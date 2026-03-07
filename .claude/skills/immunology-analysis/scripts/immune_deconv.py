#!/usr/bin/env python3
"""Immune cell deconvolution from bulk RNA-seq expression data."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Immune cell deconvolution")
    parser.add_argument("--expression", required=True, help="TPM matrix CSV (genes x samples)")
    parser.add_argument("--method", default="xcell", choices=["cibersort", "xcell", "mcp_counter", "epic"])
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    t0 = time.time()

    import pandas as pd
    import numpy as np

    df = pd.read_csv(args.expression, index_col=0)
    print(f"Loaded expression matrix: {df.shape[0]} genes x {df.shape[1]} samples", file=sys.stderr)

    # Signature-based deconvolution
    # In production: use immunedeconv R package via rpy2, or Python implementations
    # Here we demonstrate with a simplified marker-based approach

    # LM22 immune cell signatures (simplified)
    immune_signatures = {
        "B cells": ["CD19", "MS4A1", "CD79A", "CD79B", "PAX5"],
        "T cells CD4": ["CD4", "IL7R", "CCR7", "LEF1"],
        "T cells CD8": ["CD8A", "CD8B", "GZMK", "PRF1"],
        "NK cells": ["NKG7", "GNLY", "KLRD1", "NCAM1"],
        "Monocytes": ["CD14", "LYZ", "S100A8", "S100A9"],
        "Macrophages": ["CD68", "CD163", "MRC1", "MSR1"],
        "Dendritic cells": ["FCER1A", "CLEC10A", "CD1C"],
        "Neutrophils": ["FCGR3B", "CSF3R", "CXCR2"],
        "Tregs": ["FOXP3", "IL2RA", "CTLA4"],
        "Plasma cells": ["JCHAIN", "MZB1", "SDC1", "XBP1"],
    }

    # Score each cell type per sample
    scores = {}
    for cell_type, markers in immune_signatures.items():
        present = [g for g in markers if g in df.index]
        if present:
            scores[cell_type] = df.loc[present].mean(axis=0).to_dict()
        else:
            scores[cell_type] = {col: 0.0 for col in df.columns}

    # Normalize to fractions
    score_df = pd.DataFrame(scores)
    row_sums = score_df.sum(axis=1)
    fractions = score_df.div(row_sums + 1e-10, axis=0)

    out_path = args.output or args.expression.replace(".csv", f"_{args.method}_deconv.csv")
    fractions.to_csv(out_path)

    # Summary per sample
    summary = {}
    for sample in fractions.index[:5]:
        top = fractions.loc[sample].sort_values(ascending=False).head(3)
        summary[str(sample)] = {str(k): round(float(v), 4) for k, v in top.items()}

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "method": args.method,
        "samples": int(len(fractions)),
        "cell_types": list(immune_signatures.keys()),
        "output_path": out_path,
        "top_per_sample": summary,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
