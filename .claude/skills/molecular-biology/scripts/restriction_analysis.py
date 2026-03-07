#!/usr/bin/env python3
"""Restriction enzyme analysis — find cut sites and fragment sizes."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Restriction enzyme analysis")
    parser.add_argument("--sequence", required=True, help="DNA sequence or FASTA path")
    parser.add_argument("--enzymes", default="EcoRI,BamHI,HindIII",
                        help="Comma-separated enzyme list or 'all'")
    args = parser.parse_args()

    t0 = time.time()

    import os
    if os.path.exists(args.sequence):
        from Bio import SeqIO
        record = next(SeqIO.parse(args.sequence, "fasta"))
        seq = record.seq
    else:
        from Bio.Seq import Seq
        seq = Seq(args.sequence.upper().replace(" ", ""))

    from Bio import Restriction
    from Bio.Restriction import RestrictionBatch

    # Build enzyme batch
    if args.enzymes.lower() == "all":
        rb = Restriction.CommOnly
    else:
        enzyme_names = [e.strip() for e in args.enzymes.split(",")]
        rb = RestrictionBatch(enzyme_names)

    # Analyze
    analysis = Restriction.Analysis(rb, seq)
    cut_results = analysis.full()

    enzyme_data = {}
    for enzyme, sites in cut_results.items():
        if sites:
            # Calculate fragment sizes
            positions = sorted([0] + list(sites) + [len(seq)])
            fragments = [positions[i + 1] - positions[i] for i in range(len(positions) - 1)]

            enzyme_data[str(enzyme)] = {
                "cut_sites": list(sites),
                "n_cuts": len(sites),
                "fragments": sorted(fragments, reverse=True),
                "recognition_site": str(enzyme.site),
            }

    # Find compatible enzyme pairs (no overlapping sites)
    compatible_pairs = []
    enzyme_list = list(enzyme_data.keys())
    for i in range(len(enzyme_list)):
        for j in range(i + 1, len(enzyme_list)):
            e1, e2 = enzyme_list[i], enzyme_list[j]
            sites1 = set(enzyme_data[e1]["cut_sites"])
            sites2 = set(enzyme_data[e2]["cut_sites"])
            if not sites1 & sites2:
                compatible_pairs.append(f"{e1} + {e2}")

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "sequence_length": len(seq),
        "enzymes_tested": len(cut_results),
        "enzymes_with_cuts": len(enzyme_data),
        "enzyme_results": enzyme_data,
        "compatible_pairs": compatible_pairs[:10],
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
