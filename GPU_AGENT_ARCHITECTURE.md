# GPU-Accelerated Biomedical Agent — System Architecture

## Overview

This document describes a system that replaces Biomni's 178 CPU-based tool functions
with GPU-accelerated equivalents, orchestrated by the Claude Agent SDK, and provisioned
via NVIDIA NGC containers + uv for fast cold starts.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    LAYER 1: AGENT ORCHESTRATOR                         │
│                                                                        │
│  Claude Agent SDK (claude-agent-sdk)                                   │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────────────┐   │
│  │ Orchestrator│ │ Subagents  │ │ Tool       │ │ Session Management │   │
│  │ Agent      │ │ (parallel) │ │ Selection  │ │ (resume, compact)  │   │
│  └─────┬──────┘ └─────┬──────┘ └─────┬──────┘ └────────┬───────────┘   │
│        │              │              │                  │              │
├────────┼──────────────┼──────────────┼──────────────────┼──────────────┤
│        │     LAYER 2: MCP TOOL SERVERS                  │              │
│        │                                                │              │
│  ┌─────┴──────────────────────────────────────────┐     │              │
│  │ Domain MCP Servers (one per biomedical domain)  │     │              │
│  │                                                 │     │              │
│  │ ┌──────────┐ ┌──────────┐ ┌──────────────────┐ │     │              │
│  │ │genomics  │ │pharma    │ │database (45 APIs)│ │     │              │
│  │ │13 tools  │ │15 tools  │ │network I/O only  │ │     │              │
│  │ ├──────────┤ ├──────────┤ ├──────────────────┤ │     │              │
│  │ │immunology│ │genetics  │ │literature        │ │     │              │
│  │ │10 tools  │ │9 tools   │ │7 tools           │ │     │              │
│  │ ├──────────┤ ├──────────┤ ├──────────────────┤ │     │              │
│  │ │mol_bio   │ │cell_bio  │ │systems_biology   │ │     │              │
│  │ │18 tools  │ │5 tools   │ │6 tools           │ │     │              │
│  │ ├──────────┤ ├──────────┤ ├──────────────────┤ │     │              │
│  │ │cancer_bio│ │micro_bio │ │biochemistry      │ │     │              │
│  │ │5 tools   │ │12 tools  │ │6 tools           │ │     │              │
│  │ ├──────────┤ ├──────────┤ ├──────────────────┤ │     │              │
│  │ │bioenginr │ │pathology │ │physiology        │ │     │              │
│  │ │7 tools   │ │7 tools   │ │11 tools          │ │     │              │
│  │ ├──────────┤ ├──────────┤ ├──────────────────┤ │     │              │
│  │ │biophysics│ │synth_bio │ │support_tools     │ │     │              │
│  │ │3 tools   │ │8 tools   │ │2 tools           │ │     │              │
│  │ └──────────┘ └──────────┘ └──────────────────┘ │     │              │
│  └────────────────────────┬────────────────────────┘     │              │
│                           │                              │              │
├───────────────────────────┼──────────────────────────────┼──────────────┤
│                           │     LAYER 3: COMPUTE BACKEND │              │
│                           │                              │              │
│  ┌────────────────────────┼──────────────────────────────┼────────────┐ │
│  │                        ▼                              ▼            │ │
│  │  ┌─────────────────────────┐  ┌──────────────────────────────┐    │ │
│  │  │   GPU Compute Pool      │  │   CPU/Network Compute Pool   │    │ │
│  │  │                         │  │                              │    │ │
│  │  │ RAPIDS (cuDF,cuML,cuG)  │  │ API proxies (NCBI, UniProt) │    │ │
│  │  │ Parabricks (alignment)  │  │ BioPython wrappers           │    │ │
│  │  │ BioNeMo (folding, dock) │  │ Literature search            │    │ │
│  │  │ rapids-singlecell       │  │ Data lake queries            │    │ │
│  │  │ DiffDock / Vina-GPU     │  │ Wet lab protocols            │    │ │
│  │  │ scVI / Harmony-GPU      │  │                              │    │ │
│  │  │ MACS2-GPU (atacseq)     │  │                              │    │ │
│  │  └─────────────────────────┘  └──────────────────────────────┘    │ │
│  └───────────────────────────────────────────────────────────────────┘ │
│                                                                        │
├────────────────────────────────────────────────────────────────────────┤
│                    LAYER 4: DATA & PROVISIONING                        │
│                                                                        │
│  ┌─────────────────┐ ┌──────────────────┐ ┌────────────────────────┐   │
│  │ Data Lake        │ │ NGC Containers   │ │ uv Package Manager    │   │
│  │ 78 datasets      │ │ Pre-built images │ │ 10-100x faster pip    │   │
│  │ parquet/h5ad/pkl │ │ GPU drivers incl │ │ Python env in <5s     │   │
│  └─────────────────┘ └──────────────────┘ └────────────────────────┘   │
└────────────────────────────────────────────────────────────────────────┘
```

---

## LAYER 1: Agent Orchestrator (Claude Agent SDK)

### 1.1 Why Agent SDK, Not Raw Claude API or LangGraph

Biomni uses LangGraph + XML tag parsing. We replace this entirely with the Claude Agent SDK.

| Biomni Approach | Agent SDK Equivalent | Why SDK Wins |
|---|---|---|
| XML `<execute>` tag parsing with regex | Native tool calling via MCP | Type-safe, no regex fragility |
| Custom LangGraph state machine | Built-in agent loop with `query()` | Zero boilerplate |
| `ToolRetriever` (LLM picks indices) | Claude's native tool selection | Claude reads tool descriptions natively |
| Manual code execution sandbox | Built-in `Bash` tool | Sandboxed, permission-controlled |
| No subagent support | `Task` tool with `AgentDefinition` | Parallel subagents for domain isolation |
| No session management | `session_id` resume + compaction | Long-running research sessions |
| No permission control | `permission_mode` system | Safety for destructive operations |

### 1.2 Core Orchestrator Implementation

```python
import asyncio
from claude_agent_sdk import (
    query,
    ClaudeAgentOptions,
    AgentDefinition,
    ResultMessage,
    SystemMessage,
)

