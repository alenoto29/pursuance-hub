# ⚠️ DEPRECATED — errore di routing skill

Questa cartella è stata creata per sbaglio: il lavoro qui dentro ha seguito la pipeline `work/scheda-offerta/` (single-offer, standalone landing page, JSON-LD, Orbit Glass Brutal full page). Per le schede offerta su papernest.it la pipeline corretta è `work/spec_offerte_ready/` (2 HTML blocks per WordPress: `codice_intro.html` + `codice_testo.html`, niente JSON-LD, data substitution su template gold standard, page_registry per uniqueness cross-pagina).

## Output corretto

Il lavoro rifatto nella pipeline giusta è in:
- [work/spec_offerte_ready/data/template/octopus-fissa-12m/](../../spec_offerte_ready/data/template/octopus-fissa-12m/)
  - `differentiation_report.md` — pre-analisi + data source of truth
  - `codice_intro.html` — card interattiva WordPress (521 righe)
  - `codice_testo.html` — contenuto editoriale WordPress (199 righe, ~3.050 parole)
- Entry #8 aggiornata in [work/spec_offerte_ready/data/page_registry.md](../../spec_offerte_ready/data/page_registry.md)

## Cosa salvare da questa cartella

I dati estratti da ARERA 2026-04-13 sono ancora utili come **knowledge base**:
- `offer_config.json` — dati strutturati (prezzi, brand, URL, cauzione, limiti, manifesto, etc.)
- `input/ahrefs_keywords.csv` — Ahrefs matching-terms normalizzati (30 keywords)
- `output/keyword_research_octopus-fissa-12m_20260413.xlsx` + `operational_report_*.xlsx` — XLSX deliverable

Il `differentiation_report.md` in spec_offerte_ready consuma parte di questi dati. La `landing-page/octopus-fissa-12m_v1.html` (1725 righe, standalone Orbit Glass Brutal con accento magenta) NON è deployabile su papernest.it.

## Lezione per skill-builder

Aggiornare il routing in `personal/skills/ROUTING.md`: al trigger "scheda offerta papernest" → **sempre** spec_offerte_ready. La cartella `work/scheda-offerta/` è il progetto pilota Plenitude Fixa Time, non un framework generico per nuove offerte.
