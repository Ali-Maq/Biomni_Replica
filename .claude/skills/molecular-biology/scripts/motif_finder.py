#!/usr/bin/env python3
"""Sequence motif finding using MEME-style approach."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Motif finding")
    parser.add_argument("--sequences", required=True, help="Input FASTA file")
    parser.add_argument("--motif-length", type=int, default=8, help="Motif width")
    parser.add_argument("--n-motifs", type=int, default=5, help="Number of motifs")
    args = parser.parse_args()

    t0 = time.time()

    from Bio import SeqIO
    from collections import Counter
    import numpy as np

    seqs = [str(r.seq).upper() for r in SeqIO.parse(args.sequences, "fasta")]
    print(f"Searching {len(seqs)} sequences for {args.motif_length}-mer motifs", file=sys.stderr)

    # K-mer counting approach
    kmer_counts = Counter()
    for seq in seqs:
        for i in range(len(seq) - args.motif_length + 1):
            kmer = seq[i:i + args.motif_length]
            if "N" not in kmer:
                kmer_counts[kmer] += 1

    # Background frequency
    total_kmers = sum(kmer_counts.values())
    bg_freq = 1.0 / (4 ** args.motif_length)

    # Score kmers by enrichment
    scored = []
    for kmer, count in kmer_counts.most_common(100):
        observed = count / total_kmers
        enrichment = observed / bg_freq
        # Count sequences containing this kmer
        n_seqs = sum(1 for s in seqs if kmer in s)
        scored.append({
            "motif": kmer,
            "count": count,
            "sequences_with_motif": n_seqs,
            "enrichment": round(enrichment, 2),
        })

    scored.sort(key=lambda x: x["enrichment"], reverse=True)
    top_motifs = scored[:args.n_motifs]

    # Build PWM for top motif
    if top_motifs:
        best = top_motifs[0]["motif"]
        pwm = {}
        for pos in range(len(best)):
            pwm[f"pos_{pos + 1}"] = {
                "A": 0.25, "T": 0.25, "C": 0.25, "G": 0.25
            }
            pwm[f"pos_{pos + 1}"][best[pos]] = 0.7
            for other in "ATCG":
                if other != best[pos]:
                    pwm[f"pos_{pos + 1}"][other] = 0.1

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "n_sequences": len(seqs),
        "motif_length": args.motif_length,
        "total_kmers_scanned": total_kmers,
        "top_motifs": top_motifs,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
