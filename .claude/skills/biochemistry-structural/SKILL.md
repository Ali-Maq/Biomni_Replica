---
name: biochemistry-structural
description: >
  Biochemistry analysis including circular dichroism (CD) spectra
  deconvolution, enzyme kinetics fitting (Michaelis-Menten, Hill),
  isothermal titration calorimetry (ITC) analysis, protein
  stability (thermal shift), and spectroscopy data processing.
---

# Biochemistry & Structural Analysis

## Available Scripts

### CD Spectra Deconvolution
Run: `python .claude/skills/biochemistry-structural/scripts/cd_spectra.py --input <cd_data.csv> --wavelength-col <wavelength> --signal-col <mdeg>`
- Input: CSV with wavelength and CD signal columns
- Output: Secondary structure content (helix, sheet, turn, coil percentages)

### Enzyme Kinetics
Run: `python .claude/skills/biochemistry-structural/scripts/enzyme_kinetics.py --input <kinetics.csv> --model <michaelis_menten|hill|substrate_inhibition>`
- Input: CSV with substrate concentration and rate columns
- Output: Fitted parameters (Km, Vmax, Hill coefficient), R-squared, plot data

### ITC Analysis
Run: `python .claude/skills/biochemistry-structural/scripts/itc_analysis.py --input <itc_data.csv> --model <one_site|two_site>`
- Input: ITC raw data CSV
- Output: Ka, Kd, deltaH, deltaS, stoichiometry, fitted isotherm

### Thermal Shift Assay
Run: `python .claude/skills/biochemistry-structural/scripts/thermal_shift.py --input <melt_curve.csv> --protein <protein_name>`
- Input: Fluorescence vs temperature data
- Output: Tm values, deltaT for ligand stabilization
