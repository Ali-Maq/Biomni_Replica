#!/usr/bin/env python3
"""Molecular docking via DiffDock GPU service.

Thin client — the heavy model lives in the gpu-services MCP server.
"""
import argparse
import json
import sys

import requests


def main():
    parser = argparse.ArgumentParser(description="Molecular docking (DiffDock)")
    parser.add_argument("--smiles", required=True, help="Ligand SMILES string")
    parser.add_argument("--pdb", required=True, help="Path to target PDB file")
    parser.add_argument("--n-poses", type=int, default=10, help="Number of poses")
    parser.add_argument("--service-url", default="http://localhost:8080/diffdock")
    args = parser.parse_args()

    print(f"Docking {args.smiles} against {args.pdb}", file=sys.stderr)

    response = requests.post(
        args.service_url,
        json={
            "smiles": args.smiles,
            "pdb_path": args.pdb,
            "n_poses": args.n_poses,
        },
        timeout=300,
    )

    if response.status_code != 200:
        print(json.dumps({"status": "error", "message": response.text}))
        sys.exit(1)

    result = response.json()
    result["status"] = "success"
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
