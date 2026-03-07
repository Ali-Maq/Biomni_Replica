#!/usr/bin/env python3
"""Antimicrobial resistance gene prediction."""
import argparse
import json
import os
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="AMR prediction")
    parser.add_argument("--input", required=True, help="Genome assembly FASTA")
    parser.add_argument("--database", default="resfinder", choices=["resfinder", "card", "amrfinder"])
    parser.add_argument("--identity", type=float, default=80, help="Min identity pct")
    parser.add_argument("--coverage", type=float, default=60, help="Min coverage pct")
    parser.add_argument("--output-dir", default="./amr_results")
    args = parser.parse_args()

    t0 = time.time()
    os.makedirs(args.output_dir, exist_ok=True)

    try:
        if args.database == "amrfinder":
            subprocess.run([
                "amrfinder", "-n", args.input,
                "--ident_min", str(args.identity / 100),
                "--coverage_min", str(args.coverage / 100),
                "-o", os.path.join(args.output_dir, "amrfinder_results.tsv"),
            ], check=True, capture_output=True, text=True)
            results_file = os.path.join(args.output_dir, "amrfinder_results.tsv")
        else:
            # ABRicate with specified database
            subprocess.run([
                "abricate", args.input,
                "--db", args.database,
                "--minid", str(args.identity),
                "--mincov", str(args.coverage),
            ], check=True, capture_output=True, text=True,
               stdout=open(os.path.join(args.output_dir, "abricate_results.tsv"), "w"))
            results_file = os.path.join(args.output_dir, "abricate_results.tsv")
    except (FileNotFoundError, subprocess.CalledProcessError) as e:
        print(json.dumps({"status": "error", "message": f"AMR tool failed: {e}"}))
        sys.exit(1)

    # Parse results
    import pandas as pd
    try:
        df = pd.read_csv(results_file, sep="\t")
        genes = df.to_dict("records")[:20]
    except Exception:
        genes = []

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "database": args.database,
        "resistance_genes_found": len(genes),
        "identity_threshold": args.identity,
        "coverage_threshold": args.coverage,
        "genes": genes,
        "output_file": results_file,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
