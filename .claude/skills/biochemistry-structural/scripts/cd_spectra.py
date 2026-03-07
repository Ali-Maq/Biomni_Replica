#!/usr/bin/env python3
"""Circular dichroism spectra deconvolution for secondary structure."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="CD spectra deconvolution")
    parser.add_argument("--input", required=True, help="CD data CSV")
    parser.add_argument("--wavelength-col", default="wavelength")
    parser.add_argument("--signal-col", default="mdeg")
    parser.add_argument("--concentration", type=float, default=None, help="mg/mL")
    parser.add_argument("--pathlength", type=float, default=0.1, help="cm")
    args = parser.parse_args()

    t0 = time.time()
    import numpy as np
    import pandas as pd
    from scipy.optimize import least_squares

    df = pd.read_csv(args.input)
    wl = df[args.wavelength_col].values
    signal = df[args.signal_col].values

    # Reference spectra (simplified basis spectra for helix, sheet, turn, coil)
    def basis_helix(wl):
        return 70000 * np.exp(-((wl - 193) / 8) ** 2) - 35000 * np.exp(-((wl - 208) / 6) ** 2) - 35000 * np.exp(-((wl - 222) / 8) ** 2)

    def basis_sheet(wl):
        return 30000 * np.exp(-((wl - 195) / 8) ** 2) - 15000 * np.exp(-((wl - 218) / 10) ** 2)

    def basis_turn(wl):
        return 20000 * np.exp(-((wl - 205) / 10) ** 2) - 10000 * np.exp(-((wl - 225) / 12) ** 2)

    def basis_coil(wl):
        return -20000 * np.exp(-((wl - 200) / 8) ** 2) + 5000 * np.exp(-((wl - 218) / 12) ** 2)

    # Fit linear combination
    B = np.column_stack([basis_helix(wl), basis_sheet(wl), basis_turn(wl), basis_coil(wl)])

    def residual(x):
        x_norm = np.abs(x) / np.sum(np.abs(x))
        return B @ x_norm - signal

    x0 = np.array([0.3, 0.2, 0.2, 0.3])
    result_opt = least_squares(residual, x0, bounds=(0, 1))
    fractions = np.abs(result_opt.x) / np.sum(np.abs(result_opt.x))

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "wavelength_range": [float(wl.min()), float(wl.max())],
        "n_points": len(wl),
        "secondary_structure": {
            "helix": round(float(fractions[0]) * 100, 1),
            "sheet": round(float(fractions[1]) * 100, 1),
            "turn": round(float(fractions[2]) * 100, 1),
            "coil": round(float(fractions[3]) * 100, 1),
        },
        "fit_residual": round(float(np.mean(result_opt.fun ** 2)), 2),
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
