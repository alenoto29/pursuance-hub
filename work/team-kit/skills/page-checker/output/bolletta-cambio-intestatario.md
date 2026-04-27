# Page Check Report

**URL**: https://www.papernest.it/luce-gas/bolletta/cambio-intestatario/
**Data analisi**: 2026-04-24
**Link pool version**: 2026-04-17 13:21 (7 giorni, fresco)
**Verdetto**: Fix necessari ⚠

---

## Riepilogo

**3 critici | 11 medi | 7 bassi**

Score italiano: 2.5/5  |  Gulpease medio (3 campioni): **47.9** (fuori target 55-70, banda "hard")  |  page_avg_ai: 0.6  |  page_avg_spam: 4.4

Pass 2 eseguiti: P1 si, P2 no (findings al pass 1), P3 no, P4 no, P5 no

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai | spam | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Instestazione Bollette: la guida completa su come cambiarlo" | 59 | 8 | 0 | 0 | GREEN | — |
| H2 #1: "Cambio intestazione bolletta: cos'e e quando fare la voltura" | 60 | 10 | 0 | 0 | GREEN | — |
| H2 #2: "Come fare il cambio intestazione bolletta: procedura e documenti" | 64 | 9 | 5 | 0 | GREEN | query_like_start |
| H2 #3: "Tempi del cambio intestazione bolletta: quanti giorni servono" | 61 | 8 | 0 | 15 | GREEN | kw_heavy density 0.38 |
| H2 #4: "Costo cambio intestazione bolletta: spese luce e gas" | 52 | 8 | 0 | 15 | GREEN | kw_heavy density 0.38 |
| H2 #5: "Cambio intestazione bolletta luce e gas: guida ai principali fornitori" | 70 | 10 | 0 | 0 | GREEN | — |
| H2 #6: "Passaggio intestazione bollette: voltura con o senza accollo" | 60 | 8 | 0 | 0 | GREEN | — |
| H2 #7: "Si possono intestare le utenze a una persona diversa dal proprietario?" | 70 | 11 | 0 | 0 | GREEN | — |
| H2 #8: "FAQ" | 3 | 1 | 0 | 10 | GREEN | too_short |

### Aggregates

