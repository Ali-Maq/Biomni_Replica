#!/usr/bin/env python3
"""GWAS association analysis using PLINK-style genotype data."""
import argparse
import json
import os
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="GWAS analysis")
    parser.add_argument("--genotypes", required=True, help="PLINK prefix (bed/bim/fam)")
    parser.add_argument("--phenotype", required=True, help="Phenotype TSV (FID, IID, PHENO)")
    parser.add_argument("--covariates", default=None, help="Covariate TSV")
    parser.add_argument("--method", default="linear", choices=["linear", "logistic"])
    parser.add_argument("--output-dir", default="./gwas_results")
    parser.add_argument("--maf", type=float, default=0.01, help="MAF filter")
    args = parser.parse_args()

    t0 = time.time()
    os.makedirs(args.output_dir, exist_ok=True)

    out_prefix = os.path.join(args.output_dir, "gwas")

    # Run PLINK2 GWAS
    cmd = [
        "plink2",
        "--bfile", args.genotypes,
        "--pheno", args.phenotype,
        f"--{args.method}",
        "--maf", str(args.maf),
        "--out", out_prefix,
        "--threads", "8",
    ]
    if args.covariates:
        cmd.extend(["--covar", args.covariates])

    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
    except (FileNotFoundError, subprocess.CalledProcessError) as e:
        print(json.dumps({"status": "error", "message": f"PLINK2 failed: {e}"}))
        sys.exit(1)

    # Parse results
    import pandas as pd
    import numpy as np

    results_file = f"{out_prefix}.PHENO1.glm.{args.method}"
    if not os.path.exists(results_file):
        # Try alternative naming
        results_files = [f for f in os.listdir(args.output_dir) if f.endswith(".glm." + args.method)]
        if results_files:
            results_file = os.path.join(args.output_dir, results_files[0])
        else:
            print(json.dumps({"status": "error", "message": "No results file found"}))
            sys.exit(1)

    df = pd.read_csv(results_file, sep="\t")
    p_col = [c for c in df.columns if c.upper() == "P"][0]

    # Genome-wide significant hits
    sig = df[df[p_col] < 5e-8].sort_values(p_col)
    suggestive = df[df[p_col] < 1e-5].sort_values(p_col)

    # Lambda GC (genomic inflation)
    chi2 = df[p_col].apply(lambda p: (-2 * np.log(max(p, 1e-300))))
    lambda_gc = float(np.median(chi2) / 0.4549)

    # Top hits
    id_col = [c for c in df.columns if c.upper() in ["ID", "SNP", "RSID"]][0]
    chr_col = [c for c in df.columns if c.upper() in ["#CHROM", "CHR"]][0]
    pos_col = [c for c in df.columns if c.upper() in ["POS", "BP"]][0]

    top_hits = []
    for _, row in sig.head(20).iterrows():
        top_hits.append({
            "variant": str(row[id_col]),
            "chr": str(row[chr_col]),
            "pos": int(row[pos_col]),
            "p_value": float(row[p_col]),
        })

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "total_variants_tested": len(df),
        "genome_wide_significant": len(sig),
        "suggestive": len(suggestive),
        "lambda_gc": round(lambda_gc, 3),
        "top_hits": top_hits,
        "results_file": results_file,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
