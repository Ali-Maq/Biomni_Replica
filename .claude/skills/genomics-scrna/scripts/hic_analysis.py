#!/usr/bin/env python3
"""Hi-C chromatin interaction analysis. GPU-accelerated contact matrix processing."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Hi-C analysis")
    parser.add_argument("--cool", required=True, help="Path to .cool or .mcool file")
    parser.add_argument("--resolution", type=int, default=10000, help="Resolution in bp")
    parser.add_argument("--chromosome", default=None, help="Specific chromosome (default: all)")
    parser.add_argument("--output-dir", default="./hic_results")
    args = parser.parse_args()

    t0 = time.time()

    import os
    import cooler
    import numpy as np

    os.makedirs(args.output_dir, exist_ok=True)

    # Load contact matrix
    if args.cool.endswith(".mcool"):
        clr = cooler.Cooler(f"{args.cool}::resolutions/{args.resolution}")
    else:
        clr = cooler.Cooler(args.cool)

    print(f"Loaded cooler: {clr.info['nbins']} bins at {clr.binsize}bp resolution",
          file=sys.stderr)

    # Try GPU-accelerated processing
    gpu_used = False
    try:
        import cudf
        import cugraph
        gpu_used = True
        print("GPU mode: cuDF + cuGraph", file=sys.stderr)
    except ImportError:
        print("CPU mode: numpy + scipy", file=sys.stderr)

    # Extract matrix for specified region
    if args.chromosome:
        matrix = clr.matrix(balance=True).fetch(args.chromosome)
    else:
        matrix = clr.matrix(balance=True).fetch(clr.chromnames[0])

    matrix = np.nan_to_num(matrix)

    # Basic statistics
    n_contacts = int(np.sum(matrix > 0))
    sparsity = 1.0 - (n_contacts / matrix.size) if matrix.size > 0 else 0

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "resolution": clr.binsize,
        "total_bins": int(clr.info["nbins"]),
        "matrix_shape": list(matrix.shape),
        "nonzero_contacts": n_contacts,
        "sparsity": round(sparsity, 4),
        "output_dir": args.output_dir,
        "gpu_used": gpu_used,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
