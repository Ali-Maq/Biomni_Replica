#!/usr/bin/env python3
"""Thermal shift assay (DSF) — melting temperature determination."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Thermal shift assay")
    parser.add_argument("--input", required=True, help="Melt curve CSV")
    parser.add_argument("--protein", default="unknown", help="Protein name")
    parser.add_argument("--temperature-col", default=None)
    parser.add_argument("--fluorescence-col", default=None)
    args = parser.parse_args()

    t0 = time.time()
    import numpy as np
    import pandas as pd
    from scipy.signal import savgol_filter

    df = pd.read_csv(args.input)
    num_cols = df.select_dtypes(include=[np.number]).columns
    t_col = args.temperature_col or num_cols[0]
    f_col = args.fluorescence_col or num_cols[1]
    temp = df[t_col].values
    fluor = df[f_col].values

    # Smooth and compute derivative
    if len(fluor) > 10:
        fluor_smooth = savgol_filter(fluor, window_length=min(11, len(fluor) - (1 - len(fluor) % 2)), polyorder=3)
        derivative = np.gradient(fluor_smooth, temp)
        tm_idx = np.argmax(derivative)
        tm = float(temp[tm_idx])
    else:
        tm = float(temp[np.argmax(np.gradient(fluor, temp))])

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "protein": args.protein,
        "tm_celsius": round(tm, 1),
        "temperature_range": [float(temp.min()), float(temp.max())],
        "n_points": len(temp),
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
