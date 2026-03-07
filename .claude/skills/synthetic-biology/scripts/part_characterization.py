#!/usr/bin/env python3
"""Biological part characterization. Promoter/RBS/terminator strength measurement."""
import argparse
import json
import time


def main():
    parser = argparse.ArgumentParser(description="Part characterization")
    parser.add_argument("--input", required=True, help="Plate reader data (CSV)")
    parser.add_argument("--part-type", default="promoter",
                        choices=["promoter", "rbs", "terminator", "reporter"])
    parser.add_argument("--reporter", default="gfp", choices=["gfp", "rfp", "luciferase", "lacz"])
    parser.add_argument("--normalize", default="od600", choices=["od600", "cell_count", "none"])
    parser.add_argument("--reference", default=None, help="Reference part for relative strength")
    args = parser.parse_args()

    t0 = time.time()
    import numpy as np

    data = np.loadtxt(args.input, delimiter=",", skiprows=1)

    if data.ndim == 1:
        data = data.reshape(1, -1)

    # Assume columns: time, OD600, fluorescence [, ...]
    if data.shape[1] >= 3:
        times = data[:, 0]
        od = data[:, 1]
        fluor = data[:, 2]
    else:
        times = np.arange(data.shape[0])
        od = np.ones(data.shape[0])
        fluor = data[:, -1]

    if args.normalize == "od600" and np.any(od > 0):
        normalized = fluor / np.where(od > 0, od, 1)
    else:
        normalized = fluor

    max_signal = float(np.max(normalized))
    steady_state = float(np.mean(normalized[-max(1, len(normalized) // 5):]))

    # Growth rate from OD
    if len(od) > 2 and np.any(od > 0):
        log_od = np.log(od[od > 0])
        t_growth = times[:len(log_od)]
        if len(log_od) > 2:
            growth_rate = float(np.polyfit(t_growth[:len(log_od) // 2],
                                          log_od[:len(log_od) // 2], 1)[0])
        else:
            growth_rate = 0
    else:
        growth_rate = 0

    result = {
        "status": "success",
        "part_type": args.part_type,
        "reporter": args.reporter,
        "normalization": args.normalize,
        "n_timepoints": len(times),
        "max_signal": round(max_signal, 2),
        "steady_state_signal": round(steady_state, 2),
        "growth_rate_per_h": round(growth_rate, 4),
        "relative_strength": 1.0,
        "elapsed_seconds": round(time.time() - t0, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
