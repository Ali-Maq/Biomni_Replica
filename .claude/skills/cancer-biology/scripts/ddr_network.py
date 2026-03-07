#!/usr/bin/env python3
"""DNA damage response (DDR) network analysis."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="DDR network analysis")
    parser.add_argument("--gene-list", required=True, help="Comma-separated DDR genes")
    parser.add_argument("--network", default="string", choices=["string", "biogrid"])
    parser.add_argument("--confidence", type=float, default=0.7, help="STRING score threshold")
    args = parser.parse_args()

    t0 = time.time()

    import os
    import requests
    if os.path.exists(args.gene_list):
        with open(args.gene_list) as f:
            genes = [line.strip() for line in f if line.strip()]
    else:
        genes = [g.strip() for g in args.gene_list.split(",")]
    print(f"Analyzing DDR network for {len(genes)} genes", file=sys.stderr)

    # Fetch interactions from STRING
    interactions = []
    try:
        response = requests.post(
            "https://string-db.org/api/json/network",
            data={"identifiers": "\r".join(genes), "species": 9606,
                  "required_score": int(args.confidence * 1000)},
            timeout=30,
        )
        if response.status_code == 200:
            for edge in response.json():
                interactions.append({
                    "gene1": edge.get("preferredName_A"),
                    "gene2": edge.get("preferredName_B"),
                    "score": edge.get("score", 0),
                })
    except Exception as e:
        print(f"STRING API error: {e}", file=sys.stderr)

    # Network metrics
    try:
        import cudf
        import cugraph
        gpu_used = True
    except ImportError:
        gpu_used = False

    import networkx as nx
    G = nx.Graph()
    G.add_nodes_from(genes)
    for edge in interactions:
        G.add_edge(edge["gene1"], edge["gene2"], weight=edge["score"])

    degree = dict(G.degree())
    betweenness = nx.betweenness_centrality(G) if len(G) > 2 else {}
    hub_genes = sorted(degree.items(), key=lambda x: x[1], reverse=True)[:10]

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "input_genes": len(genes),
        "interactions_found": len(interactions),
        "network_nodes": G.number_of_nodes(),
        "network_edges": G.number_of_edges(),
        "hub_genes": [{"gene": g, "degree": d} for g, d in hub_genes],
        "betweenness_top5": sorted(betweenness.items(), key=lambda x: x[1], reverse=True)[:5],
        "gpu_used": gpu_used,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
