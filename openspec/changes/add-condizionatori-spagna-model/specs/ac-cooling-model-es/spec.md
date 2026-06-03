## ADDED Requirements

### Requirement: Deterministic 6-combo cooling model

The system SHALL compute residential AC cooling energy and cost for exactly 6 combos — 3 dwellings (monolocale 45 m², appartamento 90 m², villa 140 m²) × 2 efficiency classes (A+++ SEER 8.50, G SEER 2.40) — reusing the country-agnostic engine in `report-writer/tools/compute.py`. Every output value MUST be arithmetic on a sourced or transparently-declared input; no value is asserted by reasoning.

The three dwellings MUST share one construction quality (U / ACH / SHGC) and differ only in geometry; the number of split units (1/2/3) is descriptive and MUST NOT affect computed kWh.

#### Scenario: All six combos produced
- **WHEN** `compute_run.py` runs
- **THEN** `numbers.json` contains kWh/season and €/season for each of the 6 combos, using constants T_ext 33 °C, setpoint 26 °C, season 93 days, 6 h/day for all dwellings

#### Scenario: Split count does not change energy
- **WHEN** the villa (3 splits) and the monolocale (1 split) are computed at the same SEER and same floor-area-normalized load
- **THEN** the per-m² cooling energy depends only on geometry and SEER, never on the split count

### Requirement: Analysis #1 — per-degree setpoint cost

The system SHALL compute, for each combo, the change in consumption (kWh), cost (€) and price effect when the setpoint is lowered one degree at a time from 26 °C downward, reporting the marginal value, the cumulative value, and the efficiency framing.

#### Scenario: Per-degree increments from 26 °C
- **WHEN** the setpoint descends 26 → 25 → 24 → 23 → 22 °C
- **THEN** each step reports Δ kWh and Δ € versus the previous step plus the cumulative total from 26 °C

### Requirement: Analysis #2 — multi-degree linearity

The system SHALL compute multi-degree setpoint changes and report whether the effect is linear. Because one degree acts only on the envelope term (`K_tot × ΔT`) while gains are ΔT-independent, the model SHALL show the per-degree cost as constant (linear) and state this as the finding.

#### Scenario: Linear result reported honestly
- **WHEN** N degrees of setpoint change are computed for a combo
- **THEN** the total equals N × the single-degree cost, and the output states the relationship is linear

### Requirement: Analysis #3 — energy-rating impact

The system SHALL quantify how the AC energy class affects the bill by comparing A+++ (SEER 8.50) vs G (SEER 2.40) on the same cooling demand per dwelling, reporting kWh before/after, € saved per season, and % consumption cut.

#### Scenario: Rating swap on identical demand
- **WHEN** a dwelling's thermal demand is held fixed and only SEER changes from 2.40 to 8.50
- **THEN** the % cut equals `1 − 2.40/8.50` and the € saved equals (kWh_G − kWh_A+++) × price

### Requirement: Analysis #4 — operating mode (descoped from deliverable)

The system attempted to quantify AC operating-mode consumption (fan-only, fan high/low, dehumidifier). No citable ES nameplate/measured source was found for any mode quantity. Per the iron rule (zero invention), the #4 analysis MUST NOT be shipped with fabricated numbers; it is excluded from the deliverable xlsx rather than estimated. The physical consumption ordering (fan-only < dry < cool) is qualitatively certain and may be stated, but no €/kWh figure SHALL be asserted without a real source.

#### Scenario: No citable source for any mode
- **WHEN** mode-level consumption cannot be sourced from real ES nameplate/measurement
- **THEN** the deliverable omits the #4 quantitative tab rather than showing invented numbers, and the descope is recorded in the anchors (`[DA CALCOLARE]`)

#### Scenario: Reopen if a source appears
- **WHEN** a citable nameplate (fan-only W) or measured dry-mode ratio (OCU/IDAE/manufacturer) becomes available
- **THEN** #4 can be recomputed deterministically and re-added without changing the engine

### Requirement: Analysis #5 — big-house paradox

The system SHALL compare large-dwelling-with-efficient-AC against small-dwelling-with-inefficient-AC and report whether efficiency can dominate size (e.g. monolocale-G vs appartamento-A+++). The conclusion MUST emerge from the computed numbers; if a comparison does not hold, it MUST be reported as-is, not forced.

#### Scenario: Small inefficient vs larger efficient
- **WHEN** monolocale-G (SEER 2.40, 45 m²) and appartamento-A+++ (SEER 8.50, 90 m²) seasonal consumptions are compared
- **THEN** the output states which consumes more, with both kWh/season and €/season shown

### Requirement: Real ES sourcing, zero invention

Every anchor SHALL be sourced from real Spanish-market data and pinned in `.tmp/feeds/anchors.json` with its source and reference period: electricity price from Eurostat `nrg_pc_204` band DC (ES, all-in, dated semester); SEER classes from EU 626/2011 plus two real ES units; envelope parameters declared as CTE-grounded transparent assumptions. No fabricated values are permitted anywhere in the model.

#### Scenario: Price anchor is sourced and dated
- **WHEN** the €/kWh anchor is recorded
- **THEN** `anchors.json` stores the value, source `Eurostat nrg_pc_204 DC ES`, and the exact semester used

#### Scenario: A non-sourceable input is refused
- **WHEN** an analysis requires a value with no real ES source
- **THEN** the model flags `[DA CALCOLARE: motivo]` instead of inventing a number

### Requirement: Multi-tab GSheet-importable xlsx deliverable

The system SHALL produce a single multi-tab `.xlsx` via `build_xlsx.py` (`openpyxl`) — one tab per analysis plus a methodology/constants tab and a sourced-anchors tab — quality-matched to the IT `FoglioDiCalcolo_Raffrescamento2026`. The file MUST import into Google Sheets with values intact and without rework. No `.docx`, no charts.

#### Scenario: Importable spreadsheet
- **WHEN** the produced `.xlsx` is imported into Google Sheets
- **THEN** every analysis tab shows its table with numeric values and source labels, and no content depends on macros or features GSheet drops