SYSTEM_PROMPT = """
You are a GPU-accelerated biomedical research agent.

You have access to 18 domain-specific MCP tool servers covering:
genomics, pharmacology, immunology, genetics, molecular biology,
cell biology, cancer biology, microbiology, biochemistry, biophysics,
bioengineering, pathology, physiology, synthetic biology, systems biology,
literature search, database queries, and support tools.

You also have access to subagents for parallel exploration.

WORKFLOW:
1. Analyze the user's research question
2. Create a numbered plan with checkboxes
3. Select relevant tools from the MCP servers
4. Execute analysis steps, updating the plan after each
5. Synthesize results and provide a final answer

IMPORTANT:
- For heavy compute (alignment, folding, docking), tools automatically
  dispatch to GPU backends. You do not need to manage GPU allocation.
- For database queries, tools call public APIs directly.
- Always print intermediate results so the user can track progress.
- When working with large datasets, prefer GPU-accelerated libraries
  (cuDF over pandas, rapids-singlecell over scanpy).
"""


async def run_biomedical_agent(user_query: str, data_dir: str = "./data"):
    session_id = None

    async for message in query(
        prompt=user_query,
        options=ClaudeAgentOptions(
            cwd=data_dir,
            system_prompt=SYSTEM_PROMPT,
            model="claude-opus-4-6",
            thinking={"type": "adaptive"},

            # --- Tools ---
            # Task = spawn subagents, ToolSearch = dynamic tool discovery
            allowed_tools=["Read", "Write", "Bash", "Glob", "Grep",
                           "Task", "ToolSearch", "TodoWrite"],
            setting_sources=["project"],  # Load CLAUDE.md, skills from cwd
            effort="high",  # Thorough reasoning for research tasks

            # --- MCP Servers (one per domain) ---
            mcp_servers={
                "genomics":        _mcp_server("genomics"),
                "pharmacology":    _mcp_server("pharmacology"),
                "database":        _mcp_server("database"),
                "immunology":      _mcp_server("immunology"),
                "genetics":        _mcp_server("genetics"),
                "molecular_bio":   _mcp_server("molecular_biology"),
                "cell_bio":        _mcp_server("cell_biology"),
                "cancer_bio":      _mcp_server("cancer_biology"),
                "microbiology":    _mcp_server("microbiology"),
                "biochemistry":    _mcp_server("biochemistry"),
                "biophysics":      _mcp_server("biophysics"),
                "bioengineering":  _mcp_server("bioengineering"),
                "pathology":       _mcp_server("pathology"),
                "physiology":      _mcp_server("physiology"),
                "synthetic_bio":   _mcp_server("synthetic_biology"),
                "systems_bio":     _mcp_server("systems_biology"),
                "literature":      _mcp_server("literature"),
            },

            # --- Subagents for parallel research ---
            agents={
                "data-explorer": AgentDefinition(
                    description="Explores datasets in the data lake. Use for "
                                "understanding data schemas, column names, "
                                "and basic statistics before analysis.",
                    prompt="You are a data exploration specialist. "
                           "Examine the requested dataset and report its "
                           "schema, shape, sample rows, and relevant columns.",
                    tools=["Read", "Bash", "Glob", "Grep"],
                ),
                "literature-reviewer": AgentDefinition(
                    description="Searches biomedical literature for context. "
                                "Use when the user needs background on a gene, "
                                "disease, pathway, or drug.",
                    prompt="You are a biomedical literature specialist. "
                           "Search PubMed, arXiv, and Google Scholar for "
                           "relevant papers and summarize findings.",
                    tools=["Bash", "WebSearch", "WebFetch"],
                ),
                "gpu-compute": AgentDefinition(
                    description="Runs GPU-accelerated analysis tasks. Use for "
                                "single-cell analysis, molecular docking, "
                                "variant calling, or protein folding.",
                    prompt="You are a GPU compute specialist. Execute the "
                           "requested analysis using GPU-accelerated tools. "
                           "Report results with timings.",
                    tools=["Bash", "Read", "Write"],
                ),
            },

            # --- Safety ---
            permission_mode="acceptEdits",  # Auto-approve file edits
            max_turns=50,
            max_budget_usd=10.0,
        ),
    ):
        if isinstance(message, SystemMessage) and message.subtype == "init":
            session_id = message.session_id
        if isinstance(message, ResultMessage):
            if message.subtype == "success":
                return message.result, session_id
            elif message.subtype == "error_max_turns":
                print(f"Hit turn limit. Resume with session {session_id}.")
                return None, session_id
            elif message.subtype == "error_max_budget_usd":
                if message.total_cost_usd is not None:
                    print(f"Hit budget. Cost: ${message.total_cost_usd:.4f}")
                return None, session_id
            else:
                print(f"Stopped: {message.subtype}")
                return None, session_id


