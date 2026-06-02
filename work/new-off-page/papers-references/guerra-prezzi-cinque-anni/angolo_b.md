# Angolo B — Cinque anni sotto pressione: il costo cumulato della guerra-energia per le famiglie italiane

**date:** 2026-06-02  |  **numeri da:** compute_guerra.py (GME/ARERA)  |  **metodologia:** modello pass-through ARERA, baseline 2019, 26,3 mln famiglie ISTAT

---

## 1. La tesi: non un ciclo, una rottura strutturale

La letteratura economica distingue tra shock temporanei — perturbazioni che si dissolvono in mean-reversion — e shock strutturali, che spostano in modo permanente il regime di un sistema di prezzi. La crisi energetica 2021-2024 appartiene alla seconda categoria.

**Il PUN (Prezzo Unico Nazionale) nel 2019 era 52,3 €/MWh.** Nel 2024, dopo quattro anni e tre episodi di rientro, era ancora a 108,5 €/MWh — il 107% in più del baseline. Non si tratta di un ciclo che si è chiuso: il floor del mercato elettrico italiano si è alzato strutturalmente.

| Anno | PUN (€/MWh) | Variazione vs 2019 | Multiplo vs 2019 |
|------|-------------|-------------------|-----------------|
| 2018 | 61,3        | +17%              | 1,17×           |
| 2019 | **52,3**    | baseline          | **1,00×**       |
| 2020 | 38,9        | −26%              | 0,74×           |
| 2021 | 125,1       | +139%             | 2,39×           |
| 2022 | 302,9       | +479%             | **5,79×**       |
| 2023 | 128,1       | +145%             | 2,45×           |
| 2024 | 108,5       | +107%             | 2,07×           |

*Fonte: GME Annuario Statistico Mercato Elettrico. Calcoli: compute_guerra.py.*

Tre osservazioni strutturali emergono dalla serie:

**Prima.** Il 2020 è un outlier verso il basso (PUN = 38,9 €/MWh), non verso l'alto — l'effetto COVID ha compresso la domanda industriale e abbassato il prezzo sotto il baseline prebellico. Questo rende il 2019 il punto di riferimento corretto: è il "normale" pre-distorsione, né gonfiato né deflazionato da eventi eccezionali.

**Seconda.** Il rientro dal picco 2022 (302,9 €/MWh) non ha prodotto mean-reversion. Il PUN 2023 (128,1 €/MWh) è quasi il doppio del baseline; il PUN 2024 (108,5 €/MWh) rimane il doppio del baseline. La traiettoria è discendente ma converge verso un nuovo floor significativamente superiore al 2019. [DA CALCOLARE: test formale Bai-Perron structural break su serie GME giornaliera per data e significatività del break point — ipotesi forte: break primario in Feb 2022.]

**Terza.** Il gas (PSV) ha mostrato dinamiche ancora più estreme. Il PSV 2019 era 15,3 €/MWh; nel 2022 aveva raggiunto 124,8 €/MWh (8,16× il baseline). Nel 2024 era ancora a 34,1 €/MWh (2,23× il baseline). La volatilità del gas è strutturalmente maggiore di quella dell'elettricità, ma — attraverso il meccanismo di price-setting — il gas trasmette il suo regime di volatilità al mercato elettrico.

**Perché questo è diverso dagli shock passati.** Il PUN italiano ha già attraversato episodi di volatilità: il caldo estremo del 2003, la crisi finanziaria del 2008-2009, il freeze post-2011. Ma in tutti questi episodi il livello di prezzo si è riportato entro 12-18 mesi in prossimità del punto di partenza. La crisi 2021-2024 è diversa per tre ragioni strutturali: (i) la fonte primaria dello shock — il gas russo come spina dorsale del sistema energetico europeo — non è più disponibile in modo strutturale dopo il sabotaggio dei Nord Stream (settembre 2022) e le sanzioni successive; (ii) la transizione verso fonti alternative (LNG, rinnovabili, interconnessioni) richiede anni di investimento, non trimestri; (iii) il mercato elettrico marginale europeo continua a prezzare al costo del gas come fonte marginale, con solo modifiche graduali alla marginal pricing rule.

---

## 2. La struttura della bolletta — come il PUN entra in casa

Per comprendere il meccanismo di trasmissione dalla crisi wholesale alla famiglia tipo, è necessario decomporre la bolletta elettrica nella sua anatomia tariffaria.

### 2.1 Anatomia della bolletta ARERA

La bolletta elettrica per un cliente domestico in regime di Tutela/Maggior Tutela (poi Servizio a Tutele Graduali) è strutturata in tre macro-componenti:

1. **Componente energia (PUN-linked):** il costo della materia prima elettrica. Include la quota energia pura più la dispacciamento. È la componente che varia con il PUN wholesale.
2. **Componenti rete e misura:** trasporto sulla rete di distribuzione, trasmissione, misura. Sono regolate da ARERA con aggiornamenti periodici, sostanzialmente invarianti nel breve periodo.
3. **Oneri di sistema e imposte:** accisa sull'energia, IVA al 10%, oneri generali di sistema (componenti A, UC, MCT ecc.), contributi rinnovabili. In parte variabili (IVA si applica sull'intero bill) ma strutturalmente fisse per periodo tariffario.

Il modello aggregato validato ARERA (maggio 2026) colloca le **componenti fisse** (rete + oneri + tasse, esclusa la materia prima) a **~195 €/MWh** per la famiglia tipo. Questo valore è stabile nel medio periodo e funziona come "pavimento" fisso della bolletta, indipendente dal prezzo wholesale.

