# SMILES Notation Guide

## Basic Rules
- Atoms: C, N, O, S, P, F, Cl, Br, I (organic subset — no brackets needed)
- Hydrogens: Implicit (C = CH4, CC = CH3CH3)
- Branches: Parentheses `()`
- Rings: Digit pairs (C1CCCCC1 = cyclohexane)
- Double bond: `=`, Triple bond: `#`
- Aromatic: lowercase (c1ccccc1 = benzene)

## Common Functional Groups
| Group | SMILES | Example |
|-------|--------|---------|
| Hydroxyl | O | CO = methanol |
| Carboxyl | C(=O)O | CC(=O)O = acetic acid |
| Amine | N | CN = methylamine |
| Amide | C(=O)N | CC(=O)N = acetamide |
| Ester | C(=O)OC | CC(=O)OC = methyl acetate |
| Aldehyde | C=O | CC=O = acetaldehyde |
| Ketone | C(=O)C | CC(=O)C = acetone |
| Nitro | [N+](=O)[O-] | c1ccc([N+](=O)[O-])cc1 |
| Sulfhydryl | S | CS = methanethiol |

## Common Drug Scaffolds
| Drug | SMILES |
|------|--------|
| Aspirin | CC(=O)Oc1ccccc1C(=O)O |
| Ibuprofen | CC(C)Cc1ccc(C(C)C(=O)O)cc1 |
| Caffeine | Cn1c(=O)c2c(ncn2C)n(C)c1=O |
| Paracetamol | CC(=O)Nc1ccc(O)cc1 |
| Metformin | CN(C)C(=N)NC(=N)N |

## Stereochemistry
- `@` / `@@` : tetrahedral chirality
- `/` / `\` : cis/trans double bond geometry
- Example: L-alanine = N[C@@H](C)C(=O)O

## Validation
Always validate SMILES before use:
```python
from rdkit import Chem
mol = Chem.MolFromSmiles("CCO")
if mol is None:
    print("Invalid SMILES")
```
