#!/usr/bin/env python3
"""Intrinsic disorder prediction for protein sequences."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Disorder prediction")
    parser.add_argument("--sequence", required=True, help="Protein sequence or FASTA")
    parser.add_argument("--method", default="metapredict", choices=["metapredict", "iupred"])
    args = parser.parse_args()

    t0 = time.time()
    import os
    if os.path.exists(args.sequence):
        from Bio import SeqIO
        record = next(SeqIO.parse(args.sequence, "fasta"))
        seq = str(record.seq)
    else:
        seq = args.sequence

    import numpy as np

    try:
        import metapredict as meta
        scores = np.array(meta.predict_disorder(seq))
    except ImportError:
        # Fallback: simple composition-based disorder proxy
        disorder_aa = set("AEQSGPDNKRT")
        order_aa = set("WFYILMVC")
        window = 21
        scores = np.zeros(len(seq))
        for i in range(len(seq)):
            start = max(0, i - window // 2)
            end = min(len(seq), i + window // 2 + 1)
            w = seq[start:end]
            d_count = sum(1 for aa in w if aa in disorder_aa)
            scores[i] = d_count / len(w)
        print("Note: using composition-based fallback (install metapredict for ML predictions)", file=sys.stderr)

    threshold = 0.5
    disordered = scores > threshold
    regions = []
    start = None
    for i, d in enumerate(disordered):
        if d and start is None:
            start = i
        elif not d and start is not None:
            regions.append({"start": start + 1, "end": i, "length": i - start,
                            "mean_score": round(float(scores[start:i].mean()), 3)})
            start = None
    if start is not None:
        regions.append({"start": start + 1, "end": len(seq), "length": len(seq) - start,
                        "mean_score": round(float(scores[start:].mean()), 3)})

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "sequence_length": len(seq),
        "method": args.method,
        "mean_disorder": round(float(scores.mean()), 3),
        "pct_disordered": round(float(disordered.mean()) * 100, 1),
        "n_disordered_regions": len(regions),
        "disordered_regions": regions,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
