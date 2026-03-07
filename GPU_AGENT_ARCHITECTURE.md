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
│        │     LAYER 2: SKILLS + MCP SERVERS               │              │
│        │                                                │              │
│  ┌─────┴──────────────────────────────────────────┐     │              │
│  │  LAYER 2: Skills (15) + MCP Servers (3)        │     │              │
│  │                                                 │     │              │
│  │  SKILLS (progressive disclosure, script-based): │     │              │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────────────┐ │     │              │
│  │  │genomics  │ │pharma    │ │molecular_biology │ │     │              │
│  │  │13 scripts│ │15 scripts│ │18 scripts        │ │     │              │
│  │  ├──────────┤ ├──────────┤ ├──────────────────┤ │     │              │
│  │  │immunology│ │genetics  │ │cell_biology      │ │     │              │
│  │  │10 scripts│ │9 scripts │ │5 scripts         │ │     │              │
│  │  ├──────────┤ ├──────────┤ ├──────────────────┤ │     │              │
│  │  │cancer_bio│ │micro_bio │ │biochemistry      │ │     │              │
│  │  │5 scripts │ │12 scripts│ │6 scripts         │ │     │              │
│  │  ├──────────┤ ├──────────┤ ├──────────────────┤ │     │              │
│  │  │bioenginr │ │pathology │ │physiology        │ │     │              │
│  │  │7 scripts │ │7 scripts │ │11 scripts        │ │     │              │
│  │  ├──────────┤ ├──────────┤ ├──────────────────┤ │     │              │
│  │  │biophysics│ │synth_bio │ │systems_biology   │ │     │              │
│  │  │3 scripts │ │8 scripts │ │6 scripts         │ │     │              │
│  │  └──────────┘ └──────────┘ └──────────────────┘ │     │              │
│  │                                                 │     │              │
│  │  MCP SERVERS (persistent state, always-on):     │     │              │
│  │  ┌──────────────────┐ ┌──────────┐ ┌─────────┐ │     │              │
│  │  │database (45 APIs)│ │literature│ │gpu-svc  │ │     │              │
│  │  │conn pools + cache│ │7 tools   │ │DL models│ │     │              │
│  │  └──────────────────┘ └──────────┘ └─────────┘ │     │              │
│  └────────────────────────┬────────────────────────┘     │              │
│                           │                              │              │
├───────────────────────────┼──────────────────────────────┼──────────────┤
│                           │     LAYER 3: COMPUTE BACKEND │              │
│                           │                              │              │
│  ┌────────────────────────┼──────────────────────────────┼────────────┐ │
│  │                        ▼                              ▼            │ │
│  │  ┌─────────────────────────┐  ┌──────────────────────────────┐    │ │
│  │  │   GPU Compute Pool      │  │   CPU/Network Compute Pool   │    │ │
│  │  │   (Skill scripts +      │  │   (MCP servers +             │    │ │
│  │  │    gpu-svc MCP server)   │  │    Skill CPU fallbacks)      │    │ │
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

You have access to:
- 15 SKILLS (progressive disclosure) covering: genomics, pharmacology,
  immunology, genetics, molecular biology, cell biology, cancer biology,
  microbiology, biochemistry, biophysics, bioengineering, pathology,
  physiology, synthetic biology, systems biology. Each skill bundles
  GPU-accelerated scripts and reference data.
- 3 MCP SERVERS (always-on) for: database queries (45 APIs), literature
  search (7 tools), and GPU inference services (DiffDock, ESMFold, etc.)
- Subagents for parallel exploration.

WORKFLOW:
1. Analyze the user's research question
2. Create a numbered plan with checkboxes
3. Use Skills for domain-specific analysis (scripts run via Bash)
4. Use MCP tools for database queries and literature search
5. Read Skill reference/ files when you need dataset schemas or examples
6. Synthesize results and provide a final answer

IMPORTANT:
- Skill scripts auto-detect GPU availability and use rapids/CUDA when present.
- Script code stays out of context — only JSON output enters your context.
- For DL inference (docking, folding, segmentation), scripts call the
  persistent gpu-services MCP server via HTTP.