### 2.2 La funzione di bolletta

Per un cliente tipo da 2.700 kWh/anno (benchmark ARERA), la bolletta annuale è:

```
Bolletta (€/anno) = (PUN + Fissi) / 1000 × Consumo_kWh
                  = (PUN + 195) / 1000 × 2700
```

Questa formula è lineare nel PUN: ogni variazione di 10 €/MWh nel prezzo wholesale si traduce in 27 € di variazione nella bolletta annuale della famiglia tipo.

### 2.3 L'inversione strutturale delle proporzioni

La crisi ha prodotto un cambiamento qualitativo nella struttura relativa della bolletta, non solo un aumento quantitativo. Il punto è rilevante per capire l'**esposizione futura** della famiglia al rischio energetico.

| Anno | PUN (€/MWh) | Fissi (€/MWh) | PUN% del bill |
|------|-------------|---------------|----------------|
| 2018 | 61,3        | 195,0         | 24%            |
| 2019 | 52,3        | 195,0         | **21%**        |
| 2020 | 38,9        | 195,0         | 17%            |
| 2021 | 125,1       | 195,0         | 39%            |
| 2022 | 302,9       | 195,0         | **61%**        |
| 2023 | 128,1       | 195,0         | 40%            |
| 2024 | 108,5       | 195,0         | 36%            |

*Calcolo: PUN / (PUN + 195) × 100. Fissi validati ARERA mag 2026.*

**Il risultato è rilevante.** Nel 2019, la componente energia rappresentava solo il **21% della bolletta** — una quota minoritaria. Il grosso (79%) era fisso e impermeabile alle oscillazioni wholesale. Questo conferiva alla bolletta domestica una stabilità strutturale: il PUN poteva variare del 30% senza che la bolletta si muovesse proporzionalmente.

Nel **2022, la proporzione si è invertita**: il 61% della bolletta era determinato dal PUN. Il rischio wholesale era diventato dominante. Una famiglia italiana nel 2022 era esposta al mercato all'ingrosso molto più di quanto non lo fosse nel 2019 — non perché avesse scelto di esporsi, ma perché la struttura tariffaria invariante aveva amplificato lo shock relativo.

Nel **2024, la quota PUN si è stabilizzata al 36%** — ancora quasi il doppio della quota 2019. Il nuovo "normale" è una famiglia strutturalmente più esposta al rischio wholesale rispetto all'era pre-crisi. Questa implicazione — più che il numero assoluto di bolletta — è il legato strutturale della crisi 2021-2024.

---

## 3. Il modello "guerra-tax" — metodologia passo per passo

### 3.1 Definizione operativa

La **guerra-tax** è definita come il costo incrementale annuale per la famiglia tipo rispetto a un baseline pre-crisi, attribuibile alla sequenza di shock geopolitici 2021-2024. Operativamente:

```
Guerra-Tax(t) = [Bolletta(t) − Bolletta(2019)] in €/famiglia/anno
```

dove:

```
Bolletta(t) = (PUN_t + 195) / 1000 × 2700
Bolletta(2019) = (52,3 + 195) / 1000 × 2700 = 668 €/anno
```

### 3.2 Assunzioni del modello

**A1. Baseline:** Anno 2019 come anno di riferimento "normale" pre-crisi. Il 2018 non è adatto (PUN = 61,3 €/MWh, già sopra la media decennale); il 2020 non è adatto (PUN = 38,9 €/MWh, distorto dal crollo COVID-19 della domanda).

**A2. Pass-through completo:** Il modello assume che le variazioni del PUN wholesale si trasferiscano integralmente in bolletta con lag trimestrale (meccanismo ARERA di aggiornamento prezzi Mercato Tutelato). Questa assunzione è conservativa verso il basso: in realtà il meccanismo ARERA di smoothing può temporaneamente attenuare i picchi, ma sul medio periodo il pass-through è completo o quasi completo. Pagano & Giorgianni (2025, arXiv) documentano empiricamente effetti persistenti dei gas supply shock sui prezzi delle imprese italiane tramite IV-VAR; il meccanismo household è analogo e strutturalmente più diretto.

**A3. Consumo fisso:** Il consumo tipo è mantenuto a 2.700 kWh/anno (ARERA cliente tipo). In realtà, le famiglie hanno verosimilmente ridotto i consumi in risposta ai prezzi elevati (price elasticity demand-side), il che significherebbe che il costo reale per famiglia è inferiore a quanto stimato dal modello. Il modello fornisce quindi un **upper bound** del costo energetico, ma non tiene conto del costo del rationing (discomfort, rinuncia a servizi energetici).

**A4. Fissi costanti:** Le componenti fisse (195 €/MWh) sono trattate come invarianti nel periodo. In realtà ARERA ha introdotto modifiche agli oneri di sistema (in particolare, lo sgonfiamento di alcune voci A) durante il picco di crisi, nonché sospensione temporanea di alcuni oneri nel 2022-2023, che hanno parzialmente ammortizzato il picco. Il modello non tiene conto di questi interventi, il che produce una leggera sovrastima della bolletta effettiva nel 2022.

### 3.3 Limiti espliciti

