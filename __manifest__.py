{
    "name": "Fyscalys SFE – Ventes (acomptes)",
    "version": "18.0.1.0.1",
    "summary": "Factures d'acompte (FT, ET) et factures de solde normalisées DGI depuis les commandes Odoo",
    "description": """
Liaison entre Fyscalys SFE et le module Ventes d'Odoo :

- une facture d'acompte part en FT (ET à l'exportation), dans la limite du reste à facturer de la commande ;
- la facture finale, qui déduit les acomptes par des lignes négatives dans Odoo, part à la DGI avec ses
  lignes au prorata du reste à facturer (la DGI n'accepte pas de lignes négatives).
""",
    "category": "Accounting/Localizations/EDI",
    "author": "Fyscalys",
    "website": "https://github.com/Masshen/fyscalys-sfe-sale",
    "license": "OPL-1",
    "development_status": "Production/Stable",
    "depends": ["fyscalys_sfe", "sale"],
    "auto_install": True,
    "images": ["static/description/icon.png"],
    "installable": True,
}
