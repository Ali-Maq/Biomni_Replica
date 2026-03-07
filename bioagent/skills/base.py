"""Base utilities shared across all 74 skill scripts.

Eliminates boilerplate: JSON output, error handling, GPU detection,
file loading, and timing are handled once here.

Usage in a skill script:
    from bioagent.skills.base import run_skill, load_dataframe

    def analyze(args):
        df = load_dataframe(args.input)
        return {"genes_found": len(df)}

    if __name__ == "__main__":
        import argparse
        parser = argparse.ArgumentParser()
        parser.add_argument("--input", required=True)
        run_skill(parser, analyze)
"""
import json
import sys
import time
from functools import lru_cache
from pathlib import Path
from typing import Callable


def run_skill(parser, func: Callable, **extra_result):
    """Parse args, run func, print JSON result, handle errors.

    Args:
        parser: argparse.ArgumentParser (already configured)
        func: callable(args) -> dict with result data
        **extra_result: extra keys merged into output JSON
    """
    args = parser.parse_args()
    t0 = time.time()
    try:
        result = func(args)
        result["status"] = "success"
    except Exception as e:
        result = {"status": "error", "error": type(e).__name__, "message": str(e)}
    result["elapsed_seconds"] = round(time.time() - t0, 2)
    result.update(extra_result)
    print(json.dumps(result, indent=2, default=str))


@lru_cache(maxsize=1)
def gpu_available() -> bool:
    """Check if CUDA GPU is available. Cached after first call."""
    try:
        import torch
        return torch.cuda.is_available()
    except ImportError:
        return False


def load_dataframe(path: str, **kwargs):
    """Load CSV/TSV/Parquet into a DataFrame. Tries cuDF first, falls back to pandas.

    Returns:
        (df, gpu_used) tuple
    """
    p = Path(path)
    suffix = p.suffix.lower()

    if gpu_available():
        try:
            import cudf
            if suffix == ".parquet":
                return cudf.read_parquet(path, **kwargs), True
            elif suffix in (".tsv", ".tab"):
                return cudf.read_csv(path, sep="\t", **kwargs), True
            else:
                return cudf.read_csv(path, **kwargs), True
        except Exception:
            pass

    import pandas as pd
    if suffix == ".parquet":
        return pd.read_parquet(path, **kwargs), False
    elif suffix in (".tsv", ".tab"):
        return pd.read_csv(path, sep="\t", **kwargs), False
    else:
        return pd.read_csv(path, **kwargs), False


def load_fasta(path: str):
    """Load FASTA file. Returns list of (id, sequence) tuples.

    Falls back to manual parsing if Biopython is not installed.
    """
    try:
        from Bio import SeqIO
        return [(r.id, str(r.seq)) for r in SeqIO.parse(path, "fasta")]
    except ImportError:
        records = []
        current_id, current_seq = None, []
        with open(path) as f:
            for line in f:
                line = line.strip()
                if line.startswith(">"):
                    if current_id:
                        records.append((current_id, "".join(current_seq)))
                    current_id = line[1:].split()[0]
                    current_seq = []
                else:
                    current_seq.append(line)
        if current_id:
            records.append((current_id, "".join(current_seq)))
        return records


def reverse_complement(seq: str) -> str:
    """Reverse complement a DNA sequence (no dependencies)."""
    complement = str.maketrans("ATCGRYSWKMBDHVN", "TAGCYRSWMKVHDBN")
    return seq.upper().translate(complement)[::-1]


def calc_gc(seq: str) -> float:
    """Calculate GC content as a percentage."""
    seq = seq.upper()
    gc = seq.count("G") + seq.count("C")
    return round(gc / max(len(seq), 1) * 100, 1)


def trapz(y, x):
    """Numpy trapezoid integration, compatible with NumPy 1.x and 2.x."""
    import numpy as np
    _fn = getattr(np, "trapezoid", getattr(np, "trapz", None))
    return float(_fn(y, x))
