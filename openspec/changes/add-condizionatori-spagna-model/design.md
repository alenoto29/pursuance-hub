## Context

The Italian `consumo-condizionatori` analysis (in `report-writer/`) already proves the thermophysical-engine approach: cooling load = `K_tot × ΔT` (envelope) + constant solar/internal gains, converted W → thermal kWh → electrical kWh via SEER → €. The engine lives in `report-writer/tools/compute.py` and is country-agnostic (pure physics). This change builds a **Spanish-market** sibling as a standalone deliverable: a multi-tab `.xlsx` (Google-Sheets-importable), **not** a `.docx` report. Constraints fixed in the grill session (see `CONTEXT.md` → "Modello AC (deliverable xlsx)"): everything sourced real (zero invention), single climate zone, comparison axis = AC efficiency class.

## Goals / Non-Goals

**Goals:**
- 6 combos = 3 dwellings (mono 45 m² · apt 90 m² · villa 140 m²) × 2 efficiency classes (A+++ SEER 8.50 / G SEER 2.40).
- 5 analyses: (1) per-degree setpoint cost, (2) multi-degree linearity, (3) energy-rating impact, (4) operating mode, (5) big-house paradox.
- Output: one multi-tab `.xlsx`, one tab per analysis, quality-matched to the IT `FoglioDiCalcolo_Raffrescamento2026`, importable into Google Sheets with no rework.
- Every number = arithmetic on a sourced or transparently-declared input. Non-computable → `[DA CALCOLARE: motivo]`.

**Non-Goals:**
- No `.docx` report, no matplotlib charts, no PR/outreach (those stay in the IT pipeline).
- No "% of summer bill" share and no "national scale" analysis (not in the requested 5 → drops INE household-consumption and AC-diffusion dependencies).
- No multi-zone (North/South) split — single national base outdoor temp 33 °C.
- No per-split energy modelling (split count is descriptive).

## Decisions

**D1 — Reuse the country-agnostic engine, swap only data anchors.**
`tools/compute.py` physics is universal; only the anchors (price, SEER, climate, envelope) are ES. New `compute_run.py` provides ES inputs and calls existing `envelope_conductance`, `solar_internal_gains`, `cooling_load`, `marginal_degree_cost`, `efficiency_savings`. *Alt rejected:* a new engine — pure duplication.

**D2 — Envelope: same construction quality, geometry-only variation (grill option A).**
All three dwellings share one U / ACH / SHGC (CTE-grounded transparent assumptions); only geometry differs (m², disperding surface, window area scale with size; villa is detached → more exposed surface incl. roof). This keeps the big-house paradox (#5) a clean **2-variable** comparison (size × SEER). *Alt rejected:* realistic per-dwelling insulation (option B) — confounds the paradox with a third variable (insulation) and muddies the headline message.

**D3 — Split count is descriptive, not functional.**
Cooling load is set by the house (envelope + gains + ΔT), not by how many indoor units serve it. Total house load ÷ scenario SEER. 1/2/3 splits = narrative realism only. *Alt rejected:* per-split SEER / partial-area — contradicts "whole 140 m² conditioned + one scenario SEER" and over-models without changing the physics.

**D4 — #2 multi-degree accepted linear.**
One degree acts only on the envelope term (`K_tot × 1`); gains are ΔT-independent. With constant SEER, N degrees = N × constant → exactly linear by construction. Honest finding: "each degree costs the same". *Alt rejected:* part-load SEER curve to manufacture non-linearity — more work, needs a SEER-vs-load source, and the user explicitly accepted the linear result.

**D5 — Price anchor = Eurostat `nrg_pc_204` band DC, ES, all-in, latest semester.**
A bill needs the all-in €/kWh a household actually pays (energy + peajes + impuestos + IVA); band DC (2 500–5 000 kWh/yr) = típica family. Stable, citable, datable. *Alt rejected:* PVPC (esios/REE) — energy-only and volatile, a poor deterministic anchor; kept only as context cross-check.

**D6 — SEER pair A+++ 8.50 / G 2.40, EU 626/2011 + 2 real ES units.**
SEER (not EER) for both, to keep the engine's divisor consistent. Efficient = a real A+++ inverter split (SEER ≥ 8.50); inefficient = a real low-efficiency unit buyable today in ES (portable monobloc / non-inverter, SEER ≈ 2.4, class F/G) — a true split below SEER 2.60 is no longer sold (EU labelling since 2013). *Alt kept as fallback:* pure regulatory thresholds if a clean unit datasheet can't be pinned.

**D7 — #4 operating mode: nameplate-deterministic core + conditional dry mode.**
Fan-only (compressor off, indoor-fan rated W) and fan hi/lo (input power min/max) come straight from the chosen units' datasheets → real, deterministic. Dehumidifier/dry is a **latent-load** problem the sensible engine does not model → included **only if** a citable OCU/IDAE/paper measurement exists; otherwise flagged `[DA CALCOLARE]`, never estimated. *Alt rejected:* modelling latent load ourselves — invention risk, violates the iron rule.

**D8 — Output = multi-tab `.xlsx`, GSheet-importable.**
One tab per analysis + a methodology/constants tab + a sourced-anchors tab. `build_xlsx.py` via `openpyxl`. Plain values, no exotic formatting that breaks GSheet import.

## Risks / Trade-offs

- **#4 dry-mode source may not exist** → analysis #4 lands partial (fan-only + fan-speed only). *Mitigation:* those two are solid/nameplate; dry flagged transparently, no fake number.
- **33 °C as "average outdoor during operation" is an assumption** → *Mitigation:* label transparently in the methodology tab, cross-check against AEMET summer means.
- **Envelope params (U/ACH/SHGC/window) are declared assumptions, not a dataset** → *Mitigation:* state CTE grounding + physical basis in the methodology tab (same posture as the IT model).
- **The paradox conclusion (#5) must emerge, not be forced** → *Mitigation:* compute honestly; mono-G vs villa-A+++ is on the razor's edge (size ~3.1× vs SEER 3.54×) — if a comparison doesn't hold, report it as-is.
- **Eurostat semester lag** → *Mitigation:* pin the exact period in `anchors.json` and label it in the price source line.

## Migration Plan

New standalone topic dir — no migration, no rollback surface. Build `compute_run.py` → `numbers.json` → `build_xlsx.py` → `.xlsx`. `.tmp/feeds/anchors.json` is a checkpoint (not committed); re-run the fetch step if missing.

## Open Questions

- Exact real units for D6 (A+++ inverter model + portable/non-inverter low-SEER model) — pinned at fetch with datasheet URLs.
- Existence of a citable dry-mode measurement (OCU/IDAE) for D7 — resolved at fetch; if none, #4 is fan-only + fan-speed.
- ES summer solar irradiance value (Spain > IT's 220 W/m²?) — set as an ES-adjusted transparent assumption.
- Confirm apt = 90 m² against INE typical dwelling sizes at implementation.
