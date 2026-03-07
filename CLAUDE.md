# GPU-Accelerated Biomedical Agent

## Project Overview
This project replaces Biomni's 178 CPU-based biomedical tool functions with
GPU-accelerated equivalents, orchestrated by the Claude Agent SDK.

Architecture: 15 Skills (progressive disclosure) + 3 MCP Servers (persistent state).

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
- POST localhost:8080/diffdock — Molecular docking (DiffDock)
- POST localhost:8080/admet — ADMET property prediction
- POST localhost:8080/fold — Protein structure prediction (ESMFold)
- POST localhost:8080/segment — Cell segmentation (Cellpose)

## Package Management
Use `uv pip install` for any missing dependencies (10-100x faster than pip).
If a Skill script fails with ImportError, install the package with:
```bash
uv pip install <package_name>
```

## Summary Instructions
When summarizing this conversation, always preserve:
- Current research objective and acceptance criteria
- File paths that have been read or modified
- Gene lists, variant IDs, compound SMILES, dataset names
- Statistical results and p-values
- Analysis results and intermediate findings
- Tool errors and how they were resolved
