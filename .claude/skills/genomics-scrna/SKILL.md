---
name: genomics-scrna
description: >
  Analyze single-cell RNA-seq data with GPU acceleration.
  Supports cell type annotation, batch integration (scVI, Harmony),
  gene set enrichment (GSEA), ChIP-seq peak calling, and Hi-C
  chromatin interaction analysis. Uses rapids-singlecell for
  30-100x speedup over scanpy on GPU.
---

# Single-Cell & Genomics Analysis

## Available Scripts

### Cell Type Annotation
Run: `python .claude/skills/genomics-scrna/scripts/annotate_celltypes.py --input <h5ad_path> --species <human|mouse> --tissue <tissue>`
- Input: .h5ad file (AnnData format)
- Output: Annotated .h5ad with cluster labels + marker gene table (JSON)
- GPU: Yes (rapids-singlecell — 50x faster neighbors, 100x faster UMAP)
- Reference: See `reference/marker_genes.json` for known markers

### scVI Batch Integration
Run: `python .claude/skills/genomics-scrna/scripts/create_scvi_embeddings.py --input <h5ad_path> --batch-key <batch_col> --n-latent <30>`
- Input: .h5ad with batch column
- Output: .h5ad with X_scVI embedding
- GPU: Yes (native PyTorch GPU training)

### Gene Set Enrichment (GSEA)
Run: `python .claude/skills/genomics-scrna/scripts/run_gsea.py --genes '<gene1,gene2,...>' --gene-sets <KEGG_2021_Human> --organism <human>`
- Input: Comma-separated gene list
- Output: Top 20 enriched pathways with p-values (JSON)

### ChIP-seq Peak Calling
Run: `python .claude/skills/genomics-scrna/scripts/chipseq_peaks.py --treatment <bam_path> --control <bam_path> --genome-size <hs|mm>`
- Input: BAM files (treatment + control)
- Output: Peak BED file + summary statistics
- GPU: Yes (Parabricks MACS2 — 20x speedup)

### Hi-C Chromatin Interaction Analysis
Run: `python .claude/skills/genomics-scrna/scripts/hic_analysis.py --cool <cool_path> --resolution <10000>`
- Input: .cool or .mcool file
- Output: TAD boundaries, compartments, significant interactions
- GPU: Yes (cuDF + cuGraph for contact matrices)

### Parabricks Whole-Genome Pipeline
Run: `python .claude/skills/genomics-scrna/scripts/run_parabricks.py --ref <ref.fa> --r1 <R1.fq> --r2 <R2.fq> --output-dir <dir>`
- Input: FASTQ reads + reference genome
- Output: Aligned BAM + variant VCF
- GPU: Yes (Parabricks — 32x speedup over BWA+GATK)

## Data Lake Resources
- Gene sets: `./data/data_lake/gene_sets/` (MSigDB hallmark, curated, immunologic)
- Expression: `./data/data_lake/expression/` (GTEx, HPA, CZI)

## When to Use Reference Files
- Read `reference/h5ad_schema.md` if user provides unfamiliar AnnData format
- Read `reference/marker_genes.json` for canonical cell type markers
- Read `reference/gene_sets_catalog.md` to help user choose gene set libraries
