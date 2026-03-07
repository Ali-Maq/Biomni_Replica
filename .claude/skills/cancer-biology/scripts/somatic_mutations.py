#!/usr/bin/env python3
"""Somatic mutation detection. GPU via Parabricks DeepVariant, CPU fallback."""
import argparse
import json
import os
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Somatic mutation detection")
    parser.add_argument("--tumor-bam", required=True, help="Tumor BAM file")
    parser.add_argument("--normal-bam", required=True, help="Normal BAM file")
    parser.add_argument("--ref", required=True, help="Reference genome FASTA")
    parser.add_argument("--output-dir", default="./somatic_results")
    args = parser.parse_args()

    t0 = time.time()
    os.makedirs(args.output_dir, exist_ok=True)
    vcf_out = os.path.join(args.output_dir, "somatic.vcf")
    gpu_used = False

    try:
        subprocess.run([
            "pbrun", "mutectcaller",
            "--ref", args.ref,
            "--in-tumor-bam", args.tumor_bam,
            "--in-normal-bam", args.normal_bam,
            "--out-vcf", vcf_out,
        ], check=True, capture_output=True, text=True)
        gpu_used = True
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("Parabricks unavailable, using GATK Mutect2 CPU", file=sys.stderr)
        subprocess.run([
            "gatk", "Mutect2",
            "-R", args.ref,
            "-I", args.tumor_bam,
            "-I", args.normal_bam,
            "-O", vcf_out,
        ], check=True, capture_output=True, text=True)

    # Count variants
    n_variants = 0
    if os.path.exists(vcf_out):
        with open(vcf_out) as f:
            n_variants = sum(1 for line in f if not line.startswith("#"))

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "somatic_variants": n_variants,
        "vcf_path": vcf_out,
        "gpu_used": gpu_used,
        "pipeline": "Parabricks Mutect" if gpu_used else "GATK Mutect2 (CPU)",
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
