#!/usr/bin/env python3
"""Biosensor characterization — dose-response fitting, LOD/LOQ."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Biosensor characterization")
    parser.add_argument("--data", required=True, help="Response curve CSV")
    parser.add_argument("--model", default="hill", choices=["hill", "langmuir", "linear"])
    args = parser.parse_args()

    t0 = time.time()
    import numpy as np
    import pandas as pd
    from scipy.optimize import curve_fit

    df = pd.read_csv(args.data)
    num_cols = df.select_dtypes(include=[np.number]).columns
    conc = df[num_cols[0]].values
    response = df[num_cols[1]].values

    models = {
        "hill": (lambda x, Rmax, EC50, n: Rmax * x**n / (EC50**n + x**n), ["Rmax", "EC50", "n"], [max(response), np.median(conc), 1.0]),
        "langmuir": (lambda x, Rmax, Kd: Rmax * x / (Kd + x), ["Rmax", "Kd"], [max(response), np.median(conc)]),
        "linear": (lambda x, m, b: m * x + b, ["slope", "intercept"], [1.0, min(response)]),
    }

    func, pnames, p0 = models[args.model]
    popt, pcov = curve_fit(func, conc, response, p0=p0, maxfev=10000)
    perr = np.sqrt(np.diag(pcov))
    params = {n: {"value": round(float(v), 4), "std": round(float(e), 4)} for n, v, e in zip(pnames, popt, perr)}

    # LOD/LOQ from blank signal
    blank_signal = response[conc == 0] if 0 in conc else response[:3]
    blank_std = float(np.std(blank_signal)) if len(blank_signal) > 1 else float(np.std(response[:3]))
    lod_signal = float(np.mean(blank_signal)) + 3 * blank_std
    loq_signal = float(np.mean(blank_signal)) + 10 * blank_std

    dynamic_range = [float(conc.min()), float(conc.max())]

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "model": args.model,
        "n_points": len(conc),
        "parameters": params,
        "lod_signal": round(lod_signal, 4),
        "loq_signal": round(loq_signal, 4),
        "dynamic_range": dynamic_range,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
