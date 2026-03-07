# COSMIC Data Lake Files

Data location: `./data/data_lake/cosmic/`

## cancer_gene_census.parquet
The Cancer Gene Census — curated list of genes causally implicated in cancer.

| Column | Type | Description |
|--------|------|-------------|
| Gene Symbol | str | HUGO gene symbol (e.g., BRAF, TP53) |
| Entrez GeneId | int | NCBI Entrez gene ID |
| Genome Location | str | Cytogenetic band (e.g., 7q34) |
| Tier | int | 1 = strong evidence, 2 = indicative evidence |
| Hallmark | str | Associated cancer hallmarks |
| Role in Cancer | str | oncogene / TSG / fusion |
| Mutation Types | str | Missense, Nonsense, Frameshift, Splice site, etc. |
| Translocation Partner | str | Known fusion partners (e.g., ALK-EML4) |
| Tumour Types (Somatic) | str | Cancer types with somatic mutations |
| Tumour Types (Germline) | str | Cancer types with germline mutations |
| Molecular Genetics | str | Dom (dominant) / Rec (recessive) |

### Example Queries
```python
import cudf  # or pandas
df = cudf.read_parquet("./data/data_lake/cosmic/cancer_gene_census.parquet")

# All Tier 1 oncogenes
tier1_oncogenes = df[(df["Tier"] == 1) & (df["Role in Cancer"].str.contains("oncogene"))]

# Genes mutated in lung cancer
lung_genes = df[df["Tumour Types (Somatic)"].str.contains("lung", case=False, na=False)]

# Fusion genes
fusions = df[df["Mutation Types"].str.contains("T", na=False)]  # T = translocation
```

## cosmic_mutations_v101.parquet
COSMIC mutation database — all coding mutations from peer-reviewed publications.

| Column | Type | Description |
|--------|------|-------------|
| GENOMIC_MUTATION_ID | str | COSV identifier (e.g., COSV57527804) |
| GENE_NAME | str | Gene symbol |
| ACCESSION_NUMBER | str | Transcript accession |
| MUTATION_CDS | str | CDS-level change (e.g., c.1799T>A) |
| MUTATION_AA | str | Protein-level change (e.g., p.V600E) |
| MUTATION_DESCRIPTION | str | Substitution/Deletion/Insertion/Complex |
| PRIMARY_SITE | str | Tissue of origin (e.g., skin, lung) |
| SITE_SUBTYPE_1 | str | Subsite (e.g., NS, bronchus) |
| PRIMARY_HISTOLOGY | str | Histological type |
| HISTOLOGY_SUBTYPE_1 | str | Histological subtype |
| FATHMM_PREDICTION | str | PATHOGENIC / NEUTRAL |
| FATHMM_SCORE | float | Pathogenicity score (0-1) |
| MUTATION_SOMATIC_STATUS | str | Confirmed somatic / Variant of unknown origin |

### Example Queries
```python
df = cudf.read_parquet("./data/data_lake/cosmic/cosmic_mutations_v101.parquet")

# BRAF V600E mutations
braf_v600e = df[(df["GENE_NAME"] == "BRAF") & (df["MUTATION_AA"] == "p.V600E")]

# All pathogenic mutations in melanoma
melanoma_path = df[
    (df["PRIMARY_HISTOLOGY"].str.contains("melanoma", case=False, na=False)) &
    (df["FATHMM_PREDICTION"] == "PATHOGENIC")
]

# Mutation frequency per gene
gene_counts = df["GENE_NAME"].value_counts().head(20)
```
