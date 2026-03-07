#!/usr/bin/env python3
"""Microfluidic channel design calculations."""
import argparse
import json
import math
import sys


def main():
    parser = argparse.ArgumentParser(description="Microfluidic design")
    parser.add_argument("--width", type=float, required=True, help="Channel width (um)")
    parser.add_argument("--height", type=float, required=True, help="Channel height (um)")
    parser.add_argument("--length", type=float, required=True, help="Channel length (mm)")
    parser.add_argument("--flow-rate", type=float, default=10, help="Flow rate (uL/min)")
    parser.add_argument("--viscosity", type=float, default=0.001, help="Pa.s (water=0.001)")
    parser.add_argument("--density", type=float, default=1000, help="kg/m3")
    args = parser.parse_args()

    # Convert to SI
    w = args.width * 1e-6
    h = args.height * 1e-6
    L = args.length * 1e-3
    Q = args.flow_rate * 1e-9 / 60  # m3/s

    # Hydraulic diameter
    Dh = 2 * w * h / (w + h)
    A = w * h
    v = Q / A  # mean velocity

    # Reynolds number
    Re = args.density * v * Dh / args.viscosity

    # Pressure drop (rectangular channel)
    # Hagen-Poiseuille for rectangular: dP = 12 * mu * L * Q / (w * h^3) (approx for w >> h)
    alpha = 1 - 0.630 * (h / w) if w > h else 1 - 0.630 * (w / h)
    dP = 12 * args.viscosity * L * Q / (w * h ** 3 * alpha)

    # Peclet number (for mixing)
    D = 1e-9  # typical diffusion coefficient (m2/s)
    Pe = v * Dh / D

    # Mixing length estimate
    mix_length = Pe * Dh * 0.1  # approximate for T-mixer

    # Wall shear stress
    tau = 6 * args.viscosity * Q / (w * h ** 2)

    result = {
        "status": "success",
        "channel": {
            "width_um": args.width,
            "height_um": args.height,
            "length_mm": args.length,
            "hydraulic_diameter_um": round(Dh * 1e6, 1),
            "cross_section_um2": round(A * 1e12, 1),
        },
        "flow": {
            "flow_rate_uL_min": args.flow_rate,
            "mean_velocity_mm_s": round(v * 1e3, 3),
            "reynolds_number": round(Re, 4),
            "flow_regime": "laminar" if Re < 2300 else "turbulent",
        },
        "pressure": {
            "pressure_drop_Pa": round(dP, 1),
            "pressure_drop_mbar": round(dP / 100, 2),
        },
        "mixing": {
            "peclet_number": round(Pe, 0),
            "estimated_mixing_length_mm": round(mix_length * 1e3, 1),
        },
        "wall_shear_stress_Pa": round(tau, 3),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
