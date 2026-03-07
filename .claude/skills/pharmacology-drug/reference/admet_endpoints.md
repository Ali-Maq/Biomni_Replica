# ADMET Property Definitions

## Absorption
| Property | Description | Good Range | Unit |
|----------|-------------|------------|------|
| Caco-2 Permeability | Intestinal permeability (Caco-2 cell line) | > -5.15 | log cm/s |
| HIA | Human Intestinal Absorption | > 80% | % |
| Bioavailability (F) | Oral bioavailability | > 20% | % |
| P-gp Substrate | P-glycoprotein substrate prediction | No = better oral absorption | Boolean |
| Solubility (logS) | Aqueous solubility | > -4 | log mol/L |

## Distribution
| Property | Description | Good Range | Unit |
|----------|-------------|------------|------|
| PPB | Plasma Protein Binding | 20-95% | % |
| VDss | Volume of Distribution | 0.04-20 | L/kg |
| BBB Penetration | Blood-Brain Barrier crossing | log BB > -1 | log ratio |
| Fu | Fraction unbound in plasma | > 0.05 | fraction |

## Metabolism
| Property | Description | Concern | Unit |
|----------|-------------|---------|------|
| CYP2D6 Inhibitor | Inhibits CYP2D6 enzyme | Yes = drug interaction risk | Boolean |
| CYP3A4 Inhibitor | Inhibits CYP3A4 enzyme | Yes = drug interaction risk | Boolean |
| CYP2C9 Inhibitor | Inhibits CYP2C9 enzyme | Yes = drug interaction risk | Boolean |
| CYP1A2 Inhibitor | Inhibits CYP1A2 enzyme | Yes = drug interaction risk | Boolean |
| Half-life | Plasma elimination half-life | 4-12h (oral) | hours |

## Excretion
| Property | Description | Good Range | Unit |
|----------|-------------|------------|------|
| Clearance | Total body clearance | 5-20 | mL/min/kg |
| Renal OCT2 Substrate | Organic cation transporter 2 | No = fewer renal interactions | Boolean |

## Toxicity
| Property | Description | Safe Threshold | Unit |
|----------|-------------|----------------|------|
| hERG Inhibition | Cardiac ion channel block | IC50 > 10 µM | µM |
| AMES Toxicity | Mutagenicity (Ames test) | Negative | Boolean |
| Hepatotoxicity (DILI) | Drug-induced liver injury | Negative | Boolean |
| LD50 | Acute oral toxicity | > 500 mg/kg | mg/kg |
| Skin Sensitization | Allergic contact dermatitis | Negative | Boolean |
| Carcinogenicity | Long-term cancer risk | Negative | Boolean |

## Lipinski's Rule of Five
A compound is likely orally active if:
- MW ≤ 500 Da
- LogP ≤ 5
- HBD ≤ 5 (hydrogen bond donors)
- HBA ≤ 10 (hydrogen bond acceptors)
