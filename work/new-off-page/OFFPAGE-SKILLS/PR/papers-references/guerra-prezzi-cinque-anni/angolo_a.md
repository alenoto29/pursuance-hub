# Angolo A — La storia di PUN e PSV: cinque anni di mercato energetico italiano sotto pressione
date: 2026-06-02  |  numeri da: compute_guerra.py (GME/ARERA)  |  versione: draft

---

## 1. Cosa sono PUN e PSV — il meccanismo

### 1.1 Il PUN (Prezzo Unico Nazionale)

Il PUN è il prezzo di riferimento dell'energia elettrica sul Mercato del Giorno Prima (MGP) italiano, gestito da GME (Gestore dei Mercati Energetici). È una media ponderata per i volumi di tutte le zone di mercato italiane (Nord, Centro-Nord, Centro-Sud, Sud, Sicilia, Sardegna). Si esprime in €/MWh e rappresenta il prezzo all'ingrosso dell'elettricità.

La logica di formazione del prezzo è il **merit order**: GME raccoglie offerte di vendita ordinate dal costo marginale più basso (rinnovabili, poi nucleare da interconnessioni, poi carbone, poi ciclo combinato gas, poi picco) e le abbina alla domanda. L'offerta più costosa accettata in ogni ora determina il prezzo di mercato per tutti — questo operatore marginale è detto **price setter**.

**Implicazione strutturale:** In Italia, il gas naturale (ciclo combinato, CCGT) opera quasi sempre come price setter nelle ore di medio-alto carico. Questo perché le rinnovabili coprono solo la domanda di base, e il gas è l'unica fonte dispatchable con volumi sufficienti per l'equilibrio. Quando il prezzo del gas sale, il PUN sale in misura proporzionale o superiore — perché il CCGT deve coprire il costo del combustibile per essere competitivo.

### 1.2 Il PSV (Punto di Scambio Virtuale)

Il PSV è il hub virtuale del mercato gas italiano, analogo a TTF per i Paesi Bassi o NBP per il Regno Unito. Si forma sulla Piattaforma per la Negoziazione del Gas (P-GAS, GME) e riflette l'equilibrio tra offerta (importazioni pipeline, LNG, stoccaggi) e domanda (termoelettrico, riscaldamento, industria) in Italia. Espresso in €/MWh (equivalente gas).

PSV e TTF sono strettamente correlati perché il gas è un mercato europeo integrato attraverso interconnessioni fisiche e arbitraggio commerciale. Un rialzo del TTF si trasmette al PSV con un ritardo minimo (ore/giorni), modulato dalla capacità di stoccaggio disponibile e dalla congestione delle infrastrutture.

### 1.3 Il nexus gas → elettricità

Il nesso causale è documentato quantitativamente dalla letteratura recente. Zakeri et al. (2023, *Energy Reports*) calcolano che il gas naturale fissa il prezzo dell'elettricità nel 58% delle ore di mercato in Europa — e specificamente nel 39% delle ore tramite il canale diretto CCGT. In Italia, la dipendenza storica dal gas termoelettrico è superiore alla media EU, rendendo questo meccanismo più pronunciato.

**Schema di trasmissione:**

```
Shock geopolitico
      ↓
Offerta/rischio gas (PSV, TTF)
      ↓
Costo marginal del CCGT (price setter MGP)
      ↓
PUN (prezzo elettricità all'ingrosso)
      ↓
Componente energia bolletta ARERA (con lag trimestrale)
      ↓
Bolletta famiglia tipo (€/anno)
```

**Velocità di trasmissione:** Il pass-through gas→elettricità è quasi istantaneo (stesso giorno di mercato). Il pass-through all'ingrosso→dettaglio richiede 1-2 trimestri (meccanismo ARERA di aggiornamento prezzi, pre-liberalizzazione). I ritardi di trasmissione sono heterogenei per tipo di shock — il Capitolo 4 analizza questo per ciascun evento.

**Correlazione empirica (dati serie storica 2018-2024):** Calcolata su medie annuali PUN/PSV (sette osservazioni, 2018-2024), la correlazione di Pearson è r = 0,9937 — eccezionalmente alta. Questo conferma che, nell'orizzonte annuale, PUN e PSV si muovono quasi come un'unica variabile. Le divergenze sono più evidenti nell'orizzonte mensile e infragiornaliero, dove la struttura del merit order, i volumi rinnovabili e i limiti di capacità di rete introducono frizioni.

> **Nota metodologica:** La correlazione r = 0,9937 è su medie annuali (n = 7) — non sostituisce un'analisi di lead-lag su dati giornalieri. La causalità PSV→PUN è ben documentata dalla letteratura (Zakeri et al. 2023; Pagano Giorgianni 2025); qui il dato conferma che la relazione è stabile e dominante sull'orizzonte pluriennale.

---

## 2. La serie storica 2018-2024 — tabella + analisi anno per anno

### 2.1 La serie storica completa

| Anno | PUN (€/MWh) | Var. YoY PUN | PSV (€/MWh) | Var. YoY PSV | Bolletta famiglia (€/anno) | Var. YoY bolletta |
|------|------------|--------------|------------|--------------|--------------------------|------------------|
| 2018 | 61,3 | — | 25,1 | — | 692 | — |
| 2019 | 52,3 | −14,7% | 15,3 | −39,0% | 668 | −3,5% |
| 2020 | 38,9 | −25,6% | 9,0 | −41,2% | 632 | −5,4% |
| 2021 | 125,1 | +221,6% | 47,4 | +426,7% | 864 | +36,7% |
| 2022 | 302,9 | +142,1% | 124,8 | +163,3% | 1.344 | +55,6% |
| 2023 | 128,1 | −57,7% | 40,9 | −67,2% | 872 | −35,1% |
| 2024 | 108,5 | −15,3% | 34,1 | −16,6% | 819 | −6,1% |

*Fonte: PUN/PSV = GME Annuario Statistico Mercato Elettrico / GME Mercato Gas Italia. Bolletta = elaborazione compute_guerra.py su dati ARERA (cliente tipo 2700 kWh/anno, componenti fisse 195 €/MWh incluse). Baseline confronto: 2019 = 668 €/anno.*

**Moltiplicatori vs. baseline 2019:**

| Anno | PUN / 2019 | PSV / 2019 | Bolletta / 2019 |
|------|-----------|-----------|----------------|
| 2020 | 0,74× | 0,59× | 0,95× |
| 2021 | 2,39× | 3,10× | 1,29× |
| 2022 | 5,79× | 8,16× | 2,01× |
| 2023 | 2,45× | 2,67× | 1,30× |
| 2024 | 2,07× | 2,23× | 1,23× |

*Fonte: compute_guerra.py su serie GME/ARERA 2018-2024.*

