#!/usr/bin/env python3
"""Flow cytometry FCS file analysis — automated gating and population quantification."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Flow cytometry analysis")
    parser.add_argument("--fcs", required=True, help="FCS file path")
    parser.add_argument("--panel", default=None, help="Panel CSV (marker-channel mapping)")
    parser.add_argument("--markers", default=None, help="Comma-separated marker list")
    parser.add_argument("--transform", default="arcsinh", choices=["arcsinh", "logicle", "log"])
    args = parser.parse_args()

    t0 = time.time()

    import numpy as np
    import pandas as pd

    # Parse FCS or CSV file
    if args.fcs.endswith(".csv"):
        df = pd.read_csv(args.fcs)
        meta = {}
    else:
        try:
            import fcsparser
            meta, df = fcsparser.parse(args.fcs, reformat_meta=True)
        except ImportError:
            print(json.dumps({"status": "error",
                              "message": "fcsparser not installed. Run: uv pip install fcsparser. Or provide CSV."}))
            sys.exit(1)
    print(f"Loaded {len(df)} events, {len(df.columns)} channels", file=sys.stderr)

    # Apply transformation
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if args.transform == "arcsinh":
        df[numeric_cols] = np.arcsinh(df[numeric_cols] / 150)
    elif args.transform == "log":
        df[numeric_cols] = np.log1p(df[numeric_cols].clip(lower=0))

    # Basic gating: singlets via FSC-A vs FSC-H
    fsc_a = [c for c in df.columns if "FSC" in c and "A" in c]
    fsc_h = [c for c in df.columns if "FSC" in c and "H" in c]
    ssc_a = [c for c in df.columns if "SSC" in c and "A" in c]

    populations = {}
    total = len(df)

    if fsc_a and fsc_h:
        ratio = df[fsc_a[0]] / (df[fsc_h[0]] + 1e-10)
        singlets = df[(ratio > 0.8) & (ratio < 1.2)]
        populations["singlets"] = {"count": len(singlets), "pct": round(100 * len(singlets) / total, 1)}
    else:
        singlets = df

    # Live/dead if available
    live_markers = [c for c in df.columns if any(x in c.lower() for x in ["live", "viab", "zombie", "7aad"])]
    if live_markers:
        threshold = singlets[live_markers[0]].median()
        live = singlets[singlets[live_markers[0]] < threshold]
        populations["live"] = {"count": len(live), "pct": round(100 * len(live) / len(singlets), 1)}
    else:
        live = singlets

    # Channel statistics
    channel_stats = {}
    for col in numeric_cols[:20]:
        channel_stats[col] = {
            "median": round(float(live[col].median()), 3),
            "mean": round(float(live[col].mean()), 3),
            "std": round(float(live[col].std()), 3),
        }

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "total_events": total,
        "channels": list(df.columns[:20]),
        "populations": populations,
        "channel_stats": channel_stats,
        "transform": args.transform,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