def _mcp_server(domain: str) -> dict:
    """Return MCP server config for a biomedical domain."""
    return {
        "command": "uv",
        "args": ["run", "python", "-m", f"bioagent.mcp_servers.{domain}"],
        "env": {
            "DATA_LAKE_PATH": "./data/data_lake",
            "GPU_BACKEND": "auto",
        },
    }
```

### 1.3 Tool Selection: How Claude Replaces Biomni's ToolRetriever

Biomni's retriever dumps all 178 tool descriptions into a prompt, asks an LLM to pick
indices, and parses with regex. This adds latency (extra LLM call) and is fragile.

With the Agent SDK + MCP servers, Claude does this natively:

```
Biomni Flow (2 LLM calls):
  User query -> LLM #1 (retriever, picks tool indices) -> LLM #2 (executes)

Agent SDK Flow (1 LLM call):
  User query -> Claude reads MCP tool descriptions -> Claude calls tools directly
```

178 tool descriptions x ~80 tokens each = ~14K tokens. Fits easily in 200K context.
No separate retriever needed.

If tool count grows beyond reasonable limits, use Claude's server-side Tool Search tool
which dynamically discovers tools without loading all definitions into context.

### 1.4 Session Management for Long Research

```python
# Resume a multi-hour research session
async for message in query(
    prompt="Continue the GWAS analysis. Now run fine-mapping on significant loci.",
    options=ClaudeAgentOptions(resume=previous_session_id),
):
    if isinstance(message, ResultMessage):
        print(message.result)
```

For sessions approaching 200K context, compaction triggers automatically:
```python
options = ClaudeAgentOptions(betas=["compact-2026-01-12"])
```

---

## LAYER 2: MCP Tool Servers (One Per Domain)

### 2.1 Why One Server Per Domain (18 servers)

| Approach | Pros | Cons |
|---|---|---|
| One giant server (all 178 tools) | Simple deployment | Massive memory, slow startup |
| One server per tool (178 servers) | Perfect isolation | Too many processes |
| **One per domain (18 servers)** | **Balanced isolation, shared GPU context** | Slightly more config |

### 2.2 MCP Server Implementation Pattern

Each domain server follows this pattern:

```python
# bioagent/mcp_servers/genomics.py
import os
from claude_agent_sdk import tool, create_sdk_mcp_server

DATA_LAKE = os.environ.get("DATA_LAKE_PATH", "./data/data_lake")


