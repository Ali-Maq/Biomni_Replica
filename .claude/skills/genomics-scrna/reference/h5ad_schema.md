# AnnData (.h5ad) Format Reference

## Structure
AnnData is the standard format for single-cell data (used by scanpy, rapids-singlecell).

```
adata
├── .X             # (n_obs, n_vars) expression matrix (sparse or dense)
├── .obs           # (n_obs,) DataFrame — cell-level metadata
│   ├── cell_type  # Cell type annotations
│   ├── batch      # Batch/sample ID
│   ├── leiden     # Cluster assignments (after clustering)
│   └── ...
├── .var           # (n_vars,) DataFrame — gene-level metadata
│   ├── gene_ids   # Ensembl IDs
│   ├── highly_variable  # Boolean HVG flag
│   └── ...
├── .obsm          # (n_obs, n_dim) embeddings
│   ├── X_pca      # PCA coordinates
│   ├── X_umap     # UMAP coordinates
│   └── X_scVI     # scVI latent (if integrated)
├── .obsp          # (n_obs, n_obs) pairwise matrices
│   └── connectivities  # kNN graph
├── .uns           # Unstructured metadata
│   ├── leiden     # Clustering parameters
│   ├── rank_genes_groups  # Marker gene results
│   └── ...
└── .layers        # Alternative expression matrices
    ├── counts     # Raw counts
    └── normalized # Normalized values
```

## Common Operations
```python
import scanpy as sc

# Read
adata = sc.read_h5ad("data.h5ad")

# Shape
print(f"{adata.shape[0]} cells x {adata.shape[1]} genes")

# Cell metadata columns
print(adata.obs.columns.tolist())

# Gene names
print(adata.var_names[:10].tolist())

# Filter cells
adata_subset = adata[adata.obs["cell_type"] == "T cell"]

# Filter genes
adata_subset = adata[:, adata.var["highly_variable"]]
```

## File Size Guidelines
| Cells | Genes | Approx Size | Load Time (CPU) | Load Time (GPU) |
|-------|-------|-------------|-----------------|-----------------|
| 10K | 30K | ~200 MB | ~2s | ~1s |
| 100K | 30K | ~2 GB | ~15s | ~3s |
| 1M | 30K | ~20 GB | ~3min | ~20s |
