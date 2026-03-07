---
name: pharmacology-drug
description: >
  Predict ADMET properties, run molecular docking (DiffDock, Uni-Dock),
  estimate binding affinity (DeepPurpose), screen compound libraries,
  and identify drug repurposing candidates. GPU-accelerated via
  persistent DL services for 5-100x speedup.
---

# Pharmacology & Drug Discovery

## Available Scripts

### ADMET Prediction
Run: `python .claude/skills/pharmacology-drug/scripts/predict_admet.py --smiles '<SMILES>'`
- Input: SMILES string
- Output: JSON with absorption, distribution, metabolism, excretion, toxicity predictions
- GPU: Yes (calls gpu-services MCP at localhost:8080/admet)

### Molecular Docking (DiffDock)
Run: `python .claude/skills/pharmacology-drug/scripts/dock_molecule.py --smiles '<SMILES>' --pdb <pdb_path> --n-poses <10>`
- Input: Ligand SMILES + target PDB file
- Output: Top poses with confidence scores, output SDF file
- GPU: Yes (calls gpu-services MCP at localhost:8080/diffdock)

### Binding Affinity Prediction
Run: `python .claude/skills/pharmacology-drug/scripts/binding_affinity.py --smiles '<SMILES>' --target-seq '<sequence>'`
- Input: SMILES + protein sequence
- Output: Predicted Kd/Ki value with confidence
- GPU: Yes (DeepPurpose GPU inference)

### Drug Repurposing Screen
Run: `python .claude/skills/pharmacology-drug/scripts/drug_repurposing.py --target-gene <gene> --top-k <20>`
- Input: Target gene symbol
- Output: Ranked list of existing drugs with repurposing scores

### Virtual Screening
Run: `python .claude/skills/pharmacology-drug/scripts/virtual_screening.py --library <sdf_path> --target <pdb_path> --top-k <100>`
- Input: Compound library (SDF) + target (PDB)
- Output: Top hits ranked by docking score
- GPU: Yes (Uni-Dock — 100x speedup over AutoDock Vina CPU)

### Compound Similarity Search
Run: `python .claude/skills/pharmacology-drug/scripts/compound_similarity.py --smiles '<SMILES>' --database <bindingdb|chembl>`
- Input: Query SMILES + database name
- Output: Similar compounds with Tanimoto scores

## Reference Files
- Read `reference/admet_endpoints.md` for ADMET property definitions and thresholds
- Read `reference/smiles_guide.md` for SMILES notation help
