#!/usr/bin/env python3
"""Create scVI latent embeddings for scRNA-seq batch integration.

Trains a deep generative model natively on GPU for batch correction.
"""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="scVI batch integration")
    parser.add_argument("--input", required=True, help="Path to .h5ad file")
    parser.add_argument("--batch-key", required=True, help="Column name for batch")
    parser.add_argument("--n-latent", type=int, default=30, help="Latent dimensions")
    parser.add_argument("--max-epochs", type=int, default=100)
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    t0 = time.time()

    import scanpy as sc
    import scvi

    adata = sc.read_h5ad(args.input)
    print(f"Loaded {adata.shape[0]} cells x {adata.shape[1]} genes", file=sys.stderr)

    # Setup and train
    scvi.model.SCVI.setup_anndata(adata, batch_key=args.batch_key)
    model = scvi.model.SCVI(adata, n_latent=args.n_latent)

    # Uses GPU automatically if available
    model.train(max_epochs=args.max_epochs)

    # Store embeddings
    adata.obsm["X_scVI"] = model.get_latent_representation()

    out_path = args.output or args.input.replace(".h5ad", "_scvi.h5ad")
    adata.write_h5ad(out_path)

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "cells": int(adata.shape[0]),
        "n_latent": args.n_latent,
        "max_epochs": args.max_epochs,
        "batch_key": args.batch_key,
        "output_path": out_path,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
