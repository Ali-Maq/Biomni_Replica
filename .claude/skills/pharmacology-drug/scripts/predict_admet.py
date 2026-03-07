#!/usr/bin/env python3
"""Predict ADMET properties via GPU inference service."""
import argparse
import json
import sys

import requests


def main():
    parser = argparse.ArgumentParser(description="ADMET property prediction")
    parser.add_argument("--smiles", required=True, help="SMILES string")
    parser.add_argument("--service-url", default="http://localhost:8080/admet")
    args = parser.parse_args()

    print(f"Predicting ADMET for: {args.smiles}", file=sys.stderr)

    response = requests.post(
        args.service_url,
        json={"smiles": args.smiles},
        timeout=60,
    )

    if response.status_code != 200:
        print(json.dumps({"status": "error", "message": response.text}))
        sys.exit(1)

    result = response.json()
    result["status"] = "success"
    result["smiles"] = args.smiles
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