- Il modello non distingue per tipo di contratto (Mercato Libero vs. Tutelato/STG). Le famiglie nel Mercato Libero con contratti a prezzo variabile hanno avuto un'esposizione più diretta; quelle con contratti a prezzo fisso pluriennale hanno avuto un'esposizione più attenuata nel breve ma spesso maggiori rincari al rinnovo.
- La guerra-tax è calcolata come media sulla distribuzione della domanda. Le famiglie a consumo superiore alla media (ad es. riscaldamento elettrico) hanno pagato un costo proporzionalmente maggiore.
- Il counterfactual "bolletta al 2019" non è osservabile: anche senza la crisi geopolitica, altri fattori (transizione energetica, inflazione dei costi regolati, variazioni della domanda) avrebbero modificato la bolletta rispetto al 2019. La guerra-tax è quindi un costo residuo rispetto al baseline, non un costo assoluto attribuibile esclusivamente alla guerra.

---

## 4. La guerra-tax anno per anno (2021-2024)

### 4.1 Serie completa

| Anno | PUN (€/MWh) | PSV (€/MWh) | Bolletta (€/fam/anno) | ΔBolletta vs 2019 (€/fam) | Guerra-tax nazionale (mld €) |
|------|-------------|-------------|-----------------------|--------------------------|------------------------------|
| 2018 | 61,3        | 25,1        | 692                   | +24                      | —                            |
| 2019 | 52,3        | 15,3        | **668**               | **0** (baseline)         | 0                            |
| 2020 | 38,9        | 9,0         | 631                   | −37                      | —                            |
| 2021 | 125,1       | 47,4        | 864                   | +197                     | 5,18                         |
| 2022 | 302,9       | 124,8       | **1.344**             | **+677**                 | **17,81**                    |
| 2023 | 128,1       | 40,9        | 872                   | +205                     | 5,39                         |
| 2024 | 108,5       | 34,1        | 819                   | +152                     | 4,00                         |

*Fonte PUN/PSV: GME. Bolletta calcolata con modello ARERA (PUN+195)/1000×2700. Guerra-tax nazionale: ΔBolletta × 26,3 mln famiglie ISTAT. Calcoli: compute_guerra.py.*

### 4.2 Analisi anno per anno

**2021 — Il primo shock (+€197/famiglia, 5,18 mld €).**
Il 2021 è il primo anno della crisi: il PUN balza da 38,9 €/MWh (2020) a 125,1 €/MWh (+221,6% YoY). Il driver è duplice: la ripresa della domanda post-lockdown COVID (demand rebound globale) e — nella seconda metà dell'anno — la stretta strategica di Gazprom sulle forniture di gas, che riduce le iniezioni negli stoccaggi europei in vista dell'inverno. Il PSV segue con maggiore forza (+426,7% YoY, da 9,0 a 47,4 €/MWh), confermando che il segnale primario viene dal gas.

A settembre 2021, la guerra non è ancora iniziata — ma il meccanismo è già attivato. L'ampiezza dello shock (+€197/famiglia) è comparabile, in termini assoluti, a molti dei rincari visti in precedenza, ma la velocità è inedita: il PUN è quasi raddoppiato in pochi mesi.

**2022 — L'anno dell'invasione (+€677/famiglia, 17,81 mld €).**
Il 2022 è l'anno del picco: PUN a 302,9 €/MWh in media annuale, ma questa media nasconde una distribuzione fortemente asimmetrica. Il Q3 2022 ha visto un PUN trimestrale di 491 €/MWh — annualizzato, questo implica una bolletta ipotetica di **€1.852/anno**, quasi tre volte il baseline 2019. Il mese di punta (agosto 2022) ha registrato un PUN mensile di circa 543 €/MWh — il massimo storico nella storia del mercato elettrico italiano.

Il PSV nel 2022 raggiunge 124,8 €/MWh (8,16× il baseline 2019). La correlazione PUN-PSV su medie annuali è r = 0,9937: le due serie si muovono quasi in lockstep, con il gas che anticipa o conduce e l'elettricità che segue con minimo lag.

La guerra-tax 2022 di **17,81 miliardi di euro** è il numero più rilevante dell'intera analisi: in un solo anno, le famiglie italiane hanno pagato quasi 18 miliardi di euro in più rispetto al baseline pre-crisi, direttamente a causa della crisi geopolitica gas-dipendente. Per riferimento, il PNRR Italia ammonta a 191,5 miliardi su 5 anni — la guerra-tax 2022 da sola equivale a circa il 9% del totale PNRR.

**2023 — Il rimbalzo parziale (+€205/famiglia, 5,39 mld €).**
Il 2023 porta un rientro dal picco. Il PUN scende a 128,1 €/MWh (−57,7% YoY) — il calo più rapido nella serie. Le ragioni: (a) la diversificazione delle forniture di gas (Norvegia, LNG, TAP/TANAP, Marocco) avanza rapidamente; (b) la domanda industriale si contrae in risposta ai prezzi elevati; (c) stoccaggi europei a livelli record per l'estate 2023 dopo la gestione di crisi del 2022. Anche il PSV arretra a 40,9 €/MWh.

Tuttavia, la guerra-tax rimane positiva e sostanziosa: **+€205/famiglia**. Il PUN 2023 è ancora 2,45 volte il baseline 2019. Il rientro è reale, ma non completo. La bolletta 2023 (€872) è quasi identica a quella 2021 (€864): non si è fatto ritorno alla normalità pre-crisi, si è solo rientrati dal picco più estremo.

