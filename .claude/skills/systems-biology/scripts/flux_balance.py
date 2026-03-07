#!/usr/bin/env python3
"""Flux balance analysis. Genome-scale metabolic modeling with COBRApy."""
import argparse
import json
import time


def main():
    parser = argparse.ArgumentParser(description="Flux balance analysis")
    parser.add_argument("--model", required=True, help="SBML model file (.xml, .json)")
    parser.add_argument("--objective", default=None, help="Objective reaction ID")
    parser.add_argument("--knockouts", nargs="*", default=[], help="Gene knockouts")
    parser.add_argument("--media", default=None, help="Media conditions JSON file")
    parser.add_argument("--fva", action="store_true", help="Run flux variability analysis")
    parser.add_argument("--pfba", action="store_true", help="Parsimonious FBA")
    args = parser.parse_args()

    t0 = time.time()

    try:
        import cobra

        if args.model.endswith(".json"):
            model = cobra.io.load_json_model(args.model)
        else:
            model = cobra.io.read_sbml_model(args.model)

        if args.objective:
            model.objective = args.objective

        for gene_id in args.knockouts:
            gene = model.genes.get_by_id(gene_id)
            gene.knock_out()

        if args.pfba:
            solution = cobra.flux_analysis.pfba(model)
        else:
            solution = model.optimize()

        obj_value = solution.objective_value
        status = solution.status

        top_fluxes = {}
        if status == "optimal":
            sorted_fluxes = sorted(solution.fluxes.items(), key=lambda x: abs(x[1]), reverse=True)
            top_fluxes = {k: round(v, 4) for k, v in sorted_fluxes[:20]}

        fva_result = None
        if args.fva and status == "optimal":
            fva = cobra.flux_analysis.flux_variability_analysis(model, fraction_of_optimum=0.9)
            fva_result = {
                "n_reactions": len(fva),
                "blocked_reactions": int((fva["maximum"] - fva["minimum"]).abs().lt(1e-6).sum()),
            }

        result = {
            "status": "success",
            "model_id": model.id,
            "n_reactions": len(model.reactions),
            "n_metabolites": len(model.metabolites),
            "n_genes": len(model.genes),
            "objective": str(model.objective),
            "solution_status": status,
            "objective_value": round(obj_value, 6) if obj_value else None,
            "knockouts": args.knockouts,
            "top_fluxes": top_fluxes,
            "fva": fva_result,
            "elapsed_seconds": round(time.time() - t0, 1),
        }

    except ImportError:
        result = {
            "status": "error",
            "message": "COBRApy not installed. Run: uv pip install cobra",
            "elapsed_seconds": round(time.time() - t0, 1),
        }

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
