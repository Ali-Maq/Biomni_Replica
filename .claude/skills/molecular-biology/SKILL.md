---
name: molecular-biology
description: >
  Molecular biology tools including primer design, ORF annotation,
  restriction enzyme analysis, sequence alignment, cloning design,
  codon optimization, motif finding, and nucleotide composition analysis.
  Primarily CPU-based using BioPython and Primer3.
---

# Molecular Biology Tools

## Available Scripts

### Primer Design
Run: `python .claude/skills/molecular-biology/scripts/primer_design.py --sequence <seq_or_fasta> --product-size <200-500> --tm-target <60>`
- Input: Target sequence (string or FASTA path)
- Output: Forward/reverse primers with Tm, GC%, hairpin scores

### ORF Annotation
Run: `python .claude/skills/molecular-biology/scripts/orf_annotation.py --input <sequence.fasta> --min-length <100>`
- Input: Nucleotide sequence (FASTA)
- Output: ORFs with start/stop positions, reading frame, protein translation

### Restriction Enzyme Analysis
Run: `python .claude/skills/molecular-biology/scripts/restriction_analysis.py --sequence <seq_or_fasta> --enzymes '<EcoRI,BamHI,HindIII>'`
- Input: DNA sequence + enzyme list (or "all" for complete digest)
- Output: Cut sites, fragment sizes, compatible enzyme pairs

### Sequence Alignment
Run: `python .claude/skills/molecular-biology/scripts/sequence_alignment.py --query <query.fasta> --subject <subject.fasta> --method <local|global>`
- Input: Two FASTA sequences
- Output: Alignment with identity %, gaps, score

### Cloning Design
Run: `python .claude/skills/molecular-biology/scripts/cloning_design.py --insert <insert.fasta> --vector <vector_name> --method <gibson|golden_gate>`
- Input: Insert sequence + vector
- Output: Assembly primers, fragment design, protocol

### Reverse Complement
Run: `python .claude/skills/molecular-biology/scripts/reverse_complement.py --sequence '<ATCGATCG>'`
- Input: DNA sequence
- Output: Reverse complement

### GC Content / Nucleotide Composition
Run: `python .claude/skills/molecular-biology/scripts/nucleotide_composition.py --input <sequence.fasta> --window <100>`
- Input: FASTA file
- Output: GC%, AT%, per-base composition, sliding window GC

### Motif Finding
Run: `python .claude/skills/molecular-biology/scripts/motif_finder.py --sequences <seqs.fasta> --motif-length <8> --n-motifs <5>`
- Input: Set of sequences (FASTA)
- Output: Enriched motifs with E-values, position weight matrices

## Reference Files
- Read `reference/codon_tables.json` for codon usage tables by organism
