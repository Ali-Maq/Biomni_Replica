# Pathway Databases Reference

## SBML Model Repositories

| Repository | URL | Models | Use Case |
|-----------|-----|--------|----------|
| BioModels | biomodels.net | 1,000+ | Curated ODE/SBML models |
| BiGG Models | bigg.ucsd.edu | 108 | Genome-scale metabolic models (GEMs) |
| ModelSEED | modelseed.org | 80,000+ | Auto-generated metabolic models |
| JWS Online | jjj.biochem.sun.ac.za | 750+ | Kinetic models, online simulation |

## Pathway Databases for Enrichment

| Database | Coverage | API | Gene Set Format |
|----------|----------|-----|----------------|
| KEGG | 350+ pathways (human) | REST API | KGML, GMT |
| Reactome | 2,600+ pathways (human) | REST API | GMT, SBML |
| WikiPathways | 900+ pathways | SPARQL | GPML, GMT |
| GO (Gene Ontology) | 44,000+ terms | REST API | OBO, GAF |
| STRING | PPI + pathways | REST API | TSV |
| IntAct | Molecular interactions | REST API | PSI-MI |

## Genome-Scale Metabolic Models (GEMs)

| Model | Organism | Genes | Reactions | Metabolites |
|-------|----------|-------|-----------|-------------|
| Recon3D | Human | 3,288 | 13,543 | 4,140 |
| iML1515 | E. coli K-12 | 1,515 | 2,712 | 1,877 |
| iMM904 | S. cerevisiae | 904 | 1,577 | 1,226 |
| iCHO2291 | CHO cells | 2,291 | 6,663 | 4,456 |
| Mouse1 | Mouse | 2,180 | 8,399 | 3,498 |

## FBA Objective Functions

| Objective | Description | When to Use |
|-----------|-------------|-------------|
| Biomass | Maximize growth rate | Default for growth phenotype |
| ATP maintenance | Maximize ATP production | Energy metabolism studies |
| Specific metabolite | Maximize product yield | Metabolic engineering |
| Minimum flux | Minimize total flux (pFBA) | Parsimonious solutions |

## Network Analysis Metrics

| Metric | Description | cuGraph Function |
|--------|-------------|-----------------|
| Degree centrality | Connection count | `cugraph.degree_centrality()` |
| Betweenness centrality | Bridge nodes | `cugraph.betweenness_centrality()` |
| PageRank | Node importance | `cugraph.pagerank()` |
| Louvain communities | Module detection | `cugraph.louvain()` |
| Shortest path | Min hops between nodes | `cugraph.sssp()` |