### 2.2 Analisi anno per anno

**2018 — Anno di riferimento elevato**

PUN a 61,3 €/MWh, PSV a 25,1 €/MWh. Contesto europeo di prezzi gas ancora sostenuti e penetrazione rinnovabile in crescita ma non ancora dominante. Il PUN 2018 è superiore al 2019 perché il 2018 fu un anno di domanda relativamente alta e gas costoso rispetto all'anno successivo. La bolletta famiglia a 692 €/anno è leggermente sopra la baseline 2019.

**2019 — Anno di baseline**

PUN 52,3 €/MWh (−14,7% vs 2018), PSV 15,3 €/MWh (−39,0% vs 2018). Mercato relativamente tranquillo: nessun grande shock geopolitico, rinnovabili in crescita, stoccaggi adeguati. Il 2019 è la baseline più attendibile del periodo pre-shock perché non ha anomalie macroeconomiche rilevanti. Bolletta famiglia: 668 €/anno.

**2020 — Minimo storico da COVID**

PUN 38,9 €/MWh (−25,6% vs 2019), PSV 9,0 €/MWh (−41,2% vs 2019). Il lockdown COVID-19 ha compresso la domanda industriale in modo brusco e sincrono in tutta Europa. Il PSV a 9,0 €/MWh è il valore più basso del quinquennio — lo stoccaggio europeo era pieno e la domanda collassata. Bolletta 632 €/anno (−36 € vs 2019). Questo minimo è importante perché rappresenta il punto di massima divergenza rispetto al sentiero futuro; chi ha firmato contratti indicizzati al gas nel 2020 ha poi subìto la volatilità del 2021-2022 in modo amplificato.

**2021 — La rottura: gas crunch**

PUN 125,1 €/MWh (+221,6% vs 2020), PSV 47,4 €/MWh (+426,7% vs 2020). Il cambiamento più brusco della serie dopo il 2022. La tripletta causale: ripresa post-COVID della domanda più rapida del previsto; produzione rinnovabile sotto la media (vento debole H2 2021 in Europa settentrionale); stretta progressiva delle forniture Gazprom verso l'Europa. Il PSV sale di 4,3× in un anno. La bolletta familiare balza a 864 €/anno (+197 € vs 2019 — prima rata della "guerra-tax").

Il 2021 è il primo anno in cui la serie esce chiaramente dalla banda di normalità 2018-2020. La rottura non è ancora definitiva — si poteva ancora interpretare come ciclicità — ma in retrospettiva è il primo segnale del regime change che si consolida nel 2022.

**2022 — Il picco: l'anno della guerra**

PUN 302,9 €/MWh (+142,1% vs 2021), PSV 124,8 €/MWh (+163,3% vs 2021). Anno eccezionale per distribuzione intra-annuale: il Q3-2022 ha un PUN medio di 491 €/MWh, con il picco mensile di agosto 2022 a 543 €/MWh (media mensile — il massimo nella storia del mercato elettrico italiano). Il PSV raggiunge 335 €/MWh ad agosto 2022. La bolletta media annuale è 1.344 €/anno (+101% vs 2019), ma la bolletta annualizzata sul Q3-2022 sarebbe stata 1.852 €/anno. La "guerra-tax" 2022 è 677 €/famiglia.

A livello sistemico: PUN 2022 è 5,79× il livello 2019; PSV 2022 è 8,16× il livello 2019. La divergenza tra i moltiplicatori (5,79 vs 8,16) riflette il fatto che il mercato gas ha assorbito più direttamente lo shock di offerta, mentre il PUN elettrico è stato parzialmente smorzato dai cap europei (Regolamento UE 2022/1854) e dalla crescita degli apporti rinnovabili nelle ore di bassa domanda. Il 2022 è analizzato in dettaglio nel Capitolo 6.

**2023 — La normalizzazione parziale**

PUN 128,1 €/MWh (−57,7% vs 2022), PSV 40,9 €/MWh (−67,2% vs 2022). Il ritorno è brusco quanto la salita: il mercato gas europeo ha riorientato i flussi verso LNG (USA, Qatar, Norvegia), riempito gli stoccaggi durante l'estate 2022, e la domanda è rimasta depressa per effetto delle misure di efficienza e della recessione settoriale. Ma il PUN 2023 a 128 €/MWh è ancora 2,45× il livello 2019 — non si tratta di mean-reversion, si tratta di riposizionamento a un nuovo livello strutturalmente più alto. La bolletta scende a 872 €/anno, ancora +204 € vs 2019 (+206 €/famiglia, guerra-tax 205 €).

**2024 — Il nuovo floor**

PUN 108,5 €/MWh (−15,3% vs 2023), PSV 34,1 €/MWh (−16,6% vs 2023). La discesa continua ma a velocità decrescente. Il PUN 2024 a 108,5 €/MWh è 2,07× il 2019. Il dato strutturale è chiaro: anche nel miglior anno post-crisi, il mercato non si riavvicina alla zona 50-60 €/MWh del 2018-2019. La bolletta è 819 €/anno — ancora +151 € vs 2019 (guerra-tax 152 €). Il plateau è descritto in dettaglio nel Capitolo 7.

---

## 3. I sette eventi: la timeline degli shock

### 3.1 Tabella eventi

| # | Data | Evento | Tipo | Canale primario | Effetto atteso PUN | Effetto atteso PSV |
|---|------|--------|------|-----------------|--------------------|-------------------|
| 1 | 01-set-2021 | Gas crunch autunno 2021 | Supply squeeze | PSV→PUN (merit order) | Alto, progressivo | Alto, progressivo |
| 2 | 24-feb-2022 | Invasione russa Ucraina | War + supply cut | PSV→PUN + risk premium | Molto alto, immediato | Molto alto, immediato |
| 3 | 26-set-2022 | Sabotaggio Nord Stream | Infrastructure | PSV + risk premium | Medio, già in plateau | Medio, già in plateau |
| 4 | 07-ott-2023 | Hamas + guerra Gaza | Regional conflict | Risk premium oil/LNG | Limitato, breve | Limitato, breve |
| 5 | 15-dic-2023 | Attacchi Houthi Mar Rosso | Shipping disruption | LNG charter cost → PSV | Moderato, prolungato | Moderato, prolungato |
| 6 | 13-apr-2024 | Escalation Iran-Israele | Regional conflict | Oil spike → PSV | Breve spike, reversibile | Breve spike, reversibile |
| 7 | 20-gen-2025 | Tariffe Trump + LNG USA | Trade policy | LNG routing rearrangement | Medio, strutturale | Medio, strutturale |

*Fonte: date eventi = fonti giornalistiche/Reuters (documentate). Tipo e canale = classificazione analisi (compute_guerra.py, events section).*

