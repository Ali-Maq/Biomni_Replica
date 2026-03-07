---
name: genetics-variants
description: >
  Analyze genetic variants including GWAS analysis, Bayesian fine-mapping,
  liftover between genome builds, CRISPR guide design, variant annotation,
  and phylogenetic tree construction. GPU-accelerated fine-mapping via PyTorch.
---

# Genetics & Variant Analysis

## Available Scripts

### Bayesian Fine-Mapping
Run: `python .claude/skills/genetics-variants/scripts/fine_mapping.py --sumstats <gwas.tsv> --ld <ld_matrix.npy> --n-causal <3>`
- Input: GWAS summary stats + LD matrix
- Output: Credible sets with posterior inclusion probabilities
- GPU: Yes (PyTorch — 10x speedup for large loci)

### Liftover Coordinates
Run: `python .claude/skills/genetics-variants/scripts/liftover_coords.py --input <coords.bed> --from <hg19> --to <hg38>`
- Input: BED file or list of coordinates
- Output: Lifted coordinates with success/failure status

### GWAS Analysis
Run: `python .claude/skills/genetics-variants/scripts/gwas_analysis.py --genotypes <plink_prefix> --phenotype <pheno.tsv> --covariates <covar.tsv>`
- Input: PLINK genotype files + phenotype
- Output: Summary statistics with Manhattan/QQ plot data

### CRISPR Guide Design
Run: `python .claude/skills/genetics-variants/scripts/crispr_design.py --target-gene <gene> --genome <hg38> --n-guides <5>`
- Input: Target gene + genome build
- Output: Top sgRNA sequences with on/off-target scores

### Variant Annotation
Run: `python .claude/skills/genetics-variants/scripts/variant_annotation.py --vcf <variants.vcf> --genome <hg38>`
- Input: VCF file
- Output: Annotated variants with consequence, CADD, gnomAD frequency

## Reference Files
- Read `reference/genome_builds.md` for genome assembly details and liftover chain paths
