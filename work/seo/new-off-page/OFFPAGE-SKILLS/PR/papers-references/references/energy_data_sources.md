# Open energy-data sources — the raw material

The papernest signature = **open-source raw data + own estimation/calc/model**.
Papers give the *method*; these feeds give the *data* you compute on. Every
suggested analysis must name which feed(s) it pulls from, so it is actually
feasible. Italian-market first, EU for comparatives.

> Already on disk: ARERA snapshots in `work/seo/arera/<date>/`; derived constants in
> `work/seo/costanti/`. Reuse before re-downloading.

---

## Prices & wholesale markets (the core)

| Feed | What | Access | Used in |
|------|------|--------|---------|
| **GME** (Gestore Mercati Energetici) | PUN, MGP electricity hourly/daily; PSV-adjacent | `mercatoelettrico.org` — public download, some areas need free reg | war report (PUN/PSV) |
| **Snam / PSV** | gas spot PSV, storage levels | `snam.it`, GME gas section | gas reports |
| **ARERA** | regulated tariffs, maggior tutela, oneri di sistema, components | `arera.it` + local `work/seo/arera/` snapshots | bollette structure |
| **Eurostat nrg_pc** | household/industrial electricity & gas prices, EU-wide, semestral | Eurostat API (`nrg_pc_204`, `nrg_pc_205`) | cross-country (ES/FR/DE) |
| **ENTSO-E Transparency** | EU day-ahead prices, load, generation mix | free API w/ token (`transparency.entsoe.eu`) | cross-country, generation mix |

## Demand, generation, grid

| Feed | What | Access |
|------|------|--------|
| **Terna** | electricity demand, generation by source, transparency report | `terna.it` download center + Terna API |
| **GSE** | renewables production, incentives (FER), statistics | `gse.it` statistical reports |
| **IEA** | global energy balances, prices (some free) | `iea.org` — many free datasets |

## Consumption, households, macro

| Feed | What | Access |
|------|------|--------|
| **ISTAT** | household energy spend, IPCA energia (inflation), consumption | `dati.istat.it` (SDMX API), `istat.it` |
| **Eurostat energy balances** | `nrg_bal`, final consumption by sector | Eurostat API |
| **Banca d'Italia** | macro, energy-import bill, Temi di Discussione (papers+data) | `bancaditalia.it` |

## Geopolitics / risk (for shock-driven reports)

| Feed | What | Access |
|------|------|--------|
| **Geopolitical Risk Index (GPR)** | Caldara-Iacoviello daily/monthly index | `matteoiacoviello.com/gpr.htm` — free CSV |
| **ACLED / GDELT** | conflict events, dated | free (registration / BigQuery) |
| **Brent / TTF futures** | oil & EU gas benchmark | EIA, investing.com, public series |

## Weather (for heating/cooling reports)

| Feed | What | Access |
|------|------|--------|
| **HDD/CDD degree-days** | heating/cooling degree-days by region | Eurostat `nrg_chdd`, ISPRA |
| **Copernicus / ARPA** | temperature series | free APIs |

---

## How to pick feeds per report type

- **Price-shock / geopolitics** → GME (PUN/PSV) + GPR index + event dates
- **Bollette / household impact** → ARERA + ISTAT consumption + Eurostat prices
- **Renewables / generation mix** → Terna + GSE + ENTSO-E
- **Cross-country (Italia vs X)** → Eurostat nrg_pc + ENTSO-E (normalize €/MWh, PPP)
- **Heating / cooling / appliance** → HDD/CDD + ISTAT consumption + appliance specs
- **Policy (es. Superbonus)** → ENEA/ISTAT/MEF open data + own impact estimate

## Gotchas

- GME hourly PUN = large; aggregate to daily before analysis.
- ARERA legacy snapshot dates `DD-M-YYYY` auto-normalize to `YYYY-MM-DD` in the
  costanti pre-flight (ADR 2026-05-19) — keep canonical format.
- Eurostat prices are **semestral** (S1/S2) — don't claim monthly granularity.
- Always normalize to a common unit (€/MWh, €/year-per-household) before comparing
  electricity vs gas or country vs country — the war report normalizes to €/MWh.
- Cite the feed + retrieval date in the report's methodology box (top-tier editors
  check provenance).
