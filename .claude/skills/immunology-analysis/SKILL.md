---
name: immunology-analysis
description: >
  Analyze immune cell data including TCR/BCR repertoire analysis,
  ATAC-seq chromatin accessibility, flow cytometry gating,
  immune cell deconvolution, and immunohistochemistry quantification.
  GPU-accelerated via rapids-singlecell and Parabricks.
---

# Immunology Analysis

## Available Scripts

### TCR Repertoire Analysis
Run: `python .claude/skills/immunology-analysis/scripts/tcr_analysis.py --input <tcr_data.csv> --species <human|mouse>`
- Input: TCR sequencing data (CSV with CDR3, V/J gene columns)
- Output: Clonotype diversity, V/J usage, convergent clonotypes (JSON)

### ATAC-seq Analysis
Run: `python .claude/skills/immunology-analysis/scripts/atacseq_analysis.py --fragments <fragments.tsv.gz> --genome <hg38|mm10>`
- Input: Fragment file from cellranger-atac or similar
- Output: Peak matrix, motif enrichment, chromatin accessibility scores
- GPU: Yes (Parabricks peak calling + rapids-singlecell clustering)

### Flow Cytometry Gating
Run: `python .claude/skills/immunology-analysis/scripts/flow_cytometry.py --fcs <file.fcs> --panel <panel.csv>`
- Input: FCS file + panel definition (marker-channel mapping)
- Output: Gated populations with percentages, MFI values

### Immune Cell Deconvolution
Run: `python .claude/skills/immunology-analysis/scripts/immune_deconv.py --expression <tpm_matrix.csv> --method <cibersort|xcell>`
- Input: Bulk RNA-seq TPM matrix
- Output: Estimated immune cell fractions per sample

## Reference Files
- Read `reference/immune_cell_markers.json` for canonical immune cell surface markers
