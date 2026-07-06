## 1. Scaffold

- [x] 1.1 Create `work/seo/new-off-page/OFFPAGE-SKILLS/PR/report-writer/condizionatori-spagna/` with `.tmp/feeds/`
- [x] 1.2 Verify `openpyxl` available; confirm `tools/compute.py` exposes `envelope_conductance`, `solar_internal_gains`, `cooling_load`, `marginal_degree_cost`, `efficiency_savings`

## 2. Source real ES anchors → `.tmp/feeds/anchors.json`

- [x] 2.1 Price: Eurostat `nrg_pc_204` band DC, ES, latest semester, all-in → record value + source + exact period
- [x] 2.2 SEER pair: pin one real A+++ inverter unit (SEER ≥ 8.50) and one real low-SEER unit (portable/non-inverter ≈ 2.40) sold in ES → record SEER + datasheet URLs + EU 626/2011 class
- [x] 2.3 #4 nameplate: from the two units' datasheets, record indoor-fan rated power (fan-only) and input power min/max (fan hi/lo)
- [x] 2.4 #4 dry mode: search OCU/IDAE/paper for a citable dehumidifier-consumption measurement; record it OR mark dry mode `[DA CALCOLARE: nessuna misura ES citabile]`
- [x] 2.5 Envelope assumptions (CTE-grounded, transparent): single U / ACH / SHGC + per-dwelling geometry (45/90/140 m², disperding surface, window area, villa detached); ES summer irradiance value; confirm apt 90 m² vs INE typical
- [x] 2.6 Cross-check T_ext 33 °C against AEMET summer means; label as operation-hours average assumption

## 3. Compute driver `compute_run.py`

- [x] 3.1 Load anchors + declared constants (T_ext 33, setpoint 26, season 93, hours 6 all)
- [x] 3.2 Define 3 dwellings (same U/ACH/SHGC, geometry-only variation) and run engine → K_tot, gains, load per dwelling
- [x] 3.3 Compute the 6 combos (3 dwellings × SEER 8.50 / 2.40) → kWh/season, €/season
- [x] 3.4 Analysis #1: per-degree cost descending 26→22 °C — marginal, cumulative, efficiency framing
- [x] 3.5 Analysis #2: multi-degree — assert linearity (N × single-degree) and state the finding
- [x] 3.6 Analysis #3: rating impact A+++ vs G on fixed demand — kWh before/after, € saved, % cut
- [x] 3.7 Analysis #5: big-house paradox — mono-G vs apt-A+++ (and other size×SEER pairs); report which consumes more, no forcing
- [x] 3.8 Write `numbers.json` (combos + per-analysis blocks + constants + sourced anchors)

## 4. Analysis #4 — operating mode

- [x] 4.1 New helper (in topic dir, or `tools/compute.py` if generic): fan-only kWh from nameplate; fan hi/lo delta from input min/max
- [x] 4.2 Dry mode: emit measured value if sourced (2.4), else `[DA CALCOLARE: motivo]` — never estimate
- [x] 4.3 Merge #4 results into `numbers.json`

## 5. Build deliverable `build_xlsx.py`

- [x] 5.1 Multi-tab `.xlsx` via `openpyxl`: one tab per analysis (#1–#5) + methodology/constants tab + sourced-anchors tab
- [x] 5.2 Plain values + source labels, no macros/features GSheet drops; quality-match IT `FoglioDiCalcolo_Raffrescamento2026`
- [x] 5.3 Output `FoglioDeCalculo_<topic>_Papernest.xlsx` in the topic dir

## 6. Verify

- [x] 6.1 Re-run `compute_run.py` → `numbers.json` deterministic (same inputs → same outputs)
- [x] 6.2 Sanity-check paradox: confirm mono-G vs apt-A+++ direction matches computed numbers
- [x] 6.3 Import the `.xlsx` into Google Sheets → values intact, tabs readable, no rework needed
- [x] 6.4 Audit every cell traces to a sourced anchor or a declared assumption; any gap = `[DA CALCOLARE]`, no fabricated number
