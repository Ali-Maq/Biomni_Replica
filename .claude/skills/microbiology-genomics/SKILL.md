---
name: microbiology-genomics
description: >
  Microbial analysis including colony counting (Cellpose GPU),
  bacterial genome annotation (Prokka), phylogenetic tree construction,
  antimicrobial resistance prediction, 16S amplicon analysis,
  and metagenome binning.
---

# Microbiology & Genomics

## Available Scripts

### Colony Counting
Run: `python .claude/skills/microbiology-genomics/scripts/colony_counting.py --image <plate.jpg> --model <cyto2>`
- Input: Plate image (JPG/PNG/TIFF)
- Output: Colony count, size distribution, annotated image
- GPU: Yes (calls gpu-services MCP at localhost:8080/segment)

### Bacterial Genome Annotation
Run: `python .claude/skills/microbiology-genomics/scripts/genome_annotation.py --input <assembly.fasta> --genus <Escherichia> --species <coli>`
- Input: Assembled genome FASTA
- Output: GFF annotation, gene count, coding density

### Phylogenetic Tree Construction
Run: `python .claude/skills/microbiology-genomics/scripts/phylogenetics.py --alignment <msa.fasta> --method <ml|nj> --bootstrap <100>`
- Input: Multiple sequence alignment (FASTA)
- Output: Newick tree file + visualization data

### AMR Prediction
Run: `python .claude/skills/microbiology-genomics/scripts/amr_prediction.py --input <assembly.fasta> --database <resfinder|card>`
- Input: Genome assembly
- Output: Resistance genes, drug classes, confidence scores

### 16S Amplicon Analysis
Run: `python .claude/skills/microbiology-genomics/scripts/amplicon_16s.py --input <reads.fastq> --database <silva|greengenes2>`
- Input: 16S amplicon FASTQ
- Output: OTU table, taxonomy, alpha/beta diversity

## Reference Files
- Read `reference/bacterial_markers.json` for housekeeping gene lists by genus
