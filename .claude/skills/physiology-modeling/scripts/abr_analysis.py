#!/usr/bin/env python3
"""Auditory brainstem response (ABR) analysis. Peak detection, threshold estimation."""
import argparse
import json
import time


def main():
    parser = argparse.ArgumentParser(description="ABR analysis")
    parser.add_argument("--input", required=True, help="ABR data file (CSV, TXT)")
    parser.add_argument("--frequencies", nargs="+", type=float, default=None,
                        help="Stimulus frequencies (kHz)")
    parser.add_argument("--threshold-criterion", type=float, default=0.2,
                        help="Amplitude criterion for threshold (uV)")
    args = parser.parse_args()

    t0 = time.time()
    import numpy as np

    data = np.loadtxt(args.input, delimiter=",", skiprows=1)

    if data.ndim == 1:
        data = data.reshape(1, -1)

    n_traces = data.shape[0]
    results_per_trace = []
    for i in range(n_traces):
        trace = data[i]
        peak_idx = np.argmax(np.abs(trace))
        peak_amp = float(np.abs(trace[peak_idx]))
        above_threshold = peak_amp > args.threshold_criterion

        results_per_trace.append({
            "trace": i,
            "peak_amplitude_uv": round(peak_amp, 4),
            "peak_sample": int(peak_idx),
            "above_threshold": above_threshold,
            "rms_uv": round(float(np.sqrt(np.mean(trace ** 2))), 4),
        })

    threshold_traces = [r for r in results_per_trace if r["above_threshold"]]

    result = {
        "status": "success",
        "n_traces": n_traces,
        "samples_per_trace": int(data.shape[1]),
        "threshold_criterion_uv": args.threshold_criterion,
        "traces_above_threshold": len(threshold_traces),
        "trace_results": results_per_trace[:10],
        "elapsed_seconds": round(time.time() - t0, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
