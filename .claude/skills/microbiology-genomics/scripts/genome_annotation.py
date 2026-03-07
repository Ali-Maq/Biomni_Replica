#!/usr/bin/env python3
"""Bacterial genome annotation using Prokka or Bakta."""
import argparse
import json
import os
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Genome annotation")
    parser.add_argument("--input", required=True, help="Assembly FASTA")
    parser.add_argument("--genus", default="Unknown")
    parser.add_argument("--species", default="sp.")
    parser.add_argument("--output-dir", default="./annotation_results")
    parser.add_argument("--tool", default="prokka", choices=["prokka", "bakta"])
    args = parser.parse_args()

    t0 = time.time()
    os.makedirs(args.output_dir, exist_ok=True)

    prefix = f"{args.genus}_{args.species}".replace(" ", "_")

    try:
        if args.tool == "prokka":
            subprocess.run([
                "prokka", args.input,
                "--outdir", args.output_dir, "--prefix", prefix,
                "--genus", args.genus, "--species", args.species,
                "--cpus", "8", "--force",
            ], check=True, capture_output=True, text=True)
        else:
            subprocess.run([
                "bakta", args.input,
                "--output", args.output_dir, "--prefix", prefix,
                "--genus", args.genus, "--species", args.species,
                "--threads", "8",
            ], check=True, capture_output=True, text=True)
    except (FileNotFoundError, subprocess.CalledProcessError) as e:
        print(json.dumps({"status": "error", "message": str(e)}))
        sys.exit(1)

    # Parse results
    gff_file = os.path.join(args.output_dir, f"{prefix}.gff")
    n_genes, n_cds, n_rrna, n_trna = 0, 0, 0, 0
    if os.path.exists(gff_file):
        with open(gff_file) as f:
            for line in f:
                if line.startswith("#"):
                    continue
                parts = line.split("\t")
                if len(parts) >= 3:
                    feat = parts[2]
                    if feat == "CDS":
                        n_cds += 1
                    elif feat == "rRNA":
                        n_rrna += 1
                    elif feat == "tRNA":
                        n_trna += 1
                    n_genes += 1

    # Assembly stats
    from Bio import SeqIO
    contigs = list(SeqIO.parse(args.input, "fasta"))
    lengths = sorted([len(r) for r in contigs], reverse=True)
    total_len = sum(lengths)
    cumsum = 0
    n50 = 0
    for l in lengths:
        cumsum += l
        if cumsum >= total_len / 2:
            n50 = l
            break

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "tool": args.tool,
        "organism": f"{args.genus} {args.species}",
        "assembly": {"contigs": len(contigs), "total_bp": total_len, "n50": n50},
        "annotation": {"total_features": n_genes, "CDS": n_cds, "rRNA": n_rrna, "tRNA": n_trna},
        "coding_density": round(n_cds / max(len(contigs), 1), 1),
        "output_dir": args.output_dir,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