**2024 — La stabilizzazione al nuovo floor (+€152/famiglia, 4,00 mld €).**
Il 2024 consolida il plateau: PUN a 108,5 €/MWh (−15,3% YoY), PSV a 34,1 €/MWh (−16,6% YoY). I ribassi continuano ma il ritmo di discesa rallenta. La guerra-tax 2024 è la più bassa del quadriennio (€152/famiglia), ma rimane positiva: il mercato non è tornato al baseline.

**Il segnale macro del 2024 è la convergenza.** PUN e PSV sembrano stabilizzarsi in un range 100-130 €/MWh e 30-45 €/MWh rispettivamente — circa il doppio del baseline 2019 in entrambi i casi. Questo è il "nuovo floor": un livello di prezzi strutturalmente più alto, che riflette il repricing permanente del rischio geopolitico energetico post-2022.

### 4.3 Intensità temporale della crisi

| Fase | Periodo | Carattere | PUN range (€/MWh) | Guerra-tax annua typ. (mld €) |
|------|---------|----------|-------------------|-------------------------------|
| Pre-crisi | 2018-2020 | Normale + COVID dip | 39-61 | — |
| Primo shock | H2 2021 | Supply squeeze pre-war | 100-150 | ~5 |
| Picco acuto | Q1-Q3 2022 | Guerra + sanzioni | 200-543 | ~18 |
| Rientro | Q4 2022 – 2023 | Diversificazione | 100-250 | 5-6 |
| Nuovo floor | 2024-oggi | Stabilizzazione alta | 95-120 | 4 |

---

## 5. Il costo cumulato: €1.231 per famiglia, €32 miliardi per l'Italia

### 5.1 Il numero

**Guerra-tax cumulata 2021-2024:**
- Per famiglia tipo: **€1.231**
- Per il sistema Italia (26,3 mln famiglie, ISTAT): **€32,38 miliardi**

Questa cifra è la somma algebrica di quattro anni di over-costo rispetto al baseline 2019:
- 2021: 197 + 677 + 205 + 152 = **1.231 €/famiglia**
- 2021: 5,18 + 17,81 + 5,39 + 4,00 = **32,38 mld €/Italia**

Il calcolo assume, conservativamente, che il baseline rimanga a 668 €/anno (bolletta 2019). Se si utilizzasse come baseline la traiettoria tendenziale "senza crisi" — che avrebbe probabilmente portato la bolletta a scendere verso 600-650 €/anno con la crescita delle rinnovabili — l'impatto cumulato sarebbe leggermente superiore.

### 5.2 Distribuzione temporale dell'impatto

| Anno | Guerra-tax/fam (€) | % del totale cumulato | Guerra-tax nazionale (mld €) |
|------|--------------------|-----------------------|------------------------------|
| 2021 | 197               | 16%                   | 5,18                         |
| 2022 | **677**           | **55%**               | **17,81**                    |
| 2023 | 205               | 17%                   | 5,39                         |
| 2024 | 152               | 12%                   | 4,00                         |
| **Totale** | **1.231** | **100%** | **32,38** |

L'asimmetria è netta: il **2022 da solo genera il 55% del costo cumulato**. Questo riflette l'eccezionale concentrazione dello shock nel periodo febbraio-settembre 2022. Un policy analista potrebbe sostenere che, se la risposta europea fosse stata più rapida nell'estate 2022, il costo complessivo del quadriennio si sarebbe ridotto di oltre il 40%.

### 5.3 Confronto con interventi statali

Il governo italiano ha varato diversi interventi di sostegno energetico tra 2021 e 2024:

- **Azzeramento oneri di sistema:** sospensione temporanea delle componenti A2 e A3 (rinnovabili, cogenerazione) per ridurre la bolletta. Quantificazione stimata: 2-4 mld € di minori entrate/anno per il sistema.
- **Credito d'imposta energia imprese:** principalmente rivolto alle imprese energivore, non alle famiglie.
- **Bonus sociale potenziato:** ampliamento dei beneficiari e aumento del valore. La misura più diretta per le famiglie a basso reddito.
- **Decreto Aiuti e successivi:** pacchetti fiscali con varie misure di contenimento costi.

Il confronto preciso tra guerra-tax cumulata (32,38 mld €) e interventi statali richiederebbe un'analisi di finanza pubblica dedicata, che esulareleva dall'obiettivo di questo documento. Si nota, tuttavia, che la magnitudine degli interventi — tipicamente qualche miliardo per trimestre — è sistematicamente inferiore alla guerra-tax dello stesso periodo, con la parziale eccezione del 2022, quando gli interventi sono stati particolarmente sostenuti.

### 5.4 Chi ha pagato di più

Il modello presenta una media: la famiglia tipo da 2.700 kWh. Nella realtà, la distribuzione dell'impatto è non uniforme:

**Maggiore esposizione:**
- Famiglie con riscaldamento elettrico (consumi 4.000-8.000 kWh/anno): guerra-tax proporzionalmente 1,5-3× la media
- Famiglie in edifici a bassa efficienza (classe G-F-E): costi di riscaldamento non diversificabili, impatto pieno
- Famiglie con contratti Mercato Libero a prezzo variabile: esposizione diretta alle fluttuazioni mensili del PUN

**Minore esposizione:**
- Famiglie con contratti Mercato Libero a prezzo fisso pluriennale: protezione temporanea, ma solitamente con rincari al rinnovo
- Beneficiari del bonus sociale: compensazione parziale tramite credito bolletta
- Famiglie con produzione fotovoltaica in autoconsumo: parzialmente isolate dalla volatilità wholesale, con riduzione del net consumption