@tool(
    "annotate_celltype_scrna",
    "Annotate cell types in scRNA-seq data using marker genes and LLM "
    "classification. Input: path to .h5ad file, species/tissue info. "
    "Output: annotated AnnData saved to disk with cluster labels.",
    {
        "adata_path": str,
        "data_info": str,
        "cluster_method": str,
    },
)
async def annotate_celltype_scrna(args):
    import rapids_singlecell as rsc  # GPU-accelerated scanpy
    import scanpy as sc

    adata = sc.read_h5ad(args["adata_path"])

    # GPU-accelerated preprocessing
    rsc.pp.neighbors(adata)           # 50x faster than sc.pp.neighbors
    rsc.tl.leiden(adata)              # 30x faster
    rsc.tl.umap(adata)               # 100x faster
    rsc.tl.rank_genes_groups(adata, groupby="leiden")

    markers = {}
    genes = adata.uns["rank_genes_groups"]["names"]
    for col in genes.dtype.names:
        markers[col] = list(genes[col][:20])

    out_path = args["adata_path"].replace(".h5ad", "_annotated.h5ad")
    adata.write_h5ad(out_path)

    return {"content": [{
        "type": "text",
        "text": f"Annotated {len(set(adata.obs['leiden']))} clusters. "
                f"Saved to {out_path}. Top markers: {markers}"
    }]}


@tool(
    "create_scvi_embeddings",
    "Create scVI latent embeddings for scRNA-seq batch integration. "
    "Trains a deep generative model natively on GPU.",
    {"adata_path": str, "n_latent": int, "batch_key": str},
)
async def create_scvi_embeddings(args):
    import scvi
    import scanpy as sc

    adata = sc.read_h5ad(args["adata_path"])
    scvi.model.SCVI.setup_anndata(adata, batch_key=args.get("batch_key"))
    model = scvi.model.SCVI(adata, n_latent=args.get("n_latent", 30))
    model.train(max_epochs=100, accelerator="gpu")

    adata.obsm["X_scVI"] = model.get_latent_representation()
    out_path = args["adata_path"].replace(".h5ad", "_scvi.h5ad")
    adata.write_h5ad(out_path)

    return {"content": [{"type": "text", "text": f"scVI embeddings saved to {out_path}"}]}


@tool(
    "gene_set_enrichment_analysis",
    "Run GSEA using gseapy. Input: gene list. Output: enriched pathways.",
    {"gene_list": list, "gene_sets": str, "organism": str},
)
async def gene_set_enrichment_analysis(args):
    import gseapy
    result = gseapy.enrichr(
        gene_list=args["gene_list"],
        gene_sets=args.get("gene_sets", "KEGG_2021_Human"),
        organism=args.get("organism", "human"),
        outdir=None,
    )
    return {"content": [{"type": "text", "text": str(result.results.head(20).to_dict("records"))}]}


# ... remaining 10 genomics tools ...

server = create_sdk_mcp_server("genomics-tools", tools=[
    annotate_celltype_scrna,
    create_scvi_embeddings,
    gene_set_enrichment_analysis,
])

if __name__ == "__main__":
    server.run()
```

### 2.3 Complete Server Directory

```
bioagent/mcp_servers/
├── genomics.py          # 13 tools: scRNA, GSEA, ChIP-seq, Hi-C
├── pharmacology.py      # 15 tools: DiffDock, Vina, ADMET, repurposing
├── database.py          # 45 tools: UniProt, PDB, ClinVar, GWAS, BLAST
├── immunology.py        # 10 tools: ATAC-seq, flow cytometry, IHC
├── genetics.py          #  9 tools: liftover, fine-mapping, CRISPR, phylogeny
├── molecular_biology.py # 18 tools: ORF annotation, primer design, cloning
├── cell_biology.py      #  5 tools: cell cycle, motility, FACS
├── cancer_biology.py    #  5 tools: DDR network, somatic mutations, NMF
├── microbiology.py      # 12 tools: colony counting, genome annotation
├── biochemistry.py      #  6 tools: CD spectra, enzyme kinetics, ITC
├── biophysics.py        #  3 tools: disorder prediction, morphology
├── bioengineering.py    #  7 tools: CRISPR editing, calcium imaging
├── pathology.py         #  7 tools: histology, bone microCT
├── physiology.py        # 11 tools: MRI, ABR, hemodynamics
├── synthetic_biology.py #  8 tools: genome engineering, codon optimization
├── systems_biology.py   #  6 tools: FBA, signaling networks
├── literature.py        #  7 tools: PubMed, arXiv, Scholar, PDF extraction
└── support_tools.py     #  2 tools: Python REPL, source code reader
```

---

## LAYER 3: Compute Backend

### 3.1 Cold Start Analysis

This is the critical question: when a user asks a question, how fast
can each tool become available?

```
COLD START TIERS:

Tier 1: INSTANT (< 2s) — 70 tools (39%)
├── All 45 database/API tools (requests + json)
├── All 7 literature tools (requests + BeautifulSoup)
├── Light CPU tools: protocols, restriction enzymes, liftover
├── HOW: Pure Python with tiny deps. Pre-installed in base container.
└── uv install fallback: ~3 seconds

