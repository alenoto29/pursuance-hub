# Consultant brief — Rapporto annuale ISTAT 2026 / poverta energetica
date: 2026-05-30   |   papers harvested: 80   |   data: papers digest at `rapporto-annuale-2026-poverta-energetica/.tmp/papers.md`

## Topic framing
Base corretta: `Rapporto annuale 2026 - La situazione del Paese`, pubblicato da ISTAT il 21 maggio 2026, periodo di riferimento 2025. Il report mette insieme economia, ambiente, popolazione, famiglie, condizioni economiche e salute; il Capitolo 2 contiene la sezione specifica sulla poverta energetica.

Hook editoriale: ISTAT certifica due fenomeni che si incastrano bene per un report papernest. Da un lato, nel 2024-2025 le famiglie italiane sono 26,7 milioni, con dimensione media 2,2 individui, e il 37,1% e' unipersonale. Dall'altro, la poverta energetica delle famiglie sale dal 7,7% nel 2022 al 9,1% nel 2024, con Isole al 14,6%, Sud al 12,7% e famiglie con persona di riferimento straniera al 22,3%.

## Angle A — La bolletta nell'Italia delle famiglie sempre piu piccole
- **Thesis:** la trasformazione demografica raccontata da ISTAT non e' neutra per le bollette: famiglie piu piccole, anziani soli e nuclei monogenitoriali perdono economie di scala e diventano piu esposti al costo minimo dell'energia domestica.
- **Headline number (target):** "quanto costa in euro/anno vivere da soli rispetto a condividere la stessa abitazione", stimato con spesa energetica e profili familiari ISTAT, non inventato.
- **Paper basis:** `Demographic Shifts, Household Energy Needs and Vulnerability` [#18], `Energy poverty assessment: Indicators and implications for developing and developed countries` [#10], `Are they Twins or Only Friends? The Redundancy and Complementarity of Energy Poverty Indicators in Italy` [#25].
- **Journalist hook:** trasforma "famiglie unipersonali al 37,1%" in una storia di portafoglio: la nuova famiglia italiana e' piu piccola, ma la bolletta non si divide.
- **Why authority:** ISTAT fornisce il frame e i numeri base; papernest aggiunge un indice proprietario che traduce struttura familiare + energia in rischio bolletta.

## Angle B — La mappa italiana del disagio energetico: quando la transizione incontra Mezzogiorno, case e clima
- **Thesis:** la poverta energetica non e' solo reddito basso: e' un rischio territoriale che nasce dall'incrocio tra prezzi, composizione familiare, clima, qualita abitativa e capacita di accesso alle misure di sostegno.
- **Headline number (target):** "quali aree e tipologie familiari hanno il moltiplicatore piu alto di rischio bolletta", espresso come indice territoriale papernest 0-100.
- **Paper basis:** `Energy Poverty and Vulnerability Trends in Southern and Western Europe During Crisis Years` [#2], `Inflation and distributional impacts: Have mitigation policies been successful for vulnerable and energy poor households?` [#20], `Mapping social vulnerability indicators to understand the health impacts of climate change` [#26].
- **Journalist hook:** il dato ISTAT 2024 e' gia forte: Isole 14,6%, Sud 12,7%, Centro 5,6%. Il report puo' spiegare dove la bolletta diventa welfare territoriale.
- **Why authority:** combina fonte istituzionale recente, metodo da letteratura energy poverty e fonti open replicabili, senza dipendere da sondaggi proprietari.

## 10 unique analyses
Each = open data feed x paper-grade method = a number nobody else has.

| # | Analysis | Method | Data feed(s) | Output metric | Diff. | Pickup | Feasible |
|---|----------|--------|--------------|---------------|-------|--------|----------|
| 1 | Indice papernest di vulnerabilita bolletta per famiglia tipo | Own composite index | ISTAT + ARERA | indice 0-100 per tipologia familiare | M | H | yes |
| 2 | Premio "vivere soli": costo energetico non condiviso | Cross-group normalization | ISTAT + ARERA | euro/anno extra per persona sola vs coppia | E | H | yes |
| 3 | Famiglie numerose vs anziani soli: due poverta diverse | Own composite index | ISTAT + ARERA | ranking rischio per nucleo e persona di riferimento | E | H | yes |
| 4 | Mappa Sud-Isole del rischio energetico | Own composite index | ISTAT + ARERA + Eurostat nrg_pc | indice regionale e gap vs Centro/Nord | M | H | yes |
| 5 | Bolletta e clima: rischio corretto per gradi-giorno | Degree-day normalization | ISTAT + Eurostat HDD/CDD + ARERA | rischio energetico normalizzato per fabbisogno caldo/freddo | M | H | yes |
| 6 | Dal prezzo all'incidenza: shock wholesale -> poverta energetica | Pass-through / ECM regression | GME + ARERA + ISTAT | lag e quota di trasmissione a rischio poverta energetica | H | H | yes |
| 7 | Quanto hanno protetto le misure contro il caro energia | Pass-through / scenario regression | ARERA + ISTAT + Eurostat prices | euro/anno evitati per famiglia vulnerabile | M | H | yes |
| 8 | Italia-Spagna-Francia: poverta energetica a parita di famiglia | Cross-country normalization | Eurostat nrg_pc + EU-SILC/ISTAT | differenziale % e euro/anno normalizzato | M | H | yes |
| 9 | Heat-or-eat overlap: disagio energetico + insicurezza alimentare | Own composite index | ISTAT Eu-Silc + ISTAT spese famiglie | quota/indice di doppia vulnerabilita | M | H | yes |
| 10 | Dove le comunita energetiche avrebbero piu impatto sociale | Own composite index | ISTAT + GSE + Terna | score territoriale per priorita REC anti-poverta | H | M | yes |

Legend: Diff = Easy/Med/Hard, Pickup = top-tier appeal, Feasible = data actually available in `energy_data_sources.md`.

## Recommended combo
- **Angle A** + analyses **1, 2, 5, 9**. E' il mix piu forte per pickup generalista: parte dal dato ISTAT piu immediato sulle famiglie piccole, lo traduce in euro/anno, aggiunge una normalizzazione climatica difendibile e chiude con il ponte "heat-or-eat" gia presente nel Rapporto.

## Papers harvested (relevant from digest)
| # digest | Title | Year | Why it matters |
|---|---|---|---|
| 2 | Energy Poverty and Vulnerability Trends in Southern and Western Europe During Crisis Years | 2025 | comparazione EU e driver di vulnerabilita |
| 5 | Energy Poverty and Aging: A Scoping Review of Health Impacts and Policy Gaps | 2025 | ponte anziani, isolamento, salute |
| 10 | Energy poverty assessment: Indicators and implications for developing and developed countries | 2024 | indicatori single vs multidimensionali |
| 18 | Demographic Shifts, Household Energy Needs and Vulnerability | 2023 | base metodo per demografia + consumi energia in Italia |
| 20 | Inflation and distributional impacts: Have mitigation policies been successful for vulnerable and energy poor households? | 2024 | impatto shock prezzi e policy su famiglie vulnerabili |
| 25 | Are they Twins or Only Friends? The Redundancy and Complementarity of Energy Poverty Indicators in Italy | 2023 | dashboard di metriche per il caso italiano |
| 43 | Ageing and population shrinking: implications for sustainability in the urban century | 2021 | contesto su invecchiamento e sostenibilita urbana |
| 67 | Energy poverty and health: Trends in the European Union before and during the economic crisis, 2007-2016 | 2020 | legame energy poverty e salute in macro-regioni EU |

## QA gates
- **2 angles distinct:** yes. Angle A = struttura familiare/economie di scala; Angle B = mappa territoriale/transizione.
- **10 analyses feasible:** yes. Ogni riga usa feed presenti in `energy_data_sources.md`.
- **Method mapped:** yes. Ogni analisi usa composite index, cross-country normalization, degree-day normalization o pass-through.
- **High-pickup analyses:** 9 su 10 sono High.
- **Paper basis real:** yes. Titoli presi dal digest generato.
- **No fabricated results:** yes. I numeri citati sono ISTAT; gli altri sono metriche target da calcolare.
- **Headline wallet/national:** yes. Raccomandazione centrata su euro/anno e rischio bolletta.

## ISTAT source notes
- ISTAT page: `https://www.istat.it/produzione-editoriale/rapporto-annuale-2026-la-situazione-del-paese/`
- Full PDF: `https://www.istat.it/wp-content/uploads/2026/05/Rapporto-annuale-2026-Ebook.pdf`
- Key sections: Capitolo 2, `2.2 Le famiglie`, `2.4.3 La poverta energetica`.
