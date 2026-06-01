# Consultant brief — Consumo condizionatori (peso in bolletta)
date: 2026-06-01   |   papers harvested: 57   |   data: papers digest at `consumo-condizionatori/.tmp/papers.md`

> Angolo richiesto: **peso in bolletta + deep sulle analisi**. Entrambi gli angoli sono
> sbilanciati verso questo; Angle A è il taglio wallet diretto, Angle B resta distinto
> (rete/clima) ma serve da contro-narrazione. La tabella pesa le analisi che servono A.
>
> **Nota corpus:** i 57 paper sono ricchi su *carico AC / picco / demand-response*
> (Cina, India, UAE, Texas, California, EU-28) ma poveri di dato Italia-specifico. I
> paper donano il **metodo** (bottom-up UEC, degree-day, quota di carico, peak share);
> i feed italiani (ISTAT, ARERA, Terna, Eurostat CDD) donano il **dato**. Nessuna
> analisi inventata per riempire la tabella.

## Topic framing
Il condizionatore è l'elettrodomestico che cresce più in fretta in Italia ed è il
principale driver della bolletta estiva, ma quasi nessuno ne pubblica il peso in € per
la famiglia tipo. Topic stagionale (estate 2026, ondate di calore + aggiornamenti
tariffe ARERA) con hook evergreen: ogni estate riapre la domanda "quanto mi costa tenere
il fresco?". Spazio per un numero proprietario — €/stagione e % della bolletta estiva —
che oggi nessun outlet italiano calcola con metodo.

## Angle A — "Quanto pesa il condizionatore nella bolletta"
- **Thesis:** il condizionatore è la singola voce che gonfia di più la bolletta estiva
  della famiglia italiana, e il suo peso in € è quantificabile con metodo bottom-up.
- **Headline number (target):** "il condizionatore vale fino al X% della bolletta
  elettrica estiva, ~€Y a stagione per la famiglia tipo" (kWh stimati × tariffa ARERA).
- **Paper basis:** bottom-up end-use / unit energy consumption [#38 Alajmi-Phelan
  Kuwait], pattern di uso e quota AC sul consumo residenziale [#28 Ramapragada India,
  15,1 kWh/giorno estate], scomposizione component-level del carico cooling [#23
  Speake-Wilson US], decomposizione driver cooling EU-28 [#50].
- **Journalist hook:** wallet puro + nazionale — "quanto ti costa il condizionatore
  quest'estate", traducibile in €/famiglia e in totale-Italia.
- **Why authority:** calcolo proprio bottom-up su ISTAT (diffusione + consumi) × ARERA
  (€/kWh) — cifra Italia che nessun comparatore pubblica con metodo trasparente.

## Angle B — "Il caldo che fa saltare la rete: il condizionatore come nuova punta estiva"
- **Thesis:** la domanda di raffrescamento, spinta dal clima, sta rimodellando il picco
  estivo italiano — uno spostamento strutturale, non un'estate eccezionale.
- **Headline number (target):** "ogni ondata di calore aggiunge ~X GW al picco di
  domanda; il raffrescamento è cresciuto +N% in 10 anni" (Terna × gradi-giorno
  raffrescamento).
