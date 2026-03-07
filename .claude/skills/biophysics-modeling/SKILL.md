---
name: biophysics-modeling
description: >
  Biophysics analysis including intrinsic disorder prediction,
  cell/organelle morphology quantification, and molecular dynamics
  trajectory analysis. Uses IUPred, scikit-image, and MDAnalysis.
---

# Biophysics Modeling

## Available Scripts

### Intrinsic Disorder Prediction
Run: `python .claude/skills/biophysics-modeling/scripts/disorder_prediction.py --sequence '<protein_sequence>' --method <iupred|metapredict>`
- Input: Protein sequence (string or FASTA)
- Output: Per-residue disorder scores, disordered regions

### Morphology Analysis
Run: `python .claude/skills/biophysics-modeling/scripts/morphology_analysis.py --image <cells.tiff> --channel <0> --threshold <auto>`
- Input: Microscopy image (TIFF/PNG)
- Output: Area, perimeter, circularity, aspect ratio per object
- GPU: Optional (cuCIM for large images — 5-10x speedup)

### MD Trajectory Analysis
Run: `python .claude/skills/biophysics-modeling/scripts/md_trajectory.py --topology <system.pdb> --trajectory <traj.xtc> --analysis <rmsd|rmsf|contacts>`
- Input: Topology + trajectory files
- Output: RMSD/RMSF timeseries, contact maps, hydrogen bonds
