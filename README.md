# Fyscalys SFE — Ventes (acomptes) pour Odoo

Module de liaison entre [fyscalys-sfe](https://github.com/Masshen/fyscalys-sfe) et le
module Ventes d'Odoo : facture d'acompte (FT, à l'export ET) et facture de solde
normalisées DGI depuis les commandes.

**Installé automatiquement** avec `fyscalys_sfe` dès que le module Ventes est présent —
pas d'installation séparée à faire en général. Publié dans son propre dépôt uniquement
pour que son code source reste indépendant et facile à auditer.

## Branches

| Branche | Odoo |
|---|---|
| `18.0` (par défaut) | Odoo 18 |
| `19.0` | Odoo 19 |

## Installation

```bash
git clone --branch 18.0 https://github.com/Masshen/fyscalys-sfe-sale.git fyscalys_sfe_sale
```

Déposez le dossier dans le même chemin d'extensions que
[fyscalys-sfe](https://github.com/Masshen/fyscalys-sfe) (prérequis) et que le module
Ventes d'Odoo.

## Licence

[OPL-1](https://www.odoo.com/documentation/user/18.0/legal/licenses.html) (Odoo
Proprietary License v1.0) — voir [`LICENSE`](LICENSE).