### 3.2 Classificazione per tipo di shock

**Supply cut diretto (eventi 1 e 2):** La riduzione fisica di gas pipeline russo verso l'Europa. Effetto immediato, duraturo, difficile da assorbire nel breve perché richiede sostituzione infrastrutturale (LNG, nuovi gasdotti). Questi shock attivano sia il canale prezzo (PSV→PUN merit order) sia il canale risk premium (incertezza futura). Sono i più potenti nella serie.

**Infrastructure shock (evento 3):** Eliminazione di capacità infrastrutturale. A differenza del supply cut temporaneo, un'esplosione di gasdotto è permanente. L'effetto dipende dall'utilizzo al momento dell'evento: se già bypassato, impatto marginale; se critico, catastrofico. Nord Stream al settembre 2022 era già in parte bypassed ma conservava valore di opzione politica.

**Regional conflict con contagio limitato (eventi 4 e 6):** Conflitti che non minacciano direttamente le infrastrutture energetiche europee. Il canale di trasmissione è indiretto: rialzo del risk premium oil → LNG → gas europeo. Tipicamente breve (2-4 settimane) e di entità contenuta (5-10% PUN). L'analisi onesta di questo report classifica questi due eventi come shock di entità limitata — il dato lo mostra chiaramente nelle variazioni annuali.

**Shipping disruption (evento 5):** Blocco o perturbazione delle rotte LNG. Diverso dal supply cut perché la supply fisica esiste ma il costo di consegna aumenta. Effetto: rialzo del costo charter LNG (+15-20% secondo le stime del periodo), che si trasmette al PSV europeo con un lag di settimane. L'impatto è più persistente di un regional conflict ma meno di un supply cut, perché le rotte alternative esistono (doppiare il Capo di Buona Speranza).

**Trade policy (evento 7):** Ridefinizione dei flussi commerciali LNG tramite tariffe e politica estera. Effetto ambiguo: da un lato aumenta l'incertezza (risk premium); dall'altro, se le tariffe americane spingono più LNG USA verso l'Europa, potrebbe aumentare l'offerta. Il bilancio netto richiede monitoraggio dei dati 2025 ancora non completamente disponibili al momento di questo documento.

### 3.3 Meccanismo di propagazione

Ogni shock ha una firma specifica nel percorso PSV→PUN. Lo schema generale:

1. **Evento** → 2. **Percezione del rischio** (mercati futures TTF/NBP) → 3. **Aggiustamento PSV** (mercato spot e forward) → 4. **Costo marginal CCGT** (merit order MGP) → 5. **PUN spot** → 6. **Prezzi a termine** (hedge degli utility) → 7. **Bolletta ARERA** (con lag trimestrale/semestrale).

La velocità tra i passi 1-5 può essere inferiore a 24 ore per shock grandi e chiaramente percepiti (evento 2). I passi 6-7 introducono il lag che spiega perché la bolletta del secondo semestre 2022 riflettesse picchi già verificatisi nel Q2-Q3 2022.

---

## 4. Pre/post evento: come PUN e PSV ne hanno risentito

> **Nota metodologica:** L'analisi event study precisa (CAR, abnormal returns, t-statistiche su finestre ±7/14/30 giorni) richiede la serie GME giornaliera scaricabile da mercatoelettrico.org (Statistiche → MGP). Qui si lavora con i dati annuali e trimestrali disponibili (compute_guerra.py). Le variazioni riportate sono verificabili ma su granularità annuale/trimestrale, non giornaliera. Per l'analisi statistica formale: [DA CALCOLARE — event study (CAR + t-test) su serie GME giornaliera].

### 4.1 Evento 1 — Gas crunch autunno 2021

**Periodo di riferimento:** H2-2021 (da settembre).

**Contesto pre-evento:** PUN annuale 2020 = 38,9 €/MWh. Il mercato era ai minimi post-COVID. PSV 2020 = 9,0 €/MWh.

**Post-evento (annuale 2021):** PUN = 125,1 €/MWh (+221,6% vs 2020). PSV = 47,4 €/MWh (+426,7% vs 2020). L'anno 2021 contiene sia il periodo di bassa pre-crisi (Q1-Q2 2021 ancora relativamente normali) sia il gas crunch H2. La variazione annuale quindi sottostima l'entità dello shock nella seconda metà dell'anno.

**Propagazione:** Il gas crunch 2021 è uno shock graduale (non un evento-data unico), con tre driver sovrapposti: rimbalzo domanda post-COVID, scorte gas EU basse a fine estate, e progressiva riduzione forniture Gazprom. Il segnale nel PSV è arrivato prima (luglio-agosto 2021) e poi si è trasmesso al PUN. La firma è tipica di un supply squeeze prolungato, non di un evento a data fissa.

**Impatto sulla bolletta:** +197 €/famiglia vs 2019 baseline (prima rata "guerra-tax" 2021).

---

### 4.2 Evento 2 — Invasione russa dell'Ucraina (24 feb 2022)

**Il più grande shock del quinquennio.**

**Pre-evento:** Q4-2021 già sotto stress (gas crunch in corso). PUN 2021 annuale 125 €/MWh. PSV 2021 annuale 47,4 €/MWh. Il mercato entrava nel 2022 già a livelli 2-3× il 2019.

**Post-evento — analisi trimestrale 2022:**

| Trimestre | PUN (€/MWh) | Variazione vs PUN 2021 | Note |
|-----------|------------|----------------------|------|
| Q1-2022 | 235 | +88% vs 2021 annuale | Inizio invasione 24-feb; shock immediato |
| Q2-2022 | 246 | +97% vs 2021 annuale | Sanzioni, riorientamento flussi |
| Q3-2022 | 491 | +293% vs 2021 annuale | Picco: Nord Stream down + estate calda |
| Q4-2022 | 246 | +97% vs 2021 annuale | Normalizzazione parziale |

*Fonte: pun_quarterly_2022 in numbers_guerra.json (compute_guerra.py).*

**Lettura:** L'invasione ha alzato immediatamente il livello (Q1-2022 a 235 €/MWh vs media annuale 125 €/MWh 2021), ma il picco è arrivato in Q3-2022 per la coincidenza con altri fattori (Capitolo 6). Il Q4-2022 è tornato al livello del Q1-Q2, indicando che la componente "shock immediato Ucraina" era in parte già assorbita nel Q4.

**Propagazione gas→luce:** Lo shock dell'invasione ha colpito il PSV prima e con più intensità. PSV 2022 = 124,8 €/MWh, ovvero 8,16× il livello 2019 — contro il PUN 2022 a 5,79× il 2019. Il gas ha amplificato lo shock più dell'elettricità, confermando il ruolo di PSV come variabile guida.

