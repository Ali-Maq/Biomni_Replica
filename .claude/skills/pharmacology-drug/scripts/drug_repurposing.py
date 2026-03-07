#!/usr/bin/env python3
"""Drug repurposing screen — find existing drugs for a new target."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Drug repurposing screen")
    parser.add_argument("--target-gene", required=True, help="Target gene symbol")
    parser.add_argument("--top-k", type=int, default=20)
    parser.add_argument("--database", default="bindingdb",
                        choices=["bindingdb", "chembl", "drugbank"])
    args = parser.parse_args()

    t0 = time.time()
    print(f"Screening {args.database} for drugs targeting {args.target_gene}",
          file=sys.stderr)

    try:
        import cudf as pd_lib
        gpu_used = True
    except ImportError:
        import pandas as pd_lib
        gpu_used = False

    # Load drug-target interaction database
    db_path = f"./data/data_lake/drug_discovery/{args.database}_interactions.parquet"
    try:
        df = pd_lib.read_parquet(db_path)
    except FileNotFoundError:
        print(json.dumps({
            "status": "error",
            "message": f"Database not found: {db_path}. "
                       "Download it first or check data lake path."
        }))
        sys.exit(1)

    # Filter for target gene
    hits = df[df["target_gene"] == args.target_gene]
    if hasattr(hits, "to_pandas"):
        hits = hits.to_pandas()

    hits = hits.sort_values("affinity_score", ascending=True).head(args.top_k)

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "target_gene": args.target_gene,
        "database": args.database,
        "hits_found": len(hits),
        "gpu_used": gpu_used,
        "top_drugs": hits.to_dict("records") if len(hits) > 0 else [],
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
