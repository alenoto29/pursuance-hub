"""Fallback list of madri linkate dal body del hub /fornitori-energia-elettrica/.

Usato da `01_fornitori_subset.py` quando il grafo NON contiene edge in uscita
dal cluster_root (CSV quoting bug rompe il parsing del body del hub) OPPURE
quando l'export non ne cattura alcuni (link dentro attributi custom element
parzialmente persi).

Ground truth fornita da Alessandro 2026-05-19 con verifica manuale tramite
link-grabber sulla pagina live /luce-gas/fornitori-energia-elettrica/. 110 madri.
Le URL sono normalizzate (`https://www.papernest.it/...` con trailing slash).
"""

PFX = "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/"

_MADRI_SLUGS = [
    "engie", "wekiwi", "iren", "enel", "eni-plenitude", "acea", "a2a",
    "sorgenia", "edison", "omnia-energia", "optima", "4g-energia", "hera",
    "bluenergy", "poste-energia", "pulsee", "jen-energia", "asm-energia",
    "acinque", "argos", "vivi-energia", "nuovenergie", "gelsia",
    "audax-renewables", "gas-way", "met-energia", "abenergie", "agesp",
    "tea-energia", "astea-energia", "egea", "atena-vercelli",
    "camer-gas-e-power", "ecom", "ajo-energia", "gaxa", "italia-gas-luce",
    "nwg-energia", "alperia", "cva-energie", "agsm-aim-energia",
    "gritti-energia", "sinergy-luce-gas", "s4-energia", "eon", "illumia",
    "octopus-energy", "nen", "enercom", "gestori-energie-rinnovabili",
    "alegas", "amgas-bari", "amgas-foggia", "antenore-energia",
    "ariel-energia", "asec-trade", "axpo", "coop-luce-e-gas",
    "domestika-energia", "dolomiti-energia", "duferco", "eicom-energia",
    "eneide-energia", "enegan", "energrid", "energia-comune",
    "energia-verde-italia", "energia-base-trieste", "energit", "enostra",
    "esa-energie", "estra", "estenergy", "etra-energia", "facile-energy",
    "gala", "geko", "global-power", "green-network", "levigas",
    "lifegate-energy", "lirenas", "lumenergia", "lupatotina-gas",
    "made-in-energy", "magis-energia", "metano-nord", "miogas", "nova-aeg",
    "onda-piu", "phlogas", "plt-puregreen", "revoluce", "semplice-gas-e-luce",
    "sei-energia", "sev-iren", "sidigas", "sgr", "simecom", "sinergas",
    "spigas", "somet", "tate", "umbria-energy", "ubroker", "unicoge",
    "union-gas-e-luce", "unoenergy", "volty", "windtre",
]

HUB_LINKED_MADRI: set[str] = {PFX + slug + "/" for slug in _MADRI_SLUGS}
