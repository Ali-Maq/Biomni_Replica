#!/usr/bin/env python3
"""Virtual screening — dock a compound library against a target.

Uses Uni-Dock (GPU) for 100x speedup over AutoDock Vina CPU.
"""
import argparse
import json
import os
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Virtual screening")
    parser.add_argument("--library", required=True, help="Compound library (SDF)")
    parser.add_argument("--target", required=True, help="Target receptor (PDB)")
    parser.add_argument("--top-k", type=int, default=100)
    parser.add_argument("--output-dir", default="./screening_results")
    parser.add_argument("--center", default=None, help="Binding site center x,y,z")
    parser.add_argument("--box-size", default="20,20,20", help="Box size x,y,z")
    args = parser.parse_args()

    t0 = time.time()
    os.makedirs(args.output_dir, exist_ok=True)

    gpu_used = False

    # Try Uni-Dock GPU first
    try:
        cmd = [
            "unidock",
            "--receptor", args.target,
            "--ligand_index", args.library,
            "--dir", args.output_dir,
            "--exhaustiveness", "32",
        ]
        if args.center:
            cx, cy, cz = args.center.split(",")
            cmd.extend(["--center_x", cx, "--center_y", cy, "--center_z", cz])
        bx, by, bz = args.box_size.split(",")
        cmd.extend(["--size_x", bx, "--size_y", by, "--size_z", bz])

        subprocess.run(cmd, check=True, capture_output=True, text=True)
        gpu_used = True
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("Uni-Dock unavailable, falling back to Vina CPU", file=sys.stderr)
        # AutoDock Vina CPU fallback
        cmd = [
            "vina",
            "--receptor", args.target,
            "--ligand", args.library,
            "--out", os.path.join(args.output_dir, "docked.pdbqt"),
            "--exhaustiveness", "8",
        ]
        if args.center:
            cx, cy, cz = args.center.split(",")
            cmd.extend(["--center_x", cx, "--center_y", cy, "--center_z", cz])
        bx, by, bz = args.box_size.split(",")
        cmd.extend(["--size_x", bx, "--size_y", by, "--size_z", bz])

        subprocess.run(cmd, check=True, capture_output=True, text=True)

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "library": args.library,
        "target": args.target,
        "output_dir": args.output_dir,
        "gpu_used": gpu_used,
        "engine": "Uni-Dock (GPU)" if gpu_used else "AutoDock Vina (CPU)",
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