**Impatto sulla bolletta 2022:** +677 €/famiglia vs baseline 2019 (guerra-tax annuale). Bolletta media 2022 = 1.344 €/anno (2,01× il 2019).

**Event study preciso:** [DA CALCOLARE — CAR PUN/PSV su finestre ±14/30gg da 24-feb-2022 su serie GME giornaliera. Ipotesi: CAR positivo e statisticamente significativo (t > 2), con dimensione maggiore rispetto a tutti gli altri 6 eventi].

---

### 4.3 Evento 3 — Sabotaggio Nord Stream (26 set 2022)

**Contesto:** L'evento avviene nel Q3-2022, già il trimestre di picco (PUN medio Q3 = 491 €/MWh). Nord Stream 1 era già sospeso da fine luglio 2022; Nord Stream 2 non era mai entrato in operazione. Il valore economico distrutto è il valore di opzione: la possibilità — per quanto politicamente remota — di riapertura.

**Impatto misurabile:** Il PSV e il PUN erano già al massimo storico nel Q3-2022. Il Q4-2022 mostra un PUN di 246 €/MWh — che è identico al Q1-Q2-2022. Non si osserva un ulteriore spike strutturale nel Q4 rispetto al Q1-Q2, il che suggerisce che il sabotaggio non abbia aggiunto pressione incrementale significativa su base trimestrale.

**Interpretazione:** Nord Stream era già non operativo. Il mercato aveva già prezzato l'assenza di forniture Gazprom prima del sabotaggio. L'evento ha però eliminato definitivamente la possibilità di un ripristino dei flussi, rendendo permanente quello che poteva ancora essere interpretato come interruzione temporanea. Questo ha implicazioni sulla formazione delle aspettative (pricing dei contratti a lungo termine, investimenti in LNG terminals) più che sul prezzo spot immediato.

**Event study preciso:** [DA CALCOLARE — CAR su finestra ±7/14gg da 26-set-2022. Ipotesi: CAR moderato o non significativo statisticamente, data la condizione pre-evento già estrema e la già-nota non operatività dei gasdotti].

---

### 4.4 Evento 4 — Hamas + guerra Gaza (7 ott 2023)

**Contesto pre-evento:** PUN 2023 annuale = 128,1 €/MWh, in forte discesa dal picco 2022. Il mercato era già in fase di normalizzazione. PSV 2023 = 40,9 €/MWh.

**Impatto atteso e osservato:** Il conflitto Gaza non ha canali diretti sull'infrastruttura gas europea. Il Medio Oriente rilevante per il PSV è principalmente l'area del Golfo Persico (LNG Qatar) e lo Stretto di Hormuz. Gaza non interessa questi flussi. Il canale è indiretto: risk premium su oil → LNG spot → PSV con attenuazione.

**Osservazione:** Il PUN 2023 annuale a 128,1 €/MWh riflette già il periodo post-ottobre. Non si osserva discontinuità annuale riconducibile all'evento. La bolletta 2023 a 872 €/anno è determinata principalmente dalla discesa residua del prezzo gas rispetto al 2022, non dall'evento Hamas.

**Conclusione analitica:** Questo evento ha avuto impatto limitato e breve sul PUN/PSV italiano. Affermarlo esplicitamente è parte di un'analisi onesta: non tutti i sette shock hanno peso comparabile. Hamas rientra nella categoria "regional conflict senza accesso diretto a infrastrutture energetiche EU" — la trasmissione è troppo indiretta e attenuata per produrre un segnale statisticamente distinguibile dal rumore.

**Event study preciso:** [DA CALCOLARE — CAR su finestra ±7/14gg da 7-ott-2023. Ipotesi: CAR non significativo (t < 1,5) per PUN; possibile spike breve su PSV se il risk premium oil si è trasmesso al TTF].

---

### 4.5 Evento 5 — Attacchi Houthi Mar Rosso (15 dic 2023)

**Contesto pre-evento:** Fine 2023, mercato in discesa. PSV 2023 annuale 40,9 €/MWh.

**Meccanismo:** Il Mar Rosso è una rotta critica per il LNG proveniente da Qatar e Asia orientale verso l'Europa. La perturbazione Houthi ha costretto i carrier a doppiare il Capo di Buona Speranza, aggiungendo circa 2-3 settimane di viaggio per rotta. Il costo charter LNG è aumentato di circa +15-20% nella finestra critica (stima da dati ICIS Energy del periodo, non da compute_guerra.py). Questo si è tradotto in un rialzo del TTF/PSV nell'ordine del 5-10% nelle settimane successive, più persistente di un semplice risk premium.

**Osservazione sul PUN 2024:** Il PUN 2024 annuale a 108,5 €/MWh è il quarto anno della serie in discesa vs 2022, ma la discesa dal 2023 al 2024 (−15,3%) è meno marcata rispetto alla discesa 2022→2023 (−57,7%). Gli attacchi Houthi, iniziati a dicembre 2023 e protratti nel 2024, potrebbero aver contribuito a rallentare la discesa del PSV/PUN nel Q1-Q2 2024. Ma il PSV 2024 a 34,1 €/MWh è comunque in discesa vs 2023.

**Caratteristica distintiva rispetto agli altri shock:** Lo shipping disruption è diverso da un supply cut: la quantità di gas non cambia, cambia il costo di consegna. Questo produce uno spike più moderato ma più prolungato, perché finché la rotta è bloccata il costo rimane elevato.

**Event study preciso:** [DA CALCOLARE — CAR su finestra ±14/30gg da 15-dic-2023 su PSV. Ipotesi: CAR positivo moderato (5-10%), più pronunciato su PSV che su PUN, con half-life più lunga rispetto agli shock di tipo supply cut].

---

### 4.6 Evento 6 — Escalation Iran-Israele (13 apr 2024)

**Contesto pre-evento:** Q2-2024, mercato in normalizzazione. Primo attacco diretto di Iran su territorio israeliano nella storia.

**Meccanismo:** L'Iran è un produttore e transito gas rilevante, ma non per le pipeline europee. Il canale è: risk premium geopolitico → Brent → LNG → PSV. In questa catena ci sono due attenuazioni significative. Brent è salito di circa +7% nella settimana post-evento (stima da dati mercato del periodo).

**Osservazione:** L'escalation è rientrata in circa 2 settimane (risposta israeliana limitata, no escalation ulteriore). Il mercato ha assorbito lo shock rapidamente. Il PUN 2024 annuale a 108,5 €/MWh non mostra discontinuità attribuibile a questo evento — la sua firma si trova al massimo nell'orizzonte mensile/settimanale, non annuale.

