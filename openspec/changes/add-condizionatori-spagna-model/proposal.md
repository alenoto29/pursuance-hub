## Why

Papernest off-page needs a Spanish-market companion to the Italian `consumo-condizionatori` analysis: a deterministic model that shows households **how air-conditioning cost behaves** (per-degree setpoint cost, energy-rating impact, operating mode, and the "big-house paradox" — a small inefficient unit out-consuming a large efficient one). The deliverable is a clean spreadsheet a journalist or editor can import into Google Sheets, not a `.docx` report. No such ES model exists yet, and every number must be sourced real (zero invention), so the analysis is defensible in outreach.

## What Changes

- New per-topic working dir `work/seo/new-off-page/OFFPAGE-SKILLS/PR/report-writer/condizionatori-spagna/`.
- New deterministic driver `compute_run.py` (ES anchors + 6 combos × 5 analyses) **reusing** the existing country-agnostic engine in `report-writer/tools/compute.py` (`envelope_conductance`, `solar_internal_gains`, `cooling_load`, `marginal_degree_cost`, `efficiency_savings`).
- New compute function for **analysis #4 (AC operating mode)** — fan-only and fan-speed from real unit nameplate; dehumidifier only if a citable OCU/IDAE measurement exists, else flagged (never estimated).
- New `build_xlsx.py` producing a **multi-tab GSheet-importable `.xlsx`** (one tab per analysis), quality-matched to `consumo-condizionatori/FoglioDiCalcolo_Raffrescamento2026_Papernest.xlsx`.
- ES data anchors sourced and pinned in `.tmp/feeds/anchors.json`: price (Eurostat `nrg_pc_204` DC, ES), SEER classes (EU 626/2011 + 2 real ES units), envelope params (CTE-grounded transparent assumptions).
- **No** `.docx` report layer, **no** charts, **no** PR/outreach (explicit scope cut vs the IT pipeline). Also drops the IT "% of summer bill" and "national scale" analyses (not requested).

## Capabilities

### New Capabilities
- `ac-cooling-model-es`: deterministic thermophysical model of residential AC cooling cost for the Spanish market — 6 combos (3 dwellings × 2 efficiency classes A+++/G) × 5 analyses (per-degree cost, multi-degree linearity, energy-rating impact, operating mode, big-house paradox) → a multi-tab GSheet-importable `.xlsx`, every number sourced real.

### Modified Capabilities
- (none — no existing spec requirements change; the shared `tools/compute.py` engine is reused, not modified)

## Impact

- **New code**: `report-writer/condizionatori-spagna/{compute_run.py, build_xlsx.py}` + new AC-mode compute helper (in the topic dir or appended to `tools/compute.py` if generic).
- **Reused, unchanged**: `report-writer/tools/compute.py` engine functions.
- **Deps**: `openpyxl` (xlsx). Compute = stdlib only (no LLM, no scipy/pandas).
- **Data sources (new ES feeds)**: Eurostat `nrg_pc_204`, EU 626/2011 SEER label, CTE (Código Técnico), real ES unit datasheets, OCU/IDAE (conditional, #4 dry mode), AEMET (33 °C cross-check). To be noted in `papers-references/references/energy_data_sources.md` as ES feeds.
- **Iron rule**: every output value is arithmetic on sourced/declared inputs; non-computable items flagged `[DA CALCOLARE: motivo]`, never a fake number.
- **Glossary**: `CONTEXT.md` already updated with "Modello AC (deliverable xlsx)" + "modello" disambiguation (grill session).
