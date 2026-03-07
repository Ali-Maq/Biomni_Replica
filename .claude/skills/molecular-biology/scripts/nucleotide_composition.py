#!/usr/bin/env python3
"""Nucleotide composition and GC content analysis."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Nucleotide composition")
    parser.add_argument("--input", required=True, help="FASTA file")
    parser.add_argument("--window", type=int, default=100, help="Sliding window for GC")
    args = parser.parse_args()

    t0 = time.time()

    from Bio import SeqIO
    import numpy as np

    records = []
    for record in SeqIO.parse(args.input, "fasta"):
        seq = str(record.seq).upper()
        counts = {base: seq.count(base) for base in "ATCGN"}
        total = sum(counts.values())
        gc = (counts["G"] + counts["C"]) / max(total - counts["N"], 1) * 100

        # Sliding window GC
        gc_windows = []
        for i in range(0, len(seq) - args.window + 1, args.window):
            w = seq[i:i + args.window]
            w_gc = (w.count("G") + w.count("C")) / len(w) * 100
            gc_windows.append(round(w_gc, 1))

        records.append({
            "id": record.id,
            "length": len(seq),
            "composition": {k: v for k, v in counts.items() if v > 0},
            "gc_content": round(gc, 2),
            "at_content": round(100 - gc, 2),
            "gc_window_mean": round(float(np.mean(gc_windows)), 2) if gc_windows else gc,
            "gc_window_std": round(float(np.std(gc_windows)), 2) if gc_windows else 0,
            "gc_window_min": round(float(np.min(gc_windows)), 1) if gc_windows else gc,
            "gc_window_max": round(float(np.max(gc_windows)), 1) if gc_windows else gc,
        })

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "n_sequences": len(records),
        "window_size": args.window,
        "sequences": records[:20],
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
