# CLAUDE.md — papers-references (report consultant engine)

**Entry point = la skill: [`SKILL.md`](SKILL.md)** (`report-consultant`). Intent, Gotchas,
Runtime Rules, Workflow, Output Contract, QA Gates vivono lì. Questo file = solo contesto
progetto + struttura. Per eseguire: trigger `report-brief <topic> [| angle: <x>]`.

Cosa fa: dato un topic energia + framing da `intent.md` (prodotto da `grill-off stage:intent`
in report-writer), harvest dei migliori paper recenti, poi consultant brief — **2 angoli
distinti + 10 analisi feasible** che spingono un report energia papernest nella grey zone
tra articolo stampa e paper scientifico.

> **Input cambiato (redesign 2026-06-05)**: prima il trigger era `report-brief <topic>`.
> Ora consuma `<TOPIC>/intent.md` (topic + angle grezzo + framing editoriale da grill-off).
> Le analisi proposte sono già filtrate per angle, non generiche sul topic.
> Trigger aggiornato: `report-brief <topic>` legge `report-writer/<TOPIC>/intent.md` se esiste.

Vertical = **energia** (prezzi, geopolitica, rinnovabili, appliance, policy, riscaldamento).
Target = **outlet top-tier IT** (Il Sole 24 Ore, Corriere, ANSA, QualEnergia...). Ottimizza
per *editorial pickup*, non completezza accademica.

> Distinto dai sibling: `PR/` scopre i *giornalisti*; `outreach-publishers/` è il DB
> contatti. **Questo** forma il *contenuto del report*.

## Structure

```
papers-references/
  SKILL.md                       # skill report-consultant — entry point eseguibile
  CLAUDE.md                      # contesto progetto (questo file)
  references/
    apis.md                      # OpenAlex/S2/arXiv/Crossref — endpoints, params
    energy_data_sources.md       # open IT/EU feeds (GME, ARERA, ISTAT, Terna...)
    methods_toolkit.md           # paper-grade methods + when to use each
    top_tier_targets.md          # IT top-tier outlets + what makes them bite
    brief_template.md            # OUTPUT CONTRACT: 2 angles + 10 analyses
  scripts/
    fetch_papers.py              # free APIs → ranked papers.json + digest
  examples/
    war-energy_brief.md          # worked canonical brief (the "guerra" report)
  <TOPIC>/                       # per-topic working dir
    brief.md                     # the deliverable
    .tmp/                        # papers.json/.md checkpoint (not committed)
```

## Iron rules

→ vivono ora in [`SKILL.md`](SKILL.md) § Runtime Rules + § QA Gates (single source of
truth). Riassunto: mai inventare numeri · ogni analisi = feed reale + metodo · 2 angoli
distinti · cita solo paper harvested · vertical = solo energia.

## Run / deps

Zero third-party deps — `fetch_papers.py` uses only stdlib (urllib + json + xml).
Stock `python3`. `.tmp/` is a checkpoint, not committed; re-run step 1 if missing.

## References

- Worked example: `examples/war-energy_brief.md`
- Sibling engines: `work/seo/new-off-page/OFFPAGE-SKILLS/PR/`, `work/seo/new-off-page/outreach-publishers/`
- Current report style baseline: papernest.it/report/ (energy vertical, data-driven)
```

## Stato

- Scaffold + tool + references done (2026-05-30).
- Wrapped come skill `report-consultant` (SKILL.md, 2026-06-01).
- 2 brief reali: `examples/war-energy_brief.md`, `rapporto-annuale-2026-poverta-energetica/brief.md`.
- **Report writer redesign (2026-06-05)**: pipeline ora 6 skill in `report-writer/`. Input cambia
  da topic → `intent.md` (vedi nota sopra). ADR: `vault/decisions/2026-06-05_report-writer-pipeline-redesign.md`.
  OpenSpec: `openspec/changes/add-report-writer-pipeline/`. Pilot end-to-end pending.