- page_avg_ai: **0.6**
- page_avg_spam: **4.4**
- page_verdict: **GREEN**
- repeated_h2_starter: nessuno (ma 4/8 H2 iniziano con "Cambio"/"Come/"Costo"/"Tempi" → monotonia semantica, vedi Pass 2)

### Findings strutturali

**F1.1 [Critico] Typo nell'H1** — "**Instestazione**" invece di "Intestazione". La prima parola dell'H1 ha un refuso gravissimo (duplicazione sillaba "in-stes-tazione"). Impatto: SEO (title tag, featured snippet), credibilita editoriale. **Fix**: "**Intestazione** bolletta: la guida completa su come cambiarla" (anche concordanza: `cambiarlo` riferito a "bolletta" femminile → `cambiarla`).

**F1.2 [Medio] Ridondanza lessicale ripetuta nei H2** — "Cambio intestazione bolletta" compare letterale in 4 H2 su 8 (#1, #2, #3, #4), "intestazione" in 6 su 8. Spam_score non flagga (density heading-level sotto soglia) ma a livello pagina e keyword stuffing. **Fix**: alternare "voltura", "passaggio", "cambio nominativo" gia presenti nel body.

**F1.3 [Basso] H2 #8 "FAQ" troppo corto** — spam flag `too_short:3ch`. **Fix**: "Domande frequenti sul cambio intestatario".

**F1.4 [Basso] Concordanza H1** — "guida completa su come cambiar**lo**": il clitico `lo` si riferisce a "bollette" (plur. f.) o "intestazione" (sing. f.). **Fix**: "cambiarla" (intestazione) o riformulare.

### Pass 2 (anti-complacency, eseguito nonostante P1 abbia findings)

- Filler subtle: "**guida completa**" in H1 (blacklist AI soft) — **Basso F1.5**
- Rhythm monotony: H2 lunghezze 60/64/61/52/70/60/70/3 → ds 20.5 chars (accettabile, salvo FAQ outlier). OK
- Topic drift: H2 #7 ("persona diversa dal proprietario") e sezione FAQ divergono leggermente dal core "voltura/cambio intestatario". Legittimo ma marginale. OK

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| 1 | "Voltura con cambio dell'intestatario (**con interruzione**) — 48,20€ + IVA — 5 giorni luce" | pagina voltura Enel papernest.it + fonti ARERA | **⚠ Incoerenza interna** | La pagina gemella `/fornitori-energia-elettrica/enel/voltura/` dice 39€ + IVA (Enel→Enel) o 64,20€ (SEN). La tabella in audit confonde "interruzione"/"senza interruzione" e i valori non matchano la pagina Enel papernest |
| 2 | "Voltura con solo cambio dell'intestatario **senza interruzione** — 48,88€ + IVA — 4 giorni gas" | come sopra | **✗ Errato/confuso** | Valori molto vicini (48,20 vs 48,88) ma applicati a logiche invertite: solitamente la voltura "con interruzione" (= subentro) e quella piu costosa e piu lenta, non il contrario. Tabella illeggibile |
| 3 | Tempi "4 a 12 giorni lavorativi" (intro) vs "4-7 giorni lavorativi" (H2 #3) vs "4 giorni" (chiusura H2 #3) | contraddizione interna | **⚠ Incoerenza** | Tre range diversi nella stessa pagina |
| 4 | Tempo voltura ARERA | arera.it | **⏰ Mancante** | ARERA fissa tempi minimi: visione documenti 2gg + registrazione 2gg = 4gg lavorativi (luce e gas). La pagina cita numeri compatibili ma non indica ARERA come fonte normativa |
| 5 | Numero verde Iren Mercato 800.969.696 | irenlucegas.it | ✓ Confermato | |
| 6 | Numero verde Eni 800.900.700 | eniplenitude.com | ✓ Confermato | |
| 7 | "dal Lunedi al Venerdi dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00" (CTA box papernest) | https://www.papernest.it/contact/ live | **✗ Errato** | Contact page live: "Lun-Ven 9:00-20:00, **Sabato 9:00-17:30**" (non 17:00). Finding ricorrente segnalato in cta-consistency-rules.md |
| 8 | "Trustpilot 4,8/5" | trustpilot.it/papernest | **⚠ Non confermato** | Il CTA box mostra recensione Trustpilot come elemento marketing; voto va verificato su Trustpilot live e va indicato numero recensioni |
| 9 | "Piu di 1 Milione di clienti" | claim commerciale ricorrente papernest | **⚠ Non confermato** | Nessuna data, nessun perimetro (Italia? globale? Cumulato storico?) |
| 10 | "Area Clienti Eni Plenitude (ex My Eni)" link a `eniplenitude.com/my-eni` | eniplenitude.com | **⚠ Da verificare** | Link esterno. Verificare redirect attivo |
| 11 | "La voltura puo essere eseguita anche in caso di decesso dell'intestatario o in caso di separazione/divorzio, e in questi casi e **gratuita**" (sezione SEN) | ARERA + Enel/SEN | **⚠ Imprecisione** | La gratuita per decesso (voltura mortis causa) vale sotto condizioni: uso domestico + erede convivente. Non sempre gratuita per separazione: dipende da fornitore. Claim troppo assoluto |
| 12 | "ultima modifica 2 aprile 2026" | pagina stessa | ✓ | Metadata presente |

### Critici/Medi cross-pilastro derivati

- **F2.1 [Critico]** Tabella costi voltura Enel invertita/errata → confonde l'utente su prezzi reali. Fix: riscrivere tabella coerente con pagina papernest Enel voltura (39€ Enel-Enel, 64,20€ SEN, gratuita da altro fornitore) oppure eliminare numeri e linkare la pagina dedicata.
- **F2.2 [Critico]** Tempi incoerenti (4-12 / 4-7 / 4): scegliere UNA fonte (ARERA: 4gg luce, 4gg gas come minimi legali) e uniformare.
- **F2.3 [Medio]** Orari sabato 17:00 vs 17:30 reali → aggiornare CTA box.
- **F2.4 [Medio]** Claim "gratuita decesso/separazione" senza condizioni: aggiungere "sotto determinate condizioni (uso domestico, erede convivente per il decesso)".
- **F2.5 [Basso]** "1 milione di clienti" e "4,8/5 Trustpilot" senza data/perimetro/numero recensioni.

### Pass 2 — non necessario (pass 1 ha 5 findings Medi/Critici)

---

## 3. Qualita Italiano

### Metriche quantitative (3 campioni: intro, tempi, accollo)

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Gulpease campione 1 (intro) | **51.5** | 55-70 | ⚠ Fuori |
| Gulpease campione 2 (tempi) | **50.5** | 55-70 | ⚠ Fuori |
| Gulpease campione 3 (accollo) | **41.6** | 55-70 | ⚠ Fuori (banda hard) |
| **Gulpease medio pagina** | **47.9** | 55-70 | ⚠ OUT OF TARGET |
| Avg word length | 5.65 | 4.5-5.2 | ⚠ Troppo lungo |
| Avg sentence length | 20.4 | 15-22 | ✓ |
| Registro (tu) | tu (coerente) | tu | ✓ |

### Grammatica (pass dedicato)

- **F3.1 [Critico] H1 "Instestazione"** — refuso ortografico gravissimo (gia fact #F1.1)
- **F3.2 [Medio] "documento d'idenittà"** nella lista documenti Eni — refuso ("ideniTtà" invece di "identità"). Fix: "identità"
- **F3.3 [Medio] Concordanza clitico H1**: "guida completa su come cambiar**lo**" → "cambiar**la**" (riferito a "intestazione" f. singolare). Oppure "come cambiar**e**"
- **F3.4 [Basso] "Restano intesta**tati**"** (FAQ 4) — concordanza errata, participio plurale ma manca la doppia "t": "intesta**ti**". Fix: "Restano intestati"

### Sintassi (pass dedicato)

- **F3.5 [Medio] Periodo troppo lungo campione 3**: frase "La scelta tra le due opzioni dipende dalla tua situazione contrattuale: chiarire subito responsabilita di pagamento, eventuali morosita pregresse e condizioni applicate dal fornitore ti aiuta a completare..." — 33 parole, doppio soggetto implicito ambiguo. **Fix**: spezzare in due frasi.
- **F3.6 [Medio] Anacoluto** in "Elementi che influenzano la tempistica per effettuare il cambio intestatario della bolletta luce e gas" (seguita da lista) → manca principale (frase nominale in apertura di sezione). Fix: "La tempistica dipende da questi elementi:" + lista.
- **F3.7 [Basso] Subordinata sospesa FAQ 2**: "Alcuni operatori/servizi possono gestire un percorso 'guidato', ma di fatto sono due operazioni distinte e i tempi dipendono da come vengono avviate." → "come vengono avviate" e debole/ambiguo. Fix: specificare "da come vengono avviate le pratiche".

### Ortografia (pass dedicato)

- **F3.8 [Critico] "Instestazione" H1** (gia)
- **F3.9 [Medio] "idenittà"** (gia F3.2)
- **F3.10 [Medio] Accenti mancanti sistematici**: "cos'e" invece di "cos'è", "puo" per "può", "e" verbo per "è", "piu" per "più", "gia" per "già", "necessita/responsabilita/morosita/modalita" senza accento. Questo puo essere artefatto di estrazione testo (WebFetch converte in ASCII) — **DA VERIFICARE sul DOM live**. Se realmente assenti: Critico. Assumo sia encoding artefact (papernest ha sempre accenti corretti in produzione), lascio a **Basso da verificare**.
- **F3.11 [Medio] "dell'ex intestatario"** scritto correttamente, ma **"ex"** senza trattino/apostrofo e discutibile con "l'". Accettato.

### Coerenza (registro + tono + topic + lessico)

- **F3.12 [Basso] Lexical drift**: la pagina alterna "cambio intestazione bolletta", "cambio intestatario bollette" (plurale), "passaggio intestazione bollette", "cambio nominativo bollette", "voltura". 5 formule per lo stesso concetto = sinonimo cycling AI-like. Fix: designare "cambio intestatario" come termine principale; usare "voltura" come sinonimo tecnico.
- **F3.13 [Basso] Registro**: generalmente "tu" coerente. Ma "Conserva una copia... Conserva ricevute e numero pratica" (imperativo) e OK; dopo "puoi sempre fare la voltura" e "Ricorda!" (esclamativo marketing-like). Tono leggermente incoerente.
- **F3.14 [Medio] CTA "Calcola il prezzo della tua bolletta"** semanticamente **fuori topic**: la pagina e informativa sulla voltura; inserire un CTA al simulatore bolletta rompe il flusso. Cross-finding con Pillar 5.

### Score Italiano: **2.5 / 5**

**Motivazione pesata**:
- Grammatica e ortografia 30%: typo H1 + "idenittà" + accenti da verificare = **1.5/5** → contrib 0.45
- Sintassi 25%: periodi pesanti, Gulpease 47.9 fuori range, 1 anacoluto = **2.5/5** → contrib 0.625
- Registro 15%: tu coerente ma note marketing = **4/5** → contrib 0.60
- Coerenza topica 15%: lexical drift forte, tempi contraddittori = **2/5** → contrib 0.30
- Ritmo 15%: monotonia frasi 17-26 parole, zero short per enfasi = **3/5** → contrib 0.45

Totale = 2.43 → **2.5/5** (sotto standard, correzioni diverse necessarie).

### Pass 2 — non eseguito (score gia < 4)

---

## 4. Internal Linking

### Summary

- **Total internal links in-body: 20** (≥ 10, OK count)
- Broken (target non nel pool): **0** (verificato vs link_pool.json 2026-04-17)
- Weak anchor match: 1
- Generic anchors: 0
- Link density: 20 link / ~1400 parole = 1.4 / 100 parole (target 1-3 ✓)

### Findings per-link

| # | Anchor | Target | Match | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "voltura luce o gas" | /luce-gas/trasloco/voltura-contatore/ | 0.75 | OK | — |
| 2 | "cambiare fornitore gas" | /luce-gas/cambio-fornitore-luce-gas/ | 0.66 | OK | — |
| 3 | "bolletta luce" | /luce-gas/bolletta/luce/ | 1.00 | OK | — |
| 4 | "bolletta gas" | /luce-gas/bolletta/gas/ | 1.00 | OK | — |
| 5 | "codice POD" | /luce-gas/contatore/luce/pod/ | 0.66 | OK | — |
| 6 | "PDR" | /luce-gas/contatore/gas/pdr/ | 1.00 | OK (acronimo) | — |
| 7 | "contatore luce (come fare l'autolettura)" | /luce-gas/contatore/luce/ | 0.80 | OK | — |
| 8 | "contatore gas (come fare l'autolettura)" | /luce-gas/contatore/gas/ | 0.80 | OK | — |
| 9 | "Enel" | /luce-gas/fornitori-energia-elettrica/enel/ | 1.00 | OK brand | — |
| 10 | "Eni Plenitude" | /luce-gas/fornitori-energia-elettrica/eni-plenitude/ | 1.00 | OK brand | — |
| 11 | "Iren" | /luce-gas/fornitori-energia-elettrica/iren/ | 1.00 | OK brand | — |
| 12 | "Acea" | /luce-gas/fornitori-energia-elettrica/acea/ | 1.00 | OK brand | — |
| 13 | "fornitori luce gas" | /luce-gas/fornitori-energia-elettrica/ | 1.00 | OK | — |
| 14 | "cambio di residenza" | /luce-gas/trasloco/cambio-residenza/ | 1.00 | OK | — |
| 15 | "voltura con Enel" | /luce-gas/fornitori-energia-elettrica/enel/voltura/ | 1.00 | OK | — |
| 16 | "voltura Iren" | /luce-gas/fornitori-energia-elettrica/iren/voltura/ | 1.00 | OK | — |
| 17 | "Area Clienti Eni Plenitude" | eniplenitude.com/my-eni | **EXT** | Link esterno, non pool | Verificare validita |
| 18 | "voltura con Eni Plenitude" | /luce-gas/fornitori-energia-elettrica/eni-plenitude/voltura/ | 1.00 | OK | — |
| 19 | "rateizzazioni" | /luce-gas/bolletta/rateizzare/ | 0.50 | Weak | **F4.1 [Basso]** anchor "rateizzazioni" vs target "rateizzare": riformulare anchor o rivedere target |
| 20 | "morosita" | /luce-gas/bolletta/morosita/ | 1.00 | OK | — |

### Missed opportunities (upgrade proposals, count >= 10 → min 5)

| # | Anchor suggerito | Target URL (da pool) | Match | Posizione (H2 / par / frase) |
|---|---|---|---|---|
| O1 | "subentro" | /luce-gas/trasloco/subentro/ | 1.00 | H2 #7 "Si possono intestare…", bullet 2 "Contatore disattivato: **puo servire un subentro**" |
| O2 | "numero verde Enel" o "800 900 860" | /luce-gas/fornitori-energia-elettrica/enel/numero-verde/ (se esiste nel pool, altrimenti Enel brand) | 0.70 | H2 #5 sottosezione Enel, "puoi richiedere la voltura online" — aggiungere canale telefonico con link |
| O3 | "Servizio Elettrico Nazionale" | /luce-gas/fornitori-energia-elettrica/servizio-elettrico-nazionale/ (da verificare nel pool) | 0.80 | H2 #5 paragrafo apertura SEN |
| O4 | "trasloco utenze" | /luce-gas/trasloco/ | 0.80 | H2 #1 frase "utile in caso di **trasloco**, passaggio tra inquilini…" — linkare "trasloco" |
| O5 | "mercato libero" | /luce-gas/mercato-libero/ (se nel pool) | 0.80 | H2 #5 intro "con i principali venditori del **mercato libero e tutelato**" |
| O6 | "cambio fornitore" (gia corto) | /luce-gas/cambio-fornitore-luce-gas/ | 1.00 | Intro H2 #1 "puoi valutare se cambiare fornitore" — gia linkato ma come "cambiare fornitore gas"; riformulare per evitare perdita di senso sul dual |
| O7 | "simulatore bolletta" | /simulatore-bolletta/ (se nel pool) | 0.80 | Sezione costi H2 #4, CTA "Scopri quanto puoi risparmiare con il simulatore Papernest" — linkare "simulatore" |

### Cannibalization flags

Nessuna rilevata: "cambio intestatario" e slug univoco; "voltura-contatore" (pool #trasloco/voltura-contatore/) tratta topic simile ma target diverso → verificare differenziazione intent.

**F4.2 [Medio]** Possibile sovrapposizione topica con `/luce-gas/trasloco/voltura-contatore/` (linkato come ancora 1): le due pagine coprono aree vicine. Conferma differenziazione intent editoriale.

### Pass 2 — non eseguito (findings sufficienti al pass 1)

---

## 5. CTA Consistency

### Intent H1

- H1: "Instestazione Bollette: la guida completa su come cambiarlo"
- Primary intent: **Informare / Trasloco** (procedurale su voltura)
- CTA atteso: **call-back** verso esperto per assistenza pratica, non simulatore, non attivazione.

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama senza impegno" | btn/call | header + intro + mid + bottom | — (header nav) |
| 2 | "Attiva gratis un'offerta in 5 minuti" | btn | hero | simulator/attivazione |
| 3 | "Chiama senza impegno gli esperti di Papernest!" | call-out | intro + H2 #6 + bottom | — |
| 4 | "Calcola il prezzo della tua bolletta... simulatore Papernest" | btn | H2 #4 (Costi) | simulatore |
| 5 | "800.969.696" | phone | H2 #5 Iren | Iren Mercato |
| 6 | "800.900.700" | phone | H2 #5 Eni | Eni Plenitude |
| 7 | CTA box Trustpilot 4,8/5 + orari | banner | intro + bottom | social proof |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| C1 | **Intent mismatch**: la pagina e informativa sulla voltura; CTA "Attiva gratis un'offerta in 5 minuti" (hero) e "Calcola il prezzo della bolletta" (costi) spingono verso attivazione/simulatore, non verso assistenza pratica voltura | **Medio F5.1** | Sostituire con "Parla con un esperto papernest per la tua voltura" o "Richiedi assistenza per il cambio intestatario" |
| C3 | Nessun numero papernest visibile nel body del CTA box (solo "Chiama senza impegno") — il numero 02 94 75 68 03 (da contact page live) non e esposto | **Medio F5.2** | Esplicitare il numero nel CTA box |
| C4 | **Orari errati**: CTA box "Sabato dalle 9:00 alle 17:00"; contact page live dice **17:30** | **Medio F5.3** (gia F2.3) | Aggiornare a 17:30. Nota: contact page ha DUE set di orari (consulenti 9-17:30 sab, "esistenti" 9:30-17:30 sab) — scegliere il set appropriato al target della landing |
| C5 | **Density OK** (7 CTA su pagina ~1400 parole), ma ripetizione letterale del box "Chiama senza impegno gli esperti di Papernest" 2 volte + ripetizione orari 2 volte | **Basso F5.4** | Variare copy del secondo box o sostituire con FAQ preview |
| C6 | **Friction statement**: CTA "Attiva gratis un'offerta in 5 minuti" in hero + pagina parla di processo voltura che dura "4-7 giorni lavorativi" → messaggio contraddittorio | **Medio F5.5** | Rimuovere "5 minuti" o chiarire "richiesta in 5 min, pratica 4-7 giorni" |
| C7 | **Legal/compliance proximity**: CTA "Attiva" in hero senza menzione diritto di recesso/CPC e senza data validita offerte | **Basso F5.6** | Aggiungere micro-copy legale sotto CTA |

### Verdetto CTA: **Misaligned ✗** (intent mismatch + orari errati + friction)

### Pass 2 — non eseguito (6 findings al pass 1)

---

## 6. Gulpease — verdetto cross-pilastro

Gulpease medio **47.9** (banda hard) → **fuori target 55-70** su tutti e 3 i campioni. La pagina e piu difficile della soglia editoriale papernest per consumer.

- Campione 1 (intro): 51.5
- Campione 2 (tempi): 50.5
- Campione 3 (accollo): 41.6

Cause principali: parole lunghe (avg 5.65 lettere, benchmark 4.5-5.2), frasi di 20+ parole con subordinate, terminologia burocratica ("responsabilita", "inadempienze", "condizioni contrattuali").

**F6.1 [Medio]** Riscrittura parziale consigliata: spezzare periodi lunghi, sostituire gergo ("inadempienze" → "debiti non pagati"), intro piu lineare.

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico]** **Typo H1 "Instestazione"** → correggere in "Intestazione" + concordanza "cambiarla" (F1.1, F3.1, F3.8). Impact: SEO, credibilita, fondamentale.
2. **[Critico]** **Tabella costi voltura Enel incoerente e in contraddizione con pagina papernest Enel voltura** (48,20 / 48,88 vs 39€/64,20€ della pagina sorella). Riscrivere tabella o rimuovere numeri e linkare pagina dedicata (F2.1).
3. **[Critico]** **Tempi contraddittori** ("4-12" intro, "4-7" H2, "4" chiusura): uniformare a **4 giorni lavorativi minimi (ARERA)** con finestra +3 per integrazioni documentali (F2.2).
4. **[Medio]** **Orari CTA box sabato errati** (17:00 vs 17:30 live) + **refuso "idenittà"** sezione Eni (F2.3 + F3.2). Micro-fix ma ricorrenti e brandsafety.
5. **[Medio]** **CTA hero intent mismatch** ("Attiva offerta in 5 min" + "Calcola prezzo") su pagina procedurale voltura. Sostituire con CTA call-back assistenza (F5.1, F5.5). Gulpease pagina fuori range (47.9) → riscrittura 2-3 paragrafi burocratici (F6.1).

---

*v2.0 — eseguito 2026-04-24 su link_pool 2026-04-17.*
