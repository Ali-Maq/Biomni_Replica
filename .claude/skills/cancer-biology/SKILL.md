---
name: cancer-biology
description: >
  Cancer genomics analysis including somatic mutation detection
  (Parabricks DeepVariant), gene expression NMF subtyping (cuML),
  DNA damage response network analysis, tumor mutational burden,
  and cancer gene census lookups via COSMIC data lake.
---

# Cancer Biology Analysis

## Available Scripts

### Somatic Mutation Detection
Run: `python .claude/skills/cancer-biology/scripts/somatic_mutations.py --tumor-bam <tumor.bam> --normal-bam <normal.bam> --ref <ref.fa>`
- Input: Tumor/normal BAM pair + reference genome
- Output: Somatic VCF with annotations
- GPU: Yes (Parabricks DeepVariant — 25x speedup)

### Expression NMF Subtyping
Run: `python .claude/skills/cancer-biology/scripts/expression_nmf.py --expression <matrix.csv> --n-components <5>`
- Input: Gene expression matrix (genes x samples)
- Output: NMF components, sample assignments, marker genes per subtype
- GPU: Yes (cuML NMF — 30x speedup)

### DDR Network Analysis
Run: `python .claude/skills/cancer-biology/scripts/ddr_network.py --gene-list '<BRCA1,BRCA2,ATM,ATR>' --network <string|biogrid>`
- Input: DNA damage response gene list + PPI network
- Output: Network topology, hub genes, pathway enrichment

### Tumor Mutational Burden
Run: `python .claude/skills/cancer-biology/scripts/tmb_calculator.py --vcf <somatic.vcf> --bed <target_regions.bed>`
- Input: Somatic VCF + targeted regions BED
- Output: TMB (mutations/Mb), MSI status estimate

## Data Lake Resources
- COSMIC mutations: `./data/data_lake/cosmic/`
- Cancer gene sets: `./data/data_lake/gene_sets/`

## Reference Files
- Read `reference/cosmic_schema.md` for COSMIC data column descriptions and example queries
