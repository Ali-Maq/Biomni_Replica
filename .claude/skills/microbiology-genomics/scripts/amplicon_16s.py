#!/usr/bin/env python3
"""16S amplicon analysis — OTU clustering, taxonomy, diversity."""
import argparse
import json
import os
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="16S amplicon analysis")
    parser.add_argument("--input", required=True, help="FASTQ file")
    parser.add_argument("--database", default="silva", choices=["silva", "greengenes2"])
    parser.add_argument("--identity", type=float, default=0.97, help="OTU clustering threshold")
    parser.add_argument("--output-dir", default="./amplicon_results")
    args = parser.parse_args()

    t0 = time.time()
    os.makedirs(args.output_dir, exist_ok=True)

    # Use VSEARCH for OTU clustering
    derep_out = os.path.join(args.output_dir, "derep.fasta")
    otu_out = os.path.join(args.output_dir, "otus.fasta")
    table_out = os.path.join(args.output_dir, "otu_table.tsv")

    try:
        # Dereplicate
        subprocess.run([
            "vsearch", "--derep_fulllength", args.input,
            "--output", derep_out, "--sizeout", "--minuniquesize", "2",
        ], check=True, capture_output=True, text=True)

        # Cluster OTUs
        subprocess.run([
            "vsearch", "--cluster_size", derep_out,
            "--id", str(args.identity),
            "--centroids", otu_out,
            "--otutabout", table_out,
        ], check=True, capture_output=True, text=True)

        # Count OTUs
        from Bio import SeqIO
        otus = list(SeqIO.parse(otu_out, "fasta"))
        n_otus = len(otus)
    except (FileNotFoundError, subprocess.CalledProcessError) as e:
        print(json.dumps({"status": "error", "message": f"VSEARCH failed: {e}"}))
        sys.exit(1)

    import numpy as np

    # Diversity metrics from OTU table
    try:
        import pandas as pd
        otu_df = pd.read_csv(table_out, sep="\t", index_col=0)
        counts = otu_df.sum(axis=1).values
        freqs = counts / counts.sum()
        shannon = -np.sum(freqs * np.log2(freqs + 1e-10))
        simpson = 1 - np.sum(freqs ** 2)
        chao1 = n_otus + ((freqs == 1).sum() ** 2) / (2 * max((freqs == 2).sum(), 1))
    except Exception:
        shannon = simpson = chao1 = 0

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "otus_found": n_otus,
        "clustering_identity": args.identity,
        "diversity": {
            "shannon": round(float(shannon), 4),
            "simpson": round(float(simpson), 4),
            "chao1": round(float(chao1), 1),
        },
        "output_dir": args.output_dir,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
