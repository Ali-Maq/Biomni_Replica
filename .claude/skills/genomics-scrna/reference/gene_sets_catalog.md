# Gene Set Libraries Available for GSEA

## MSigDB Collections (via gseapy)

| Library Name | Description | Gene Sets | Use When |
|-------------|-------------|-----------|----------|
| `KEGG_2021_Human` | KEGG metabolic/signaling pathways | 332 | Pathway analysis, metabolism |
| `GO_Biological_Process_2021` | Gene Ontology biological processes | 6,036 | Broad functional annotation |
| `GO_Molecular_Function_2021` | Gene Ontology molecular functions | 1,645 | Enzymatic/binding functions |
| `GO_Cellular_Component_2021` | Gene Ontology cellular location | 996 | Subcellular localization |
| `Reactome_2022` | Reactome signaling pathways | 1,615 | Detailed signaling cascades |
| `WikiPathway_2023_Human` | Community-curated pathways | 664 | Disease-specific pathways |
| `MSigDB_Hallmark_2020` | Cancer hallmark gene sets | 50 | Cancer biology, broad themes |
| `GWAS_Catalog_2019` | GWAS-associated genes | 1,737 | Genetic association context |
| `Jensen_DISEASES` | Disease-gene associations | 1,811 | Disease relevance |
| `CellMarker_Augmented_2021` | Cell type markers | 1,097 | Cell type identification |
| `PanglaoDB_Augmented_2021` | scRNA-seq cell markers | 178 | Single-cell annotation |
| `TF_Perturbations_Followed_by_Expression` | TF target genes | 2,302 | Transcription factor analysis |
| `ChEA_2022` | ChIP-seq TF binding | 676 | Regulatory network analysis |
| `ENCODE_TF_ChIP-seq_2015` | ENCODE TF targets | 816 | Gene regulation |
| `DrugMatrix` | Drug-induced expression | 7,876 | Pharmacogenomics |
| `DSigDB` | Drug signatures | 4,761 | Drug mechanism of action |

## Data Lake Gene Sets (./data/data_lake/gene_sets/)

| File | Format | Description |
|------|--------|-------------|
| `msigdb_hallmark.gmt` | GMT | MSigDB hallmark collection |
| `msigdb_c2_curated.gmt` | GMT | Curated pathway gene sets |
| `msigdb_c7_immunologic.gmt` | GMT | Immunologic signature gene sets |
| `mousemmine_go.gmt` | GMT | Mouse GO annotations |

## Choosing the Right Library

- **Quick overview**: Use `MSigDB_Hallmark_2020` (50 sets, broad coverage)
- **Metabolic analysis**: Use `KEGG_2021_Human`
- **Immune profiling**: Use `msigdb_c7_immunologic.gmt` from data lake
- **Cancer research**: Use `MSigDB_Hallmark_2020` + `Reactome_2022`
- **Cell type annotation**: Use `CellMarker_Augmented_2021` or `PanglaoDB_Augmented_2021`
- **Drug response**: Use `DSigDB` or `DrugMatrix`
