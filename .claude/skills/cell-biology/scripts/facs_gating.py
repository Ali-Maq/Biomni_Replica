#!/usr/bin/env python3
"""FACS gating and population analysis."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="FACS gating")
    parser.add_argument("--fcs", required=True, help="FCS file path")
    parser.add_argument("--markers", required=True, help="Comma-separated marker list")
    parser.add_argument("--method", default="auto", choices=["auto", "manual", "clustering"])
    args = parser.parse_args()

    t0 = time.time()

    import fcsparser
    import numpy as np
    import pandas as pd

    meta, df = fcsparser.parse(args.fcs, reformat_meta=True)
    markers = [m.strip() for m in args.markers.split(",")]
    print(f"Gating {len(df)} events on {markers}", file=sys.stderr)

    # Arcsinh transform
    for col in df.select_dtypes(include=[np.number]).columns:
        df[col] = np.arcsinh(df[col] / 150)

    # Auto-gating using Gaussian mixture
    from sklearn.mixture import GaussianMixture

    populations = {}
    available_markers = [m for m in markers if m in df.columns]

    if len(available_markers) >= 2:
        X = df[available_markers[:2]].values
        gmm = GaussianMixture(n_components=min(4, len(df) // 100), random_state=42)
        labels = gmm.fit_predict(X)
        df["population"] = labels

        for pop_id in sorted(df["population"].unique()):
            pop = df[df["population"] == pop_id]
            stats = {}
            for marker in available_markers:
                stats[marker] = {
                    "median": round(float(pop[marker].median()), 3),
                    "mean": round(float(pop[marker].mean()), 3),
                }
            populations[f"Pop_{pop_id}"] = {
                "count": int(len(pop)),
                "pct": round(100 * len(pop) / len(df), 1),
                "marker_stats": stats,
            }

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "total_events": len(df),
        "markers_used": available_markers,
        "n_populations": len(populations),
        "populations": populations,
        "method": args.method,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
