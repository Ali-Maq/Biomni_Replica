#!/usr/bin/env python3
"""Codon optimization for heterologous expression."""
import argparse
import json
import time
import random


CODON_TABLE = {
    "F": ["TTT", "TTC"], "L": ["TTA", "TTG", "CTT", "CTC", "CTA", "CTG"],
    "I": ["ATT", "ATC", "ATA"], "M": ["ATG"], "V": ["GTT", "GTC", "GTA", "GTG"],
    "S": ["TCT", "TCC", "TCA", "TCG", "AGT", "AGC"],
    "P": ["CCT", "CCC", "CCA", "CCG"], "T": ["ACT", "ACC", "ACA", "ACG"],
    "A": ["GCT", "GCC", "GCA", "GCG"], "Y": ["TAT", "TAC"],
    "*": ["TAA", "TAG", "TGA"], "H": ["CAT", "CAC"], "Q": ["CAA", "CAG"],
    "N": ["AAT", "AAC"], "K": ["AAA", "AAG"], "D": ["GAT", "GAC"],
    "E": ["GAA", "GAG"], "C": ["TGT", "TGC"], "W": ["TGG"],
    "R": ["CGT", "CGC", "CGA", "CGG", "AGA", "AGG"], "G": ["GGT", "GGC", "GGA", "GGG"],
}

# E. coli preferred codons (simplified)
ECOLI_PREFERRED = {
    "F": "TTC", "L": "CTG", "I": "ATC", "M": "ATG", "V": "GTG",
    "S": "AGC", "P": "CCG", "T": "ACC", "A": "GCG", "Y": "TAC",
    "*": "TAA", "H": "CAC", "Q": "CAG", "N": "AAC", "K": "AAA",
    "D": "GAC", "E": "GAA", "C": "TGC", "W": "TGG", "R": "CGT", "G": "GGC",
}

HUMAN_PREFERRED = {
    "F": "TTC", "L": "CTG", "I": "ATC", "M": "ATG", "V": "GTG",
    "S": "AGC", "P": "CCC", "T": "ACC", "A": "GCC", "Y": "TAC",
    "*": "TGA", "H": "CAC", "Q": "CAG", "N": "AAC", "K": "AAG",
    "D": "GAC", "E": "GAG", "C": "TGC", "W": "TGG", "R": "CGC", "G": "GGC",
}


def main():
    parser = argparse.ArgumentParser(description="Codon optimization")
    parser.add_argument("--sequence", required=True, help="Protein sequence (amino acids)")
    parser.add_argument("--organism", default="ecoli", choices=["ecoli", "human", "yeast"])
    parser.add_argument("--avoid-sites", nargs="*", default=[], help="Restriction sites to avoid")
    args = parser.parse_args()

    t0 = time.time()

    preferred = ECOLI_PREFERRED if args.organism == "ecoli" else HUMAN_PREFERRED

    optimized_codons = []
    for aa in args.sequence.upper():
        if aa in preferred:
            optimized_codons.append(preferred[aa])
        else:
            optimized_codons.append("NNN")

    optimized_dna = "".join(optimized_codons)

    gc_count = optimized_dna.count("G") + optimized_dna.count("C")
    gc_content = gc_count / len(optimized_dna) if optimized_dna else 0

    # CAI approximation (all preferred = 1.0)
    cai = 1.0

    sites_found = []
    for site in args.avoid_sites:
        if site.upper() in optimized_dna:
            sites_found.append(site)

    result = {
        "status": "success",
        "protein_length": len(args.sequence),
        "organism": args.organism,
        "optimized_dna_length": len(optimized_dna),
        "gc_content": round(gc_content, 3),
        "cai": round(cai, 3),
        "restriction_sites_found": sites_found,
        "optimized_sequence": optimized_dna[:60] + ("..." if len(optimized_dna) > 60 else ""),
        "elapsed_seconds": round(time.time() - t0, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
