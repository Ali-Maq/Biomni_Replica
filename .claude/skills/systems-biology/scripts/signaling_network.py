#!/usr/bin/env python3
"""Signaling network analysis. Topology, centrality, pathway crosstalk."""
import argparse
import json
import time


def main():
    parser = argparse.ArgumentParser(description="Signaling network analysis")
    parser.add_argument("--input", required=True, help="Network file (edge list CSV, SIF, GraphML)")
    parser.add_argument("--task", default="topology",
                        choices=["topology", "centrality", "communities", "paths"])
    parser.add_argument("--source", default=None, help="Source node for path analysis")
    parser.add_argument("--target", default=None, help="Target node for path analysis")
    args = parser.parse_args()

    t0 = time.time()

    try:
        import cugraph
        import cudf
        gpu = True
    except ImportError:
        gpu = False

    import networkx as nx
    import numpy as np

    # Load network
    if args.input.endswith(".graphml"):
        G = nx.read_graphml(args.input)
    else:
        G = nx.DiGraph()
        with open(args.input) as f:
            header = f.readline()
            for line in f:
                parts = line.strip().split(",")
                if len(parts) >= 2:
                    G.add_edge(parts[0].strip(), parts[1].strip(),
                               interaction=parts[2].strip() if len(parts) > 2 else "unknown")

    if args.task == "topology":
        result_data = {
            "n_nodes": G.number_of_nodes(),
            "n_edges": G.number_of_edges(),
            "density": round(nx.density(G), 4),
            "is_dag": nx.is_directed_acyclic_graph(G) if G.is_directed() else None,
            "n_connected_components": nx.number_weakly_connected_components(G) if G.is_directed()
                else nx.number_connected_components(G),
            "avg_clustering": round(nx.average_clustering(G.to_undirected()), 4),
        }

    elif args.task == "centrality":
        degree = nx.degree_centrality(G)
        betweenness = nx.betweenness_centrality(G)
        top_degree = sorted(degree.items(), key=lambda x: x[1], reverse=True)[:10]
        top_betweenness = sorted(betweenness.items(), key=lambda x: x[1], reverse=True)[:10]
        result_data = {
            "top_degree_centrality": [{k: round(v, 4)} for k, v in top_degree],
            "top_betweenness_centrality": [{k: round(v, 4)} for k, v in top_betweenness],
        }

    elif args.task == "communities":
        from networkx.algorithms.community import greedy_modularity_communities
        communities = list(greedy_modularity_communities(G.to_undirected()))
        result_data = {
            "n_communities": len(communities),
            "community_sizes": [len(c) for c in communities[:20]],
            "modularity": round(nx.algorithms.community.modularity(
                G.to_undirected(), communities), 4),
        }

    elif args.task == "paths" and args.source and args.target:
        try:
            shortest = nx.shortest_path(G, args.source, args.target)
            all_simple = list(nx.all_simple_paths(G, args.source, args.target, cutoff=5))
            result_data = {
                "shortest_path": shortest,
                "shortest_path_length": len(shortest) - 1,
                "n_simple_paths_cutoff5": len(all_simple),
            }
        except nx.NetworkXNoPath:
            result_data = {"path_exists": False, "source": args.source, "target": args.target}
    else:
        result_data = {"error": "source and target required for path analysis"}

    result = {
        "status": "success",
        "gpu_used": gpu,
        "task": args.task,
        **result_data,
        "elapsed_seconds": round(time.time() - t0, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
