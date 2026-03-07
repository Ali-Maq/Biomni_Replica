#!/usr/bin/env python3
"""Reverse complement a DNA sequence."""
import argparse
import json
import sys


def main():
    parser = argparse.ArgumentParser(description="Reverse complement")
    parser.add_argument("--sequence", required=True, help="DNA sequence")
    args = parser.parse_args()

    seq = args.sequence.upper().replace(" ", "")
    complement = str.maketrans("ATCGRYSWKMBDHVN", "TAGCYRSWMKVHDBN")
    rc = seq.translate(complement)[::-1]

    gc = (seq.count("G") + seq.count("C")) / max(len(seq), 1) * 100

    result = {
        "status": "success",
        "input": str(seq),
        "reverse_complement": rc,
        "length": len(seq),
        "gc_content": round(gc, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
