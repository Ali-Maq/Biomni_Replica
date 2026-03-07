#!/usr/bin/env python3
"""Tumor mutational burden (TMB) calculator."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="TMB calculator")
    parser.add_argument("--vcf", required=True, help="Somatic VCF file")
    parser.add_argument("--bed", default=None, help="Target regions BED file")
    parser.add_argument("--genome-size", type=float, default=None, help="Covered Mb (auto if BED)")
    args = parser.parse_args()

    t0 = time.time()

    # Count mutations
    n_mutations = 0
    mutation_types = {"SNV": 0, "INS": 0, "DEL": 0, "MNV": 0}

    with open(args.vcf) as f:
        for line in f:
            if line.startswith("#"):
                continue
            parts = line.strip().split("\t")
            if len(parts) >= 5:
                ref, alt = parts[3], parts[4]
                n_mutations += 1
                if len(ref) == len(alt) == 1:
                    mutation_types["SNV"] += 1
                elif len(ref) < len(alt):
                    mutation_types["INS"] += 1
                elif len(ref) > len(alt):
                    mutation_types["DEL"] += 1
                else:
                    mutation_types["MNV"] += 1

    # Calculate covered region size
    if args.bed:
        covered_bp = 0
        with open(args.bed) as f:
            for line in f:
                if line.startswith("#"):
                    continue
                parts = line.strip().split("\t")
                if len(parts) >= 3:
                    covered_bp += int(parts[2]) - int(parts[1])
        covered_mb = covered_bp / 1e6
    elif args.genome_size:
        covered_mb = args.genome_size
    else:
        covered_mb = 30.0  # Default WES target (~30 Mb)

    tmb = n_mutations / max(covered_mb, 0.001)

    # TMB classification
    if tmb >= 20:
        tmb_class = "TMB-High"
    elif tmb >= 10:
        tmb_class = "TMB-Intermediate"
    else:
        tmb_class = "TMB-Low"

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "total_mutations": n_mutations,
        "mutation_types": mutation_types,
        "covered_mb": round(covered_mb, 2),
        "tmb_per_mb": round(tmb, 2),
        "tmb_classification": tmb_class,
        "note": "TMB-High (≥20 mut/Mb) may predict immunotherapy response",
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