Tier 2: FAST (2-10s) — 60 tools (34%)
├── Medium CPU tools: image analysis, curve fitting, statistics
├── scipy/sklearn/scikit-image based tools
├── scanpy (CPU mode) for small datasets
├── HOW: Pre-installed in bioagent-cpu container = instant.
│        uv pip install from scratch = 5-8 seconds.
└── Pre-built container eliminates this entirely.

Tier 3: MODERATE (10-30s) — 30 tools (17%)
├── GPU tools with pre-loaded libraries:
│   rapids-singlecell, cuML, cuDF (RAPIDS stack)
│   GSEA with large gene set libraries
│   Genome annotation tools
├── HOW: RAPIDS NGC container has everything.
│        Cold start = container start + CUDA init (~10s)
│        Warm start = instant (container already running)
└── NGC IMAGE: nvcr.io/nvidia/rapidsai/notebooks:24.04

Tier 4: SLOW FIRST TIME (30-120s), FAST AFTER — 18 tools (10%)
├── Deep learning model loading:
│   DiffDock (~60s model load, ~5s per inference after)
│   scVI training (~30s setup, minutes for training)
│   AlphaFold2/ESMFold (~60-120s model load)
│   Cellpose (~15s model load)
│   AutoDock Vina-GPU (~10s setup)
├── HOW: Run as PERSISTENT SERVICES (always-on).
│        Agent calls them via HTTP -> <1s response.
│        OR: Pre-warm container on session start.
├── NGC IMAGES:
│   nvcr.io/nvidia/clara/bionemo-framework:1.5
│   nvcr.io/nvidia/clara/clara-parabricks:4.3.1
└── This eliminates cold start entirely for DL tools.

WARM START (all containers running):
ALL 178 tools respond in < 2 seconds (excluding actual compute time)
```

### 3.2 Three Container Images

```
IMAGE 1: bioagent-cpu (covers 130 tools)
├── Base: python:3.11-slim
├── Size: ~2 GB
├── Install: uv pip install biopython requests scanpy scikit-image
│            scipy scikit-learn pandas gseapy rdkit cobra pybedtools
│            pymed scholarly arxiv pyliftover gget
├── Cold start: 3-5s with uv (0s if pre-built)
└── GPU: None needed

IMAGE 2: bioagent-rapids (covers 30 tools)
├── Base: nvcr.io/nvidia/rapidsai/notebooks:24.04
├── Size: ~8 GB (pre-built by NVIDIA)
├── Additional: rapids-singlecell, harmony-pytorch
├── Cold start: 10-15s (CUDA init)
├── GPU: 1x A100/H100 (shared across tools)
└── Key replacements:
    pandas    -> cuDF       (10-100x)
    sklearn   -> cuML       (10-50x)
    numpy     -> CuPy       (10-100x)
    networkx  -> cuGraph    (10-100x)
    scanpy    -> rapids-sc  (30-100x)

IMAGE 3: bioagent-dl (covers 18 tools)
├── Base: nvcr.io/nvidia/clara/bionemo-framework:1.5
├── Size: ~15 GB (pre-built by NVIDIA)
├── Additional: DiffDock, scVI, Cellpose, DeepPurpose
├── Cold start: 30-120s (model loading)
├── GPU: 1x A100/H100 (dedicated)
├── DEPLOYMENT: Run as persistent service (always-on)
│   Agent calls via HTTP:
│     POST /diffdock   {"smiles": "...", "pdb": "..."}
│     POST /admet      {"smiles": "..."}
│     POST /fold       {"sequence": "..."}
└── This eliminates cold start entirely for DL tools.
```

### 3.3 NVIDIA Parabricks — Replacing Entire Pipelines

For genomics heavy lifting, Parabricks replaces multiple CPU tools:

```
BIOMNI APPROACH (CPU, ~24 hours):       PARABRICKS APPROACH (GPU, ~45 min):
1. BWA-MEM alignment    ~6h             pbrun fq2bam
2. samtools sort        ~1h               --ref GRCh38.fa
3. GATK MarkDups        ~1h               --in-fq R1.fq R2.fq
4. GATK BQSR            ~2h               --out-bam aligned.bam    ~25 min
5. GATK HaplotypeCaller ~8h               --out-variants vars.vcf
6. MACS2 peaks          ~1h
7. DeepVariant          ~4h             pbrun deepvariant
                                          --ref GRCh38.fa
TOTAL: ~24 hours                          --in-bam aligned.bam     ~20 min
CPU: 32 cores                             --out-variants deep.vcf

                                        TOTAL: ~45 min on 1x A100
                                        SPEEDUP: ~32x
