#!/usr/bin/env python3
"""GPU-accelerated scRNA-seq cell type annotation.

Runs entirely outside Claude's context. Only stdout/stderr is returned.
Uses rapids-singlecell when GPU is available, falls back to scanpy on CPU.
"""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Annotate cell types in scRNA-seq data")
    parser.add_argument("--input", required=True, help="Path to .h5ad file")
    parser.add_argument("--species", default="human", choices=["human", "mouse"])
    parser.add_argument("--tissue", default="unknown", help="Tissue type for marker context")
    parser.add_argument("--output", default=None, help="Output path (default: input_annotated.h5ad)")
    parser.add_argument("--n-top-genes", type=int, default=2000, help="Number of HVGs")
    parser.add_argument("--resolution", type=float, default=1.0, help="Leiden resolution")
    args = parser.parse_args()

    t0 = time.time()

    # GPU-accelerated imports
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
    print(f"Loaded {adata.shape[0]} cells x {adata.shape[1]} genes", file=sys.stderr)

    # Preprocessing pipeline
    if gpu_available:
        rsc.pp.normalize_total(adata)
        rsc.pp.log1p(adata)
        rsc.pp.highly_variable_genes(adata, n_top_genes=args.n_top_genes)
        adata_hvg = adata[:, adata.var.highly_variable].copy()
        rsc.pp.scale(adata_hvg)
        rsc.pp.pca(adata_hvg)
        rsc.pp.neighbors(adata_hvg)
        rsc.tl.leiden(adata_hvg, resolution=args.resolution)
        rsc.tl.umap(adata_hvg)
        rsc.tl.rank_genes_groups(adata_hvg, groupby="leiden")
    else:
        sc.pp.normalize_total(adata)
        sc.pp.log1p(adata)
        sc.pp.highly_variable_genes(adata, n_top_genes=args.n_top_genes)
        adata_hvg = adata[:, adata.var.highly_variable].copy()
        sc.pp.scale(adata_hvg)
        sc.tl.pca(adata_hvg)
        sc.pp.neighbors(adata_hvg)
        sc.tl.leiden(adata_hvg, resolution=args.resolution)
        sc.tl.umap(adata_hvg)
        sc.tl.rank_genes_groups(adata_hvg, groupby="leiden")

    # Extract top markers per cluster
    markers = {}
    genes = adata_hvg.uns["rank_genes_groups"]["names"]
    for col in genes.dtype.names:
        markers[col] = list(genes[col][:20])

    # Save annotated data
    out_path = args.output or args.input.replace(".h5ad", "_annotated.h5ad")
    adata_hvg.write_h5ad(out_path)

    elapsed = time.time() - t0
    n_clusters = len(set(adata_hvg.obs["leiden"]))

    # JSON output — this is what Claude sees
    result = {
        "status": "success",
        "clusters": n_clusters,
        "cells": int(adata_hvg.shape[0]),
        "genes": int(adata_hvg.shape[1]),
        "output_path": out_path,
        "elapsed_seconds": round(elapsed, 1),
        "gpu_used": gpu_available,
        "species": args.species,
        "tissue": args.tissue,
        "top_markers": {k: v[:5] for k, v in markers.items()},
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
