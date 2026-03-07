#!/usr/bin/env python3
"""Molecular dynamics trajectory analysis — RMSD, RMSF, contacts."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="MD trajectory analysis")
    parser.add_argument("--topology", required=True, help="Topology PDB file")
    parser.add_argument("--trajectory", required=True, help="Trajectory XTC/DCD file")
    parser.add_argument("--analysis", default="rmsd", choices=["rmsd", "rmsf", "contacts", "all"])
    parser.add_argument("--selection", default="protein and name CA", help="MDAnalysis selection")
    args = parser.parse_args()

    t0 = time.time()

    import MDAnalysis as mda
    from MDAnalysis.analysis import rms, contacts
    import numpy as np

    u = mda.Universe(args.topology, args.trajectory)
    n_frames = len(u.trajectory)
    print(f"Loaded trajectory: {n_frames} frames, {len(u.atoms)} atoms", file=sys.stderr)

    results = {}
    atoms = u.select_atoms(args.selection)

    if args.analysis in ("rmsd", "all"):
        R = rms.RMSD(atoms, atoms, ref_frame=0)
        R.run()
        rmsd_data = R.results.rmsd[:, 2]
        results["rmsd"] = {
            "mean_angstrom": round(float(np.mean(rmsd_data)), 3),
            "max_angstrom": round(float(np.max(rmsd_data)), 3),
            "final_angstrom": round(float(rmsd_data[-1]), 3),
        }

    if args.analysis in ("rmsf", "all"):
        R = rms.RMSF(atoms)
        R.run()
        rmsf_data = R.results.rmsf
        top_flexible = np.argsort(-rmsf_data)[:10]
        results["rmsf"] = {
            "mean_angstrom": round(float(np.mean(rmsf_data)), 3),
            "max_angstrom": round(float(np.max(rmsf_data)), 3),
            "most_flexible_residues": [int(atoms[i].resid) for i in top_flexible],
        }

    if args.analysis in ("contacts", "all"):
        ref = u.select_atoms(args.selection)
        try:
            nc = contacts.Contacts(u, select=(args.selection, args.selection),
                                    refgroup=(ref, ref), radius=4.5, method="soft_cut")
            nc.run()
            q_values = nc.results.timeseries[:, 1]
            results["contacts"] = {
                "mean_fraction_native": round(float(np.mean(q_values)), 3),
                "final_fraction_native": round(float(q_values[-1]), 3),
            }
        except Exception:
            results["contacts"] = {"error": "Contact analysis requires matching selections"}

    elapsed = time.time() - t0
    output = {
        "status": "success",
        "n_frames": n_frames,
        "n_atoms": len(u.atoms),
        "selection": args.selection,
        "n_selected": len(atoms),
        "analysis": results,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
