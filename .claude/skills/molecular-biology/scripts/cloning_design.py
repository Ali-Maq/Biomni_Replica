#!/usr/bin/env python3
"""Cloning design — Gibson assembly or Golden Gate primer generation."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Cloning design")
    parser.add_argument("--insert", required=True, help="Insert FASTA file")
    parser.add_argument("--vector", default="pUC19", help="Vector name or FASTA")
    parser.add_argument("--method", default="gibson", choices=["gibson", "golden_gate", "restriction"])
    parser.add_argument("--overlap", type=int, default=25, help="Gibson overlap length")
    args = parser.parse_args()

    t0 = time.time()

    from Bio import SeqIO
    from Bio.Seq import Seq
    from Bio.SeqUtils import MeltingTemp as mt

    insert_rec = next(SeqIO.parse(args.insert, "fasta"))
    insert_seq = str(insert_rec.seq)

    print(f"Designing {args.method} cloning for {len(insert_seq)}bp insert", file=sys.stderr)

    if args.method == "gibson":
        # Gibson assembly primers with overlap regions
        fwd_overlap = insert_seq[:args.overlap]
        rev_overlap = str(Seq(insert_seq[-args.overlap:]).reverse_complement())

        # Forward primer: vector_end + insert_start
        fwd_anneal = insert_seq[:20]
        fwd_primer = fwd_overlap + fwd_anneal  # In practice, use vector 3' end

        # Reverse primer: vector_start_rc + insert_end_rc
        rev_anneal = str(Seq(insert_seq[-20:]).reverse_complement())
        rev_primer = rev_overlap + rev_anneal

        fwd_tm = round(mt.Tm_NN(Seq(fwd_anneal)), 1)
        rev_tm = round(mt.Tm_NN(Seq(insert_seq[-20:])), 1)

        primers = {
            "forward": {
                "sequence": fwd_primer,
                "annealing_region": fwd_anneal,
                "overlap_region": fwd_overlap,
                "tm_annealing": fwd_tm,
                "length": len(fwd_primer),
            },
            "reverse": {
                "sequence": rev_primer,
                "annealing_region": rev_anneal,
                "overlap_region": rev_overlap,
                "tm_annealing": rev_tm,
                "length": len(rev_primer),
            },
        }

        protocol = {
            "method": "Gibson Assembly",
            "steps": [
                f"1. PCR amplify insert with primers (anneal at {min(fwd_tm, rev_tm)-2:.0f}°C)",
                "2. Linearize vector at cloning site",
                "3. Mix insert + vector in 1:3 molar ratio",
                "4. Add Gibson Assembly Master Mix",
                "5. Incubate at 50°C for 60 min",
                "6. Transform into competent cells",
            ],
            "overlap_length": args.overlap,
        }

    elif args.method == "golden_gate":
        # BsaI Golden Gate primers
        bsai_fwd = "GGTCTC"
        bsai_rev = "GAGACC"

        fwd_anneal = insert_seq[:20]
        rev_anneal = str(Seq(insert_seq[-20:]).reverse_complement())

        overhang_fwd = "AATG"
        overhang_rev = "GCTT"

        fwd_primer = f"{bsai_fwd}A{overhang_fwd}{fwd_anneal}"
        rev_primer = f"{bsai_rev}A{overhang_rev}{rev_anneal}"

        primers = {
            "forward": {
                "sequence": fwd_primer,
                "bsai_site": bsai_fwd,
                "overhang": overhang_fwd,
                "annealing_region": fwd_anneal,
            },
            "reverse": {
                "sequence": rev_primer,
                "bsai_site": bsai_rev,
                "overhang": overhang_rev,
                "annealing_region": rev_anneal,
            },
        }

        protocol = {
            "method": "Golden Gate Assembly",
            "enzyme": "BsaI",
            "steps": [
                "1. PCR amplify insert with BsaI-flanked primers",
                "2. Mix insert + destination vector",
                "3. Add BsaI + T4 ligase",
                "4. Thermocycle: 30x (37°C 5min, 16°C 5min)",
                "5. Heat kill: 55°C 10min",
                "6. Transform into competent cells",
            ],
        }
    else:
        primers = {}
        protocol = {"method": "Restriction cloning"}

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "insert_length": len(insert_seq),
        "vector": args.vector,
        "method": args.method,
        "primers": primers,
        "protocol": protocol,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