---

## 6. Il pass-through: come e quanto velocemente arriva in bolletta

### 6.1 Il meccanismo ARERA di aggiornamento prezzi

Il sistema di tutela italiano prevede un aggiornamento trimestrale della componente energia da parte di ARERA. Il meccanismo operativo:

1. ARERA calcola il prezzo di riferimento della componente energia per il trimestre successivo basandosi sui prezzi forward dei mercati wholesale (PUN a termine).
2. L'aggiornamento viene pubblicato prima dell'inizio del trimestre (tipicamente a fine mese precedente).
3. Il nuovo prezzo è applicato in bolletta dal primo giorno del trimestre.

Il lag strutturale del sistema è quindi di **circa 1-3 mesi** dal movimento wholesale alla bolletta retail (trimestrale con forward pricing). In pratica, uno shock che emerge nel mercato spot in gennaio verrà riflesso nella bolletta del trimestre successivo, con un'attenuazione se il forward pricing prevede un rientro.

### 6.2 Evidenza empirica: Pagano & Giorgianni (2025)

Pagano & Giorgianni (2025, arXiv) analizzano l'impatto dei gas supply shock sui prezzi delle imprese italiane tramite un modello IV-VAR su dati 2021-2024. I principali risultati rilevanti:

- I **gas supply shock trasmettono in modo persistente** ai prezzi dell'energia per le imprese italiane, con effetti che si esauriscono gradualmente nell'arco di 4-8 trimestri — non in 1-2 trimestri come ci si aspetterebbe da un meccanismo di pass-through puramente meccanico.
- Il meccanismo identificato include sia **canali diretti** (prezzo materia prima → costo energia) sia **canali indiretti** (aumenti dei costi di trasporto + input intermedi + anticipazioni inflattive).
- Questo suggerisce che il **pass-through per le famiglie** — più diretto, senza i canali indiretti di supply chain — abbia un lag più breve ma probabilmente meno persistente.

*Nota metodologica: Pagano & Giorgianni (2025) si concentra sulle imprese, non sulle famiglie. Per un'analisi rigorosa del pass-through household, sarebbe necessaria una stima separata su serie ARERA retail mensili vs PUN mensile. [DA CALCOLARE: ECM (Error Correction Model) su ARERA retail mensile vs PUN mensile 2018-2024, stima del coefficiente di pass-through e del lag mediano.]*

### 6.3 Il nexus gas-elettricità come amplificatore

Zakeri et al. (2023, Energy Reports) quantificano il meccanismo strutturale: il gas naturale è il marginal setter del prezzo dell'elettricità europeo nel **58% delle ore** (periodo pre-crisi). In Italia, storicamente gas-dipendente (quota gas nella generazione ~40-45% pre-crisi), questa proporzione è strutturalmente superiore alla media europea.

Il meccanismo è il seguente: i CCGT (cicli combinati a gas) sono spesso le unità marginali nel merit order. Il loro costo variabile è dominato dal costo del combustibile (gas). Quando il prezzo del gas sale, il costo marginale del CCGT sale, e — nel sistema di prezzi marginali uniforme dell'European Market Coupling — l'intero prezzo dell'elettricità converge verso il nuovo costo marginale del gas.

La correlazione r = 0,9937 tra PUN e PSV annuali (2018-2024) è la conferma numerica di questo meccanismo: le due serie si muovono quasi perfettamente in sincronia. La causalità è unidirezionale: gas → elettricità (non viceversa), e il pass-through è quasi completo nell'arco del trimestre.

**Implicazione politica:** ridurre l'esposizione della bolletta elettrica italiana agli shock del gas non è possibile tramite aggiustamenti regolatori, ma solo tramite (a) riduzione della quota gas nel mix di generazione (rinnovabili + nucleare/importazioni) e/o (b) riforme strutturali al meccanismo di marginal pricing europeo. La traiettoria delle rinnovabili in Italia è positiva (solare aggiuntivo 5-6 GW/anno dal 2023), ma il rebalancing del mix richiede un orizzonte decennale, non triennale.

---

## 7. La struttura del bill è cambiata per sempre?

### 7.1 La traiettoria della quota PUN

| Anno | PUN (€/MWh) | Quota PUN nel bill | Fascia |
|------|-------------|---------------------|--------|
| 2018 | 61,3        | 24%                 | Pre-crisi alta |
| 2019 | 52,3        | **21%** ← baseline | Pre-crisi normale |
| 2020 | 38,9        | 17%                 | COVID dip |
| 2021 | 125,1       | 39%                 | Prima transizione |
| 2022 | 302,9       | **61%** ← picco    | Crisi acuta |
| 2023 | 128,1       | 40%                 | Rientro parziale |
| 2024 | 108,5       | **36%** ← nuovo floor | Stabilizzazione |

*Quota PUN = PUN / (PUN + 195) × 100. Fissi = 195 €/MWh (ARERA mag 2026).*

### 7.2 Il "nuovo normale"

Con PUN 2024 a 108,5 €/MWh e proiezioni conservative per il 2025 nello stesso range, la quota PUN si stabilizza intorno al **35-38% della bolletta**. Questo è circa il doppio della quota pre-crisi (21%).

Il significato pratico: una famiglia italiana del 2024 è **1,7-1,8 volte più esposta alle oscillazioni del mercato wholesale** rispetto alla famiglia italiana del 2019, a parità di contratto. Questo non è un effetto della scelta contrattuale individuale, ma della struttura tariffaria ereditata dalla crisi.

