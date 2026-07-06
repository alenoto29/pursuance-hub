# Consultant brief — Coppa del Mondo 2026 (consumo energetico per guardarla)

date: 2026-06-02   |   papers harvested: 60 + 35 (due query)   |   data: digest in `coppa-del-mondo/.tmp/papers.md` + `papers2.md`
angle richiesto: quanto si consuma — e quanto costa in bolletta — per guardare i Mondiali.

## 🔒 Grill outcomes (2026-06-02, `grill-with-docs`) — LEGGI PRIMA
Decisioni lockate con Alessandro. **Raffinano/contraddicono** il brief sotto. Pick confermato:
**Angle A + analisi 1, 2, 3, 4, 10.**

1. **Italia ASSENTE ai Mondiali 2026** → framing generico "guardare i Mondiali", NON Italia-centric.
   Hook: *"anche senza azzurri in campo, costa €X agli italiani"* (più controintuitivo).
   Aggregato nazionale = solo livelli senza-Italia (audience più bassa, niente toggle 10M).
2. **Scenario visione (spina dei numeri):** headline = spettatore tipo = **10 partite × 2,25h**
   (gara 1,83h + ~25 min pre/post leggero). Range tabella: occasionale **5** / appassionato **25**.
   "Maratoneta ~50" tagliato (irrealistico senza azzurri + gironi simultanei).
3. **Analisi 3 reframe:** "sovrapprezzo orario USA" → **"mappa delle fasce"**. Direzione ONESTA:
   le partite notturne (cuore fuso USA, kickoff IT 00:00/03:00) cadono in **F3 = fascia più
   economica** → sull'energia costano *meno*, non di più. Vale solo per tariffe a fasce
   (monoraria = orario irrilevante; mostro **entrambe**). Calendario = slot ufficiali FIFA 2026
   → ora IT, tabella-input deterministica (no numeri inventati).
4. **Analisi 4 reframe:** causale → **co-consumo descrittivo "costo del comfort"** (NO claim "la
   partita ha causato l'AC" = over-claim). Due scenari impilati: **solo-TV vs TV+AC** (AC additivo
   solo se acceso). Pricing fascia coerente con #3 (notte = F3). Scala nazionale pesata su
   **% ISTAT diffusione AC** + CDD Eurostat. Finding chiave: **AC ≈ 10× TV**.
5. **Gerarchia headline (contraddice brief):** per-famiglia ≈ **€1–3** → troppo piccolo per titolo.
   Titolo = **AC flip + totale nazionale €milioni** ("d'estate i Mondiali = X mln agli italiani,
   ~80% è condizionatore non TV"). Per-famiglia = dettaglio relatable. **Cross-country (10)** =
   hook esclusivo secondario, rafforzato da Italia-out ("spagnoli qualificati pagano Y% meno").

**Pre-flight deep stage (verificare PRIMA di compute):** ARERA prezzi **F1/F2/F3** (serve F3
notte!) in `work/seo/arera/<date>/` o GME · spec AC (potenza resa + SEER) EU energy-label · calendario
FIFA 2026 kickoff→ora IT · ISTAT diffusione AC + famiglie con TV · Eurostat nrg_pc_204 ultimo semestre.

---

> ⚠️ **Flag corpus (QA gate 4/5).** Semantic Scholar ha risposto `429` su entrambe le
> query → niente tldr e niente paper canonici sul "TV pickup" (i picchi di domanda da
> broadcast, lett. National Grid UK). OpenAlex ha reso molto forecasting domestico
> generico + COVID off-topic. **Method-anchor reali sufficienti** comunque estratti
> (sotto). Le analisi appliance (1, 9, 10) si appoggiano a *bottom-up accounting*
> validato dai paper NILM harvested — famiglia di metodi che il `methods_toolkit.md`
> (oggi price-centric) non lista ancora → vedi Nota a fondo pagina.

## Topic framing
I Mondiali di calcio 2026 (USA/Canada/Messico, 11 giugno–19 luglio) iniziano tra pochi
giorni. Per la prima volta da anni l'host è oltreoceano: **fuso USA = partite italiane
di sera e notte** — e in piena estate, quindi con **condizionatore acceso**. Doppio gancio
da prima pagina: "quanto mi costa guardarli" (portafoglio) + "quanto pesa sulla rete"
(sistema). Nessuno ha ancora messo il numero italiano in bolletta.

## Angle A — "Quanto ti costa guardare i Mondiali" (portafoglio / bottom-up)
- **Thesis:** guardare i Mondiali aggiunge un costo misurabile alla bolletta della
  famiglia italiana — TV + decoder/standby + (essendo estate) condizionatore nelle
  finestre serali/notturne delle partite.
- **Headline number (target):** € a famiglia per l'intero torneo (scenario tifoso medio
  vs hardcore) + totale nazionale. *Da calcolare, non asserito.*
