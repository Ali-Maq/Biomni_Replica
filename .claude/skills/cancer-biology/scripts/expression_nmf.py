#!/usr/bin/env python3
"""NMF subtyping of gene expression data. GPU via cuML, CPU via sklearn."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Expression NMF subtyping")
    parser.add_argument("--expression", required=True, help="Expression matrix CSV")
    parser.add_argument("--n-components", type=int, default=5)
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    t0 = time.time()

    import numpy as np

    gpu_used = False
    try:
        import cudf
        import cuml
        df = cudf.read_csv(args.expression, index_col=0)
        X = df.values
        model = cuml.decomposition.NMF(n_components=args.n_components, max_iter=200)
        W = model.fit_transform(X)
        H = model.components_
        gpu_used = True
        print("GPU mode: cuML NMF", file=sys.stderr)
        W = W.to_pandas().values if hasattr(W, 'to_pandas') else np.array(W)
        H = H.to_pandas().values if hasattr(H, 'to_pandas') else np.array(H)
        samples = df.columns.to_pandas().tolist() if hasattr(df.columns, 'to_pandas') else list(df.columns)
        genes = df.index.to_pandas().tolist() if hasattr(df.index, 'to_pandas') else list(df.index)
    except ImportError:
        import pandas as pd
        from sklearn.decomposition import NMF
        print("CPU mode: sklearn NMF", file=sys.stderr)
        df = pd.read_csv(args.expression, index_col=0)
        X = df.values.clip(min=0)
        model = NMF(n_components=args.n_components, max_iter=200, random_state=42)
        W = model.fit_transform(X)
        H = model.components_
        samples = list(df.columns)
        genes = list(df.index)

    # Assign samples to subtypes
    assignments = np.argmax(H.T if H.shape[1] == len(samples) else W, axis=1)

    # Top marker genes per component
    markers = {}
    for k in range(args.n_components):
        if W.shape[0] == len(genes):
            top_idx = np.argsort(-W[:, k])[:20]
            markers[f"subtype_{k}"] = [genes[i] for i in top_idx]
        else:
            top_idx = np.argsort(-H[k, :])[:20]
            markers[f"subtype_{k}"] = [genes[i] for i in top_idx if i < len(genes)]

    # Subtype sizes
    subtype_sizes = {}
    for k in range(args.n_components):
        subtype_sizes[f"subtype_{k}"] = int((assignments == k).sum())

    out_path = args.output or args.expression.replace(".csv", "_nmf.csv")

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "n_genes": len(genes),
        "n_samples": len(samples),
        "n_components": args.n_components,
        "reconstruction_error": round(float(model.reconstruction_err_) if hasattr(model, 'reconstruction_err_') else 0, 4),
        "subtype_sizes": subtype_sizes,
        "top_markers": {k: v[:5] for k, v in markers.items()},
        "output_path": out_path,
        "gpu_used": gpu_used,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
