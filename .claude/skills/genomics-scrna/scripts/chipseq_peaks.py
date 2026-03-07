#!/usr/bin/env python3
"""ChIP-seq peak calling. Uses Parabricks on GPU if available, MACS2 on CPU."""
import argparse
import json
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="ChIP-seq peak calling")
    parser.add_argument("--treatment", required=True, help="Treatment BAM file")
    parser.add_argument("--control", default=None, help="Control/input BAM file")
    parser.add_argument("--genome-size", default="hs", choices=["hs", "mm", "ce", "dm"])
    parser.add_argument("--output-dir", default="./chipseq_results")
    parser.add_argument("--broad", action="store_true", help="Call broad peaks (H3K27me3, etc.)")
    args = parser.parse_args()

    t0 = time.time()

    import os
    os.makedirs(args.output_dir, exist_ok=True)

    # Try Parabricks GPU path first
    gpu_used = False
    try:
        cmd = ["pbrun", "macs2", "--treatment", args.treatment,
               "--genome-size", args.genome_size,
               "--output-dir", args.output_dir]
        if args.control:
            cmd.extend(["--control", args.control])
        if args.broad:
            cmd.append("--broad")
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        gpu_used = True
    except (FileNotFoundError, subprocess.CalledProcessError):
        # Fallback to MACS2 CPU
        print("Parabricks not available, using MACS2 CPU", file=sys.stderr)
        cmd = ["macs2", "callpeak", "-t", args.treatment,
               "-g", args.genome_size, "--outdir", args.output_dir,
               "-n", "chipseq"]
        if args.control:
            cmd.extend(["-c", args.control])
        if args.broad:
            cmd.append("--broad")
        subprocess.run(cmd, check=True, capture_output=True, text=True)

    # Count peaks
    peak_file = os.path.join(args.output_dir,
                             "chipseq_peaks.broadPeak" if args.broad
                             else "chipseq_peaks.narrowPeak")
    n_peaks = 0
    if os.path.exists(peak_file):
        with open(peak_file) as f:
            n_peaks = sum(1 for _ in f)

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "peaks_found": n_peaks,
        "peak_file": peak_file,
        "output_dir": args.output_dir,
        "gpu_used": gpu_used,
        "broad_peaks": args.broad,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
