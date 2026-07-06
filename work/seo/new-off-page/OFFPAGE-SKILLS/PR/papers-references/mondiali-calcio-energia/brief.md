# Consultant brief — mondiali-calcio-energia
date: 2026-06-23   |   papers harvested: 60   |   data: papers digest at papers-references/mondiali-calcio-energia/.tmp/papers.md

## Topic framing
I Mondiali di calcio 2026 negli USA, Canada e Messico saranno i più costosi della storia, ma qual è il loro reale consumo energetico "sul campo"? Questo report analizza il costo dell'elettricità per disputare una singola partita nei moderni stadi americani rispetto ad uno stadio storico della Serie A italiana, traducendo i megawattora consumati in costi in bolletta e in termini di paragone quotidiani per i consumatori italiani.

## Angle A — "Il costo energetico di 90 minuti di gioco: USA 2026 vs Serie A"
- **Thesis:** Giocare una partita dei Mondiali nei super-stadi statunitensi ha un costo energetico nettamente superiore a una partita di Serie A a causa dell'imponente uso di HVAC (aria condizionata) negli stadi USA d'estate e di maxi-schermi a LED ad alta risoluzione.
- **Headline number (target):** Costo in euro dell'energia consumata in 90 minuti per una singola partita negli USA vs Italia + quanti anni di consumo di una famiglia italiana copre quella partita. *Da calcolare, non asserito.*
- **Paper basis:** Environmental management of sport events [#7 Daddi 2021]; Review of energy-efficient research in sports buildings [#10 Qian 2024]; Impact of stadiums on carbon emissions [#11 Xuan 2025].
- **Journalist hook:** Il parallelismo tra il costo della partita di calcio e la bolletta elettrica delle famiglie italiane, unendo sport, sostenibilità e portafoglio.
- **Why authority:** Stime basate sulle schede tecniche reali di illuminazione e climatizzazione stadi (es. MetLife Stadium / Lincoln Financial Field vs San Siro), tariffe microimprese ARERA e dati di consumo domestico ISTAT.

## Angle B — "La transizione energetica degli stadi: L'efficienza del fotovoltaico on-site"
- **Thesis:** Molti stadi statunitensi scelti per il Mondiale compensano i consumi delle partite tramite massicce installazioni fotovoltaiche on-site (stadi green), mentre gli stadi storici italiani della Serie A restano legati interamente alla rete elettrica nazionale a causa di vincoli e ritardi strutturali.
- **Headline number (target):** Quota percentuale di energia solare prodotta on-site ed auto-consumata per match in USA vs Italia. *Da calcolare, non asserito.*
- **Paper basis:** Willingness to pay for green stadiums [#6 Lyu 2023]; Circular economy application for a Green Stadium [#21 Al-Hamrani 2021]; LCA of sports buildings [#36 2020].
- **Journalist hook:** L'esclusione dell'Italia non solo dal campo ma anche dalla modernizzazione energetica degli stadi rispetto agli stadi del Mondiale USA.
- **Why authority:** Analisi quantitativa basata sulla potenza di targa degli impianti fotovoltaici stadi (es. Lincoln Financial Field con i suoi pannelli solari e micro-turbine vs San Siro/Olimpico) e dati GSE/ENTSO-E.

## 10 unique analyses
Each = open data feed x paper-grade method = a number nobody else has.

| # | Analysis | Method | Data feed(s) | Output metric | Diff. | Pickup | Feasible |
|---|----------|--------|--------------|---------------|-------|--------|----------|
| 1 | Consumo e costo elettrico per l'illuminazione del campo (Field Lighting) | Bottom-up appliance accounting | Specifiche fari LED/stadi (kW) + Tariffe microimprese ARERA | €/partita (illuminazione) | E | M | yes |
| 2 | Consumo e costo della climatizzazione/ventilazione (HVAC) negli stadi USA | Degree-day normalization | Copernicus temperature + Eurostat CDD + Specifiche HVAC stadi USA | €/partita (climatizzazione) | M | H | yes |
| 3 | Costo energetico dei maxischermi LED e dei tabelloni digitali per 90 minuti | Bottom-up appliance accounting | Specifiche schermi stadi USA vs San Siro | €/partita (schermi) | E | L | yes |
| 4 | Costo energetico totale di una partita del Mondiale negli USA | Composite index (Indice costo partita) | Specifiche stadi USA + Tariffe EIA USA (convertite in €) | €/partita totale (USA) | M | H | yes |
| 5 | Costo energetico totale di una partita di Serie A in Italia | Composite index (Indice costo partita) | Specifiche stadi italiani (es. San Siro) + ARERA tariffe microimprese | €/partita totale (Italia) | M | M | yes |
| 6 | Equivalenza in consumi domestici di una partita del Mondiale | Cross-country normalization | ISTAT consumi domestici + ARERA tariffe residenti | N. anni di bolletta domestica di una famiglia media | E | H | yes |
| 7 | Copertura da fotovoltaico on-site negli stadi del Mondiale USA | Composite index | Dati produzione solare stadi USA (es. Lincoln Financial Field) + ENTSO-E mix | % di auto-sufficienza energetica della partita | M | H | yes |
| 8 | Impatto di CO2 derivante dai consumi elettrici di una partita (Carbon Footprint) | Life Cycle Assessment (LCA) | Terna emission factor per MWh + Consumi totali stimati | kg di CO2 equivalenti per partita | M | M | yes |
| 9 | Costo energetico dell'evento ripartito per singolo spettatore presente | Cross-country normalization | Capacità stadi + Tariffe elettriche locali | €/spettatore per match | E | M | yes |
| 10 | Confronto cross-country dei costi di gestione energetica stadio (USA vs IT vs ES) | Cross-country normalization | Eurostat nrg_pc_204 + ENTSO-E Day-Ahead prices | €/partita normalizzato per nazione | E | H | yes |

Legend: Diff = difficulty (Easy/Med/Hard), Pickup = top-tier appeal (High/Med/Low), Feasible = data actually available in energy_data_sources.md (drop if no).

## Recommended combo
- **Angle:** A + analyses 1, 2, 4, 5, 6 — Questa combinazione massimizza l'appeal editoriale focalizzandosi sul portafoglio del lettore italiano (costo energetico partita USA vs Serie A e traduzione in equivalenti domestici in bolletta), mantenendo il calcolo deterministico e solido basato su specifiche hardware stadi e tariffe ARERA.

## Papers harvested (top of digest)
| # | Title | Year | Cit. | Venue | Source | Score |
|---|-------|------|------|-------|--------|-------|
| 1 | Sports Business Administration and New Age Technology: Role of AI | 2025 | 0 | arXiv | arxiv | 0.75 |
| 2 | TAX-EXEMPT MUNICIPAL BONDS AND THE FINANCING OF PROFESSIONAL SPORTS STADIUMS | 2020 | 64 | National Tax Journal | openalex | 0.6346 |
| 3 | Review on Wearable Technology in Sports: Concepts, Challenges and Opportunities | 2023 | 235 | Applied Sciences | openalex | 0.5762 |
| 4 | TENG-Boosted Smart Sports with Energy Autonomy and Digital Intelligence | 2025 | 75 | Nano-Micro Letters | openalex | 0.5147 |
| 5 | AI-big data analytics for building automation and management systems: a survey | 2022 | 492 | Artificial Intelligence Review | openalex | 0.35 |
| 6 | Unveiling willingness to pay for green stadiums: Insights from a choice experiment | 2023 | 20 | Journal of Cleaner Production | openalex | 0.3482 |
| 7 | Environmental management of sport events: a focus on European professional football | 2021 | 48 | Sport Business and Management | openalex | 0.3422 |
| 8 | Neural network-based MPC system for optimizing BAMS of sports facilities | 2022 | 116 | Applied Energy | openalex | 0.3369 |
