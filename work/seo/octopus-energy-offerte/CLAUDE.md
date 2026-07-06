# octopus-energy-offerte

**Categoria**: Pagina offerte fornitore (CONTEXT.md line 39-41)
**URL live**: `/luce-gas/fornitori-energia-elettrica/octopus-energy/offerte/`
**ADR**: [`vault/decisions/2026-05-21_octopus-offerte-one-off-hardcoded-prices.md`](../../vault/decisions/2026-05-21_octopus-offerte-one-off-hardcoded-prices.md)

One-off. NON skill. NON dentro `fornitori-vert/` (categoria diversa).

## Struttura

```
work/seo/octopus-energy-offerte/
├── CLAUDE.md                 ← questo file
├── _data/
│   └── competitor_offers.yaml   ← prezzi 16 offerte concorrenti + 4 Octopus (manuale)
├── builds/
│   └── codice_testo.html        ← output finale per WordPress (copia/incolla)
└── references/
    └── intro_links.md           ← URL + anchor verificati in internal-linking-database.md
```

## Profilo consumo canonical

`225 kWh/mese luce + 117 Smc/mese gas` (= 2700 kWh/anno + 1404 Smc/anno). Riusato da fornitori-vert/eni + sorgenia. NON cambiare senza approvazione design/SEO team.

## Stima mensile formula

- **Fissa**: `(prezzo_kWh * 2700 + ccv_anno) / 12` luce. `(prezzo_smc * 1404 + ccv_anno_gas) / 12` gas. Dual = somma.
- **Variabile**: `((F1 + PUN) * 2700 + ccv) / 12` luce. `((F1 + PSV) * 1404 + ccv) / 12` gas. PUN/PSV snapshot in yaml.

## Partner status

| Fornitore | Partner? | CTA tipo |
|---|---|---|
| Octopus Energy | NO | "Scopri di più" → URL fornitore |
| Magis | SÌ | tel `02 94 75 68 03` |
| Iren | SÌ | tel `02 94 75 68 03` |
| Illumia | SÌ | tel `02 94 75 68 03` |
| Engie | SÌ | tel `02 94 75 68 03` |
| Enel | NO | "Scopri di più" → URL fornitore |
| Plenitude | NO | "Scopri di più" → URL fornitore |
| Edison | NO | "Scopri di più" → URL fornitore |
| Sorgenia | NO | "Scopri di più" → URL fornitore |

## Refresh prezzi

Manuale. Frequenza consigliata: **mensile** o ad ogni cambio significativo costanti ARERA. Edit `_data/competitor_offers.yaml` + rigen `builds/codice_testo.html`. Owner: Alessandro.

## CTA mapping

| Posizione | Costante / blocco |
|---|---|
| Dopo intro | `ppn-cta-block-double` (open/closed call) |
| Dopo H2 fisso | `ppn-cta-block-double` (idem) |
| Dopo H2 variabile | — |
| Dopo H2 compara | `$IT_NRJ0_simulatore_bolletta_fullwidth$` |
| Dopo H2 recensioni | `ppn-cta-block-double` (idem) |
| Fuori tag (penultimo) | `$IT_NRJ0_no_foto_menu_mobile$` |
| Fuori tag (ultimo) | `$IT_AI_disclaimer$` |

## Source dati

- **Prezzi 16 concorrenti**: manuale curato (yaml). NO pull ARERA.
- **Prezzi Octopus**: yaml manuale (Fissa 12M + Flex luce/gas).
- **Recensioni Octopus carousel**: `work/seo/recensioni-sentiment/pages/octopus/output/to_append.xlsx`. NO Trustpilot (solo YouTube/Reddit/FB/X — memory `feedback_no_trustpilot_reviews`).
- **Internal links intro**: `work/seo/internal-linking-database.md` (override esplicito per `/octopus-flex/`).
