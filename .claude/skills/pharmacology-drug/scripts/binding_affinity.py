#!/usr/bin/env python3
"""Predict drug-target binding affinity using DeepPurpose."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Binding affinity prediction")
    parser.add_argument("--smiles", required=True, help="Drug SMILES string")
    parser.add_argument("--target-seq", required=True, help="Target protein sequence")
    parser.add_argument("--model", default="MPNN_CNN", help="DeepPurpose model")
    args = parser.parse_args()

    t0 = time.time()

    from DeepPurpose import DTI as models
    from DeepPurpose import utils

    # Encode drug and target
    drug_encoding = "MPNN"
    target_encoding = "CNN"

    X_drug = [args.smiles]
    X_target = [args.target_seq]

    # Load pretrained model
    model = models.model_pretrained(model="MPNN_CNN_BindingDB")

    # Predict
    y_pred = models.predict(model, X_drug, X_target)

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "smiles": args.smiles,
        "target_length": len(args.target_seq),
        "predicted_kd": float(y_pred[0]),
        "model": args.model,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