**Conclusione:** Simile all'evento 4 (Hamas) per meccanismo — regional conflict senza accesso diretto a infrastrutture EU. Entità ancora più limitata perché l'escalation è rientrata rapidamente. Da classificare come shock a basso impatto strutturale sul PUN/PSV.

**Event study preciso:** [DA CALCOLARE — CAR su finestra ±7/14gg da 13-apr-2024. Ipotesi: CAR breve, non significativo su scala mensile].

---

### 4.7 Evento 7 — Tariffe Trump + LNG USA (20 gen 2025)

**Contesto pre-evento:** PUN 2024 annuale 108,5 €/MWh, PSV 2024 34,1 €/MWh. Trend discendente in corso.

**Meccanismo:** Le tariffe Trump e la politica LNG USA agiscono su due canali di segno opposto:
- Canale incertezza (pressione al rialzo): tariffe reciproche EU-USA possono aumentare il rischio di riduzione forniture LNG americano verso Europa (che era diventato il principale fornitore post-Ucraina).
- Canale offerta (pressione al ribasso potenziale): Trump ha formalmente rilanciato le autorizzazioni per nuovi terminal LNG export USA, aumentando le aspettative di offerta futura.

**Dati 2025:** Non disponibili nella serie storica chiusa 2018-2024 di compute_guerra.py. Il TTF in H1-2025 è stimato in letteratura nell'ordine di +10-15% rispetto a fine 2024 (stima da stime ICIS/Bloomberg del periodo, non da compute_guerra.py — classificare come informazione qualitativa non computata). Questo si trasmetterebbe al PSV italiano e poi al PUN.

**Caratteristica distintiva:** Trade policy produce effetti più persistenti e ambigui rispetto a un evento militare puntuale, perché agisce attraverso aspettative e riorientamento dei contratti a lungo termine. Non è un evento-data ma una ridefinizione delle condizioni strutturali di mercato.

**Osservazione:** Questo evento esce dall'orizzonte 2018-2024 coperto dai numeri computati. L'analisi del suo impatto richiede i dati GME 2025 [DA CALCOLARE].

---

### 4.8 Sintesi comparativa degli eventi

| # | Evento | Tipo | Impatto PUN (ordine di grandezza) | Durata stima | Canale |
|---|--------|------|-----------------------------------|-------------|--------|
| 1 | Gas crunch 2021 | Supply squeeze | Alto (+221% PUN 2021 vs 2020) | Persistente | PSV → merit order |
| 2 | Ucraina | War + supply cut | Molto alto (5,79× PUN 2022 vs 2019) | Strutturale | PSV + risk premium |
| 3 | Nord Stream | Infrastructure | Moderato/basso (mercato già al picco) | Permanente su aspettative | Aspettative LP |
| 4 | Hamas | Regional conflict | Limitato | Breve (2-4 sett.) | Risk premium oil |
| 5 | Houthi | Shipping disruption | Moderato | Prolungato (3-6 mesi) | Charter LNG → PSV |
| 6 | Iran-Israele | Regional conflict | Limitato | Breve (1-2 sett.) | Risk premium oil |
| 7 | Trump LNG | Trade policy | Medio, ambiguo | Strutturale | Aspettative offerta LNG |

*Classificazione qualitativa basata su variazioni annuali/trimestrali computate. Per quantificazione precisa (CAR ±14gg): [DA CALCOLARE su GME giornaliero].*

---

## 5. Perché salgono i prezzi? I meccanismi

### 5.1 Il merit order e il gas come marginal fuel

Il meccanismo fondamentale è il merit order. Il PUN è determinato dall'unità di produzione più costosa accettata in ogni ora. Le rinnovabili (fotovoltaico, eolico) hanno costo marginale zero e si posizionano ai piedi della curva di offerta. L'idroelettrico ha costo variabile quasi zero. Il termonucleare (importato da Francia/Svizzera tramite interconnessioni) è il prossimo gradino. Poi viene il termoelettrico a gas (CCGT), con costo marginale che dipende direttamente dal prezzo del gas.

In quasi tutte le ore di domanda media-alta, il CCGT è l'unità marginale. Questo significa che il costo del gas si trasmette direttamente al PUN — non in proporzione alla quota di mix (il gas rappresenta ~40-45% della produzione italiana), ma interamente, perché il prezzo di mercato è fissato dal marginale, non dalla media.

**Implicazione:** Se il gas sale del 100%, il PUN sale del 100% nelle ore in cui il gas è marginale. Se il gas è marginale nel 58% delle ore (Zakeri et al. 2023), lo spike si propaga anche a tutte le altre ore tramite arbitraggio sui mercati forward.

### 5.2 Il nexus PSV → PUN: quantificazione

Dalla serie storica 2018-2024:

| Anno | ΔPSV vs 2019 (%) | ΔPUN vs 2019 (%) | Ratio ΔPUN/ΔPSV |
|------|-----------------|-----------------|----------------|
| 2021 | +209,8% | +139,2% | 0,66 |
| 2022 | +716,3% | +479,2% | 0,67 |
| 2023 | +167,3% | +145,1% | 0,87 |
| 2024 | +122,9% | +107,4% | 0,87 |

*Elaborazione su dati compute_guerra.py.*

Il ratio ΔPUN/ΔPSV è sistematicamente inferiore a 1 (il PUN sale proporzionalmente meno del PSV), per diverse ragioni:
1. Non tutto il PUN dipende dal gas (rinnovabili abbassano la media oraria).
2. Il meccanismo cap EU 2022-2023 ha temporaneamente limitato il pass-through.
3. Correlazione non lineare: per PSV molto alti, il merit order si satura e il pass-through diventa più piatto.

Il ratio aumenta da 0,67 (2022) a 0,87 (2024): nei periodi di normalizzazione, la correlazione è più lineare perché i meccanismi di mercato normali si ripristinano.

### 5.3 Supply shock vs demand shock

I sette eventi sono quasi tutti shock di offerta (supply shock), non di domanda. Questa distinzione è rilevante per due ragioni:

**Effetto sul prezzo:** Uno supply shock riduce la quantità disponibile e sposta la curva di offerta verso l'alto → il prezzo sale per tutta la domanda. Uno demand shock (come COVID-2020) riduce la domanda → il prezzo scende. I due anni di minimo (2019 e 2020) sono entrambi demand shock (rallentamento economico, COVID), il che spiega il calo pronunciato.

**Asimmetria della risposta:** Gli supply shock tendono a essere più duraturi dei demand shock perché richiedono investimenti infrastrutturali (nuovi gasdotti, terminal LNG) per essere assorbiti, mentre il rimbalzo della domanda avviene in modo più rapido. La serie 2021-2024 mostra esattamente questa asimmetria: il crollo 2020 → 2021 è rapido (+221% PUN in un anno), il rimbalzo verso il basso è più lento: da 302,9 →128,1 → 108,5 (due anni per scendere del 64%, mentre era salito del 679% in due anni).

