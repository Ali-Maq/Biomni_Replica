#!/usr/bin/env python3
"""Compound similarity search using molecular fingerprints."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Compound similarity search")
    parser.add_argument("--smiles", required=True, help="Query SMILES")
    parser.add_argument("--database", default="bindingdb",
                        choices=["bindingdb", "chembl"])
    parser.add_argument("--top-k", type=int, default=20)
    parser.add_argument("--fingerprint", default="morgan",
                        choices=["morgan", "maccs", "topological"])
    args = parser.parse_args()

    t0 = time.time()

    from rdkit import Chem, DataStructs
    from rdkit.Chem import AllChem

    # Generate query fingerprint
    mol = Chem.MolFromSmiles(args.smiles)
    if mol is None:
        print(json.dumps({"status": "error", "message": "Invalid SMILES"}))
        sys.exit(1)

    if args.fingerprint == "morgan":
        query_fp = AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=2048)
    elif args.fingerprint == "maccs":
        from rdkit.Chem import MACCSkeys
        query_fp = MACCSkeys.GenMACCSKeys(mol)
    else:
        query_fp = Chem.RDKFingerprint(mol)

    # Load database (GPU path uses cuDF, CPU uses pandas)
    try:
        import cudf
        df = cudf.read_parquet(
            f"./data/data_lake/drug_discovery/{args.database}_compounds.parquet"
        ).to_pandas()
        gpu_used = True
    except (ImportError, FileNotFoundError):
        import pandas as pd
        try:
            df = pd.read_parquet(
                f"./data/data_lake/drug_discovery/{args.database}_compounds.parquet"
            )
            gpu_used = False
        except FileNotFoundError:
            print(json.dumps({
                "status": "error",
                "message": f"Database not found. Check data lake path."
            }))
            sys.exit(1)

    # Compute similarities
    similarities = []
    for _, row in df.iterrows():
        ref_mol = Chem.MolFromSmiles(row.get("smiles", ""))
        if ref_mol is None:
            continue
        if args.fingerprint == "morgan":
            ref_fp = AllChem.GetMorganFingerprintAsBitVect(ref_mol, 2, nBits=2048)
        elif args.fingerprint == "maccs":
            ref_fp = MACCSkeys.GenMACCSKeys(ref_mol)
        else:
            ref_fp = Chem.RDKFingerprint(ref_mol)

        sim = DataStructs.TanimotoSimilarity(query_fp, ref_fp)
        if sim > 0.3:
            similarities.append({
                "smiles": row.get("smiles"),
                "name": row.get("name", "unknown"),
                "tanimoto": round(sim, 4),
            })

    similarities.sort(key=lambda x: x["tanimoto"], reverse=True)
    top_hits = similarities[:args.top_k]

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "query_smiles": args.smiles,
        "database": args.database,
        "fingerprint": args.fingerprint,
        "hits_found": len(top_hits),
        "gpu_used": gpu_used,
        "top_similar": top_hits,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