- Read Skill reference/ files for dataset column names and example queries.
- If a script fails with ImportError, install with: uv pip install <pkg>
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
            # Skill = 15 domain skills (progressive disclosure)
            # Task = spawn subagents
            # ToolSearch = dynamic MCP tool discovery
            allowed_tools=["Read", "Write", "Bash", "Glob", "Grep",
                           "Task", "ToolSearch", "TodoWrite", "Skill"],
            setting_sources=["project"],  # Loads CLAUDE.md + .claude/skills/
            effort="high",  # Thorough reasoning for research tasks

            # --- MCP Servers (3 persistent-state services only) ---
            mcp_servers={
                "database":     _mcp_server("database"),
                "literature":   _mcp_server("literature"),
                "gpu-services": _mcp_server("gpu_services"),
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
                    tools=["Bash", "Read", "Write", "Skill"],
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

## LAYER 2: Skills + MCP Hybrid Architecture

### 2.1 Why Skills + MCP (Not MCP-Only)

The previous design used 18 MCP servers (one per domain). This works but has a
fundamental context cost problem: **MCP servers load ALL tool schemas into every
request**, even if only 2 of 45 database tools are needed. At ~80 tokens per
tool, 178 tools = ~14K tokens consumed on every turn.

**Agent Skills** solve this with **3-level progressive disclosure**:

```
Level 1: METADATA (~100 tokens per skill — ALWAYS loaded)
  Just the skill name + description from SKILL.md frontmatter.
  Claude sees "genomics-scrna: Analyze single-cell RNA-seq data..."
  and decides whether to invoke it. Cost: 18 skills x 100 tokens = 1,800 tokens.

Level 2: SKILL.md INSTRUCTIONS (<5K tokens — loaded ONLY when triggered)
  Full instructions, parameters, examples, constraints.
  Loaded when Claude decides to use this skill. Never loaded otherwise.

Level 3: BUNDLED SCRIPTS + REFERENCE FILES (unlimited — loaded on demand)
  Python/bash scripts that execute via Bash tool.
  Script CODE never enters context — only the OUTPUT does.
  Reference files (dataset schemas, API docs) loaded only when needed.
```

**Context cost comparison:**

| Approach | Tokens per turn (typical query using 3 tools) |
|---|---|
| 18 MCP servers (all schemas) | ~14,000 tokens (all 178 tool descriptions) |
| 18 Skills (progressive disclosure) | ~2,400 tokens (1,800 metadata + ~600 for 3 triggered skills) |
| Hybrid (Skills + targeted MCP) | ~3,000 tokens (best of both) |

### 2.2 Skills vs MCP: Decision Framework

| Criterion | Use a Skill | Use an MCP Server |
|---|---|---|
| Stateless computation | Yes — scripts run and exit | Overkill |
| Needs persistent state (connection pool, model in GPU RAM) | No | Yes — server stays alive |
| Bundled scripts/templates | Yes — perfect fit | No bundling support |
| Reference data (schemas, examples) | Yes — loaded on demand | Must be in tool descriptions |
| Real-time API with auth tokens | Possible but awkward | Yes — server manages auth state |
| Parallelizable read-only queries | Skills run via Bash | MCP with `readOnlyHint: true` |

**Result: 15 Skills + 3 MCP Servers**

```
SKILLS (15 domains — stateless, script-based):
  genomics, pharmacology, immunology, genetics, molecular_biology,
  cell_biology, cancer_biology, microbiology, biochemistry, biophysics,
  bioengineering, pathology, physiology, synthetic_biology, systems_biology

MCP SERVERS (3 domains — need persistent state or heavy real-time I/O):
  database     — 45 tools, persistent API connection pools + rate limiting
  literature   — 7 tools, streaming search results + session-based pagination
  gpu-services — persistent DL models in GPU RAM (DiffDock, ESMFold, Cellpose)
```

### 2.3 Skill Architecture: Filesystem Layout

```
.claude/skills/
├── genomics-scrna/
│   ├── SKILL.md                    # Metadata + instructions (<5K tokens)
│   ├── scripts/
│   │   ├── annotate_celltypes.py   # GPU: rapids-singlecell
│   │   ├── create_scvi_embeddings.py
│   │   ├── run_gsea.py
│   │   ├── chipseq_peaks.py        # GPU: Parabricks MACS2
│   │   ├── hic_analysis.py
│   │   └── common.py               # Shared utilities (logging, I/O)
│   └── reference/
│       ├── h5ad_schema.md          # AnnData format reference
│       ├── marker_genes.json       # Known cell type markers
│       └── gene_sets_catalog.md    # Available MSigDB collections
│
├── pharmacology-drug/
│   ├── SKILL.md
│   ├── scripts/
│   │   ├── predict_admet.py        # GPU: TorchDrug
│   │   ├── dock_molecule.py        # GPU: Uni-Dock or DiffDock service
│   │   ├── binding_affinity.py     # GPU: DeepPurpose
│   │   ├── drug_repurposing.py
│   │   └── virtual_screening.py
│   └── reference/
│       ├── admet_endpoints.md      # ADMET property definitions
│       └── smiles_guide.md         # SMILES notation reference
│
├── immunology-analysis/
│   ├── SKILL.md
│   ├── scripts/
│   │   ├── tcr_analysis.py
│   │   ├── atacseq_analysis.py     # GPU: Parabricks + rapids-sc
│   │   ├── flow_cytometry.py
│   │   └── immune_deconv.py
│   └── reference/
│       └── immune_cell_markers.json
│
├── genetics-variants/
│   ├── SKILL.md
│   ├── scripts/
│   │   ├── fine_mapping.py         # GPU: PyTorch
│   │   ├── liftover_coords.py
│   │   ├── gwas_analysis.py
│   │   ├── crispr_design.py
│   │   └── variant_annotation.py
│   └── reference/
│       └── genome_builds.md
│
├── molecular-biology/
│   ├── SKILL.md
│   ├── scripts/
│   │   ├── primer_design.py
│   │   ├── orf_annotation.py
│   │   ├── restriction_analysis.py
│   │   ├── sequence_alignment.py
│   │   └── cloning_design.py
│   └── reference/
│       └── codon_tables.json
│
├── cell-biology/
│   ├── SKILL.md
│   └── scripts/
│       ├── cell_cycle_analysis.py
│       ├── motility_tracking.py
│       └── facs_gating.py
│
├── cancer-biology/
│   ├── SKILL.md
│   ├── scripts/
│   │   ├── somatic_mutations.py    # GPU: Parabricks DeepVariant
│   │   ├── expression_nmf.py       # GPU: cuML NMF
│   │   └── ddr_network.py
│   └── reference/
│       └── cosmic_schema.md
│
├── microbiology-genomics/
│   ├── SKILL.md
│   ├── scripts/
│   │   ├── colony_counting.py      # GPU: Cellpose service
│   │   ├── genome_annotation.py
│   │   ├── phylogenetics.py
│   │   └── amr_prediction.py
│   └── reference/
│       └── bacterial_markers.json
│
├── biochemistry-structural/
│   ├── SKILL.md
│   └── scripts/
│       ├── cd_spectra.py
│       ├── enzyme_kinetics.py
│       └── itc_analysis.py
│
├── biophysics-modeling/
│   ├── SKILL.md
│   └── scripts/
│       ├── disorder_prediction.py
│       └── morphology_analysis.py
│
├── bioengineering-design/
│   ├── SKILL.md
│   └── scripts/
│       ├── crispr_editing.py
│       ├── calcium_imaging.py      # GPU: cuCIM
│       └── protein_design.py
│
├── pathology-imaging/
│   ├── SKILL.md
│   ├── scripts/
│   │   ├── histology_segmentation.py  # GPU: cuCIM + Cellpose
│   │   ├── bone_microct.py
│   │   └── slide_analysis.py
│   └── reference/
│       └── stain_protocols.md
│
├── physiology-modeling/
│   ├── SKILL.md
│   ├── scripts/
│   │   ├── mri_analysis.py
│   │   ├── hemodynamics.py         # GPU: torchdiffeq
│   │   ├── abr_analysis.py
│   │   └── ecg_processing.py
│   └── reference/
│       └── physiological_norms.json
│
├── synthetic-biology/
│   ├── SKILL.md
│   └── scripts/
│       ├── codon_optimization.py
│       ├── gene_circuit_design.py
│       └── genome_engineering.py
│
└── systems-biology/
    ├── SKILL.md
    ├── scripts/
    │   ├── flux_balance.py
    │   ├── signaling_network.py    # GPU: cuGraph
    │   └── metabolic_simulation.py # GPU: torchdiffeq
    └── reference/
        └── pathway_databases.md
```

### 2.4 SKILL.md Anatomy (Example: genomics-scrna)

```markdown
---
name: genomics-scrna
description: >
  Analyze single-cell RNA-seq data with GPU acceleration.
  Supports cell type annotation, batch integration (scVI, Harmony),
  gene set enrichment (GSEA), ChIP-seq peak calling, and Hi-C
  chromatin interaction analysis. Uses rapids-singlecell for
  30-100x speedup over scanpy on GPU.
---

# Single-Cell & Genomics Analysis

## Available Scripts

### Cell Type Annotation
Run: `bash -c "python .claude/skills/genomics-scrna/scripts/annotate_celltypes.py --input <h5ad_path> --species <human|mouse> --tissue <tissue>"`
- Input: .h5ad file (AnnData format)
- Output: Annotated .h5ad with cluster labels + marker gene table
- GPU: Yes (rapids-singlecell — 50x faster neighbors, 100x faster UMAP)
- Reference: See `reference/marker_genes.json` for known markers

### scVI Batch Integration
Run: `bash -c "python .claude/skills/genomics-scrna/scripts/create_scvi_embeddings.py --input <h5ad_path> --batch-key <batch_col> --n-latent <30>"`
- Input: .h5ad with batch column
- Output: .h5ad with X_scVI embedding
- GPU: Yes (native PyTorch GPU training)

### Gene Set Enrichment (GSEA)
Run: `bash -c "python .claude/skills/genomics-scrna/scripts/run_gsea.py --genes '<gene1,gene2,...>' --gene-sets <KEGG_2021_Human> --organism <human>"`
- Input: Comma-separated gene list
- Output: Top 20 enriched pathways with p-values

### ChIP-seq Peak Calling
Run: `bash -c "python .claude/skills/genomics-scrna/scripts/chipseq_peaks.py --treatment <bam_path> --control <bam_path>"`
- GPU: Yes (Parabricks MACS2 — 20x speedup)

### Hi-C Analysis
Run: `bash -c "python .claude/skills/genomics-scrna/scripts/hic_analysis.py --cool <cool_path> --resolution <10000>"`
- GPU: Yes (cuDF + cuGraph for contact matrices)

## Data Lake Resources
- Gene sets: `./data/data_lake/gene_sets/` (MSigDB hallmark, curated, immunologic)
- Expression: `./data/data_lake/expression/` (GTEx, HPA, CZI)

## When to Use Reference Files
- Read `reference/h5ad_schema.md` if user provides unfamiliar AnnData format
- Read `reference/marker_genes.json` for canonical cell type markers
- Read `reference/gene_sets_catalog.md` to help user choose gene set libraries
```

### 2.5 How Progressive Disclosure Works at Runtime

```
User: "Annotate cell types in my scRNA-seq data at /data/pbmc.h5ad"

STEP 1 — Claude sees 15 skill metadata entries (~1,800 tokens total):
  "genomics-scrna: Analyze single-cell RNA-seq data with GPU acceleration..."
  "pharmacology-drug: Predict ADMET properties, molecular docking..."
  "immunology-analysis: TCR analysis, ATAC-seq, flow cytometry..."
  ... (12 more, ~100 tokens each)

STEP 2 — Claude triggers genomics-scrna skill (~2K tokens loaded):
  Full SKILL.md with script paths, parameters, examples.
  Claude reads the "Cell Type Annotation" section.

STEP 3 — Claude executes via Bash (0 tokens for script code):
  Bash("python .claude/skills/genomics-scrna/scripts/annotate_celltypes.py \
        --input /data/pbmc.h5ad --species human --tissue blood")

  Script runs rapids-singlecell on GPU. Only OUTPUT enters context:
  "Annotated 12 clusters. Saved to /data/pbmc_annotated.h5ad.
   Top markers: {'0': ['CD3D','CD3E',...], '1': ['CD14','LYZ',...]}"

STEP 4 — If Claude needs marker reference (~500 tokens, on demand):
  Read(".claude/skills/genomics-scrna/reference/marker_genes.json")
  Uses known markers to assign labels: cluster 0 = T cells, cluster 1 = Monocytes

TOTAL CONTEXT COST: ~2,500 tokens (vs ~14,000 with all-MCP approach)
```

### 2.6 Bundled Script Pattern (Example)

Scripts are self-contained Python files with CLI interfaces. They execute
via Bash — the script code NEVER enters Claude's context window.

```python
# .claude/skills/genomics-scrna/scripts/annotate_celltypes.py
"""GPU-accelerated scRNA-seq cell type annotation.

Runs entirely outside Claude's context. Only stdout/stderr is returned.
"""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Path to .h5ad file")
    parser.add_argument("--species", default="human")
    parser.add_argument("--tissue", default="unknown")
    parser.add_argument("--output", default=None, help="Output path (default: input_annotated.h5ad)")
    args = parser.parse_args()

    t0 = time.time()

    # GPU-accelerated imports (heavy — but never loaded into Claude's context)
    try:
        import rapids_singlecell as rsc
        gpu_available = True
        print("GPU mode: rapids-singlecell", file=sys.stderr)
    except ImportError:
        gpu_available = False
        print("CPU fallback: scanpy", file=sys.stderr)

    import scanpy as sc

    # Load data
    adata = sc.read_h5ad(args.input)
    print(f"Loaded {adata.shape[0]} cells x {adata.shape[1]} genes")

    # Preprocessing
    if gpu_available:
        rsc.pp.normalize_total(adata)
        rsc.pp.log1p(adata)
        rsc.pp.highly_variable_genes(adata, n_top_genes=2000)
        adata_hvg = adata[:, adata.var.highly_variable].copy()
        rsc.pp.scale(adata_hvg)
        rsc.pp.pca(adata_hvg)
        rsc.pp.neighbors(adata_hvg)
        rsc.tl.leiden(adata_hvg)
        rsc.tl.umap(adata_hvg)
        rsc.tl.rank_genes_groups(adata_hvg, groupby="leiden")
    else:
        sc.pp.normalize_total(adata)
        sc.pp.log1p(adata)
        sc.pp.highly_variable_genes(adata, n_top_genes=2000)
        adata_hvg = adata[:, adata.var.highly_variable].copy()
        sc.pp.scale(adata_hvg)
        sc.tl.pca(adata_hvg)
        sc.pp.neighbors(adata_hvg)
        sc.tl.leiden(adata_hvg)
        sc.tl.umap(adata_hvg)
        sc.tl.rank_genes_groups(adata_hvg, groupby="leiden")

    # Extract markers
    markers = {}
    genes = adata_hvg.uns["rank_genes_groups"]["names"]
    for col in genes.dtype.names:
        markers[col] = list(genes[col][:20])

    # Save
    out_path = args.output or args.input.replace(".h5ad", "_annotated.h5ad")
    adata_hvg.write_h5ad(out_path)

    elapsed = time.time() - t0
    n_clusters = len(set(adata_hvg.obs["leiden"]))

    # This JSON output is what Claude sees in context
    result = {
        "status": "success",
        "clusters": n_clusters,
        "cells": adata_hvg.shape[0],
        "output_path": out_path,
        "elapsed_seconds": round(elapsed, 1),
        "gpu_used": gpu_available,
        "top_markers": {k: v[:5] for k, v in markers.items()},
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
```

### 2.7 MCP Servers (3 Persistent Services)

The remaining 3 MCP servers handle domains that need persistent state:

```python
# bioagent/mcp_servers/database.py — 45 API tools
# Needs: connection pools, rate limiters, auth token refresh, response caching

# bioagent/mcp_servers/literature.py — 7 search tools
# Needs: session-based pagination, streaming results, PDF extraction state

# bioagent/mcp_servers/gpu_services.py — DL model inference
# Needs: models held in GPU RAM (DiffDock, ESMFold, Cellpose, ADMET)
# Exposes: predict_structure, dock_molecule, predict_admet, segment_cells
```

```
bioagent/mcp_servers/
├── database.py          # 45 tools: UniProt, PDB, ClinVar, GWAS, BLAST
│                        # Persistent connection pools + rate limiting
├── literature.py        #  7 tools: PubMed, arXiv, Scholar, PDF extraction
│                        # Session pagination + streaming
└── gpu_services.py      #  Persistent DL inference (DiffDock, ESMFold, etc.)
                         #  Called by Skill scripts via HTTP when needed
```

### 2.8 Updated Orchestrator (Skills + MCP Hybrid)

```python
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
            # Skill = progressive disclosure for 15 bio domains
            # Task = spawn subagents
            # ToolSearch = dynamic MCP tool discovery
            allowed_tools=["Read", "Write", "Bash", "Glob", "Grep",
                           "Task", "ToolSearch", "TodoWrite", "Skill"],
            setting_sources=["project"],  # Loads CLAUDE.md + .claude/skills/

            effort="high",

            # --- MCP Servers (only 3, for persistent-state domains) ---
            mcp_servers={
                "database":     _mcp_server("database"),
                "literature":   _mcp_server("literature"),
                "gpu-services": _mcp_server("gpu_services"),
            },

            # --- Subagents ---
            agents={
                "data-explorer": AgentDefinition(
                    description="Explores datasets in the data lake.",
                    prompt="Examine the dataset and report schema, shape, "
                           "sample rows, and relevant columns.",
                    tools=["Read", "Bash", "Glob", "Grep"],
                ),
                "literature-reviewer": AgentDefinition(
                    description="Searches biomedical literature for context.",
                    prompt="Search PubMed, arXiv, Scholar for relevant papers.",
                    tools=["Bash", "WebSearch", "WebFetch"],
                ),
                "gpu-compute": AgentDefinition(
                    description="Runs GPU-accelerated analysis tasks.",
                    prompt="Execute the requested GPU analysis. Report results "
                           "with timings.",
                    tools=["Bash", "Read", "Write", "Skill"],
                ),
            },

            permission_mode="acceptEdits",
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
```

---

## LAYER 3: Compute Backend (Skills-Aware)

### 3.1 How Skills Change the Compute Model

With MCP-only architecture, compute dispatch was implicit — each MCP server
decided whether to use GPU or CPU internally. With Skills, compute dispatch
becomes **explicit and visible**: each script has a clear GPU/CPU path, and
Claude can see from the SKILL.md whether GPU is required.

```
SKILL SCRIPT EXECUTION MODEL:

  Claude calls Bash("python .claude/skills/genomics-scrna/scripts/annotate_celltypes.py ...")
       │
       ▼
  Script detects compute environment:
       │
       ├── GPU available? → import rapids_singlecell (50-100x speedup)
       │                     import cudf, cuml, cugraph
       │
       └── CPU fallback?  → import scanpy, pandas, sklearn
                             (Still works, just slower)
       │
       ▼
  Script writes results to disk + prints JSON summary to stdout
       │
       ▼
  Only stdout/stderr enters Claude's context (~200-500 tokens)
  Script code (50-500 lines) stays OUT of context entirely
```

**Key insight**: Skills' bundled scripts pattern is a perfect fit for GPU tool
wrappers. A 300-line GPU script with heavy imports (rapids, torch, cudf)
executes without any of that code consuming context tokens. Only the JSON
result (~200 tokens) enters the conversation.

### 3.2 Cold Start Analysis (Skills-Aware)

```
COLD START TIERS (revised for Skills architecture):

Tier 1: INSTANT (< 2s) — 70 tools (39%)
├── All 45 database tools (MCP server — always running)
├── All 7 literature tools (MCP server — always running)
├── Light Skill scripts: restriction enzymes, liftover, protocols
├── HOW: MCP servers start with orchestrator. Skill scripts use
│        pre-installed deps in base container.
└── Context cost: ~0 tokens (MCP tools discovered on demand via ToolSearch)

Tier 2: FAST (2-10s) — 60 tools (34%)
├── Skill scripts: image analysis, curve fitting, statistics
├── scipy/sklearn/scikit-image based scripts
├── scanpy (CPU mode) for small datasets
├── HOW: Scripts call pre-installed packages. Skill metadata loaded
│        in ~100 tokens, SKILL.md only when triggered (~2K tokens).
└── Context cost: ~2,100 tokens when used, 100 tokens when not

Tier 3: MODERATE (10-30s) — 30 tools (17%)
├── GPU Skill scripts:
│   rapids-singlecell, cuML, cuDF (RAPIDS stack)
│   GSEA with large gene set libraries
│   Genome annotation tools
├── HOW: Scripts auto-detect GPU. RAPIDS NGC container pre-started.
│        Cold start = CUDA init (~10s). Warm = instant.
│        Script output only: ~300 tokens regardless of script complexity
└── NGC IMAGE: nvcr.io/nvidia/rapidsai/notebooks:24.04

Tier 4: PERSISTENT DL SERVICES — 18 tools (10%)
├── MCP gpu-services server (always-on):
│   DiffDock, ESMFold, Cellpose, ADMET models in GPU RAM
├── Skill scripts call these via HTTP:
│   requests.post("http://localhost:8080/diffdock", json={...})
├── HOW: Models pre-loaded at system start. Zero inference cold start.
│        Skill scripts are thin HTTP clients (~20 lines).
└── Context cost: Skill script output only (~200 tokens)

WARM START (containers + MCP servers running):
ALL 178 tools respond in < 2 seconds (excluding actual compute time)
```

### 3.3 Skill Scripts Calling GPU Services

For Tier 4 (DL inference), Skill scripts act as thin HTTP clients to the
persistent gpu-services MCP server:

```python
# .claude/skills/pharmacology-drug/scripts/dock_molecule.py
"""Molecular docking via DiffDock GPU service.

Thin client — the heavy model lives in the gpu-services MCP server.
"""
import argparse
import json
import requests
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--smiles", required=True)
    parser.add_argument("--pdb", required=True, help="Path to target PDB file")
    parser.add_argument("--n-poses", type=int, default=10)
    args = parser.parse_args()

    # Call persistent DiffDock service (model already in GPU RAM)
    response = requests.post(
        "http://localhost:8080/diffdock",
        json={
            "smiles": args.smiles,
            "pdb_path": args.pdb,
            "n_poses": args.n_poses,
        },
        timeout=300,
    )

    if response.status_code != 200:
        print(json.dumps({"status": "error", "message": response.text}))
        sys.exit(1)

    result = response.json()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
```

### 3.4 Three Container Images (Unchanged Strategy, Skills-Aware)

```
IMAGE 1: bioagent-cpu (runs 15 Skill script environments + 2 MCP servers)
├── Base: python:3.11-slim
├── Size: ~2 GB
├── Pre-installed: biopython requests scanpy scikit-image scipy
│                  scikit-learn pandas gseapy rdkit cobra pybedtools
│                  pymed scholarly arxiv pyliftover gget
├── Skills: All 15 domain skills' scripts run here (CPU path)
├── MCP: database.py + literature.py servers run here
├── Cold start: 0s (always running with orchestrator)
└── GPU: None needed

IMAGE 2: bioagent-rapids (GPU environment for Skill scripts)
├── Base: nvcr.io/nvidia/rapidsai/notebooks:24.04
├── Size: ~8 GB (pre-built by NVIDIA)
├── Additional: rapids-singlecell, harmony-pytorch
├── Skills: Same scripts auto-detect GPU and import rapids
├── Cold start: 10-15s (CUDA init)
├── GPU: 1x A100/H100 (shared across scripts)
└── Key replacements:
    pandas    -> cuDF       (10-100x)
    sklearn   -> cuML       (10-50x)
    numpy     -> CuPy       (10-100x)
    networkx  -> cuGraph    (10-100x)
    scanpy    -> rapids-sc  (30-100x)

IMAGE 3: bioagent-dl (persistent gpu-services MCP server)
├── Base: nvcr.io/nvidia/clara/bionemo-framework:1.5
├── Size: ~15 GB (pre-built by NVIDIA)
├── Models: DiffDock, scVI, Cellpose, DeepPurpose, ESMFold
├── MCP: gpu_services.py server (always-on, models in GPU RAM)
├── GPU: 1x A100/H100 (dedicated)
├── Skill scripts call via HTTP:
│     POST /diffdock   {"smiles": "...", "pdb": "..."}
│     POST /admet      {"smiles": "..."}
│     POST /fold       {"sequence": "..."}
└── Cold start: 0s for inference (models pre-loaded)
```

### 3.5 NVIDIA Parabricks — Replacing Entire Pipelines

For genomics heavy lifting, Parabricks replaces multiple CPU tools.
Wrapped as a Skill script that Claude invokes via Bash:

```
BIOMNI APPROACH (CPU, ~24 hours):       PARABRICKS SKILL SCRIPT (GPU, ~45 min):
1. BWA-MEM alignment    ~6h             python .claude/skills/genomics-scrna/
2. samtools sort        ~1h               scripts/run_parabricks.py \
3. GATK MarkDups        ~1h               --ref GRCh38.fa \
4. GATK BQSR            ~2h               --r1 R1.fq --r2 R2.fq \
5. GATK HaplotypeCaller ~8h               --output-dir ./results/
6. MACS2 peaks          ~1h
7. DeepVariant          ~4h             Script runs pbrun fq2bam + deepvariant
                                        internally. Claude sees only:
TOTAL: ~24 hours                        {"status":"success","bam":"aligned.bam",
CPU: 32 cores                            "vcf":"variants.vcf","elapsed":"45m"}

                                        TOTAL: ~45 min on 1x A100
                                        SPEEDUP: ~32x
                                        CONTEXT COST: ~200 tokens (JSON output)
```

### 3.6 uv Speed Advantage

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

# Skill scripts can self-install missing deps:
# #!/usr/bin/env bash
# uv pip install --quiet cooltools  # <3s if not already installed
# python .claude/skills/genomics-scrna/scripts/hic_analysis.py "$@"
```

---

## LAYER 4: Data & Provisioning (Skills-Aware)

### 4.1 Three-Tier Data Architecture

Data descriptions are split across three tiers matching the Skills
progressive disclosure model:

```
TIER 1: CLAUDE.md — Always loaded (~2K tokens)
  High-level catalog of what's available. Loaded via setting_sources=["project"].

TIER 2: Skill reference/ files — Loaded on demand (~500-2K tokens each)
  Per-domain dataset schemas, column descriptions, example queries.
  Only loaded when Claude needs them for a specific analysis.

TIER 3: Actual data files — Never in context
  Parquet, h5ad, CSV files on disk. Scripts read them directly.
  Claude only sees paths and summary statistics.
```

### 4.2 CLAUDE.md Data Catalog (Tier 1 — Always Loaded)

```markdown
# CLAUDE.md (project root)

## Biomedical Data Lake (./data/data_lake/)

### Public Databases
| Category | Path | Key Datasets |
|----------|------|-------------|
| Cancer mutations | cosmic/ | COSMIC v101 gene census, mutation data |
| Gene sets | gene_sets/ | MSigDB hallmark, curated, immunologic (14 files) |
| Protein interactions | interactions/ | STRING, BioGRID, IntAct (8 files) |
| Genetic variants | variants/ | GWAS catalog, GeneBass pLoF/missense (5 files) |
| Gene expression | expression/ | GTEx tissue TPM, Human Protein Atlas, CZI |
| Drug discovery | drug_discovery/ | BindingDB, Broad hub, Enamine REAL |
| Ontologies | ontologies/ | GO, HPO, DisGeNET, MeSH |
| Specialized | specialized/ | TCR databases, miRNA targets, virus-host PPI |

### Model Weights (./data/models/)
Pre-downloaded: DiffDock, Cellpose, liftover chain files

### Per-Skill Reference Files
Each skill in .claude/skills/<domain>/reference/ has detailed schemas
for datasets in its domain. Read these when you need column names,
data types, or example queries for a specific dataset.

## GPU Services (always available)
- POST localhost:8080/diffdock — Molecular docking
- POST localhost:8080/admet — ADMET property prediction
- POST localhost:8080/fold — Protein structure prediction (ESMFold)
- POST localhost:8080/segment — Cell segmentation (Cellpose)

## Summary Instructions
When summarizing this conversation, always preserve:
- Current research objective and acceptance criteria
- File paths that have been read or modified
- Gene lists, variant IDs, compound SMILES, dataset names
- Statistical results and p-values
- Analysis results and intermediate findings
```

### 4.3 Skill Reference Files (Tier 2 — On Demand)

```markdown
# .claude/skills/cancer-biology/reference/cosmic_schema.md
# Only loaded when Claude reads it for a cancer genomics analysis

## COSMIC Data Lake Files

### cosmic/cancer_gene_census.parquet
| Column | Type | Description |
|--------|------|-------------|
| Gene Symbol | str | HUGO gene symbol |
| Entrez GeneId | int | NCBI Entrez ID |
| Genome Location | str | Cytogenetic band |
| Tier | int | 1 = strong evidence, 2 = indicative |
| Hallmark | str | Associated cancer hallmarks |
| Role in Cancer | str | oncogene / TSG / fusion |
| Mutation Types | str | Missense, Nonsense, Frameshift, etc. |
| Translocation Partner | str | Known fusion partners |
| Tumour Types (Somatic) | str | Cancer types with somatic mutations |
| Tumour Types (Germline) | str | Cancer types with germline mutations |

### cosmic/cosmic_mutations_v101.parquet
| Column | Type | Description |
|--------|------|-------------|
| GENOMIC_MUTATION_ID | str | COSV identifier |
| GENE_NAME | str | Gene symbol |
| MUTATION_CDS | str | CDS-level change (c.1799T>A) |
| MUTATION_AA | str | Protein-level change (p.V600E) |
| PRIMARY_SITE | str | Tissue of origin |
| PRIMARY_HISTOLOGY | str | Histological type |
| FATHMM_PREDICTION | str | Pathogenicity prediction |

### Example Queries (for Claude to adapt)
```python
import cudf  # or pandas
df = cudf.read_parquet("./data/data_lake/cosmic/cancer_gene_census.parquet")
tier1_oncogenes = df[(df["Tier"] == 1) & (df["Role in Cancer"].str.contains("oncogene"))]
```
```

### 4.4 Data Lake Structure on Disk (Tier 3 — Never in Context)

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
│   │   └── specialized/               # TCR, miRNA, virus-host PPI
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

### 4.5 GPU-Accelerated Data Loading (in Skill Scripts)

```python
# Inside a Skill script (never enters Claude's context):

# Auto-detect GPU for data loading
try:
    import cudf
    df = cudf.read_parquet("./data/data_lake/drug_discovery/BindingDB_All.parquet")
    # ~2s on A100 for 2GB file
except ImportError:
    import pandas as pd
    df = pd.read_parquet("./data/data_lake/drug_discovery/BindingDB_All.parquet")
    # ~30s on CPU for same file
```

### 4.6 Provisioning: How Skills Get Their Dependencies

```
STRATEGY: Pre-built containers + self-healing Skill scripts

1. CONTAINER-LEVEL (built once, runs forever):
   - bioagent-cpu container has all CPU packages pre-installed
   - bioagent-rapids container has RAPIDS + rapids-singlecell
   - bioagent-dl container has PyTorch + BioNeMo models

2. SKILL-LEVEL (scripts self-install if needed):
   Each script can include a shebang wrapper that ensures deps:

   #!/usr/bin/env bash
   # Self-healing dependency check
   python -c "import cooltools" 2>/dev/null || uv pip install --quiet cooltools
   exec python "$(dirname "$0")/hic_analysis.py" "$@"

   This adds ~2s worst-case (uv install) and 0s if already installed.

3. CLAUDE.md-LEVEL (instructions for Claude):
   "If a Skill script fails with ImportError, install the package
    with: uv pip install <package_name>"
   Claude can self-recover from missing dependencies.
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

### Phase 1: Foundation — Skills Scaffold + MCP Servers (Week 1-2)
```
1. [ ] Set up project structure: .claude/skills/, bioagent/mcp_servers/
2. [ ] Create CLAUDE.md with data lake catalog + GPU services endpoints
3. [ ] Implement database MCP server (45 tools, connection pools, caching)
4. [ ] Implement literature MCP server (7 tools, PubMed/arXiv/Scholar)
5. [ ] Create first 3 Skills with SKILL.md + bundled scripts:
       - molecular-biology (18 scripts, CPU-only)
       - genetics-variants (9 scripts, CPU with GPU optional)
       - systems-biology (6 scripts, CPU with cuGraph optional)
6. [ ] Wire up Claude Agent SDK orchestrator (hybrid: Skills + 2 MCP)
7. [ ] Test end-to-end: user query -> Skill script -> JSON result
8. [ ] Test end-to-end: user query -> MCP database tool -> result
```

### Phase 2: GPU Skills + RAPIDS Container (Week 3-4)
```
1. [ ] Set up RAPIDS NGC container (bioagent-rapids)
2. [ ] Create genomics-scrna Skill (13 scripts, rapids-singlecell)
       - Scripts auto-detect GPU with CPU fallback
       - Reference files: h5ad_schema.md, marker_genes.json
3. [ ] Create immunology-analysis Skill (10 scripts, ATAC-seq + rapids)
4. [ ] Create cancer-biology Skill (5 scripts, cuML NMF, Parabricks)
5. [ ] Create pathology-imaging Skill (7 scripts, cuCIM + Cellpose)
6. [ ] Benchmark: GPU vs CPU for each script
7. [ ] Verify progressive disclosure context savings
```

### Phase 3: Deep Learning Services (Week 5-6)
```
1. [ ] Set up BioNeMo NGC container (bioagent-dl)
2. [ ] Implement gpu-services MCP server (persistent DL models):
       - /diffdock, /admet, /fold, /segment endpoints
3. [ ] Create pharmacology-drug Skill (15 scripts, calls gpu-services)
       - Scripts are thin HTTP clients to gpu-services MCP
       - Reference files: admet_endpoints.md, smiles_guide.md
4. [ ] Create microbiology-genomics Skill (12 scripts, colony counting DL)
5. [ ] Create bioengineering-design Skill (7 scripts, CRISPR + imaging)
```

### Phase 4: Remaining Domain Skills (Week 7-8)
```
1. [ ] Create biochemistry-structural Skill (6 scripts)
2. [ ] Create biophysics-modeling Skill (3 scripts)
3. [ ] Create cell-biology Skill (5 scripts)
4. [ ] Create physiology-modeling Skill (11 scripts, torchdiffeq GPU)
5. [ ] Create synthetic-biology Skill (8 scripts, codon optimization)
6. [ ] Add reference/ files for all Skills with dataset schemas
7. [ ] Verify all 15 Skills + 3 MCP servers work together
```

### Phase 5: Integration + Optimization (Week 9-10)
```
1. [ ] Data lake reference files for all 78 datasets
2. [ ] Self-healing dependency scripts (uv pip install on ImportError)
3. [ ] Subagent patterns for parallel research (gpu-compute with Skill)
4. [ ] Session management (resume, compaction, CLAUDE.md preservation)
5. [ ] Context budget analysis: measure actual token usage per query type
6. [ ] Benchmarking suite (reproduce Biomni's 100-task eval)
7. [ ] Deployment: Docker Compose (3 containers + orchestrator)
```

---

## KEY ARCHITECTURAL DECISIONS

### Decision 1: Skills-First, MCP Where Needed (Hybrid Architecture)

15 of 18 domains are implemented as Skills (progressive disclosure,
script-based). Only 3 domains use MCP servers (persistent state needed):
database (connection pools), literature (session pagination), gpu-services
(DL models in GPU RAM).

Skills save ~80% context tokens compared to all-MCP approach:
- 15 skills x 100 tokens metadata = 1,500 tokens (always loaded)
- vs 178 tools x 80 tokens = 14,000 tokens (all MCP schemas)

Skills' bundled scripts also keep GPU code OUT of context. A 300-line
rapids-singlecell script executes via Bash and only ~200 tokens of
JSON output enter the conversation.

### Decision 2: ToolSearch for MCP + Skills for Domains

Two complementary discovery mechanisms:
- **Skills** (15 domains): Progressive disclosure. Claude sees ~100 tokens
  metadata always, triggers SKILL.md (~2K tokens) only when needed,
  executes bundled scripts via Bash (0 tokens for code).
- **ToolSearch** (3 MCP servers): On-demand discovery of database/literature
  tools. 52 MCP tools discovered as needed instead of all loaded upfront.
  Replaces Biomni's entire `retriever.py` with zero custom code.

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