```

### 3.4 uv Speed Advantage

```bash
# Traditional pip (what Biomni uses implicitly):
$ time pip install scanpy gseapy rdkit scipy scikit-learn pandas
# real    1m 42s

# With uv:
$ time uv pip install scanpy gseapy rdkit scipy scikit-learn pandas
# real    0m 8s

# 12x speedup for package installation.
# Full bioagent-cpu stack (~80 packages):
$ time uv pip install -r requirements-cpu.txt
# real    0m 15s  (vs 4+ minutes with pip)
```

---

## LAYER 4: Data Layer

### 4.1 Data Lake Structure

```
data/
├── data_lake/                          # 78 datasets (from Biomni)
│   ├── public_databases/               # Freely downloadable
│   │   ├── cosmic/                     # COSMIC v101 (cancer mutations)
│   │   ├── gene_sets/                  # MSigDB, MouseMine (14 files)
│   │   ├── interactions/               # Protein-protein interactions (8 files)
│   │   ├── variants/                   # GWAS, GeneBass (5 files)
│   │   ├── expression/                 # GTEx, Protein Atlas, CZI
│   │   ├── drug_discovery/             # BindingDB, Broad hub, Enamine
│   │   ├── ontologies/                 # GO, HPO, DisGeNET
│   │   └── specialized/                # TCR, miRNA, virus-host PPI
│   └── user_data/                      # User-uploaded datasets
│
├── models/                             # Pre-downloaded model weights
│   ├── diffdock/
│   ├── cellpose/
│   └── liftover/
│
├── cache/                              # API response cache
│   ├── uniprot/
│   ├── ncbi/
│   └── pubmed/
│
└── results/{session_id}/               # Per-session output
    ├── figures/
    ├── tables/
    └── reports/
```

### 4.2 GPU-Accelerated Data Loading

```python
# Biomni (CPU):
import pandas as pd
df = pd.read_parquet("BindingDB_All.parquet")  # ~30s for 2GB

