#!/usr/bin/env python3
"""Isothermal titration calorimetry (ITC) data analysis."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="ITC analysis")
    parser.add_argument("--input", required=True, help="ITC data CSV")
    parser.add_argument("--model", default="one_site", choices=["one_site", "two_site"])
    parser.add_argument("--cell-conc", type=float, default=None, help="Cell protein uM")
    parser.add_argument("--syringe-conc", type=float, default=None, help="Syringe ligand uM")
    args = parser.parse_args()

    t0 = time.time()
    import numpy as np
    import pandas as pd
    from scipy.optimize import curve_fit

    df = pd.read_csv(args.input)
    num_cols = df.select_dtypes(include=[np.number]).columns
    molar_ratio = df[num_cols[0]].values
    heat = df[num_cols[1]].values

    # One-site binding model
    def one_site_model(x, n, Ka, dH, offset):
        Xt = x
        r = 1 + Xt * Ka + 1 / (n * Ka)
        theta = (r - np.sqrt(r**2 - 4 * Xt * Ka)) / (2 * Ka)
        q = n * dH * theta + offset
        return q

    try:
        p0 = [1.0, 1e5, -5000, 0]
        popt, pcov = curve_fit(one_site_model, molar_ratio, heat, p0=p0, maxfev=10000)
        n, Ka, dH, offset = popt
        Kd = 1 / Ka
        dG = -8.314 * 298.15 * np.log(Ka) / 1000  # kJ/mol
        dS = (dH - dG * 1000) / 298.15  # J/mol/K

        params = {
            "n_stoichiometry": round(float(n), 3),
            "Ka_M-1": f"{Ka:.2e}",
            "Kd_M": f"{Kd:.2e}",
            "deltaH_cal_mol": round(float(dH), 1),
            "deltaG_kJ_mol": round(float(dG), 2),
            "deltaS_J_mol_K": round(float(dS), 1),
        }
        fit_success = True
    except Exception:
        params = {}
        fit_success = False

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "model": args.model,
        "n_injections": len(heat),
        "fit_converged": fit_success,
        "thermodynamic_parameters": params,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
