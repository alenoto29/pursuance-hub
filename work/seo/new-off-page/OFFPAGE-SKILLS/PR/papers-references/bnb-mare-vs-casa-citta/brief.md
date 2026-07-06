# Consultant brief — bnb-mare-vs-casa-citta
date: 2026-06-05   |   papers harvested: 4   |   data: papers digest at `../report-writer/bnb-mare-vs-casa-citta/.tmp/papers.md`

## Topic framing
Confronto data-driven tra un appartamento turistico stile BnB al mare e una casa normale in citta, con focus sulla spesa energetica totale in bolletta. Il gancio e stagionale: estate, affitti brevi e peso reale dell'energia sui costi di gestione degli immobili turistici.

Nota corpus: harvest paper magro e solo parzialmente centrato. I paper danno soprattutto cornice metodologica su scelte residenziali, vulnerabilita energetica e turismo/energia; il valore del report deve venire dal modello Papernest su feed open energia + scenari trasparenti, non dalla letteratura specifica sugli affitti brevi.

## Angle A — Il BnB al mare costa piu della casa normale
- **Thesis:** A parita di confronto annuale, il profilo energetico di un appartamento turistico al mare puo pesare piu in bolletta di una casa normale in citta, per effetto di climatizzazione estiva, costi fissi e uso concentrato nei mesi caldi.
- **Headline number (target):** Delta annuo in euro tra bolletta totale stimata di un BnB al mare e bolletta totale stimata di una casa urbana standard.
- **Paper basis:** Desvallees & Haine (2025) per energia come variabile incorporata nelle scelte abitative; Szaruga et al. (2023) per legame tra turismo, accommodation availability e intensita energetica. [#2, #4]
- **Journalist hook:** "Quanto costa davvero in energia mettere a reddito una casa al mare?" e un numero spendibile per estate, host, famiglie e consumatori.
- **Why authority:** Papernest puo costruire un profilo proprietario solo su fonti primarie reali: consumi/spese domestiche ISTAT, prezzi e componenti ARERA ufficiali, gradi-giorno Eurostat/ISPRA e presenze turistiche ISTAT. `work/seo/costanti` e escluso perche non misura consumi reali ne profili BnB.

## Angle B — Il costo nascosto degli affitti brevi
- **Thesis:** Anche quando la bolletta totale del BnB non supera sempre quella della casa urbana, il costo energetico per stagione o per notte occupata puo comprimere i margini degli host piu di quanto emerga dai canoni di affitto.
- **Headline number (target):** Quota della spesa energetica estiva sul ricavo lordo o sul costo per notte occupata di un appartamento turistico al mare.
- **Paper basis:** Szaruga et al. (2023) per approccio turismo x energia; Desvallees & Haine (2025) per esposizione ai costi energetici legata alle scelte residenziali. [#4, #2]
- **Journalist hook:** Taglio business/consumer: il caro energia entra nei margini degli affitti brevi proprio nei mesi di maggiore domanda.
- **Why authority:** L'analisi combina prezzi energia, scenari di occupazione e profilo termico, trasformando il tema astratto "consumi" in euro per host e per stagione.

## 10 unique analyses
Each = open data feed x paper-grade method = a number nobody else has.

| # | Analysis | Method | Data feed(s) | Output metric | Diff. | Pickup | Feasible |
|---|----------|--------|--------------|---------------|-------|--------|----------|
| 1 | Delta bolletta totale BnB mare vs casa citta | Own composite index | ISTAT CEF/microdati household energy consumption; ARERA official domestic electricity/gas price components; Eurostat household prices as benchmark | Euro/anno di differenza tra i due profili | M | H | yes |
| 2 | Scenario estivo BnB: quanto pesa giugno-settembre | Degree-day normalization | Eurostat/ISPRA CDD by region/NUTS; ARERA official price components; ISTAT CEF consumption baseline | Euro stagione estiva e quota su totale annuo | M | H | yes |
| 3 | Extra raffrescamento mare vs citta | Degree-day normalization | Eurostat/ISPRA CDD; technical appliance assumptions documented from manufacturer/energy-label data; ARERA official prices | Euro attribuibili al raffrescamento | M | H | yes |
| 4 | Costi fissi: la bolletta che resta anche quando la casa e vuota | Bill decomposition | ARERA official tariff components and fixed charges for domestic electricity/gas | Euro/anno di quota fissa e incidenza % sul BnB | E | H | yes |
| 5 | Break-even occupazione: quante notti servono per assorbire l'energia | Own composite index | ISTAT Movimento turistico/alloggi privati for occupancy seasonality; ARERA official prices; BnB scenario assumptions documented | Notti necessarie per coprire la spesa energetica | M | H | yes |
| 6 | Sensibilita al prezzo energia: cosa succede con +10% prezzo kWh/Smc | Scenario / pass-through style | ARERA official price components; Eurostat household electricity/gas prices | Euro extra per BnB vs casa citta sotto shock prezzo | E | M | yes |
| 7 | Potenza impegnata e profilo appliance: quanto cambia il conto | Scenario decomposition | ARERA official fixed/power components; ENEA/manufacturer energy-label assumptions; ISTAT appliance ownership where available | Delta euro per livello di dotazioni energivore | M | M | yes |
| 8 | Citta vs localita costiera: ranking climatico del rischio bolletta estiva | Cross-region normalization + degree-days | Eurostat/ISPRA CDD by region/NUTS; ARERA official prices; selected coastal/urban municipalities | Indice Papernest rischio bolletta estiva per cluster geografico | H | H | yes |
| 9 | Profilo annuale: casa abitata tutto l'anno vs casa concentrata in estate | Own composite index | ISTAT CEF consumption/spend; ISTAT Movimento turistico for seasonal occupancy; CDD/HDD | Rapporto tra bolletta annua e mesi effettivi di utilizzo | M | M | yes |
| 10 | Scenario host: incidenza energia su ricavo lordo affitto breve | Own composite index | Banca d'Italia tourism spending / ISTAT tourism context; optional AirDNA only if licensed/exportable; ARERA official prices | Percentuale del ricavo lordo assorbita dall'energia | M | H | conditional |

Legend: Diff = difficulty (Easy/Med/Hard), Pickup = top-tier appeal (High/Med/Low), Feasible = data actually available from primary public sources or licensed/exportable datasets. `work/seo/costanti` must not be used for this report.

## Recommended combo
- **Angle:** A + analyses 1, 2, 3, 4 — massimizza pickup perche produce un claim headline netto sul delta totale, poi lo spiega con stagione estiva, raffrescamento e costi fissi. Tenere analisi 5 come sidebar se serve un numero business per host.

## Papers harvested (top of digest)
| # | Title | Year | Cit. | Venue | Source | Score |
|---|-------|------|------|-------|--------|-------|
| 1 | Consumer housing choices among residents living in wooden multi-storey buildings | 2023 | 11 | Housing Studies | openalex | 0.85 |
| 2 | Double energy vulnerabilities in France: When residential choices lock households into patterns of energy dependence | 2025 | 1 | Energy Research & Social Science | openalex | 0.4725 |
| 3 | Innovative Approach for the Development of Sustainable Settlements in East Africa | 2022 | 2 | Research for development | openalex | 0.4384 |
| 4 | The Impact of the COVID-19 Pandemic, Transport Accessibility, and Accommodation Accessibility on the Energy Intensity of Public Tourist Transport | 2023 | 2 | Energies | openalex | 0.3634 |

## QA notes
- 2 angles distinct: Angle A = bolletta totale comparativa; Angle B = costo nascosto/margine host.
- Thin corpus: only papers #2 and #4 are directly useful. Do not over-cite #1/#3 in the final report unless a specific methodological reason emerges.
- No results asserted: all euro/% values are targets for deterministic calculation in analyzer.
- Data correction: do not use `work/seo/costanti`; use official ARERA values/pages or downloaded primary datasets, plus ISTAT/Eurostat/ISPRA/Banca d'Italia as needed.
- Recommended next step: pick Angle A with analyses 1, 2, 3, 4.
