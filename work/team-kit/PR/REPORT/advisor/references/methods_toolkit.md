# Methods toolkit — the grey zone

The bridge between a papernest report and a scientific paper is **method**, not more
citations. Each method below: what it is, when to use, data needed, and the
journalist-facing payoff. Pick methods that (a) a paper validates, (b) your open
data can feed, (c) produce ONE headline number a top-tier editor can quote.

> Rule: borrow the *machinery + vocabulary* of these methods, keep the readable
> papernest style. The methodology lives in a box/footnote, never the lede.

---

## 1. Event study  ★ (you already do this informally)

- **What:** measure abnormal price moves in a window around a dated event; test if
  the move is statistically real (CAR = cumulative abnormal return, t-stat).
- **When:** any "shock → price" report (war, OPEC, policy, sabotage).
- **Data:** GME PUN/PSV daily + event dates.
- **Payoff:** "the +21% is statistically significant (p<0.01), not noise" — kills the
  n=7 critique that sinks the current war report.
- **Papers:** energy-market event studies; MacKinlay (1997) for the canonical method.

## 2. GARCH / EGARCH volatility

- **What:** model time-varying volatility; show volatility *clustering* after shocks.
- **When:** gas (PSV) reports — gas is the volatility amplifier.
- **Data:** daily PSV/TTF returns.
- **Payoff:** "after a shock, gas stays turbulent for N days, not just spikes once."
- **Papers:** abundant in Energy Economics; arXiv `q-fin.ST` for variants.

## 3. Structural break test (Chow / Bai-Perron)

- **What:** detect a date where the price *regime* changed, statistically.
- **When:** "did Ukraine permanently change the Italian market?"
- **Data:** PUN/PSV long series.
- **Payoff:** "Feb 2022 is a structural break — a new normal, not a blip."

## 4. Pass-through / ECM regression (wholesale → retail)

- **What:** estimate how, and how fast, wholesale price moves reach the bill.
- **When:** bollette-impact reports.
- **Data:** GME wholesale + ARERA retail, monthly.
- **Payoff:** "a +10% wholesale shock hits your bill after ~8 weeks, at 60% pass-through."

## 5. Synthetic control / counterfactual

- **What:** build a "what the price *would* have been without the event" path.
- **When:** isolating a single event's true cost.
- **Data:** PUN + comparator markets (ENTSO-E) as donor pool.
- **Payoff:** "the war added €X to the average bill vs the no-war counterfactual."

## 6. Own composite index  ★ (signature authority move)

- **What:** construct a branded index from open inputs (e.g. "Indice papernest del
  rischio bolletta") — normalized, weighted, dated.
- **When:** any topic you want to *own* a recurring metric on.
- **Data:** any combination of feeds, transparently weighted.
- **Payoff:** journalists cite *your named index* → recurring authority + backlinks.
- **Note:** this is the highest-leverage move — an index is quotable forever.

## 7. Correlation w/ Geopolitical Risk Index (GPR)

- **What:** regress/correlate PUN against the free Caldara-Iacoviello GPR index.
- **When:** geopolitics reports — externally validated risk measure.
- **Data:** GME PUN + GPR CSV (free).
- **Payoff:** "every +10 pts of global geopolitical risk = +€Y/MWh in Italy."

## 8. Degree-day normalization (HDD/CDD)

- **What:** adjust consumption/price for weather, isolating the non-weather signal.
- **When:** heating/cooling/seasonal reports ("costo di 1°C in più").
- **Data:** HDD/CDD (Eurostat) + ISTAT consumption.
- **Payoff:** "stripping out the mild winter, prices *still* rose X%."

## 9. Lead-lag analysis

- **What:** which series moves first (PUN vs PSV, gas vs power)?
- **When:** mechanism reports.
- **Data:** two aligned daily series.
- **Payoff:** "gas leads power by ~2 days — watch PSV to predict your bill."

## 10. Cross-country normalization

- **What:** compare Italy vs ES/FR/DE on a fair unit (€/MWh, PPP-adjusted).
- **When:** comparative reports (the Earth-Day Spagna report).
- **Data:** Eurostat nrg_pc + ENTSO-E.
- **Payoff:** "Italians pay X% more than Spaniards for the same kWh — here's why."

---

## Difficulty / risk ladder (pick to match effort + safety)

| Tier | Methods | Risk |
|------|---------|------|
| Easy, safe | event study (descriptive), degree-day, cross-country, lead-lag | low |
| Medium | abnormal-return t-tests, pass-through regression, GPR correlation, composite index | medium |
| Hard | GARCH, structural break, synthetic control | needs care; cite assumptions |

**Never fabricate a number.** If the data to run a method isn't in
`energy_data_sources.md`, mark the analysis *infeasible* and drop it. A wrong stat
in a top-tier outlet is a reputational fire.
