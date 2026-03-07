#!/usr/bin/env python3
"""Genetic circuit design. Toggle switches, oscillators, logic gates."""
import argparse
import json
import time


def main():
    parser = argparse.ArgumentParser(description="Gene circuit design")
    parser.add_argument("--circuit", required=True,
                        choices=["toggle_switch", "repressilator", "and_gate",
                                 "or_gate", "not_gate", "feedforward"])
    parser.add_argument("--simulate", action="store_true", help="Run ODE simulation")
    parser.add_argument("--duration", type=float, default=100, help="Simulation time (hours)")
    parser.add_argument("--steps", type=int, default=1000, help="Time steps")
    args = parser.parse_args()

    t0 = time.time()

    circuits = {
        "toggle_switch": {
            "components": ["promoter_A", "repressor_A", "promoter_B", "repressor_B"],
            "interactions": [
                {"from": "repressor_A", "to": "promoter_B", "type": "repression"},
                {"from": "repressor_B", "to": "promoter_A", "type": "repression"},
            ],
            "n_genes": 2, "n_promoters": 2,
        },
        "repressilator": {
            "components": ["lacI", "tetR", "cI", "pLac", "pTet", "pLambda"],
            "interactions": [
                {"from": "lacI", "to": "pLac", "type": "repression"},
                {"from": "tetR", "to": "pTet", "type": "repression"},
                {"from": "cI", "to": "pLambda", "type": "repression"},
            ],
            "n_genes": 3, "n_promoters": 3,
        },
        "and_gate": {
            "components": ["input_A", "input_B", "split_intein_N", "split_intein_C", "output_gene"],
            "interactions": [
                {"from": "input_A", "to": "split_intein_N", "type": "activation"},
                {"from": "input_B", "to": "split_intein_C", "type": "activation"},
            ],
            "n_genes": 3, "n_promoters": 2,
        },
        "or_gate": {
            "components": ["input_A", "input_B", "output_gene"],
            "interactions": [
                {"from": "input_A", "to": "output_gene", "type": "activation"},
                {"from": "input_B", "to": "output_gene", "type": "activation"},
            ],
            "n_genes": 1, "n_promoters": 2,
        },
        "not_gate": {
            "components": ["input", "repressor", "output_gene"],
            "interactions": [
                {"from": "input", "to": "repressor", "type": "activation"},
                {"from": "repressor", "to": "output_gene", "type": "repression"},
            ],
            "n_genes": 2, "n_promoters": 2,
        },
        "feedforward": {
            "components": ["input", "gene_X", "gene_Y", "output"],
            "interactions": [
                {"from": "input", "to": "gene_X", "type": "activation"},
                {"from": "input", "to": "output", "type": "activation"},
                {"from": "gene_X", "to": "output", "type": "activation"},
            ],
            "n_genes": 3, "n_promoters": 3,
        },
    }

    circuit = circuits[args.circuit]
    sim_result = None

    if args.simulate:
        import numpy as np
        from scipy.integrate import odeint

        if args.circuit == "toggle_switch":
            def model(y, t, alpha=5.0, beta=5.0, n=2):
                u, v = y
                du = alpha / (1 + v ** n) - u
                dv = beta / (1 + u ** n) - v
                return [du, dv]

            t_span = np.linspace(0, args.duration, args.steps)
            y0 = [0.5, 2.5]
            sol = odeint(model, y0, t_span)
            sim_result = {
                "final_state": [round(float(sol[-1, 0]), 3), round(float(sol[-1, 1]), 3)],
                "steady_state": bool(np.std(sol[-100:, 0]) < 0.01),
                "n_timepoints": args.steps,
            }
        else:
            sim_result = {"note": "Simulation available for toggle_switch"}

    result = {
        "status": "success",
        "circuit_type": args.circuit,
        "n_components": len(circuit["components"]),
        "n_interactions": len(circuit["interactions"]),
        "n_genes": circuit["n_genes"],
        "n_promoters": circuit["n_promoters"],
        "components": circuit["components"],
        "interactions": circuit["interactions"],
        "simulation": sim_result,
        "elapsed_seconds": round(time.time() - t0, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
