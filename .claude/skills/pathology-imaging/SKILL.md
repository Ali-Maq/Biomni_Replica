---
name: pathology-imaging
description: >
  Pathology and histology analysis including tissue segmentation
  (Cellpose GPU), bone micro-CT analysis, whole slide image analysis,
  stain deconvolution (H&E, IHC), and digital pathology measurements.
  GPU-accelerated via cuCIM and Cellpose.
---

# Pathology & Imaging

## Available Scripts

### Histology Segmentation
Run: `python .claude/skills/pathology-imaging/scripts/histology_segmentation.py --slide <slide.svs> --model <cellpose|hovernet> --stain <he|ihc>`
- Input: Whole slide image (SVS, TIFF, NDPI)
- Output: Cell/nuclei segmentation masks, cell counts, classification
- GPU: Yes (cuCIM + Cellpose — 10x speedup)

### Bone Micro-CT Analysis
Run: `python .claude/skills/pathology-imaging/scripts/bone_microct.py --input <scan.nii.gz> --voxel-size <0.01>`
- Input: Micro-CT volume (NIfTI or DICOM series)
- Output: BV/TV, Tb.Th, Tb.Sp, Tb.N, cortical thickness

### Whole Slide Analysis
Run: `python .claude/skills/pathology-imaging/scripts/slide_analysis.py --slide <slide.svs> --task <tumor_detection|grading|stain_quant>`
- Input: Whole slide image
- Output: Tile-level predictions, heatmap, summary statistics
- GPU: Yes (cuCIM for tile extraction — 5x speedup)

### Stain Deconvolution
Run: `python .claude/skills/pathology-imaging/scripts/stain_deconv.py --image <tissue.tiff> --stain <he|masson|pas>`
- Input: Stained tissue image
- Output: Separated stain channels, quantification per channel

## Reference Files
- Read `reference/stain_protocols.md` for staining protocols and expected color vectors