La componente fissa (195 €/MWh) è rimasta nominalmente invariata, ma il suo peso relativo si è ridotto da 79% a 64% della bolletta. In altri termini: la "protezione naturale" che la struttura tariffaria conferiva alla famiglia tipo si è erosa significativamente.

### 7.3 Tre scenari futuri

**Scenario 1 — Convergenza lenta (base case).**
Il PUN rientra gradualmente verso 80-90 €/MWh entro 2026-2027, tracinato dall'aggiunta di capacità rinnovabile (solare + aggiustamento termico) e dalla domanda industriale ancora depressa. La quota PUN nella bolletta scende verso 29-32% — ancora superiore al baseline 2019, ma non drammaticamente. La guerra-tax annua converge verso 50-100 €/famiglia.

**Scenario 2 — Nuovo shock geopolitico.**
Un ulteriore shock al fornitore di gas (escalation Iran, blocco LNG, disruption Norvegia) riporta il PSV a 60-80 €/MWh e il PUN a 150-200 €/MWh. La quota PUN nella bolletta torna al 43-51%. Data la maggiore quota PUN di partenza (36% vs. 21% pre-crisi), l'elasticità del costo per la famiglia a questo shock è **strutturalmente maggiore** di quanto non fosse nel 2019.

**Scenario 3 — Accelerazione rinnovabili + price reform.**
Addizione massiva di rinnovabili + riforma del marginal pricing europeo (cap per generatori infra-marginali, ormai in discussione a Bruxelles) → PUN si disaccoppia parzialmente dal gas → la quota PUN nella bolletta ritorna strutturalmente verso 25-30%. Questo è lo scenario che avrebbe il maggiore impatto strutturale sulla stabilità del bill retail, ma richiede riforme regolamentari EU e orizzonti di investimento 2027-2030.

### 7.4 L'assicurazione rinnovabili

Zakeri et al. (2023) quantificano l'"insurance value" delle rinnovabili: ogni GW di solare/eolico aggiuntivo riduce strutturalmente l'esposizione della bolletta al gas. Fosse et al. (2025, Nature Energy) stimano un β-sensitivity: per ogni €/MWh di variazione del gas, le bollette dei mercati con alta quota rinnovabile si muovono di meno. L'Italia, con la sua dotazione solare, ha un potenziale di "auto-assicurazione" significativo — a condizione che il ritmo di permitting e installazione acceleri rispetto agli anni 2020-2022.

Il punto non è banale: la guerra-tax 2021-2024 di €1.231/famiglia è, in parte, il costo di non aver diversificato abbastanza in anticipo. Le famiglie che hanno installato impianti fotovoltaici con storage prima del 2021 hanno sostenuto una guerra-tax molto inferiore alla media.

---

## 8. Counterfactual narrativo: "senza i 7 shock"

### 8.1 Premessa metodologica

Un counterfactual formale — tipicamente basato su synthetic control (Abadie & Gardeazabal 2003) con donor pool di paesi europei comparabili — richiederebbe dati giornalieri da ENTSO-E Transparency Platform per Austria, Svizzera, Francia, Spagna come controlli. [DA CALCOLARE: synthetic control richiede prezzi giornalieri comparatori (AT, CH, FR da ENTSO-E API). Token ENTSO-E disponibile su portale europeo, registrazione gratuita.]

Quello che segue è un **counterfactual analitico basato sui numeri disponibili**: un ragionamento fondato sui dati della serie storica, non un'inferenza statistica formale.

### 8.2 La sequenza causale dei 7 shock

Per costruire il counterfactual, è necessario prima riconoscere che i sette eventi non sono indipendenti — formano una sequenza che si autoalimenta:

| # | Evento | Data | Tipo |
|---|--------|------|------|
| 1 | Gas crunch autunno 2021 | Set 2021 | Supply squeeze (Gazprom strategico) |
| 2 | Invasione russa Ucraina | 24 Feb 2022 | War supply cut (fonte primaria) |
| 3 | Sabotaggio Nord Stream | 26 Set 2022 | Infrastructure destruction |
| 4 | Hamas + guerra Gaza | 7 Ott 2023 | Regional conflict (spillover oil/LNG) |
| 5 | Attacchi Houthi Mar Rosso | Dic 2023 | Shipping disruption (LNG routing) |
| 6 | Escalation Iran-Israele | 13 Apr 2024 | Regional conflict (oil spike breve) |
| 7 | Tariffe Trump + LNG USA | 20 Gen 2025 | Trade policy (riconfigura flussi) |

*Fonte: compute_guerra.py § events.*

### 8.3 Il counterfactual "senza i 7 shock"

**Anno 2021 — Senza l'evento #1 (gas crunch Gazprom):**
Il PUN nel 2021 avrebbe verosimilmente riflesso solo il rimbalzo della domanda post-COVID, che da solo — senza la stretta supply — avrebbe spinto il PUN verso 65-80 €/MWh, non verso 125 €/MWh. Il differenziale "war premium" implicito nell'H2 2021 è dell'ordine di 40-60 €/MWh.

