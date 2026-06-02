# Consultant brief — finale-champions-league
date: 2026-06-02   |   papers harvested: 96 (2 query)   |   data: finale-champions-league/.tmp/papers.{json,md} + papers2.{json,md}

> **⚠ Thin corpus flag:** nessun paper specificamente su TV energy consumption during sports events.
> Corpus metodologico sufficiente (causal impact su domanda grid, appliance modeling, carbon footprint
> mega eventi). Analisi ridotte da 10 a 8 — tutte feasible. Non inventate per riempire la tabella.

---

## Topic framing

La Finale di Champions League sincronizza oltre 10 milioni di italiani davanti allo schermo in contemporanea — il singolo evento di massa TV più potente del calendario. Nessuno ha mai tradotto quella serata in kWh, in € di bolletta, in impatto visibile sulla rete Terna. Papernest può farlo: è un numero brandizzato, esclusivo, ripetibile ogni anno — con hook naturale (la finale, sempre a maggio/giugno). Angolo: wallet individuale + scala nazionale + confronto europeo.

---

## Angle A — "Il conto nazionale della partita: X milioni di € in bolletta, in 90 minuti"

- **Thesis:** La Finale di Champions League genera un picco di domanda elettrica domestica sincronizzato, misurabile nel dato orario Terna. Tradotto in ARERA tariffe, quella serata ha un costo aggregato quantificabile in milioni di €, che gli italiani pagano senza saperlo.
- **Headline number (target):** X GWh di domanda anomala in fascia serata finale + Y milioni di € costo aggregato nazionale (da Terna orario + ARERA prezzo monorario) — descritto come target di calcolo, mai asserito.
- **Paper basis:** Wakashiro (2022, arXiv) [#paper1-41] — Bayesian structural time-series per stimare impatto causale di eventi eccezionali sulla domanda grid; Zhang, Zhao, Diao (2026, arXiv) [#paper2-5] — coincident peak pricing e comportamento del carico aggregato in eventi sincronizzati.
- **Journalist hook:** "Quella sera Terna ha registrato un picco misurabile: milioni di famiglie accendevano lo schermo nello stesso momento. Il conto è X milioni di euro. Tradotto sulla bolletta media: Y centesimi in più."
- **Why authority:** Papernest è il primo a convertire il dato Terna in costo-bolletta per evento sportivo. Numero branded, replicabile ogni anno. Crossover sport + energia mai fatto da outlet IT.

---

## Angle B — "55 pollici vs smartphone: quanto ti costa vedere la finale?"

- **Thesis:** La scelta dell'apparecchio con cui guardi la finale determina un costo per serata molto diverso: tra una TV legacy classe F da 65" e uno smartphone, il delta è reale. Moltiplicato per le famiglie italiane, rivela chi paga la Champions più del dovuto.
- **Headline number (target):** €/serata per tipo di apparecchio (TV 65" legacy, TV 43" classe A, tablet, smartphone) × stima famiglie per categoria ISTAT — numero da calcolare con ENEA wattage + ARERA €/kWh.
- **Paper basis:** Shajalal et al. (2024, Technological Forecasting and Social Change) [#paper1-5] — ForecastExplainer, metodologia per contributo per-appliance alla domanda domestica; Zhang, Zhou, Ye (2023, Energy and Buildings) [#paper1-22] — simulazione stocastica occupancy + uso appliance per serata-tipo.
- **Journalist hook:** "Chi ha ancora il vecchio maxi-schermo paga la finale X volte di più di chi usa una smart TV moderna. Su 5 milioni di famiglie, è un divario di Y milioni di euro all'anno — solo per le partite."
- **Why authority:** Angolo consumer tech + bolletta. Personalizzabile ("il tuo TV costa quanto?"). Reprendibile da Corriere Economia, Sole 24 Ore, Money.it, tech verticals. Nessun altro ha il breakdown per classe energetica su un evento sportivo specifico.

---

## 8 analisi feasible (thin corpus: 10 → 8)

| # | Analysis | Method | Data feed(s) | Output metric | Diff | Pickup | Feasible |
|---|----------|--------|--------------|---------------|------|--------|----------|
| 1 | Spike domanda Terna in serata finale vs baseline settimanale | Causal impact — Bayesian structural time-series (Wakashiro 2022) | Terna orario download center (serie storica finali CL 2021-2024) | GWh anomali in fascia 20:00-23:00 serata finale, ±CI | M | H | yes |
| 2 | Costo aggregato nazionale serata finale in bolletta | Bottom-up: GWh anomalo × ARERA prezzo monorario tutela/mercato libero | Terna (#1 output) + ARERA tariffe vigenti | € milioni costo nazionale per serata + €/famiglia media | E | H | yes |
| 3 | Consumo per-apparecchio: 90+30 min di visione | Appliance energy modeling (wattage × durata, ENEA classi) | ENEA database classi energetiche TV + ARERA €/kWh | €/partita per tipo device (65" F, 43" A, tablet, smartphone) | E | H | yes |
| 4 | Spread di costo Italia vs Spagna / Germania per la stessa visione | Cross-country normalization (analisi #3 × Eurostat prezzi) | Eurostat nrg_pc_204 (prezzi famiglie H IT/ES/DE/FR semestrale) | % in più che paga un italiano vs uno spagnolo per 2h Champions | E | H | yes |
| 5 | Ranking eventi sportivi per impatto grid Terna: finale CL vs derby vs Mondiali | Event comparison multi-finestre (lead-lag, Terna orario) | Terna serie oraria — finali CL, derby IT (es. 2022-23), Mondiali 2022 | Classifica eventi per GWh anomali: Champions = X, derby = Y, … | M | H | yes |
| 6 | Disaggregazione: quota domanda da visione TV vs raffrescamento (AC) | Degree-day normalization su serata finale (HDD/CDD) | Terna orario + Eurostat nrg_chdd (CDD fine maggio, regioni IT) | Quota % domanda finale attribuibile a TV vs AC — separa i due effetti | M | M | yes |
| 7 | Carbon footprint del telespettatore tipo per la finale | Emission factor × consumo per-appliance (metodo #3) | ISPRA fattore emissione rete IT 2024 (gCO2/kWh) + analisi #3 | gCO2 per 2h visione Champions per tipo device + confronto nazionale | E | M | yes |
| 8 | Scenario efficienza: risparmio se parco TV IT fosse tutto classe A | Counterfactual statico (top-down) | ISTAT indagine ICT famiglie (% TV per fascia età/dimensione), ENEA classi, ARERA | € risparmiabili/anno nazionali se parco TV fosse tutto classe A — quota "eventi sportivi" | M | M | yes |

**Analisi droppate (thin corpus / infeasibility):**
- *Social-event ML forecasting (IET 2023 paper)*: metodo presente ma richiede training set multiannuale open + social media signal non disponibile in IT — infeasible con dati open soli.
- *Event study su prezzo spot PUN intraday durante finale*: GME intraday granulare copre fascia mercato, ma il link causale "spettatori TV → PUN" è troppo indiretto per essere difendibile in un report top-tier.

---

## Recommended combo

**Angolo A + analisi 1, 2, 4, 5** — massimizza headline number scalabile (spike grid + costo nazionale + confronto europeo + classifica eventi sportivi). Analisi 5 (ranking eventi) estende la shelf life del report oltre la finale singola: diventa contenuto annuale. Analisi 3 opzionale come sidebar consumer ("qual è il tuo TV?"). Sforzo totale: 2 dataset Terna (orario, storico finali) + ARERA prezzo + Eurostat nrg_pc.

---

## Papers harvested — top 8 per tracciabilità

| # | Title | Anno | Cit. | Rilevanza per questo report |
|---|-------|------|------|----------------------------|
| 1 | Causal impact of severe events on electricity demand: COVID-19 in Japan — Wakashiro (arXiv 2022) | 2022 | — | **Metodo causal impact su domanda grid** (Bayesian structural time-series) |
| 2 | Modeling Coincident Peak Pricing in Electricity Markets — Zhang, Zhao, Diao (arXiv 2026) | 2026 | — | Peak demand, coincident load spike, comportamento famiglie in evento sincronizzato |
| 3 | ForecastExplainer: Explainable household energy demand — Shajalal et al. (TF&SC 2024) | 2024 | 36 | Contributo per-appliance alla domanda domestica (metodo per isolare quota TV) |
| 4 | Study on Life-Cycle Carbon Footprints of Mega Sporting Events — Wang et al. (Buildings 2024) | 2024 | 2 | Carbon accounting eventi sportivi: framework trasferibile alla visione domestica |
| 5 | Time series ML augmented with social network events — anonimo (IET conf. 2023) | 2023 | 1 | Domanda elettrica nazionale + eventi sociali sincronizzati |
| 6 | Novel method for simulating occupancy in residential spaces — Zhang, Zhou, Ye (E&B 2023) | 2023 | 11 | Occupancy + uso appliance per serata-tipo — base per analisi #3 |
| 7 | COVID-19 impacts on residential occupancy schedules — Mitra et al. (Applied Energy 2022) | 2022 | 35 | Come eventi sincronizzati nazionali cambiano schedule consumo domestico |
| 8 | Peak Electricity Demand and Global Warming — Maheshwari et al. (arXiv 2019) | 2019 | — | Extreme value approach per peak demand: metodologia base per analisi #1 |
