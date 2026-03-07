---
name: systems-biology
description: >
  Systems biology analysis including flux balance analysis (FBA/pFBA),
  signaling network analysis (GPU-accelerated via cuGraph),
  metabolic network simulation (GPU ODE solver), pathway enrichment,
  and multi-omics data integration.
---

# Systems Biology

## Available Scripts

### Flux Balance Analysis
Run: `python .claude/skills/systems-biology/scripts/flux_balance.py --model <model.xml> --objective <biomass> --method <fba|pfba|fva>`
- Input: SBML metabolic model
- Output: Flux distribution, growth rate, essential genes/reactions
- GPU: Optional (cupy for large LP — 5x speedup)

### Signaling Network Analysis
Run: `python .claude/skills/systems-biology/scripts/signaling_network.py --network <edges.csv> --source-nodes '<EGF,TNF>' --target-nodes '<ERK,AKT>'`
- Input: Edge list + source/target nodes
- Output: Shortest paths, centrality, network motifs, influence scores
- GPU: Yes (cuGraph — 10-50x speedup for large networks)

### Metabolic Network Simulation
Run: `python .claude/skills/systems-biology/scripts/metabolic_simulation.py --model <ode_model.sbml> --time-span <0,100> --perturbations <perturb.json>`
- Input: ODE model (SBML) + perturbation parameters
- Output: Time course simulations, steady states, sensitivity analysis
- GPU: Yes (torchdiffeq — 10x speedup)

### Pathway Enrichment
Run: `python .claude/skills/systems-biology/scripts/pathway_enrichment.py --gene-list '<gene1,gene2,...>' --database <kegg|reactome|go>`
- Input: Gene list + pathway database
- Output: Enriched pathways with p-values, fold enrichment

### Multi-Omics Integration
Run: `python .claude/skills/systems-biology/scripts/multiomics_integration.py --transcriptomics <rna.csv> --proteomics <prot.csv> --metabolomics <metab.csv>`
- Input: Multiple omics matrices
- Output: Integrated factors, joint pathway analysis, correlation networks

## Reference Files
- Read `reference/pathway_databases.md` for available pathway databases and model repositories