- **Paper basis:** amplificazione domanda da clima [#49 Nature Comm], impatti climatici
  sui sistemi energetici [#43 Nature Energy], impatto su rete BT della crescita cooling
  [#10], quota AC sul carico di picco 39-53% [#25].
- **Journalist hook:** rischio blackout / infrastruttura nazionale / clima — angolo
  "sistema-paese", non portafoglio.
- **Why authority:** correlazione domanda Terna ↔ gradi-giorno su serie lunga = misura
  propria di sensibilità della rete al caldo.

## 10 unique analyses
Ognuna = feed open × metodo paper-grade = un numero che nessun altro ha. (E/M/H =
difficoltà; H/M/L = pickup top-tier; Feasible = dato presente in `energy_data_sources.md`.)

| # | Analysis | Method | Data feed(s) | Output metric | Diff. | Pickup | Feasible |
|---|----------|--------|--------------|---------------|-------|--------|----------|
| 1 | Peso AC sulla bolletta estiva famiglia tipo | bottom-up end-use (UEC) | ISTAT consumi+diffusione AC × ARERA €/kWh | % bolletta estiva + €/stagione | M | H | yes |
| 2 | "Costo di 1°C in più" — consumo normalizzato sul caldo | degree-day normalization (CDD) | Eurostat CDD `nrg_chdd` + ISTAT consumi | €/famiglia per CDD extra | M | H | yes |
| 3 | Indice papernest del costo del fresco (branded, ricorrente) | composite index | ARERA €/kWh + CDD + profilo AC tipo | indice €/stagione datato | M | H | yes |
| 4 | Consumo nazionale per raffrescamento + crescita decennale | bottom-up + trend/decomposizione | Terna domanda + Eurostat `nrg_bal` + CDD | TWh cooling + % crescita 10 anni | M | H | yes |
| 5 | Quota AC sul picco estivo (giorni di ondata di calore) | event study su heatwave | Terna domanda oraria + temp Copernicus/ARPA | GW extra al picco / % del picco | M | M | yes |
| 6 | Sensibilità domanda ↔ temperatura | regressione/correlazione | Terna domanda + serie temperatura | GW per +1°C oltre soglia | M | M | yes |
| 7 | Italia vs ES/FR/DE: costo del raffrescamento | cross-country normalization | Eurostat `nrg_pc` + `nrg_chdd` | €/famiglia vs vicini | M | M | yes |
| 8 | Vecchio AC vs inverter: risparmio €/anno | bottom-up confronto COP/SCOP | spec apparecchi (COP/SCOP) + ARERA + CDD | €/anno risparmiati | E | M | yes |
| 9 | Crescita strutturale della domanda cooling | structural break / trend su CDD | Eurostat CDD serie lunga + Terna | anno di break / pendenza | H | M | yes |
| 10| Spostare l'AC in fascia oraria: risparmio TOU | load shift / cost (fasce) | ARERA tariffe fasce F1/F2/F3 + profilo AC | €/anno risparmiati shiftando | M | M | yes |

Legend: Diff = Easy/Med/Hard · Pickup = High/Med/Low · Feasible = dato in `energy_data_sources.md`.

## Recommended combo
- **Angle A** (peso in bolletta) + analisi **1, 2, 3, 4** — accoppia l'headline wallet
  (#1 €/stagione + #3 indice ricorrente quotabile) con il rigore che lo difende (#2
  normalizzazione sul caldo, sterilizza l'obiezione "è solo stata un'estate calda") e la
  scala nazionale (#4 TWh-Italia). Pickup massimo, sforzo medio, tutto feasible su dato
  open. #3 è la mossa-firma: un indice datato che i giornalisti possono citare ogni estate.

## Papers harvested (top digest)

| # | Title | Year | Cit. | Venue |
|---|-------|------|------|-------|
| 1 | Quantifying impact of residential space heating electrification on Texas grid | 2021 | 87 | Applied Energy |
| 2 | Cooling seasonal performance of inverter AC using model prediction control for DR | 2021 | 52 | Energy and Buildings |
| 3 | Passive Building Energy Saving: envelope retrofit to reduce cooling (arid) | 2024 | 38 | Sustainability |
| 23 | Component-level analysis of heating and cooling loads in U.S. residential stock | 2023 | 14 | Energy and Buildings |
| 28 | AC load patterns & electricity consumption, residential, tropical India | 2022 | 29 | Energy Inform. |
| 38 | Modeling/forecasting end-use energy consumption, residential Kuwait (bottom-up) | 2020 | 40 | Energies |
| 49 | Amplification of future energy demand growth due to climate change | 2019 | 595 | Nature Communications |
| 50 | Decomposing drivers of residential space cooling energy consumption in EU-28 | 2020 | 27 | Energy and Built Env. |

> Skew geografico: corpus dominato da studi extra-UE su demand-response/picco. Per dato
> Italia → backbone = feed open (ISTAT, ARERA, Terna, Eurostat). I paper sopra valgono
> come **metodo** (#38/#23 bottom-up, #50 decomposizione EU, #28 quota AC, #49 clima).

## Nota metodologica (gap toolkit — per stage-3)
6/10 analisi mappano un metodo già in `methods_toolkit.md` (#2 degree-day, #3 composite
index, #5 event study, #6 correlation, #7 cross-country, #9 structural break). Le analisi
**#1, #4, #8** poggiano su **bottom-up end-use / UEC** e la **#10** su **load-shift TOU**:
metodi paper-grade reali (li eseguono #38 Kuwait, #23 US, #28 India) ma NON ancora
enumerati nel toolkit, tarato sui report price-shock. Non droppate perché feasible +
paper-backed e perché reggono l'angolo richiesto. **Azione consigliata:** aggiungere
"bottom-up end-use (UEC)" come metodo #11 al toolkit dopo questo run.
