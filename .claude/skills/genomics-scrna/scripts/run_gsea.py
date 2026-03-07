#!/usr/bin/env python3
"""Run Gene Set Enrichment Analysis using gseapy."""
import argparse
import json
import sys


def main():
    parser = argparse.ArgumentParser(description="Gene Set Enrichment Analysis")
    parser.add_argument("--genes", required=True, help="Comma-separated gene list")
    parser.add_argument("--gene-sets", default="KEGG_2021_Human",
                        help="Gene set library name")
    parser.add_argument("--organism", default="human", choices=["human", "mouse"])
    parser.add_argument("--top-k", type=int, default=20)
    args = parser.parse_args()

    import gseapy

    gene_list = [g.strip() for g in args.genes.split(",") if g.strip()]
    print(f"Running GSEA with {len(gene_list)} genes against {args.gene_sets}",
          file=sys.stderr)

    result = gseapy.enrichr(
        gene_list=gene_list,
        gene_sets=args.gene_sets,
        organism=args.organism,
        outdir=None,
    )

    top = result.results.head(args.top_k)
    output = {
        "status": "success",
        "n_genes": len(gene_list),
        "gene_set_library": args.gene_sets,
        "n_enriched": len(top),
        "top_pathways": top.to_dict("records"),
    }
    print(json.dumps(output, indent=2, default=str))


if __name__ == "__main__":
    main()