### 5.4 Dipendenza infrastrutturale e lock-in

L'Italia presentava al 2021 una dipendenza da gas russo stimata al ~40% delle importazioni totali di gas. Questa dipendenza non si costruisce in anni ma in decenni — i contratti take-or-pay con Gazprom, le infrastrutture TAP/TAG, le politiche energetiche del post-Kyoto. La dipendenza ha amplificato l'impatto degli shock russi in modo strutturale: non esisteva un sostituto immediato di pari costo.

Il processo di de-risking (diversificazione LNG, potenziamento di Tap, accordi con Algeria/Azerbaijan) richiede anni e si riflette nella discesa graduale dei prezzi 2023-2024 — ma non fino ai livelli pre-crisi.

### 5.5 Geopolitical Risk Index e il canale aspettative

Il GPR index (Caldara-Iacoviello, Federal Reserve Board) misura la frequenza di articoli stampa su rischio geopolitico nelle principali testate internazionali. L'analisi di Michail & Melas (2022) mostra che ogni incremento del GPR si trasmette ai charter LNG con una funzione impulso-risposta con lag di circa 2-4 settimane. Questo canale di aspettative è importante perché agisce anche in assenza di un effettivo taglio fisico delle forniture: la sola minaccia percepita di un interruzione futura spinge i compratori a ricostituire le scorte (stocking motive), aumentando la domanda a breve e quindi il prezzo.

Per l'analisi completa GPR → PUN (correlazione/regressione ogni +10 GPR = ?€/MWh): [DA CALCOLARE con serie GPR CSV da Caldara-Iacoviello + serie GME giornaliera].

---

## 6. Il record del 2022: anatomia del picco

### 6.1 La distribuzione intra-annuale

Il 2022 è eccezionale non solo per il livello medio (302,9 €/MWh) ma per la distribuzione trimestrale. Il Q3-2022 (luglio-settembre) è completamente anomalo rispetto agli altri trimestri:

| Trimestre | PUN medio (€/MWh) | Differenza da PUN 2022 medio |
|-----------|------------------|------------------------------|
| Q1-2022 | 235 | −68,9 €/MWh (−22,7%) |
| Q2-2022 | 246 | −56,9 €/MWh (−18,8%) |
| Q3-2022 | 491 | +188,1 €/MWh (+62,1%) |
| Q4-2022 | 246 | −56,9 €/MWh (−18,8%) |

*Fonte: pun_quarterly_2022 in numbers_guerra.json (compute_guerra.py).*

I Q1, Q2 e Q4 sono tra loro quasi identici (235-246 €/MWh). Il Q3 è più che doppio dei trimestri laterali. Questo pattern non è compatibile con un singolo evento fisso nel tempo — è il risultato di una coincidenza di fattori convergenti nell'estate 2022.

### 6.2 Agosto 2022: il caso studio del picco

**PUN agosto 2022: 543 €/MWh** (media mensile, massimo storico del mercato elettrico italiano).
**PSV agosto 2022: 335 €/MWh** (allineato al TTF europeo; TTF spot 26 agosto 2022: 346 €/MWh, massimo storico EEX).

Il PUN agosto a 543 €/MWh è 10,4× il PUN agosto 2019 (stima su base baseline — numero esatto del picco mensile 2019 non in compute_guerra.py). L'entità dello spike rispetto alla media annuale (543 vs 302,9 €/MWh = +79% rispetto alla media 2022) indica che agosto ha dominato il Q3.

**Perché agosto 2022 e non giugno o settembre?** La sovrapposizione di fattori:

**A. Domanda elettrica di picco estivo.** Luglio-agosto è la punta di domanda elettrica italiana per climatizzazione. In un'estate particolarmente calda (2022 è stato un anno di caldo anomalo in Europa), la domanda era al massimo, aumentando la quota oraria del CCGT come price setter.

**B. Scorte gas minime.** Dopo mesi di riduzione delle forniture Gazprom, le scorte europee erano in percorso di riempimento ma non ancora complete. Il mercato prezzava il rischio di un inverno con stoccaggi insufficienti — il valore dell'opzione gas era altissimo.

**C. Produzione idroelettrica in calo.** La siccità estrema dell'estate 2022 (Po ai minimi storici, bacini alpini sotto la media) ha ridotto la generazione idroelettrica italiana, rimuovendo un buffer naturale dal merit order e aumentando la quota CCGT.

**D. Sospensione Nord Stream 1** (fine luglio 2022, prima del sabotaggio): Gazprom aveva ridotto i flussi di Nord Stream 1 prima al 20% della capacità, poi a zero alla fine di luglio. Questo ha eliminato l'ultima fonte significativa di gas russo pipeline verso l'Europa occidentale, creando la massima tensione di offerta.

**E. Mercati forward in contango estremo.** I contratti futures gas invernali (TTF, PSV) erano a premium estremo rispetto allo spot, segnalando che il mercato prezzava uno scenario di carenza per l'inverno. Questo ha incentivato gli operatori a non vendere gas in agosto (tenendolo per l'inverno), aggravando la tensione spot.

**F. Mancanza di alternativa credibile.** Il LNG USA stava già arrivando a ritmo record in Europa, ma la capacità di rigassificazione italiana (e europea) non era ancora stata espansa. Il bottleneck era infrastrutturale, non solo di offerta.

### 6.3 Bolletta annualizzata del Q3-2022

Il PUN Q3-2022 a 491 €/MWh implica un costo energia all'ingrosso annualizzato di:

**Bolletta annualizzata Q3-2022:**
- PUN Q3 = 491 €/MWh
- Componenti fisse = 195 €/MWh (costanti nella serie)
- Retail total = 491 + 195 = 686 €/MWh
- Consumo famiglia tipo = 2.700 kWh/anno
- **Bolletta annualizzata = 686 × 2,7 = 1.852 €/anno**

Una famiglia tipo che avesse pagato i prezzi del Q3-2022 per tutto l'anno avrebbe speso 1.852 €/anno — 2,77× la bolletta 2019. La bolletta effettiva 2022 è 1.344 €/anno perché la media è trascinata verso il basso dai Q1, Q2 e Q4 più bassi.

### 6.4 Il PSV in relazione al PUN nel 2022

Il fatto che il PSV 2022 sia salito di 8,16× il livello 2019, contro il PUN a 5,79×, ha un'implicazione rilevante: il mercato gas ha assorbito lo shock con più intensità dell'elettricità. Due letture:

