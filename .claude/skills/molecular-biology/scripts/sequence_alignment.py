#!/usr/bin/env python3
"""Pairwise sequence alignment (local or global)."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Sequence alignment")
    parser.add_argument("--query", required=True, help="Query FASTA file")
    parser.add_argument("--subject", required=True, help="Subject FASTA file")
    parser.add_argument("--method", default="local", choices=["local", "global"])
    parser.add_argument("--matrix", default="BLOSUM62", help="Scoring matrix (protein)")
    parser.add_argument("--seq-type", default="auto", choices=["auto", "dna", "protein"])
    args = parser.parse_args()

    t0 = time.time()

    from Bio import SeqIO, pairwise2
    from Bio.Align import substitution_matrices

    query_rec = next(SeqIO.parse(args.query, "fasta"))
    subject_rec = next(SeqIO.parse(args.subject, "fasta"))
    query_seq = str(query_rec.seq)
    subject_seq = str(subject_rec.seq)

    # Auto-detect sequence type
    if args.seq_type == "auto":
        dna_chars = set("ATCGNatcgn")
        is_dna = all(c in dna_chars for c in query_seq[:100])
    else:
        is_dna = args.seq_type == "dna"

    print(f"Aligning {query_rec.id} ({len(query_seq)}) vs "
          f"{subject_rec.id} ({len(subject_seq)}), "
          f"{'DNA' if is_dna else 'protein'} {args.method}", file=sys.stderr)

    if is_dna:
        match, mismatch, gap_open, gap_extend = 2, -1, -5, -0.5
        if args.method == "local":
            alignments = pairwise2.align.localms(
                query_seq, subject_seq, match, mismatch, gap_open, gap_extend,
                one_alignment_only=True)
        else:
            alignments = pairwise2.align.globalms(
                query_seq, subject_seq, match, mismatch, gap_open, gap_extend,
                one_alignment_only=True)
    else:
        matrix = substitution_matrices.load(args.matrix)
        if args.method == "local":
            alignments = pairwise2.align.localds(
                query_seq, subject_seq, matrix, -10, -0.5,
                one_alignment_only=True)
        else:
            alignments = pairwise2.align.globalds(
                query_seq, subject_seq, matrix, -10, -0.5,
                one_alignment_only=True)

    if not alignments:
        print(json.dumps({"status": "error", "message": "No alignment found"}))
        sys.exit(1)

    aln = alignments[0]
    aligned_query, aligned_subject, score, begin, end = aln

    # Calculate statistics
    matches = sum(1 for a, b in zip(aligned_query, aligned_subject)
                  if a == b and a != "-")
    mismatches = sum(1 for a, b in zip(aligned_query, aligned_subject)
                     if a != b and a != "-" and b != "-")
    gaps = sum(1 for a, b in zip(aligned_query, aligned_subject)
               if a == "-" or b == "-")
    aln_len = len(aligned_query)
    identity = matches / max(aln_len, 1) * 100

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "query": query_rec.id,
        "subject": subject_rec.id,
        "method": args.method,
        "seq_type": "dna" if is_dna else "protein",
        "score": round(float(score), 1),
        "identity_pct": round(identity, 2),
        "matches": matches,
        "mismatches": mismatches,
        "gaps": gaps,
        "alignment_length": aln_len,
        "query_length": len(query_seq),
        "subject_length": len(subject_seq),
        "alignment_preview": {
            "query": aligned_query[:80],
            "subject": aligned_subject[:80],
        },
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
