#!/usr/bin/env python3
"""TCR repertoire analysis — clonotype diversity, V/J usage, convergence."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="TCR repertoire analysis")
    parser.add_argument("--input", required=True, help="TCR data CSV (CDR3, V/J gene cols)")
    parser.add_argument("--species", default="human", choices=["human", "mouse"])
    parser.add_argument("--chain", default="TRB", choices=["TRA", "TRB", "both"])
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    t0 = time.time()

    import pandas as pd
    import numpy as np

    df = pd.read_csv(args.input)
    print(f"Loaded {len(df)} TCR sequences", file=sys.stderr)

    # Clonotype frequency
    cdr3_col = [c for c in df.columns if "cdr3" in c.lower()][0]
    clonotypes = df[cdr3_col].value_counts()
    n_unique = len(clonotypes)
    n_total = clonotypes.sum()

    # Diversity metrics
    freqs = clonotypes.values / n_total
    shannon = -np.sum(freqs * np.log2(freqs + 1e-10))
    simpson = 1 - np.sum(freqs ** 2)
    clonality = 1 - (shannon / np.log2(n_unique)) if n_unique > 1 else 0

    # V gene usage
    v_col = [c for c in df.columns if c.lower().startswith("v")][0] if any(
        c.lower().startswith("v") for c in df.columns) else None
    v_usage = df[v_col].value_counts().head(10).to_dict() if v_col else {}

    # J gene usage
    j_col = [c for c in df.columns if c.lower().startswith("j")][0] if any(
        c.lower().startswith("j") for c in df.columns) else None
    j_usage = df[j_col].value_counts().head(10).to_dict() if j_col else {}

    # Top clonotypes
    top_clones = clonotypes.head(20).to_dict()

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "total_sequences": int(n_total),
        "unique_clonotypes": int(n_unique),
        "diversity": {
            "shannon_entropy": round(float(shannon), 4),
            "simpson_index": round(float(simpson), 4),
            "clonality": round(float(clonality), 4),
        },
        "top_clonotypes": {str(k): int(v) for k, v in list(top_clones.items())[:10]},
        "v_gene_usage": {str(k): int(v) for k, v in v_usage.items()},
        "j_gene_usage": {str(k): int(v) for k, v in j_usage.items()},
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