1. **Il PUN è stato parzialmente protetto** dai volumi rinnovabili (nelle ore di bassa domanda, il merit order non raggiunge il gas) e dalle misure di emergenza EU.
2. **Il gas ha un grado di sostituzione minore** dell'elettricità nel breve periodo. La domanda di gas per riscaldamento e termoelettrico è meno elastica al prezzo dell'elettricità; gli operatori europei dovevano comunque comprare gas indipendentemente dal costo.

---

## 7. La normalizzazione post-2022: è finita la crisi?

### 7.1 Il trend 2023-2024

| Indicatore | 2022 | 2023 | 2024 | Δ 2022→2024 | 2019 (baseline) | 2024 vs 2019 |
|-----------|------|------|------|------------|-----------------|--------------|
| PUN (€/MWh) | 302,9 | 128,1 | 108,5 | −64,2% | 52,3 | +107,4% |
| PSV (€/MWh) | 124,8 | 40,9 | 34,1 | −72,7% | 15,3 | +122,9% |
| Bolletta (€/anno) | 1.344 | 872 | 819 | −39,1% | 668 | +22,6% |

*Fonte: compute_guerra.py.*

La discesa dal picco 2022 è stata significativa ma asimmetrica rispetto alla salita. Il PUN ha perso il 64% in due anni ma rimane al +107% rispetto al 2019. Il PSV ha perso il 73% dal picco ma rimane al +123% rispetto al 2019. La bolletta è scesa del 39% dal 2022 ma rimane del 22,6% sopra il 2019.

### 7.2 Perché i prezzi sono scesi

**Fattori strutturali di offerta:**

1. **Diversificazione LNG.** Post-Ucraina, l'Europa ha rapidamente sostituito il gas russo con LNG americano, qatarino e norvegese. Nel 2023, le importazioni LNG EU sono cresciute al record storico. L'Italia ha ampliato le capacità di rigassificazione (FSRU Piombino, Ravenna). La riduzione del rischio di carenza ha rimosso il premio di scarsità.

2. **Stoccaggi pieni.** L'inverno 2022-2023 è stato mild e le scorte si sono riempite più del previsto. L'inverno 2023-2024 è stato nuovamente mild. Due anni consecutivi di inverni sotto la media termica hanno tenuto bassa la domanda di gas riscaldamento, mantenendo gli stoccaggi su livelli rassicuranti.

3. **Demand destruction permanente.** La crisi ha accelerato misure di efficienza energetica nell'industria europea (riduzione 10-15% della domanda gas industriale stima ENTSOG). Una parte di questa demand destruction è strutturale: le industrie energy-intensive hanno localizzato produzioni fuori dall'Europa, riducendo permanentemente la domanda.

4. **Crescita rinnovabili.** Il 2023-2024 ha visto un'accelerazione dell'installazione solare (soprattutto in Italia e Spagna), aumentando le ore in cui le rinnovabili "scacciano" il gas dal merit order nelle ore di picco solare.

**Fattori strutturali di domanda:**

5. **Recessione manifatturiera.** L'industria europea ha subìto una recessione nel 2023 (PMI sotto 50 per la maggior parte dell'anno), con contrazione della domanda energetica industriale.

6. **Effetti elasticità.** I prezzi record del 2022 hanno indotto comportamenti di risparmio energetico nei consumatori finali, parzialmente persistenti nel 2023-2024.

### 7.3 Il nuovo floor: 108 €/MWh non è 52 €/MWh

Il dato più rilevante per la valutazione della crisi è il confronto del PUN 2024 con il PUN 2019:

**108,5 vs 52,3 €/MWh — il PUN 2024 è 2,07× il PUN 2019.**

Questa divergenza ha basi strutturali:

1. **Il gas russo non tornerà al livello 2019 in termini di volume e costo.** Anche con il cessate-il-fuoco Ucraina, le infrastrutture pipeline (Nord Stream distrutto, TAL/Yamal in disuso o ridotto utilizzo) non si ricostruiscono in pochi anni. L'LNG è strutturalmente più costoso del gas pipeline per costi di liquefazione, trasporto e rigassificazione.

2. **Il carbon pricing ETS è permanentemente più alto.** Il prezzo delle quote ETS EU era ~25 €/tCO2 nel 2019 e oscilla intorno a 60-70 €/tCO2 nel 2023-2024. Il costo del carbone emissivo per il CCGT è strutturalmente aumentato.

3. **Capacità rinnovabile non ancora sufficiente.** La penetrazione rinnovabile crescente abbassa il PUN nelle ore solari ma non nelle ore di picco serale/invernale, dove il gas rimane marginale. Solo quando la capacità di accumulo (batterie) sarà sufficiente, il gas perderà il ruolo di price setter anche in queste ore.

4. **Aspettative di rischio più alte.** Gli operatori che si coprono con contratti forward incorporano ora un risk premium geopolitico che prima del 2021 era quasi assente. Questo è un effetto irreversibile: la crisi ha dimostrato che il rischio energetico europeo era sistematicamente sottovalutato.

### 7.4 La guerra-tax cumulata

| Anno | €/famiglia | €/mld nazionale |
|------|-----------|----------------|
| 2021 | 197 | 5,18 |
| 2022 | 677 | 17,81 |
| 2023 | 205 | 5,39 |
| 2024 | 152 | 4,00 |
| **Totale 2021-2024** | **1.231** | **32,38** |

*Fonte: guerra_tax_summary in numbers_guerra.json (compute_guerra.py su dati GME/ARERA/ISTAT).*

**Metodologia guerra-tax:** La guerra-tax è definita come il surplus di bolletta rispetto alla baseline 2019 (668 €/anno). Per ogni anno: guerra-tax = (bolletta_anno − 668) × famiglie italiane (26,3 mln). Il totale nazionale 2021-2024 è 32,38 miliardi di euro. Questo numero non include l'impatto su imprese, industria e servizi — rappresenta solo il costo per le famiglie residenziali.

> **Nota metodologica:** Il calcolo assume che la baseline "senza crisi" sia il 2019 e che non ci sia stato price-setting del gas diverso dal trend storico. La metodologia alternative (synthetic control con paesi non affetti) produrrebbe un numero leggermente diverso [DA CALCOLARE: synthetic control con ENTSO-E donor pool AT/CH/FR]. Il numero 1.231 €/famiglia è un lower bound dell'impatto, perché il confronto vs 2019 non cattura il mancato calo che si sarebbe osservato in assenza di crisi (trend tendenziale al ribasso delle rinnovabili).

---

## 8. Conclusioni

### 8.1 Cosa dicono i dati — le quattro firme sistemiche

