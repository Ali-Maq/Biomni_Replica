#!/usr/bin/env python3
"""Open reading frame (ORF) annotation from nucleotide sequence."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="ORF annotation")
    parser.add_argument("--input", required=True, help="FASTA file")
    parser.add_argument("--min-length", type=int, default=100, help="Min ORF length (nt)")
    parser.add_argument("--genetic-code", type=int, default=1, help="NCBI genetic code")
    args = parser.parse_args()

    t0 = time.time()

    from Bio import SeqIO
    from Bio.Seq import Seq

    orfs = []
    for record in SeqIO.parse(args.input, "fasta"):
        seq = str(record.seq).upper()
        # Search all 6 reading frames
        for strand, nuc in [("+", seq), ("-", str(Seq(seq).reverse_complement()))]:
            for frame in range(3):
                trans = str(Seq(nuc[frame:]).translate(table=args.genetic_code))
                aa_start = 0
                while True:
                    start = trans.find("M", aa_start)
                    if start == -1:
                        break
                    stop = trans.find("*", start)
                    if stop == -1:
                        stop = len(trans)
                    orf_len = (stop - start) * 3
                    if orf_len >= args.min_length:
                        nt_start = frame + start * 3
                        nt_end = frame + stop * 3
                        orfs.append({
                            "record": record.id,
                            "strand": strand,
                            "frame": frame + 1,
                            "nt_start": nt_start,
                            "nt_end": nt_end,
                            "length_nt": orf_len,
                            "length_aa": stop - start,
                            "protein": trans[start:stop][:50] + ("..." if stop - start > 50 else ""),
                        })
                    aa_start = max(start + 1, stop + 1)

    orfs.sort(key=lambda x: x["length_nt"], reverse=True)

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "total_orfs": len(orfs),
        "min_length_filter": args.min_length,
        "longest_orf_nt": orfs[0]["length_nt"] if orfs else 0,
        "orfs": orfs[:20],
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
