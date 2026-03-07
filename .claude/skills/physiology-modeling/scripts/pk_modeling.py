#!/usr/bin/env python3
"""Pharmacokinetic modeling. Compartmental PK parameter estimation."""
import argparse
import json
import time
import math


def main():
    parser = argparse.ArgumentParser(description="PK modeling")
    parser.add_argument("--input", required=True, help="Concentration-time data (CSV: time,conc)")
    parser.add_argument("--model", default="one_compartment",
                        choices=["one_compartment", "two_compartment", "nca"])
    parser.add_argument("--dose", type=float, required=True, help="Dose (mg)")
    parser.add_argument("--route", default="iv", choices=["iv", "oral"])
    parser.add_argument("--weight", type=float, default=70, help="Body weight (kg)")
    args = parser.parse_args()

    t0 = time.time()
    import numpy as np

    data = np.loadtxt(args.input, delimiter=",", skiprows=1)
    times = data[:, 0]
    concs = data[:, 1]

    if args.model == "nca":
        # Non-compartmental analysis
        cmax = float(np.max(concs))
        tmax = float(times[np.argmax(concs)])
        _trapz = getattr(np, "trapezoid", getattr(np, "trapz", None))
        auc = float(_trapz(concs, times))

        # Terminal phase
        if len(concs) > 3:
            log_conc = np.log(concs[concs > 0])
            t_pos = times[concs > 0]
            if len(log_conc) > 2:
                slope = np.polyfit(t_pos[-3:], log_conc[-3:], 1)[0]
                half_life = -math.log(2) / slope if slope < 0 else float("inf")
            else:
                half_life = None
        else:
            half_life = None

        clearance = args.dose / auc if auc > 0 else 0
        vd = clearance * (half_life / math.log(2)) if half_life and half_life != float("inf") else 0

        pk_params = {
            "cmax_mg_l": round(cmax, 3),
            "tmax_h": round(tmax, 2),
            "auc_mg_h_l": round(auc, 2),
            "half_life_h": round(half_life, 2) if half_life and half_life != float("inf") else None,
            "clearance_l_h": round(clearance, 3),
            "vd_l": round(vd, 2),
            "vd_l_kg": round(vd / args.weight, 3) if vd > 0 else 0,
        }
    else:
        # Simple one-compartment fit via log-linear regression
        pos_mask = concs > 0
        if pos_mask.sum() > 1:
            log_c = np.log(concs[pos_mask])
            t_pos = times[pos_mask]
            coeffs = np.polyfit(t_pos, log_c, 1)
            ke = -coeffs[0]
            c0 = math.exp(coeffs[1])
            half_life = math.log(2) / ke if ke > 0 else None
            vd = args.dose / c0 if c0 > 0 else 0
            clearance = ke * vd
            auc = c0 / ke if ke > 0 else 0
        else:
            ke = c0 = half_life = vd = clearance = auc = 0

        pk_params = {
            "ke_per_h": round(float(ke), 4),
            "c0_mg_l": round(float(c0), 3),
            "half_life_h": round(float(half_life), 2) if half_life else None,
            "vd_l": round(float(vd), 2),
            "clearance_l_h": round(float(clearance), 3),
            "auc_mg_h_l": round(float(auc), 2),
        }

    result = {
        "status": "success",
        "model": args.model,
        "route": args.route,
        "dose_mg": args.dose,
        "n_timepoints": len(times),
        "time_range_h": [round(float(times[0]), 2), round(float(times[-1]), 2)],
        "pk_parameters": pk_params,
        "elapsed_seconds": round(time.time() - t0, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
