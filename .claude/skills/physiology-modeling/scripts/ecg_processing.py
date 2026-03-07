#!/usr/bin/env python3
"""ECG signal processing. R-peak detection, HRV analysis, interval measurement."""
import argparse
import json
import time


def main():
    parser = argparse.ArgumentParser(description="ECG processing")
    parser.add_argument("--input", required=True, help="ECG data file (CSV, EDF)")
    parser.add_argument("--sample-rate", type=float, default=500, help="Sample rate (Hz)")
    parser.add_argument("--lead", type=int, default=0, help="Lead index (0-based)")
    parser.add_argument("--task", default="rpeak",
                        choices=["rpeak", "hrv", "intervals", "full"])
    args = parser.parse_args()

    t0 = time.time()
    import numpy as np
    from scipy import signal as sig

    data = np.loadtxt(args.input, delimiter=",", skiprows=1)
    if data.ndim == 2:
        ecg = data[:, args.lead]
    else:
        ecg = data

    # Bandpass filter 0.5-40 Hz
    nyq = args.sample_rate / 2
    b, a = sig.butter(3, [0.5 / nyq, min(40 / nyq, 0.99)], btype="band")
    filtered = sig.filtfilt(b, a, ecg)

    # R-peak detection via peak finding on squared derivative
    diff_ecg = np.diff(filtered)
    squared = diff_ecg ** 2
    window = int(0.12 * args.sample_rate)
    if window > 0:
        kernel = np.ones(window) / window
        integrated = np.convolve(squared, kernel, mode="same")
    else:
        integrated = squared

    threshold = np.mean(integrated) + 0.5 * np.std(integrated)
    min_distance = int(0.3 * args.sample_rate)
    peaks, _ = sig.find_peaks(integrated, height=threshold, distance=min_distance)

    rr_intervals = np.diff(peaks) / args.sample_rate * 1000  # ms

    rpeak_result = {
        "n_peaks": len(peaks),
        "mean_hr_bpm": round(60000 / np.mean(rr_intervals), 1) if len(rr_intervals) > 0 else 0,
        "duration_seconds": round(len(ecg) / args.sample_rate, 1),
    }

    hrv_result = {}
    if args.task in ("hrv", "full") and len(rr_intervals) > 2:
        sdnn = float(np.std(rr_intervals))
        rmssd = float(np.sqrt(np.mean(np.diff(rr_intervals) ** 2)))
        pnn50 = float(np.sum(np.abs(np.diff(rr_intervals)) > 50) / len(rr_intervals) * 100)
        hrv_result = {
            "sdnn_ms": round(sdnn, 1),
            "rmssd_ms": round(rmssd, 1),
            "pnn50_pct": round(pnn50, 1),
            "mean_rr_ms": round(float(np.mean(rr_intervals)), 1),
        }

    result = {
        "status": "success",
        "task": args.task,
        "sample_rate_hz": args.sample_rate,
        "n_samples": len(ecg),
        **rpeak_result,
        "hrv": hrv_result if hrv_result else None,
        "elapsed_seconds": round(time.time() - t0, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
