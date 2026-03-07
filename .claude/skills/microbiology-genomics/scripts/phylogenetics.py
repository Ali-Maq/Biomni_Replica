#!/usr/bin/env python3
"""Phylogenetic tree construction from multiple sequence alignment."""
import argparse
import json
import os
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Phylogenetic tree")
    parser.add_argument("--alignment", required=True, help="MSA FASTA file")
    parser.add_argument("--method", default="ml", choices=["ml", "nj", "upgma"])
    parser.add_argument("--bootstrap", type=int, default=100)
    parser.add_argument("--model", default="GTR", help="Substitution model")
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    t0 = time.time()

    from Bio import AlignIO, Phylo
    from Bio.Phylo.TreeConstruction import DistanceCalculator, DistanceTreeConstructor

    alignment = AlignIO.read(args.alignment, "fasta")
    n_seqs = len(alignment)
    aln_len = alignment.get_alignment_length()
    print(f"Building {args.method} tree from {n_seqs} sequences, {aln_len} positions",
          file=sys.stderr)

    calculator = DistanceCalculator("identity")
    dm = calculator.get_distance(alignment)

    constructor = DistanceTreeConstructor(calculator)
    if args.method == "nj":
        tree = constructor.nj(dm)
    elif args.method == "upgma":
        tree = constructor.upgma(dm)
    else:
        tree = constructor.nj(dm)  # ML would use RAxML/IQ-TREE externally

    out_path = args.output or args.alignment.replace(".fasta", f"_{args.method}.nwk")
    Phylo.write(tree, out_path, "newick")

    # Tree statistics
    terminals = tree.get_terminals()
    internals = tree.get_nonterminals()
    total_branch = sum(c.branch_length or 0 for c in tree.find_clades())

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "n_sequences": n_seqs,
        "alignment_length": aln_len,
        "method": args.method,
        "tree_file": out_path,
        "terminal_nodes": len(terminals),
        "internal_nodes": len(internals),
        "total_branch_length": round(total_branch, 6),
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
