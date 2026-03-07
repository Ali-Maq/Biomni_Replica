#!/usr/bin/env python3
"""Cell cycle phase analysis from DNA content (PI staining) data."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Cell cycle analysis")
    parser.add_argument("--input", required=True, help="CSV with DNA content data")
    parser.add_argument("--marker", default=None, help="DNA content column name")
    parser.add_argument("--method", default="watson", choices=["watson", "dean", "histogram"])
    args = parser.parse_args()

    t0 = time.time()

    import numpy as np
    import pandas as pd
    from scipy.optimize import curve_fit
    from scipy.stats import norm

    df = pd.read_csv(args.input)
    col = args.marker or df.select_dtypes(include=[np.number]).columns[0]
    data = df[col].dropna().values

    print(f"Analyzing {len(data)} cells for cell cycle", file=sys.stderr)

    # Histogram-based analysis
    hist, bin_edges = np.histogram(data, bins=256, density=True)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2

    # Watson pragmatic model: two Gaussians (G1, G2/M) + S-phase
    def watson_model(x, g1_mean, g1_std, g1_amp, g2_amp, s_amp):
        g2_mean = g1_mean * 2
        g2_std = g1_std * np.sqrt(2)
        g1 = g1_amp * norm.pdf(x, g1_mean, g1_std)
        g2 = g2_amp * norm.pdf(x, g2_mean, g2_std)
        s_mask = (x >= g1_mean) & (x <= g2_mean)
        s = np.zeros_like(x)
        s[s_mask] = s_amp
        return g1 + g2 + s

    try:
        median_val = np.median(data)
        p0 = [median_val, median_val * 0.05, 1.0, 0.3, 0.1]
        bounds = ([0, 0, 0, 0, 0], [np.inf, np.inf, np.inf, np.inf, np.inf])
        popt, _ = curve_fit(watson_model, bin_centers, hist, p0=p0, bounds=bounds, maxfev=5000)

        g1_mean, g1_std = popt[0], popt[1]
        g2_mean = g1_mean * 2

        # Assign phases
        g1_mask = data < (g1_mean + 2 * g1_std)
        g2_mask = data > (g2_mean - 2 * g1_std * np.sqrt(2))
        s_mask = ~g1_mask & ~g2_mask

        g1_pct = g1_mask.sum() / len(data) * 100
        s_pct = s_mask.sum() / len(data) * 100
        g2m_pct = g2_mask.sum() / len(data) * 100
        fit_success = True
    except Exception:
        g1_pct = s_pct = g2m_pct = 0
        fit_success = False

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "total_cells": len(data),
        "method": args.method,
        "fit_converged": fit_success,
        "phases": {
            "G1": round(g1_pct, 1),
            "S": round(s_pct, 1),
            "G2_M": round(g2m_pct, 1),
        },
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