- **Paper basis:** disaggregazione appliance NILM [#21 Wilhelm 2021; #52 Holweger 2019];
  eventi locali come driver di consumo [#15 Bernier 2025]; modellazione domanda su date
  speciali/festivi [#2 Lan 2023].
- **Journalist hook:** wallet + nazionale + twist estivo (AC + orari notturni USA) —
  numero che ogni famiglia capisce.
- **Why authority:** bottom-up trasparente (specifiche EU energy label × ore-partita ×
  prezzo ARERA per fascia), replicabile, con il taglio AC che nessun comunicato ha.

## Angle B — "Il picco dei Mondiali sulla rete" (sistema / sincronizzazione)
- **Thesis:** le partite ad alta audience creano un bump **sincronizzato e misurabile**
  nella domanda elettrica nazionale (il "TV pickup" all'italiana) — e quel picco
  coincidente ha un costo di sistema al prezzo all'ingrosso.
- **Headline number (target):** +MW di picco sincronizzato per partita top + €/evento al
  PUN orario, vs baseline. *Da calcolare.*
- **Paper basis:** causal impact di eventi sulla domanda elettrica [#36 Wakashiro 2022,
  Bayesian structural TS]; sincronizzazione della domanda [#10 Shove 2020; #14 collective
  synchronization 2022]; rassegna peak-demand [#9 Dai 2021]; coincident-peak pricing
  [#1 Zhang 2026].
- **Journalist hook:** "la rete italiana sente i Mondiali" — nazionale, esclusivo (event
  study proprio su dati Terna), niente da nessun'altra parte.
- **Why authority:** event study su Terna ad alta risoluzione + controfattuale =
  spina scientifica, superficie leggibile.

**A ≠ B:** A è micro/portafoglio bottom-up per famiglia; B è macro/rete event-study sul
carico aggregato. Tesi, metodo, feed-principale e metrica diversi.

## 10 analisi uniche
Ognuna = feed open × metodo paper-grade = un numero che nessun altro ha.

| # | Analisi | Metodo | Feed | Output metric | Diff. | Pickup | Feasible |
|---|---------|--------|------|---------------|-------|--------|----------|
| 1 | Costo TV per partita per famiglia | Bottom-up appliance accounting (NILM-validated) | EU energy-label TV specs (W per classe) + ARERA tariffe | €/partita/famiglia per taglia TV | E | M | yes |
| 2 | **Costo intero torneo per famiglia** (tifoso medio vs hardcore) | Composite index (Indice papernest costo-Mondiali) | Calendario FIFA (n partite) + ARERA + PUN per fascia | €/torneo/famiglia (range) + totale nazionale | E | **H** | yes |
| 3 | **Mappa fasce orarie**: dove cadono le partite (F1/F2/F3) — *reframe, vedi 🔒#3* | Decomposizione prezzo per fascia | Calendario FIFA (kickoff ora IT) + ARERA fasce F1/F2/F3 + PUN orario GME | % partite per fascia + €/kWh; night USA = F3 (più economica), solo tariffe a fasce | M | **H** | yes |
| 4 | **Costo del comfort**: AC che gira durante le ore-partita (co-consumo) — *reframe, vedi 🔒#4* | Degree-day normalization (toolkit #8) + co-consumo descrittivo | Eurostat CDD `nrg_chdd` + ISTAT diffusione AC + specs AC | €/famiglia AC durante visione (solo-TV vs TV+AC); AC ≈ 10× TV | M | **H** | yes |
| 5 | **Picco di domanda sincronizzato sulle partite top** | Event study / Bayesian structural TS (toolkit #1; paper #36) | Terna demand 15-min/orario + calendario partite | +MW di picco sincronizzato per partita top vs baseline | H | **H** | yes |
| 6 | Costo di sistema del picco Mondiali | Event study × prezzo | Terna demand + GME PUN orario | €/evento e €/torneo (wholesale) del bump | M | M | yes |
| 7 | Micro-surge all'intervallo (il "kettle" italiano) | Event study intra-day | Terna ad alta risoluzione (15-min) attorno al 45'/fischio finale | ampiezza del salto domanda all'intervallo | H | M | yes* |
| 8 | Quota TV sul consumo domestico nella finestra-partita | NILM disaggregation (paper #21, #52) | ISTAT consumi + profili NILM pubblici | % del carico serale = intrattenimento TV durante i Mondiali | M | M | yes* |
| 9 | Streaming vs TV: costo del dispositivo di visione | Bottom-up comparison | EU energy-label specs per device (TV 65" vs smartphone/tablet/laptop) | €/partita per device ("4K su TV grande = Nx vs smartphone") | E | M | yes |
| 10 | **Cross-country: guardare i Mondiali in Italia vs ES/FR/DE** | Cross-country normalization (toolkit #10) | Eurostat `nrg_pc_204` (prezzi famiglia) | €/torneo per famiglia per paese ("X% più degli spagnoli") | E | **H** | yes |

Legenda: Diff = difficoltà (E/M/H), Pickup = appeal top-tier (H/M/L), Feasible = feed
realmente in `energy_data_sources.md`. `yes*` = feasible ma dipende dalla granularità
15-min Terna effettivamente pubblicata / da stima su profili pubblici → verificare in
pre-flight, altrimenti declassare.

## Recommended combo
- **Angle A + analisi 1, 2, 3, 4, 10** (pick confermato, post-grill). Headline NON è il
  per-famiglia (troppo piccolo, ≈€1–3) ma l'**AC flip + totale nazionale €milioni** (vedi
  🔒#5). Struttura: (1) costo TV per partita = base relatable · (2) costo torneo per
  famiglia = dettaglio · (3) mappa fasce = twist "notte USA in F3" · (4) costo del comfort
  AC = il finding controintuitivo "paghi un condizionatore non una TV" · (10) cross-country
  = hook esclusivo ("spagnoli qualificati pagano meno per guardarne di più").
- **Se c'è tempo per un secondo pezzo** → Angle B (analisi 5 + 6): l'event study su Terna
  è il colpo d'autorità "rete", ma è Hard e va in pre-flight per granularità dati.

## Papers harvested (top rilevanti — tracciabilità)
> Solo i paper *davvero* attinenti all'angolo energia/eventi/appliance. Il resto del
> corpus (60+35) era forecasting domestico generico o COVID/social-protection off-topic
> — escluso a ragione, non citato.

| # | Titolo | Anno | Fonte | Uso |
|---|--------|------|-------|-----|
| 36 | Causal impact of severe events on electricity demand: COVID-19 in Japan (Wakashiro) | 2022 | arXiv 2206.02122 | metodo event→domanda (Bayesian structural TS) — Angle B |
| 15 | Leveraging External Factors in Household-Level Consumption Forecasting (Bernier et al.) | 2025 | arXiv 2506.14472 | eventi locali come driver di consumo — Angle A |
| 21 | Smart Meter NILM for Human Activity Recognition (Wilhelm & Kasbauer) | 2021 | Sensors | disaggregazione/rilevamento appliance — A (1,8) |
| 52 | Unsupervised disaggregation of low-sampling-rate consumption (Holweger et al.) | 2019 | arXiv 1908.10713 | quota energia per categoria appliance — A (8) |
| 2 | Daily Consumption Forecasting w/ Piecewise Linear + Dilated CNN (Lan et al.) | 2023 | arXiv 2310.15204 | domanda su date speciali/festivi — A |
| 10 | Conceptualising flexibility: time & society in the energy sector (Blue, Shove, Forman) | 2020 | Time & Society | sincronizzazione sociale della domanda — B |
| 14 | Collective effects and synchronization of demand in DR | 2022 | arXiv | sincronizzazione domanda — B (5) |
| 9 | Electrical peak demand forecasting — A review (Dai, Meng, Dai) | 2021 | arXiv 2108.01393 | metodi peak-demand — B |
| 1 | Modeling Coincident Peak Pricing in Electricity Markets (Zhang et al.) | 2026 | arXiv 2605.16794 | costo del picco coincidente — B (6) |
| 49 | Are French Football Fans Sensitive to Outcome Uncertainty (Arrondel & Duhautois) | 2020 | Economie et Statistique | driver di audience (tangenziale) |

---

## Note per lo stage-3 (report writer) e per la skill
- **Toolkit gap (feedback loop):** le analisi 1/9 (e in parte 8) usano *bottom-up
  appliance accounting* — feed reale (EU energy label + ARERA) ma metodo non nel
  `methods_toolkit.md`, che è price-centric. È legittimo (validato dai paper NILM
  harvested), ma andrebbe aggiunto al toolkit come voce "bottom-up appliance accounting"
  prima di altri report appliance (condizionatori, Mondiali...). → candidato Gotcha update.
- **Calendario FIFA = input event-date**, non un energy feed: serve solo a datare le
  finestre (come gli event dates nell'event study). I numeri vengono da Terna/PUN/ARERA.
- **MAI inventare:** tutti gli output sopra sono *target da calcolare*. Italia
  qualificata o no NON asserito — il framing regge a prescindere dalla partecipazione
  azzurra.
- **Pre-flight stage-3:** verificare granularità 15-min Terna (analisi 5/7) e che lo
  snapshot ARERA fasce sia in `work/seo/arera/<date>/` — altrimenti declassare 5/7.