**Anno 2022 — Senza gli eventi #2 e #3 (invasione + Nord Stream):**
Questo è il counterfactual più rilevante. Senza l'invasione, il prezzo del gas europeo nel 2022 non avrebbe sperimentato la traiettoria verso 335 €/MWh al PSV spot. Una proiezione conservativa — basata sui prezzi forward dei mercati europei a fine 2021, pre-invasione — collocava il PUN 2022 in un range di 100-150 €/MWh. La differenza rispetto al 302,9 €/MWh realizzato implica un "war premium" di circa 150-200 €/MWh sulla media annuale 2022. Il sabotaggio dei Nord Stream (evento #3) ha consolidato il cut di fornitura come permanente — un fattore che probabilmente ha tenuto più alti i prezzi nel Q4 2022 di quanto non avrebbero fatto le sole sanzioni.

**Anni 2023-2024 — Senza gli eventi #4, #5, #6:**
Gli shock Hamas, Houthi e Iran-Israele hanno avuto effetti più limitati e di breve durata sul PSV e sul PUN italiano (visibili come spike settimanali, non come shift di regime annuale). Il loro effetto sul costo cumulato 2021-2024 è probabilmente modesto rispetto agli eventi #1-3.

**Il costo del "non-war path" — ragionamento sintetico:**
Se il PUN 2022 fosse rimasto a 100-130 €/MWh (scenario no-war, solo rimbalzo post-COVID), la bolletta 2022 sarebbe stata nell'ordine di 800-880 €/anno — invece di 1.344 €/anno. Il differenziale per quella singola annata è 460-540 €/famiglia.

Sommando questo con una traiettoria di rientro 2023-2024 più rapida (in assenza del repricing strutturale post-war), il costo cumulato 2021-2024 in scenario no-war sarebbe stato probabilmente nell'ordine di 200-400 €/famiglia — contro i 1.231 €/famiglia misurati. Il **"conto della guerra"** in termini di bollette domestiche è dell'ordine di **800-1.000 €/famiglia** in valore presente.

Questo ragionamento, lo si ribadisce, non è un synthetic control formale — è un'analisi basata su ordini di grandezza e sulla logica della sequenza causale. Il numero preciso richiede il dataset ENTSO-E e il calcolo formale.

---

## 9. Conclusioni e implicazioni per il futuro

### 9.1 Cosa è successo: riepilogo strutturale

Cinque anni di crisi energetica hanno prodotto tre effetti strutturali misurabili:

**I. Repricing permanente del floor.** Il PUN non è tornato al baseline 2019. Con 108,5 €/MWh nel 2024, il mercato si è stabilizzato a poco più del doppio del livello pre-crisi. La convergenza verso 52-60 €/MWh del 2019-2020 non è attesa nel breve-medio termine, salvo cambiamenti radicali nel mix di generazione o nel meccanismo di pricing europeo.

**II. Inversione strutturale della bolletta.** La quota PUN nel bill è passata dal 21% al 36% tra 2019 e 2024. Le famiglie italiane sono oggi strutturalmente più esposte al rischio wholesale di quanto non lo fossero prima della crisi — non per scelta, ma per effetto della dinamica tariffaria.

**III. Costo reale misurato.** €1.231/famiglia di guerra-tax cumulata in quattro anni (2021-2024), pari a 32,38 miliardi per il sistema Italia. Questo è un trasferimento di reddito reale dalle famiglie consumatrici verso la catena di fornitura energetica, in parte riassorbito da interventi statali ma non neutralizzato.

### 9.2 Il rischio dei prossimi shock

La maggiore esposizione strutturale al rischio wholesale (quota PUN 36% vs 21%) ha una conseguenza diretta: uno shock futuro di eguale entità a uno shock passato produce oggi un impatto in bolletta **1,7× maggiore** rispetto al 2019, a parità di tutti gli altri parametri.

Concretamente: se un nuovo shock portasse il PUN da 108 a 200 €/MWh (+86%), l'incremento di bolletta sarebbe +231 €/anno. Lo stesso incremento assoluto del PUN (+86 €/MWh) nel 2019 (da 52 a 138 €/MWh) avrebbe prodotto un incremento di bolletta di +232 €/anno — quasi identico in termini assoluti, ma ben diverso in termini relativi (35% della bolletta vs. 47% della bolletta).

In altri termini: la **volatilità relativa** della bolletta si è alzata. La famiglia del 2024 subirà oscillazioni percentuali più ampie rispetto alla famiglia del 2019 per shock dello stesso tipo.

### 9.3 Cosa cambia con più rinnovabili

La letteratura (Fosse et al. 2025, Nature Energy; Zakeri et al. 2023) suggerisce un meccanismo chiaro: l'aggiunta di capacità rinnovabile con costi variabili zero o quasi-zero riduce strutturalmente la frequenza e l'entità dei periodi in cui unità gas-fired sono al margine. In Italia, il boom del solare del 2023-2025 (+5-6 GW/anno) sta producendo effetti osservabili: nelle ore diurne estive, il PUN italiano scende già regolarmente verso 10-30 €/MWh (fenomeno del "solar cannibalism" in senso letterale, con prezzi spesso negativi in determinati slot).

Tuttavia, il solare è intermittente. Nelle ore serali invernali, il gas rimane frequentemente al margine. Fino a quando la capacità di storage (batterie, pompaggio idro, idrogeno) non sarà sufficiente a ridistribuire temporalmente il surplus solare, il gas rimarrà il setter del prezzo nelle ore critiche.

**La traiettoria richiesta:** ridurre strutturalmente la quota PUN nella bolletta dal 36% attuale verso il 20-25% richiede non solo più rinnovabili, ma una riforma del sistema di marginal pricing (decoupling gas-electricity), maggiore storage e — probabilmente — un orizzonte temporale di 5-10 anni. I numeri del presente documento documentano il costo del ritardo nella transizione energetica: €1.231/famiglia in quattro anni è, tra le altre cose, anche il costo della dipendenza storica dal gas come backbone del sistema elettrico italiano.

