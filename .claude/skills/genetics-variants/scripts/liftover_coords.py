#!/usr/bin/env python3
"""Liftover genomic coordinates between genome builds."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Liftover coordinates")
    parser.add_argument("--input", required=True, help="BED file or chr:pos list")
    parser.add_argument("--from-build", default="hg19", dest="from_build")
    parser.add_argument("--to-build", default="hg38", dest="to_build")
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    t0 = time.time()

    from pyliftover import LiftOver

    chain_map = {
        ("hg19", "hg38"): "hg19ToHg38",
        ("hg38", "hg19"): "hg38ToHg19",
        ("mm10", "mm39"): "mm10ToMm39",
        ("mm39", "mm10"): "mm39ToMm10",
    }

    key = (args.from_build, args.to_build)
    chain_name = chain_map.get(key, f"{args.from_build}To{args.to_build.capitalize()}")

    # Try local chain file first, then download
    import os
    local_chain = f"./data/models/liftover/{chain_name}.over.chain.gz"
    if os.path.exists(local_chain):
        lo = LiftOver(local_chain)
    else:
        lo = LiftOver(args.from_build, args.to_build)

    # Parse input
    coords = []
    with open(args.input) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) >= 3:
                coords.append((parts[0], int(parts[1]), int(parts[2])))
            elif ":" in line:
                chrom, pos = line.split(":")
                coords.append((chrom, int(pos), int(pos) + 1))

    # Liftover
    results = []
    success = 0
    failed = 0
    for chrom, start, end in coords:
        new_start = lo.convert_coordinate(chrom, start)
        new_end = lo.convert_coordinate(chrom, end)
        if new_start and new_end:
            results.append({
                "from": f"{chrom}:{start}-{end}",
                "to": f"{new_start[0][0]}:{new_start[0][1]}-{new_end[0][1]}",
                "status": "success",
            })
            success += 1
        else:
            results.append({
                "from": f"{chrom}:{start}-{end}",
                "to": None,
                "status": "failed",
            })
            failed += 1

    # Save output
    out_path = args.output or args.input.replace(".bed", f"_{args.to_build}.bed")
    with open(out_path, "w") as f:
        for r in results:
            if r["status"] == "success":
                parts = r["to"].replace(":", "\t").replace("-", "\t")
                f.write(parts + "\n")

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "total_coords": len(coords),
        "lifted_successfully": success,
        "failed": failed,
        "from_build": args.from_build,
        "to_build": args.to_build,
        "output_path": out_path,
        "sample_results": results[:5],
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
