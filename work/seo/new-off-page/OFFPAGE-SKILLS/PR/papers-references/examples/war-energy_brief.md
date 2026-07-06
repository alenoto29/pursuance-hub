# Consultant brief — Guerra e mercato energetico italiano (WORKED EXAMPLE)
date: 2026-05-30   |   papers harvested: ~ (illustrative)   |   data: see .tmp/papers.md

> Canonical example of the deliverable, built on the existing "Quando la guerra
> muove i prezzi" report. Shows how each analysis upgrades an *informal* event study
> into the grey zone. Numbers below are described as TARGETS, never asserted.

## Topic framing
Energy prices react to geopolitical shocks. The current report already runs an
informal event study (pre/post 14gg windows on PUN/PSV) but calls it nothing and
lacks significance testing — easy to dismiss at n=7. The opportunity: give it the
econometric spine top-tier editors and rival analysts respect, while keeping the
"firma dei conflitti" readability. Hook: every new conflict reopens the "what will
my bill do?" question — evergreen + event-triggered.

## Angle A — "La firma econometrica della guerra"
- **Thesis:** geopolitical shocks move Italian wholesale prices in a *statistically
  significant, predictable* pattern — not noise, a signature.
- **Headline number (target):** "+21% medio sul PUN nelle 2 settimane post-conflitto,
  statisticamente significativo (p<0.01)" — the current % + a significance stamp.
- **Paper basis:** geopolitical-risk-index literature (Caldara-Iacoviello GPR);
  energy-market event-study papers; MacKinlay event-study method. [from digest]
- **Journalist hook:** "la guerra ha una firma misurabile sul prezzo dell'energia" —
  authority framing, quotable, defensible.
- **Why authority:** turns a descriptive table into a tested result; named method +
  external index = hard to wave away.

## Angle B — "La tassa-guerra nella bolletta degli italiani"
- **Thesis:** geopolitical risk imposes a measurable extra cost on the typical
  household bill — a hidden "war premium".
- **Headline number (target):** "ogni grande conflitto è costato in media €X all'anno
  alla famiglia tipo" (wholesale shock → retail, on ISTAT consumption).
- **Paper basis:** wholesale-to-retail pass-through papers; energy-poverty literature.
- **Journalist hook:** pure wallet/national angle — "quanto ti costa la guerra in
  bolletta" — maximum pickup for generalist outlets.
- **Why authority:** translates abstract €/MWh into €/family — exclusive calc on open
  data, nobody publishes this for Italy.

## 10 unique analyses

| # | Analysis | Method | Data feed(s) | Output metric | Diff. | Pickup | Feasible |
|---|----------|--------|--------------|---------------|-------|--------|----------|
| 1 | Abnormal returns + t-test on the 7 events | event study | GME PUN/PSV + event dates | CAR % + p-value | M | H | yes |
| 2 | Gas volatility clustering post-shock | GARCH | PSV daily returns | vol half-life (days) | H | M | yes |
| 3 | Ukraine = structural break? | Bai-Perron | PUN long series | break date + CI | H | M | yes |
| 4 | Wholesale→retail pass-through lag | ECM regression | GME + ARERA monthly | weeks + % pass-through | M | H | yes |
| 5 | "War premium" €/year on typical bill | pass-through x consumption | GME + ISTAT | €/family/year | M | H | yes |
| 6 | PUN vs Geopolitical Risk Index | correlation/regression | GME PUN + GPR CSV | €/MWh per +10 GPR pts | M | H | yes |
| 7 | Shock half-life: days to mean-revert | event study | PUN/PSV per event | days per event | E | M | yes |
| 8 | PUN vs PSV lead-lag | cross-correlation | GME PUN + PSV daily | lead in days | E | M | yes |
| 9 | No-war counterfactual price path | synthetic control | PUN + ENTSO-E donors | €/MWh avoided | H | H | yes |
| 10| IT vs ES/FR shock-sensitivity | cross-country normalization | Eurostat nrg_pc + ENTSO-E | sensitivity ratio | M | H | yes |

Legend: Diff = Easy/Med/Hard, Pickup = High/Med/Low, Feasible = data in
energy_data_sources.md.

## Recommended combo
- **Angle B** (la tassa-guerra) + analyses **1, 4, 5, 6** — pairs the wallet headline
  (#5) with the rigor that defends it (#1 significance, #4 mechanism, #6 external
  validation). Max pickup, medium effort, all feasible on open data.

## Papers harvested
(top of `fetch_papers.py` digest — populate on live run; cite real titles only.)
