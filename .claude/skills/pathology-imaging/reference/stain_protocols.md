# Histology Stain Reference

## Common Stains and Color Vectors

### H&E (Hematoxylin and Eosin)
- **Hematoxylin**: Stains nuclei blue/purple (basophilic)
- **Eosin**: Stains cytoplasm/ECM pink/red (eosinophilic)
- Color deconvolution vectors (Ruifrok & Johnston):
  - Hematoxylin: [0.644, 0.717, 0.267]
  - Eosin: [0.093, 0.954, 0.283]

### IHC (Immunohistochemistry)
- **DAB (3,3'-Diaminobenzidine)**: Brown chromogen, marks positive staining
- **Hematoxylin counterstain**: Blue nuclei
- Color vectors:
  - DAB: [0.268, 0.570, 0.776]
  - Hematoxylin: [0.650, 0.704, 0.286]

### Special Stains
| Stain | Target | Color |
|-------|--------|-------|
| Masson's Trichrome | Collagen (blue), muscle (red), nuclei (black) | Multi |
| PAS | Glycogen, mucins | Magenta |
| Oil Red O | Lipids | Red (frozen sections only) |
| Congo Red | Amyloid | Red/green birefringence |
| Alcian Blue | Acid mucopolysaccharides | Blue |
| Silver (Gomori) | Reticulin fibers | Black |
| Iron (Prussian Blue) | Hemosiderin/iron | Blue |
| Von Kossa | Calcium | Black/brown |

## Tissue Processing Notes
- **FFPE** (Formalin-Fixed Paraffin-Embedded): Standard, best for morphology
- **Frozen sections**: Required for Oil Red O, faster but lower quality
- **Section thickness**: Typically 4-5 µm for H&E, 2-3 µm for IHC

## Digital Pathology Image Formats
| Format | Extension | Typical Size | Multi-resolution |
|--------|-----------|-------------|------------------|
| Aperio SVS | .svs | 1-10 GB | Yes (pyramidal TIFF) |
| Hamamatsu NDPI | .ndpi | 2-20 GB | Yes |
| Leica SCN | .scn | 1-5 GB | Yes |
| Generic TIFF | .tiff | Variable | Optional |
| DICOM WSI | .dcm | Variable | Yes |
