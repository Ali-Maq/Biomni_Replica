---
name: bioengineering-design
description: >
  Bioengineering tools including CRISPR editing efficiency prediction,
  calcium imaging trace analysis (GPU-accelerated), protein engineering
  design, biosensor characterization, and microfluidic design calculations.
---

# Bioengineering Design

## Available Scripts

### CRISPR Editing Efficiency
Run: `python .claude/skills/bioengineering-design/scripts/crispr_editing.py --guides <guides.csv> --genome <hg38> --model <deepspcas9>`
- Input: CSV with guide sequences
- Output: On-target efficiency scores, off-target predictions

### Calcium Imaging Analysis
Run: `python .claude/skills/bioengineering-design/scripts/calcium_imaging.py --input <recording.tiff> --fps <30> --method <suite2p>`
- Input: TIFF stack of calcium imaging
- Output: ROI traces, spike detection, correlation matrix
- GPU: Yes (cuCIM for image processing — 10x speedup)

### Protein Design
Run: `python .claude/skills/bioengineering-design/scripts/protein_design.py --sequence '<protein_sequence>' --task <stability|binding> --target-position <50-60>`
- Input: Protein sequence + design objective
- Output: Suggested mutations with predicted effects

### Biosensor Characterization
Run: `python .claude/skills/bioengineering-design/scripts/biosensor_characterization.py --data <response_curve.csv> --model <hill|langmuir>`
- Input: Concentration-response data
- Output: LOD, LOQ, dynamic range, fitted parameters

### Microfluidic Design
Run: `python .claude/skills/bioengineering-design/scripts/microfluidic_design.py --channels <channel_specs.json> --flow-rate <10> --fluid <water>`
- Input: Channel geometry + flow conditions
- Output: Reynolds number, pressure drop, mixing efficiency
