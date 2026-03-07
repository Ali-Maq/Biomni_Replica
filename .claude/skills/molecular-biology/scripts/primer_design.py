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

    size_range = [int(x) for x in args.product_size.split("-")]

    try:
        import primer3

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
    except ImportError:
        # CPU fallback: simple sliding-window Tm-based primer selection
        def _calc_tm(seq):
            """Wallace rule for short oligos, SantaLucia for longer."""
            if len(seq) < 14:
                return 2 * (seq.count("A") + seq.count("T")) + 4 * (seq.count("G") + seq.count("C"))
            gc = (seq.count("G") + seq.count("C")) / len(seq)
            return 64.9 + 41 * (gc - 16.4 / len(seq))

        primer_pairs = []
        for start in range(0, min(len(sequence) - size_range[0], 50), 10):
            fwd = sequence[start:start + 20]
            for plen in range(size_range[0], min(size_range[1] + 1, len(sequence) - start), 50):
                rev_start = start + plen - 20
                if rev_start < 0 or rev_start + 20 > len(sequence):
                    continue
                rev_seq = sequence[rev_start:rev_start + 20]
                complement = str.maketrans("ATCGRYSWKMBDHVN", "TAGCYRSWMKVHDBN")
                rev = rev_seq.translate(complement)[::-1]
                fwd_tm = _calc_tm(fwd)
                rev_tm = _calc_tm(rev_seq)
                gc_fwd = (fwd.count("G") + fwd.count("C")) / len(fwd) * 100
                gc_rev = (rev_seq.count("G") + rev_seq.count("C")) / len(rev_seq) * 100
                if abs(fwd_tm - args.tm_target) < 10 and abs(rev_tm - args.tm_target) < 10:
                    primer_pairs.append({
                        "pair_index": len(primer_pairs),
                        "forward": {"sequence": fwd, "tm": round(fwd_tm, 1), "gc_pct": round(gc_fwd, 1),
                                    "position": start, "length": 20},
                        "reverse": {"sequence": rev, "tm": round(rev_tm, 1), "gc_pct": round(gc_rev, 1),
                                    "position": rev_start, "length": 20},
                        "product_size": plen,
                        "penalty": round(abs(fwd_tm - args.tm_target) + abs(rev_tm - args.tm_target), 3),
                    })
                if len(primer_pairs) >= args.n_primers:
                    break
            if len(primer_pairs) >= args.n_primers:
                break
        primer_pairs.sort(key=lambda x: x["penalty"])
        n_returned = len(primer_pairs)
        print("Note: using simple Tm fallback (install primer3-py for full design)", file=sys.stderr)

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "sequence_length": len(sequence),
        "pairs_found": len(primer_pairs),
        "primer_pairs": primer_pairs[:args.n_primers],
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