# GPU-accelerated:
import cudf
df = cudf.read_parquet("BindingDB_All.parquet")  # ~2s on A100
```

---

## COMPLETE GPU REPLACEMENT MAP

### Tier S: Massive Speedup (20-100x) — Always Use GPU

| Biomni Function | CPU Library | GPU Replacement | Speedup |
|---|---|---|---|
| `annotate_celltype_scRNA` (neighbors) | scanpy | rapids-singlecell | 50x |
| `annotate_celltype_scRNA` (leiden) | scanpy | rapids-singlecell | 30x |
| `annotate_celltype_scRNA` (umap) | scanpy | rapids-singlecell | 100x |
| `annotate_celltype_scRNA` (rank_genes) | scanpy | rapids-singlecell | 20x |
| `docking_autodock_vina` | AutoDock Vina | Uni-Dock (GPU) | 100x |
| `perform_chipseq_peak_calling_macs2` | MACS2 | Parabricks | 20x |
| `analyze_atac_seq` | MACS2 + scanpy | Parabricks + rapids-sc | 20-50x |
| `detect_somatic_mutations` | custom | Parabricks DeepVariant | 25x |
| `perform_gene_expression_nmf` | sklearn NMF | cuML NMF | 30x |
| `decode_behavior_from_neural_traj` | sklearn | cuML | 50x |

### Tier A: Significant Speedup (5-20x) — GPU Recommended

| Biomni Function | CPU Library | GPU Replacement | Speedup |
|---|---|---|---|
| `run_diffdock_with_smiles` | DiffDock CPU | BioNeMo DiffDock | 10x |
| `predict_admet_properties` | custom MPNN | TorchDrug GPU | 10x |
| `predict_binding_affinity` | custom CNN | DeepPurpose GPU | 5x |
| `create_scvi_embeddings` | scVI | scVI (native GPU) | 5x |
| `create_harmony_embeddings` | harmony | harmony-pytorch GPU | 5x |
| `bayesian_finemapping` | PyTorch CPU | PyTorch GPU | 10x |
| `segment_cells_with_deep_learning` | custom | Cellpose-GPU | 10x |
| `analyze_chromatin_interactions` | cooler+scipy | cuDF+cuGraph | 10x |
| `perform_flux_balance_analysis` | cobra | cobra+cupy | 5x |
| `simulate_metabolic_network` | scipy ODE | torchdiffeq GPU | 10x |

### Tier B: Moderate Speedup (2-10x) — GPU Optional

| Function Category | CPU Library | GPU Replacement | Speedup |
|---|---|---|---|
| Image analysis (15 tools) | scikit-image | cuCIM | 5-10x |
| Statistical fitting (20 tools) | scipy.optimize | cupy.optimize | 2-5x |
| DataFrame ops (all pandas tools) | pandas | cuDF | 10x |
| ODE simulations (8 tools) | scipy.integrate | torchdiffeq | 5-10x |
| Graph/network analysis (5 tools) | networkx | cuGraph | 10-50x |
| Clustering/PCA (10 tools) | sklearn | cuML | 10-30x |

### Tier C: No GPU Needed — Already Fast

| Function Category | Count | Why No GPU |
|---|---|---|
| API calls (database.py) | 45 | Network I/O bound |
| Literature search | 7 | Network I/O bound |
| Protocol lookups | 5 | Returns static data |
| Restriction enzyme analysis | 4 | String matching, ms |
| Sequence parsing/annotation | 8 | BioPython, fast enough |
| Liftover coordinates | 1 | Dict lookup |
| Basic statistics | 10 | Completes in ms-seconds |

---

## IMPLEMENTATION PLAN

### Phase 1: Foundation (Week 1-2)
```
1. [ ] Set up project structure (bioagent/)
2. [ ] Implement base MCP server pattern
3. [ ] Port database.py (45 tools) — no GPU, pure API wrappers
4. [ ] Port literature.py (7 tools) — no GPU
5. [ ] Port molecular_biology.py (18 tools) — mostly CPU-light
6. [ ] Port support_tools.py (2 tools) — Python REPL
7. [ ] Wire up Claude Agent SDK orchestrator with these 4 servers
8. [ ] Test end-to-end: user query -> agent -> MCP tool -> result
```

### Phase 2: GPU Acceleration (Week 3-4)
```
1. [ ] Set up RAPIDS NGC container (bioagent-rapids)
2. [ ] Port genomics.py with rapids-singlecell (13 tools)
3. [ ] Port immunology.py with rapids-singlecell (10 tools)
4. [ ] Port cancer_biology.py with cuML/cuDF (5 tools)
5. [ ] Port genetics.py with GPU fine-mapping (9 tools)
6. [ ] Benchmark: CPU vs GPU for each tool
```

### Phase 3: Deep Learning Services (Week 5-6)
```
1. [ ] Set up BioNeMo NGC container (bioagent-dl)
2. [ ] Port pharmacology.py — DiffDock, ADMET, binding affinity (15 tools)
3. [ ] Set up persistent DL model services
4. [ ] Port microbiology.py — cell segmentation DL (12 tools)
5. [ ] Port bioengineering.py — CRISPR, calcium imaging (7 tools)
```

### Phase 4: Remaining Domains (Week 7-8)
```
1. [ ] Port biochemistry.py (6 tools)
2. [ ] Port biophysics.py (3 tools)
3. [ ] Port cell_biology.py (5 tools)
4. [ ] Port pathology.py (7 tools)
5. [ ] Port physiology.py (11 tools)
6. [ ] Port synthetic_biology.py (8 tools)
7. [ ] Port systems_biology.py (6 tools)
```

### Phase 5: Integration (Week 9-10)
```
1. [ ] Data lake with cuDF-optimized parquet loading
2. [ ] API response caching layer
3. [ ] Subagent patterns for parallel research
4. [ ] Session management (resume, compaction)
5. [ ] Benchmarking suite (reproduce Biomni's 100-task eval)
6. [ ] Deployment scripts (Docker Compose / Kubernetes)
```

---

## KEY ARCHITECTURAL DECISIONS

### Decision 1: MCP Servers via Agent SDK (not raw Claude API tools)

The Agent SDK's `mcp_servers` parameter lets each domain run as an
isolated process. Tools are discovered automatically. No manual tool
schema management. Hot-reloadable during development.

### Decision 2: ToolSearch for on-demand tool discovery

The Agent SDK has a built-in `ToolSearch` tool that lets Claude dynamically
discover tools from MCP servers WITHOUT preloading all 178 definitions.
This is Biomni's ToolRetriever built into the SDK natively.

Two strategies:
- **Preload all (simple)**: 178 tools x ~80 tokens = ~14K tokens. Works.
  But each MCP server loads ALL schemas into every request.
- **ToolSearch (production)**: Tools discovered on-demand. Context cost
  scales with tools actually USED, not AVAILABLE. Replaces Biomni's
  entire `retriever.py` with zero custom code.

### Decision 3: Three-tier container strategy

- bioagent-cpu: Always running, handles 73% of tools
- bioagent-rapids: Started on demand, 10s cold start, handles 17%
- bioagent-dl: Persistent service, zero cold start, handles 10%

Balances cost (no GPU for UniProt queries) with latency (DL models always warm).

### Decision 4: uv over pip/conda

10-100x faster than pip. Installing full CPU stack: 15s vs 4min.
Critical for cold starts and on-demand dependency installation.

### Decision 5: Session resumption + compaction

Biomedical research sessions span hours. Session resumption preserves
full context. Compaction handles sessions approaching 200K context
by summarizing earlier turns.

---

## ADDENDUM: Corrections From Latest Agent SDK Docs (March 2026)

### Correction 1: Subagents use `Task` tool, not `Agent`

The Agent SDK invokes subagents via the **`Task`** tool:

```python
# CORRECT: Include Task in allowed_tools for subagent access
allowed_tools=["Read", "Write", "Bash", "Glob", "Grep", "Task"]

agents={
    "code-reviewer": AgentDefinition(
        description="Expert code reviewer.",
        prompt="Analyze code quality.",
        tools=["Read", "Glob", "Grep"],
    )
}
```

### Correction 2: ToolSearch replaces Biomni's entire ToolRetriever

The SDK's built-in `ToolSearch` tool dynamically discovers tools from MCP
servers without preloading all schemas. This is the production-recommended
approach for 178+ tools:

```python
# Claude sees "predict ADMET for aspirin"
# 1. Calls ToolSearch("ADMET pharmacology drug prediction")
# 2. ToolSearch returns matching tools from connected MCP servers
# 3. Claude calls the discovered tool
# No custom retriever code needed.
```

### Correction 3: setting_sources loads CLAUDE.md and skills

```python
options=ClaudeAgentOptions(
    setting_sources=["project"],  # Loads CLAUDE.md, skills/, commands/
)
```

This means our data lake descriptions and library catalog go in CLAUDE.md:

```markdown
# CLAUDE.md (in project root)

## Biomedical Data Lake
Available at ./data/data_lake/:
- cosmic/: Cancer mutations, gene census (COSMIC v101)
- gene_sets/: MSigDB hallmark, curated, immunologic
- variants/: GWAS catalog, GeneBass pLoF/missense
- expression/: GTEx tissue TPM, Human Protein Atlas

## Summary Instructions
When summarizing this conversation, always preserve:
- Current research objective and acceptance criteria
- File paths that have been read or modified
- Analysis results and intermediate findings
- Tool errors and how they were resolved
```

### Correction 4: Effort levels for cost optimization

```python
# Simple database query
effort="low"     # "What genes associate with BRCA1?" -> query API -> done

# Standard analysis
effort="medium"  # "Run GSEA on this gene list" -> format -> done

# Complex research (default)
effort="high"    # "Analyze scRNA-seq and identify novel cell types"

# Deep investigation (Opus 4.6 only)
effort="max"     # "Design CRISPR screen for DNA repair in glioblastoma"
```

### Correction 5: ResultMessage subtypes for error handling

```python
if isinstance(message, ResultMessage):
    if message.subtype == "success":
        print(message.result)
    elif message.subtype == "error_max_turns":
        print(f"Hit turn limit. Resume session {message.session_id}")
    elif message.subtype == "error_max_budget_usd":
        if message.total_cost_usd is not None:
            print(f"Hit budget at ${message.total_cost_usd:.4f}")
    elif message.subtype == "error_during_execution":
        print("API or execution error")
```

### Correction 6: Compaction with customizable preservation

Context compaction fires automatically at ~200K. Customize what gets
preserved via CLAUDE.md (loaded by setting_sources):

```markdown
## Summary Instructions
When summarizing, always preserve:
- The current research objective
- All file paths modified
- Gene lists, variant IDs, dataset names
- Statistical results and p-values
```

### Correction 7: Parallel tool execution rules

Read-only tools (Read, Glob, Grep, MCP readOnly tools) run concurrently.
State-modifying tools (Edit, Write, Bash) run sequentially.
Mark MCP tools as readOnly for parallel execution:

```python
@tool(
    "query_uniprot",
    "Query UniProt protein database",
    {"query": str},
    annotations={"readOnlyHint": True},  # Enables parallel execution
)
async def query_uniprot(args):
    ...
```

### New: Hooks for GPU audit and safety

```python
from claude_agent_sdk import HookMatcher

async def log_gpu_usage(input_data, tool_use_id, context):
    tool_name = input_data.get("tool_name", "unknown")
    with open("./gpu_audit.log", "a") as f:
        f.write(f"{tool_name}: {input_data}\n")
    return {}

options = ClaudeAgentOptions(
    hooks={
        "PostToolUse": [
            HookMatcher(
                matcher="diffdock|admet|scvi|cellpose|vina",
                hooks=[log_gpu_usage],
            )
        ]
    }
)
```
