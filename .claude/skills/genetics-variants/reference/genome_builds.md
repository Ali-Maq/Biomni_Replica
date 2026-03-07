# Genome Assembly Reference

## Human Genome Builds
| Build | UCSC | NCBI | Ensembl | Release Year | Notes |
|-------|------|------|---------|-------------|-------|
| GRCh38 | hg38 | GCF_000001405.40 | Homo_sapiens.GRCh38 | 2013 (current) | Standard for new analyses |
| GRCh37 | hg19 | GCF_000001405.25 | Homo_sapiens.GRCh37 | 2009 | Legacy, many GWAS datasets |
| T2T-CHM13 | hs1 | GCF_009914755.1 | — | 2022 | Complete telomere-to-telomere |

## Mouse Genome Builds
| Build | UCSC | NCBI | Release Year |
|-------|------|------|-------------|
| GRCm39 | mm39 | GCF_000001635.27 | 2020 (current) |
| GRCm38 | mm10 | GCF_000001635.26 | 2012 |

## Liftover Chain Files
Located at `./data/models/liftover/`:
| From | To | Chain File |
|------|-----|------------|
| hg19 | hg38 | hg19ToHg38.over.chain.gz |
| hg38 | hg19 | hg38ToHg19.over.chain.gz |
| mm10 | mm39 | mm10ToMm39.over.chain.gz |
| mm39 | mm10 | mm39ToMm10.over.chain.gz |
| hg19 | mm10 | hg19ToMm10.over.chain.gz |

## Chromosome Naming
| UCSC | Ensembl/NCBI | Notes |
|------|-------------|-------|
| chr1 | 1 | UCSC adds "chr" prefix |
| chrX | X | |
| chrM | MT | Mitochondrial |
| chr1_random | — | Unlocalized scaffolds |

## Common Coordinate Gotchas
- hg19 vs hg38 coordinates can differ by megabases for some loci
- Always check build before merging datasets
- GWAS Catalog uses GRCh38 since 2020 (older studies may be GRCh37)
- gnomAD v4 uses GRCh38; gnomAD v2 uses GRCh37
