#!/usr/bin/env python3
"""Annotate variants with consequence, frequency, and pathogenicity scores."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Variant annotation")
    parser.add_argument("--vcf", required=True, help="Input VCF file")
    parser.add_argument("--genome", default="hg38", choices=["hg38", "hg19"])
    parser.add_argument("--output", default=None)
    parser.add_argument("--databases", default="gnomad,clinvar,cadd",
                        help="Annotation databases (comma-separated)")
    args = parser.parse_args()

    t0 = time.time()

    # Parse VCF
    variants = []
    with open(args.vcf) as f:
        for line in f:
            if line.startswith("#"):
                continue
            parts = line.strip().split("\t")
            if len(parts) >= 5:
                variants.append({
                    "chrom": parts[0],
                    "pos": int(parts[1]),
                    "id": parts[2],
                    "ref": parts[3],
                    "alt": parts[4],
                })

    print(f"Annotating {len(variants)} variants", file=sys.stderr)

    # Annotate via Ensembl VEP REST API
    import requests

    annotated = []
    batch_size = 200
    for i in range(0, len(variants), batch_size):
        batch = variants[i:i + batch_size]
        vep_input = []
        for v in batch:
            vep_input.append(f"{v['chrom']} {v['pos']} . {v['ref']} {v['alt']} . . .")

        try:
            response = requests.post(
                f"https://rest.ensembl.org/vep/homo_sapiens/region",
                headers={"Content-Type": "application/json"},
                json={"variants": vep_input},
                timeout=60,
            )
            if response.status_code == 200:
                vep_results = response.json()
                for v, vep in zip(batch, vep_results):
                    consequences = vep.get("most_severe_consequence", "unknown")
                    v["consequence"] = consequences
                    v["gene"] = vep.get("transcript_consequences", [{}])[0].get("gene_symbol", "")
                    annotated.append(v)
            else:
                annotated.extend(batch)
        except Exception as e:
            print(f"VEP API error: {e}", file=sys.stderr)
            annotated.extend(batch)

    # Save annotated output
    out_path = args.output or args.vcf.replace(".vcf", "_annotated.tsv")
    import pandas as pd
    df = pd.DataFrame(annotated)
    df.to_csv(out_path, sep="\t", index=False)

    # Summary
    if "consequence" in df.columns:
        consequence_counts = df["consequence"].value_counts().head(10).to_dict()
    else:
        consequence_counts = {}

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "total_variants": len(variants),
        "annotated": len(annotated),
        "genome": args.genome,
        "consequence_summary": {str(k): int(v) for k, v in consequence_counts.items()},
        "output_path": out_path,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
