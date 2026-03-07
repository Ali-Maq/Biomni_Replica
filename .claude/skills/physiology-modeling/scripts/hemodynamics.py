#!/usr/bin/env python3
"""Hemodynamics modeling. Blood flow, pressure, vascular resistance."""
import argparse
import json
import math
import time


def main():
    parser = argparse.ArgumentParser(description="Hemodynamics modeling")
    parser.add_argument("--heart-rate", type=float, required=True, help="Heart rate (bpm)")
    parser.add_argument("--systolic", type=float, required=True, help="Systolic BP (mmHg)")
    parser.add_argument("--diastolic", type=float, required=True, help="Diastolic BP (mmHg)")
    parser.add_argument("--stroke-volume", type=float, default=70, help="Stroke volume (mL)")
    parser.add_argument("--cvp", type=float, default=5, help="Central venous pressure (mmHg)")
    parser.add_argument("--height", type=float, default=None, help="Height (cm) for BSA")
    parser.add_argument("--weight", type=float, default=None, help="Weight (kg) for BSA")
    args = parser.parse_args()

    t0 = time.time()

    map_bp = args.diastolic + (args.systolic - args.diastolic) / 3.0
    pulse_pressure = args.systolic - args.diastolic
    cardiac_output = (args.heart_rate * args.stroke_volume) / 1000.0  # L/min
    svr = ((map_bp - args.cvp) / cardiac_output) * 80 if cardiac_output > 0 else 0
    rate_pressure_product = args.heart_rate * args.systolic

    bsa = None
    cardiac_index = None
    if args.height and args.weight:
        bsa = 0.007184 * (args.height ** 0.725) * (args.weight ** 0.425)  # DuBois
        cardiac_index = cardiac_output / bsa if bsa > 0 else 0

    result = {
        "status": "success",
        "inputs": {
            "heart_rate_bpm": args.heart_rate,
            "systolic_mmhg": args.systolic,
            "diastolic_mmhg": args.diastolic,
            "stroke_volume_ml": args.stroke_volume,
            "cvp_mmhg": args.cvp,
        },
        "derived": {
            "map_mmhg": round(map_bp, 1),
            "pulse_pressure_mmhg": round(pulse_pressure, 1),
            "cardiac_output_lpm": round(cardiac_output, 2),
            "svr_dynes_sec_cm5": round(svr, 0),
            "rate_pressure_product": round(rate_pressure_product, 0),
            "bsa_m2": round(bsa, 2) if bsa else None,
            "cardiac_index_lpm_m2": round(cardiac_index, 2) if cardiac_index else None,
        },
        "interpretation": {
            "map_normal": 70 <= map_bp <= 105,
            "co_normal": 4.0 <= cardiac_output <= 8.0,
            "svr_normal": 800 <= svr <= 1200,
        },
        "elapsed_seconds": round(time.time() - t0, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
