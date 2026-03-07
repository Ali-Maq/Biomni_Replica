#!/usr/bin/env python3
"""Enzyme kinetics fitting — Michaelis-Menten, Hill, substrate inhibition."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Enzyme kinetics")
    parser.add_argument("--input", required=True, help="CSV with [S] and rate columns")
    parser.add_argument("--model", default="michaelis_menten",
                        choices=["michaelis_menten", "hill", "substrate_inhibition"])
    parser.add_argument("--substrate-col", default=None)
    parser.add_argument("--rate-col", default=None)
    args = parser.parse_args()

    t0 = time.time()
    import numpy as np
    from scipy.optimize import curve_fit

    data = np.loadtxt(args.input, delimiter=",", skiprows=1)
    s_idx = int(args.substrate_col) if args.substrate_col and args.substrate_col.isdigit() else 0
    r_idx = int(args.rate_col) if args.rate_col and args.rate_col.isdigit() else 1
    S = data[:, s_idx]
    v = data[:, r_idx]

    models = {
        "michaelis_menten": (lambda S, Vmax, Km: Vmax * S / (Km + S), ["Vmax", "Km"], [max(v), np.median(S)]),
        "hill": (lambda S, Vmax, Km, n: Vmax * S**n / (Km**n + S**n), ["Vmax", "Km", "n"], [max(v), np.median(S), 1.0]),
        "substrate_inhibition": (lambda S, Vmax, Km, Ki: Vmax * S / (Km + S + S**2/Ki), ["Vmax", "Km", "Ki"], [max(v), np.median(S), max(S)*10]),
    }

    func, param_names, p0 = models[args.model]

    try:
        popt, pcov = curve_fit(func, S, v, p0=p0, maxfev=10000)
        perr = np.sqrt(np.diag(pcov))
        v_pred = func(S, *popt)
        ss_res = np.sum((v - v_pred) ** 2)
        ss_tot = np.sum((v - np.mean(v)) ** 2)
        r_squared = 1 - ss_res / max(ss_tot, 1e-10)

        params = {name: {"value": round(float(val), 4), "std_error": round(float(err), 4)}
                  for name, val, err in zip(param_names, popt, perr)}
        fit_success = True
    except Exception as e:
        params = {}
        r_squared = 0
        fit_success = False

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "model": args.model,
        "n_points": len(S),
        "fit_converged": fit_success,
        "parameters": params,
        "r_squared": round(float(r_squared), 6),
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
