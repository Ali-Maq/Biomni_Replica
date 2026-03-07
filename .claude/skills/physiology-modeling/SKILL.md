---
name: physiology-modeling
description: >
  Physiological data analysis including MRI image processing,
  hemodynamic modeling (GPU ODE solver), auditory brainstem response
  (ABR) analysis, ECG processing, respiratory mechanics, and
  pharmacokinetic modeling. GPU-accelerated ODE solving via torchdiffeq.
---

# Physiology Modeling

## Available Scripts

### MRI Analysis
Run: `python .claude/skills/physiology-modeling/scripts/mri_analysis.py --input <brain.nii.gz> --task <segmentation|registration|volumetry>`
- Input: NIfTI MRI volume
- Output: Segmentation masks, volumes, registration transforms

### Hemodynamic Modeling
Run: `python .claude/skills/physiology-modeling/scripts/hemodynamics.py --model <windkessel|1d_flow> --params <params.json> --duration <10>`
- Input: Model parameters JSON + simulation duration
- Output: Pressure/flow waveforms, derived metrics (CO, SVR, compliance)
- GPU: Yes (torchdiffeq — 5-10x speedup for ODE systems)

### ABR Analysis
Run: `python .claude/skills/physiology-modeling/scripts/abr_analysis.py --input <abr_traces.csv> --frequencies '<4000,8000,16000>'`
- Input: ABR trace data
- Output: Wave I-V latencies, thresholds, amplitudes per frequency

### ECG Processing
Run: `python .claude/skills/physiology-modeling/scripts/ecg_processing.py --input <ecg.csv> --sampling-rate <500>`
- Input: ECG time series
- Output: R-peaks, HR, HRV metrics, QT interval, ST segment analysis

### Pharmacokinetic Modeling
Run: `python .claude/skills/physiology-modeling/scripts/pk_modeling.py --data <pk_data.csv> --model <one_compartment|two_compartment|pop_pk>`
- Input: Time-concentration data
- Output: PK parameters (Cmax, Tmax, AUC, t1/2, clearance, Vd)
- GPU: Optional (torchdiffeq for population PK with many subjects)

### Respiratory Mechanics
Run: `python .claude/skills/physiology-modeling/scripts/respiratory_mechanics.py --pressure <p_data.csv> --flow <flow_data.csv>`
- Input: Pressure and flow time series
- Output: Compliance, resistance, work of breathing

## Reference Files
- Read `reference/physiological_norms.json` for normal ranges of physiological parameters
