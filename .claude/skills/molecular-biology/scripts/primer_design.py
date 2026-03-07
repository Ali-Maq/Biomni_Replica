#!/usr/bin/env python3
"""PCR primer design using Primer3."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="PCR primer design")
    parser.add_argument("--sequence", required=True, help="Target sequence or FASTA path")
    parser.add_argument("--product-size", default="200-500", help="Product size range")
    parser.add_argument("--tm-target", type=float, default=60.0, help="Target Tm")
    parser.add_argument("--n-primers", type=int, default=5, help="Number of primer pairs")
    args = parser.parse_args()

    t0 = time.time()

    import os
    if os.path.exists(args.sequence):
        with open(args.sequence) as f:
            lines = f.readlines()
            sequence = "".join(l.strip() for l in lines if not l.startswith(">"))
    else:
        sequence = args.sequence.upper().replace(" ", "")

    print(f"Designing primers for {len(sequence)}bp sequence", file=sys.stderr)

    import primer3

    size_range = [int(x) for x in args.product_size.split("-")]

    results = primer3.bindings.design_primers(
        seq_args={
            "SEQUENCE_TEMPLATE": sequence,
        },
        global_args={
            "PRIMER_NUM_RETURN": args.n_primers,
            "PRIMER_OPT_TM": args.tm_target,
            "PRIMER_MIN_TM": args.tm_target - 5,
            "PRIMER_MAX_TM": args.tm_target + 5,
            "PRIMER_PRODUCT_SIZE_RANGE": [size_range],
            "PRIMER_OPT_SIZE": 20,
            "PRIMER_MIN_SIZE": 18,
            "PRIMER_MAX_SIZE": 25,
            "PRIMER_OPT_GC_PERCENT": 50.0,
            "PRIMER_MIN_GC": 30.0,
            "PRIMER_MAX_GC": 70.0,
        },
    )

    primer_pairs = []
    n_returned = results.get("PRIMER_PAIR_NUM_RETURNED", 0)
    for i in range(n_returned):
        pair = {
            "pair_index": i,
            "forward": {
                "sequence": results.get(f"PRIMER_LEFT_{i}_SEQUENCE"),
                "tm": round(results.get(f"PRIMER_LEFT_{i}_TM", 0), 1),
                "gc_pct": round(results.get(f"PRIMER_LEFT_{i}_GC_PERCENT", 0), 1),
                "position": results.get(f"PRIMER_LEFT_{i}", [0, 0])[0],
                "length": results.get(f"PRIMER_LEFT_{i}", [0, 0])[1],
            },
            "reverse": {
                "sequence": results.get(f"PRIMER_RIGHT_{i}_SEQUENCE"),
                "tm": round(results.get(f"PRIMER_RIGHT_{i}_TM", 0), 1),
                "gc_pct": round(results.get(f"PRIMER_RIGHT_{i}_GC_PERCENT", 0), 1),
                "position": results.get(f"PRIMER_RIGHT_{i}", [0, 0])[0],
                "length": results.get(f"PRIMER_RIGHT_{i}", [0, 0])[1],
            },
            "product_size": results.get(f"PRIMER_PAIR_{i}_PRODUCT_SIZE"),
            "penalty": round(results.get(f"PRIMER_PAIR_{i}_PENALTY", 0), 3),
        }
        primer_pairs.append(pair)

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "sequence_length": len(sequence),
        "pairs_found": n_returned,
        "primer_pairs": primer_pairs,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
