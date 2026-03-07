---
name: synthetic-biology
description: >
  Synthetic biology tools including codon optimization, gene circuit
  design and simulation, genome engineering (recombineering design),
  part characterization, and metabolic pathway design using
  standardized biological parts.
---

# Synthetic Biology

## Available Scripts

### Codon Optimization
Run: `python .claude/skills/synthetic-biology/scripts/codon_optimization.py --sequence '<protein_sequence>' --organism <ecoli|human|yeast> --avoid '<restriction_sites>'`
- Input: Protein sequence + target organism
- Output: Optimized DNA sequence, CAI score, GC content

### Gene Circuit Design
Run: `python .claude/skills/synthetic-biology/scripts/gene_circuit_design.py --circuit <toggle_switch|repressilator|custom> --params <params.json>`
- Input: Circuit type or custom SBML + parameters
- Output: Steady states, bifurcation analysis, simulation traces

### Genome Engineering Design
Run: `python .claude/skills/synthetic-biology/scripts/genome_engineering.py --target-region <chr:start-end> --modification <insertion|deletion|replacement> --payload <sequence.fasta>`
- Input: Target genomic region + desired modification
- Output: Homology arms, selection cassette, verification primers

### Part Characterization
Run: `python .claude/skills/synthetic-biology/scripts/part_characterization.py --data <characterization.csv> --part-type <promoter|rbs|terminator>`
- Input: Characterization assay data
- Output: Strength metrics (RPU for promoters, TIR for RBS), dose-response curves

### Metabolic Pathway Design
Run: `python .claude/skills/synthetic-biology/scripts/pathway_design.py --substrate '<glucose>' --product '<lycopene>' --host <ecoli>`
- Input: Substrate, product, host organism
- Output: Optimal pathway, required enzymes, predicted yield
