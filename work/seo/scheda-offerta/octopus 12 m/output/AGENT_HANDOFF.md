---
source_agent: seo-scheda-offerta (multi-offer mode)
prepared_for: frontend-scheda-offerta agent
offer: Octopus Fissa 12M
offer_folder: octopus 12 m
date: 2026-04-13
scope: luce monorario + gas (entrambi prezzo fisso 12 mesi)
output_dir: octopus 12 m/landing-page/
skill_required: frontend-design
---

# Agent Handoff — Octopus Fissa 12M

## Cosa è pronto

Tutti i deliverable SEO per la scheda offerta Octopus Fissa 12M su papernest.it sono in
`octopus 12 m/output/`:

| File | Contenuto | Stato |
|------|-----------|-------|
| `keyword_research_octopus-fissa-12m_20260413.xlsx` | Keyword research clustered (4 sheet) | Pronto |
| `operational_report_octopus-fissa-12m_20260413.xlsx` | Technical SEO + forecast | Pronto |
| `content_brief_octopus-fissa-12m_20260413.md` | Brief 11 sezioni, ≥1.500 parole | Pronto |
| `copy_suggestions_octopus-fissa-12m_20260413.md` | 3 title + 3 meta + H1 + 10 FAQ | Pronto |
| `jsonld_schema_octopus-fissa-12m_20260413.json` | JSON-LD @graph 7 nodi | Pronto |
| `../FRONTEND_DESIGN_HANDOFF.md` | Handoff completo per frontend agent | Pronto |

## Cosa serve fare adesso (frontend agent)

1. **Leggi `octopus 12 m/FRONTEND_DESIGN_HANDOFF.md`** dall'inizio alla fine prima di scrivere
   una sola riga di HTML.
2. **Invoca la skill `frontend-design`** all'inizio del processo (gate obbligatorio).
3. Aspetta il prompt utente per il layout specifico — non generare HTML preventivamente.
4. Output atteso: file singolo `octopus-fissa-12m_v1.html` in
   `octopus 12 m/landing-page/`, HTML5 semantico CSS-only (no JS framework), JSON-LD verbatim
   dalla Sezione 9 del handoff nel `<head>`.

## Punti di attenzione (DIVERSI da Plenitude Fixa Time)

| Aspetto | Plenitude Fixa Time | Octopus Fissa 12M |
|---------|---------------------|-------------------|
| Variant selector | Bioraria/Monoraria | **NESSUNO** — solo monorario |
| Sezione confronto competitor | Sì | **NO** — incoerente col brand Octopus |
| Sostenibilità | Non centrale | **Centrale** — 100% rinnovabile certificata GSE |
| Brand storytelling | ENI parent company | **Manifesto trasparenza** (link obbligatorio) |
| Cauzione | Non menzionata | **Da menzionare**: 16 €/kW luce + scalata gas |
| Customer service | Generico | Numero verde 02 3858 2776 + ciao@octopusenergy.it visibili |
| Validità prezzi | 25/03/2026 | **30/04/2026** (override utente; ARERA dichiara 15/04) |

## Hard rules

- **Prezzi:** SOLO i valori da `offer_config.json` → luce 0,132 €/kWh + 72 €/anno (6 €/mese);
  gas 0,540 €/Smc + 84 €/anno (7 €/mese). Zero invenzioni.
- **Struttura tariffaria:** Octopus Fissa 12M è **monoraria**, non bioraria.
- **No competitor comparison**, **no variant selector**.
- **Manifesto Octopus** menzionato almeno 2 volte con link a https://octopusenergy.it/manifesto.
- **Disclaimer prezzi** visibile in pagina con data 13/04/2026.
- **JSON-LD verbatim** — copia esatta dalla sezione 9 di FRONTEND_DESIGN_HANDOFF.md, nessuna
  modifica.
- **Word count** corpo testo ≥ 1.500 parole.
- **Validità** prezzi: priceValidUntil = 2026-04-30.

## Reflection gate da superare

Soglia: 90/100. Tool:
```bash
python3 tools/multi_offer_reflection.py --offer "octopus 12 m"
```

## Domande prima di iniziare?

Tutti i dati sono in `offer_config.json` (source of truth) e nei deliverable in `output/`.
Il brand voice è documentato nel content brief sezione 6 (trasparenza radicale + Manifesto).
Per dubbi su brand palette consultare `octopus 12 m/FRONTEND_DESIGN_HANDOFF.md` sezione 2.

---

*Generato da: seo-scheda-offerta multi-offer pipeline*
*Data: 2026-04-13 | Offer slug: octopus-fissa-12m*