### 9.4 Un'agenda di calcolo residua

L'analisi presentata in questo documento è fondata su numeri tracciabili e metodologia trasparente. Rimangono tre calcoli formali da eseguire per portare l'analisi a livello di paper-grade:

1. **[DA CALCOLARE: Bai-Perron structural break]** — Test formale sul break del regime PUN, con data precisa e intervallo di confidenza. Richiede: serie GME giornaliera + libreria Python `ruptures`. Ipotesi forte: break primario in corrispondenza dell'invasione (Feb 2022), possibile secondo break nel Q3 2022.

2. **[DA CALCOLARE: Synthetic control]** — Counterfactual formale tramite synthetic control su donor pool AT, CH, FR, ES. Richiede: ENTSO-E Transparency Platform API (registrazione gratuita), prezzi DAM giornalieri 2018-2024. Output: "€X di bollette in più in 5 anni" con stima statistica — il numero esclusivo che rende il report citabile.

3. **[DA CALCOLARE: ECM pass-through]** — Error Correction Model su ARERA retail mensile vs PUN mensile 2018-2024. Output: coefficiente di pass-through stimato (range atteso: 0,7-0,95) e lag mediano in settimane. Confermerebbe o smentisce l'assunzione A2 del modello guerra-tax.

Questi tre calcoli trasformano l'analisi da "solida e quantitativa" a "publicabile su outlet top-tier con piena autorevolezza".

---

## Appendice — Serie numeriche di riferimento

### A1. PUN e PSV annuali (2018-2024)

| Anno | PUN (€/MWh) | PSV (€/MWh) | PUN YoY% | PSV YoY% | PUN/PSV ratio |
|------|-------------|-------------|-----------|-----------|---------------|
| 2018 | 61,3        | 25,1        | —         | —         | 2,44          |
| 2019 | 52,3        | 15,3        | −14,7%    | −39,0%    | 3,42          |
| 2020 | 38,9        | 9,0         | −25,6%    | −41,2%    | 4,32          |
| 2021 | 125,1       | 47,4        | +221,6%   | +426,7%   | 2,64          |
| 2022 | 302,9       | 124,8       | +142,1%   | +163,3%   | 2,43          |
| 2023 | 128,1       | 40,9        | −57,7%    | −67,2%    | 3,13          |
| 2024 | 108,5       | 34,1        | −15,3%    | −16,6%    | 3,18          |

*Fonte: GME Annuario Statistico Mercato Elettrico; GME Mercato Gas Italia.*

### A2. Bollette e guerra-tax (famiglia tipo, 2.700 kWh/anno)

| Anno | Bolletta (€/anno) | ΔBolletta vs 2019 (€) | Guerra-tax IT (mld €) | Quota PUN% |
|------|------------------|----------------------|----------------------|------------|
| 2018 | 692              | +24                  | —                    | 24%        |
| 2019 | **668**          | 0 (baseline)         | 0                    | 21%        |
| 2020 | 631              | −37                  | —                    | 17%        |
| 2021 | 864              | +197                 | 5,18                 | 39%        |
| 2022 | 1.344            | +677                 | 17,81                | 61%        |
| 2023 | 872              | +205                 | 5,39                 | 40%        |
| 2024 | 819              | +152                 | 4,00                 | 36%        |

*Bolletta = (PUN + 195) / 1000 × 2700. Fissi = 195 €/MWh (ARERA validato mag 2026). Famiglie IT = 26,3 mln (ISTAT 2023-24). Calcoli: compute_guerra.py.*

### A3. PUN trimestrale 2022

| Trimestre | PUN (€/MWh) | Bolletta annualizzata (€) |
|-----------|-------------|--------------------------|
| Q1 2022   | 235,0       | 1.161                    |
| Q2 2022   | 246,0       | 1.191                    |
| Q3 2022   | **491,0**   | **1.852** ← picco        |
| Q4 2022   | 246,0       | 1.191                    |
| Media 2022 | 302,9      | 1.344                    |

*Fonte: GME. Bolletta annualizzata = (PUN_q + 195) / 1000 × 2700.*

### A4. Riepilogo guerra-tax cumulata

| Voce | Valore |
|------|--------|
| Guerra-tax 2021 (famiglia) | €197 |
| Guerra-tax 2022 (famiglia) | €677 |
| Guerra-tax 2023 (famiglia) | €205 |
| Guerra-tax 2024 (famiglia) | €152 |
| **Totale cumulato 2021-2024 (famiglia)** | **€1.231** |
| **Totale cumulato 2021-2024 (Italia)** | **€32,38 mld** |
| Correlazione PUN-PSV annuale (r) | 0,9937 |
| Gas come marginal setter EU | 58% delle ore (Zakeri et al. 2023) |
| Quota PUN bolletta 2019 | 21% |
| Quota PUN bolletta 2022 | 61% |
| Quota PUN bolletta 2024 | 36% |

---

*Documento preparato per il report "Come la guerra muove i prezzi — cinque anni sotto pressione".*
*Angolo B: costo cumulato strutturale. Per l'Angolo A (ranking comparativo dei 7 shock tramite event study), vedere analisi separata.*
*Metodologia completa e script: compute_guerra.py. Dati sorgente: GME, ARERA, ISTAT.*
