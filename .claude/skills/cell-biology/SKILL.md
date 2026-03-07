---
name: cell-biology
description: >
  Cell biology analysis including cell cycle phase classification,
  cell motility tracking, FACS data gating and analysis, cell
  proliferation assays, and morphological measurements.
---

# Cell Biology Analysis

## Available Scripts

### Cell Cycle Analysis
Run: `python .claude/skills/cell-biology/scripts/cell_cycle_analysis.py --input <data.csv> --marker <DNA_content_col>`
- Input: CSV with DNA content measurements (e.g., PI staining)
- Output: G1/S/G2M phase percentages, histogram data

### Cell Motility Tracking
Run: `python .claude/skills/cell-biology/scripts/motility_tracking.py --input <tracks.csv> --pixel-size <0.65> --time-interval <5>`
- Input: CSV with x,y,t tracking data
- Output: Speed, directionality, MSD, rose plots

### FACS Gating
Run: `python .claude/skills/cell-biology/scripts/facs_gating.py --fcs <file.fcs> --markers '<FSC-A,SSC-A,CD3,CD4>'`
- Input: FCS file + marker list
- Output: Population gates, percentages, MFI per population