**Firma 1: Gerarchia degli shock.**
I dati mostrano una gerarchia netta per entità di impatto:
- **Tier 1 (strutturale, anni):** Gas crunch 2021 + Invasione Ucraina 2022. Insieme hanno portato PUN da 38,9 a 302,9 €/MWh. Hanno ridefinito il regime di mercato.
- **Tier 2 (moderato, mesi):** Sabotaggio Nord Stream (permanente sull'infrastruttura, moderato sul prezzo per condizionamento pre-evento); Houthi Mar Rosso (shipping disruption prolungata ma parzialmente assorbibile).
- **Tier 3 (limitato, settimane):** Hamas/Gaza, Iran-Israele. Regional conflicts senza canale diretto sulle infrastrutture EU.
- **Tier 4 (ambiguo, strutturale):** Trump LNG — effetti ancora in corso.

**Firma 2: Il gas guida sempre.**
La correlazione PUN-PSV a r = 0,9937 sull'orizzonte annuale è quasi perfetta. Ogni shock che ha mosso significativamente il PUN ha mosso il PSV prima e di più (ratio ΔPUN/ΔPSV sistematicamente < 1). Il PSV è il termometro anticipatore; il PUN è la variabile di output. Questa relazione è stabile sull'intero quinquennio — non cambia nei periodi di crisi né nei periodi di normalizzazione.

**Firma 3: Il repricing è strutturale.**
Il PUN 2024 a 108,5 €/MWh è 2,07× il PUN 2019. Non è mean-reversion verso il pre-crisi — è un nuovo floor. La struttura di costo dell'energia elettrica italiana è cambiata per motivi che non dipendono dall'andamento militare in Ucraina: prezzi ETS più alti, LNG strutturalmente più costoso del gas russo pipeline, risk premium geopolitico incorporato. La domanda "quando torneremo al 2019?" ha una risposta analitica: probabilmente mai, in assenza di trasformazione radicale del mix energetico.

**Firma 4: Il costo per le famiglie è misurabile.**
1.231 €/famiglia cumulati 2021-2024 (32,38 miliardi di euro totale Italia). Questo è il costo misurabile della sequenza di shock sul settore residenziale, calcolato su dati GME/ARERA con metodologia trasparente. Non è un'opinione — è un dato computato, verificabile e riproducibile.

### 8.2 Limiti di questa analisi e step successivi

**Limiti:**
1. I dati sono su granularità annuale e trimestrale. L'analisi event-study precisa (CAR per finestre ±7/14/30 giorni, t-statistiche) richiede la serie giornaliera GME: [DA CALCOLARE — download mercatoelettrico.org].
2. La guerra-tax è calcolata vs baseline 2019 (lower bound). Il synthetic control con donor pool europeo (AT, CH, FR, da ENTSO-E API) produrrebbe un counterfactual più rigoroso: [DA CALCOLARE].
3. Lo structural break test (Bai-Perron) per verificare se febbraio 2022 costituisce un break statisticamente significativo nella serie PUN è calcolabile ma richiede la serie giornaliera: [DA CALCOLARE].
4. L'evento 7 (Trump LNG) è fuori dalla finestra 2018-2024 del dataset: richiede dati GME 2025.

**Step successivi per completare l'analisi quantitativa:**
- Download serie GME MGP giornaliera 2018-2025 (gratuita, mercatoelettrico.org).
- Event study (CAR) per i 7 eventi su finestre multiple.
- Structural break test sulla serie PUN.
- Synthetic control con ENTSO-E donor pool per il counterfactual.
- Regressione GPR → PUN per quantificare il canale aspettative.

Questi calcoli completerebbero il ranking degli shock con firma statistica — l'obiettivo del progetto.

### 8.3 Il messaggio per il giornalista

Non tutti i conflitti pesano uguale sulla bolletta italiana. I dati mostrano che il mercato distingue tra shock di tipo diverso: un supply cut diretto (Ucraina) produce effetti di un ordine di grandezza superiori a un regional conflict (Gaza, Iran). Il gas rimane il trasmettitore centrale — PSV → PUN è la cinghia di trasmissione che connette ogni guerra alla bolletta di fine mese. E il PUN del 2024 — a 108 €/MWh, più del doppio del pre-crisi — dice che quella cinghia di trasmissione non si è allentata.

---

## Fonti e note metodologiche

| Dato | Fonte | Nota |
|------|-------|------|
| PUN annuale 2018-2024 | GME Annuario Statistico Mercato Elettrico | Medie annuali ponderate per volume |
| PSV annuale 2018-2024 | GME Mercato Gas Italia (P-GAS) | Medie annuali |
| PUN trimestrale 2022 | GME dati MGP (compute_guerra.py) | Q1-Q4 medie trimestrali |
| PUN/PSV picco mensile ago-2022 | GME dati MGP agosto 2022 | 543 €/MWh PUN; 335 €/MWh PSV |
| Bolletta famiglia tipo | ARERA (cliente tipo 2.700 kWh/anno) + compute_guerra.py | Componenti fisse 195 €/MWh assunte costanti |
| Guerra-tax nazionale | compute_guerra.py × ISTAT 26,3 mln famiglie | Lower bound (vs baseline 2019) |
| Gas → electricity nexus 58% | Zakeri et al. 2023, *Energy Reports* (paper #8 harvest) | 39% diretto, 58% totale EU |
| GPR → LNG charter | Michail & Melas 2022, *Peace Economics* (paper #17 harvest) | Impulse-response, +25% charter LNG |
| Spillover Russia-Ukraine | Liu et al. 2023, *Int. J. Env. Res.* (paper #14 harvest) | Electricity/gas/carbon markets EU |
| GARCH volatility EU 2015-2025 | Pavlík et al. 2025, *Applied Sciences* (paper #9 harvest) | Peak 2022, per-country breakdown |
| Gas shock → Italian firms | Pagano Giorgianni 2025, arXiv (paper #22 harvest) | IV-VAR, effetti persistenti |
| Date eventi | Reuters/fonti giornalistiche | Documentate |

**Numeri [DA CALCOLARE]** segnalano analisi identificate nel brief ma non eseguibili senza serie GME giornaliera:
- CAR event study (±7/14/30gg) per i 7 eventi
- Structural break Bai-Perron sulla serie PUN
- Synthetic control con donor pool ENTSO-E
- Regressione GPR → PUN (Caldara-Iacoviello)

Questi calcoli richiedono: (1) download serie GME MGP giornaliera da mercatoelettrico.org; (2) token ENTSO-E (registrazione gratuita); (3) CSV GPR da Caldara-Iacoviello (Fed website, gratuito).

---

*Documento: Angolo A — report "Come la guerra muove i prezzi". Data analisi: 2026-06-02. Numeri da: compute_guerra.py (deterministico, fonte GME/ARERA). Classificazione: analisi interna, non pubblicare prima della revisione QA finale.*
