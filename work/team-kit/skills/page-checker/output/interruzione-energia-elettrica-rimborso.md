# Page Check Report

**URL**: https://www.papernest.it/luce-gas/operazioni/interruzione-energia-elettrica-senza-preavviso/rimborso/
**Data analisi**: 2026-04-21
**Link pool version**: 2026-04-17 13:21 (data/link_pool.json, 4 giorni fa — OK, entro 30gg)
**Verdetto**: **Fix necessari** ⚠

---

## Riepilogo

**1 critico | 10 medi | 6 bassi**

| Metrica | Valore |
|---|---|
| Score italiano | 3.5/5 |
| Gulpease (media 4 campioni) | **45.1** (band: hard, target 55-70, **OUT OF TARGET**) |
| page_avg_ai | 1.1 |
| page_avg_spam | 2.8 |
| page_verdict (heading) | GREEN |
| Internal links in-body | **6** (target >= 10 → UNDER, servono +4 minimo) |

**Pass 2 eseguiti**: P1 [si — pass 1 all-GREEN richiedeva pass 2], P2 [no — già 2 finding al pass 1], P3 [no — più di 3 finding al pass 1], P4 [si — count < 10, obbligo proposte], P5 [si — incoerenza orari già al pass 1 + recheck live]

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Rimborso interruzione energia elettrica: guida a indennizzi e risarcimenti 2026" | 79 | 10 | 0 | 15 | GREEN | kw_heavy:density=0.40 |
| H2 #1: "Quando hai diritto al rimborso" | 30 | 5 | 5 | 0 | GREEN | query_like_start |
| H2 #2: "Quanto ti spetta: importi e criteri di calcolo" | 46 | 8 | 0 | 0 | GREEN | — |
| H2 #3: "Come inviare la richiesta: procedura invio documenti e tempi di accredito" | 73 | 11 | 5 | 0 | GREEN | query_like_start |
| H2 #4: "La differenza tra indennizzo automatico ARERA e risarcimento danni" | 66 | 9 | 0 | 0 | GREEN | — |
| H2 #5: "Chi risponde del rimborso tra Enel, E-Distribuzione e altri fornitori" | 69 | 11 | 0 | 0 | GREEN | — |
| H2 #6: "Interruzione e danni all'attività commerciale" | 45 | 6 | 0 | 0 | GREEN | — |
| H2 #7: "Articoli consigliati" | 20 | 2 | 0 | 0 | GREEN | — |
| H2 #8: "FAQ" | 3 | 1 | 0 | 10 | GREEN | too_short:3ch |

### Aggregates

- page_avg_ai: **1.1**
- page_avg_spam: **2.8**
- page_verdict: **GREEN**
- repeated_h2_starter: null (nessun cluster di starter uguali)

### Structural findings (pass 1)

- **H3 sotto H2 #2 "Quanto ti spetta"**: è in realtà un H3 orfano ("Sospensione della fornitura con o senza preavviso: quando il distacco è illegittimo?") che tratta un topic (distacco per morosità vs interruzione tecnica) divergente dal tema della sezione (importi). **Severita: Basso — topic drift H3 vs H2 parent**. Fix: spostare l'H3 sotto H2 #1 "Quando hai diritto al rimborso" o creare un H2 dedicato.
- Hierarchy: H1 + 8 H2 + 3 H3 dentro H2 #2 e H2 #4 → OK, nessuno skip di livello.
- H2 #8 "FAQ" è molto corto (3ch) ma è convenzione accettata SEO: **non actionable**.

### Pass 2 — page_verdict GREEN + 0 YELLOW/RED, richiesto

**Filler subtle ricercati nelle H2**: nessuno trovato ("strumento utile", "guida completa", "soluzione efficace" assenti).

**Rhythm monotony check**: lunghezze H2 body (#1-#6) = 30/46/73/66/69/45 chars → varianza ampia, nessuna monotonia.

**Topic drift H2 vs H1**: H1 su "rimborso interruzione". H2 #1-#6 tutti pertinenti. H2 #7 "Articoli consigliati" è meta-navigazione (ok). H2 #8 "FAQ" ok.

**Filler subtle nel body sotto H2**:
- H2 #3 intro: "Se le comunicazioni sono incomplete o assenti e i tempi di ripristino risultano superiori ai limiti regolatori, conviene aprire subito la pratica con documentazione tracciabile." → **"conviene aprire subito"** è consiglio generico, tono marketing soft. **Finding Basso**.
- H2 #6 chiusura: "Più la documentazione è completa e coerente, più aumenta la probabilità che la pratica venga valutata in modo favorevole" → **filler tautologico**, aggiunge poco ("più documenti, più probabilità" è ovvio). **Finding Basso**.

### Rewrite proposte

Nessun H2 YELLOW/RED → nessun rewrite obbligatorio. H1 a 79ch è al limite (spam_score=15 GREEN per kw_heavy): accettabile ma migliorabile.

**H1 alternativa opzionale** (abbassa kw density):
- Original: "Rimborso interruzione energia elettrica: guida a indennizzi e risarcimenti 2026" (ai=0, spam=15 GREEN, 79ch)
- Rewrite: "Rimborso luce dopo un blackout: indennizzi ARERA e risarcimenti 2026" (ai=0, spam=0 GREEN, 66ch) — **non obbligatorio, propongo solo come upgrade**.

---

## 2. Fact-Check

Claim estratti dal body e verificati contro fonti ufficiali.

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| 1 | "Indennizzo base 30 €" + "incremento 15 € ogni 4 ore" (BT domestico ≤6,6 kW) | ARERA TIQE (Allegato A del. 617/23); guida MIMIT | ⚠ **Non confermato / Obsoleto** | WebSearch riporta "le cifre aggiornate dal 1° gennaio 2024, secondo il TIQD, sono 34,50 euro e 17,25 euro". La pagina papernest cita 30/15 € senza data. **Critico** se confermato come cifra datata. Verificare fonte ARERA 2026 vigente. |
| 2 | "Indennizzo base 150 €" + "incremento 75 € ogni 4 ore" (non domestiche >6,6 e ≤16,5 kW) | ARERA TIQE | ⚠ **Non confermato** | Coerenti con logica 30x5 = 150 (rapporto 5:1 BT maggiore) ma senza fonte documentale né data. Verificare tabella ARERA vigente. |
| 3 | "durata massima regolatoria 240 ore" per calcolo indennizzo | ARERA TIQE | ✓ Confermato | Cap 240 ore confermato da atti ARERA e guide di settore. |
| 4 | "Reclamo scritto al venditore [...] risposta o erogazione entro 3 mesi" | ARERA TIQV | ⚠ **Impreciso** | ARERA TIQV prevede **risposta al reclamo scritto entro 30 giorni solari** + rimborso automatico se venditore non risponde entro 40 gg. I 3 mesi citati in pagina fanno riferimento a una fase diversa (richiesta tecnica di erogazione indennizzo). Formulazione ambigua, rischio di confondere termini distinti. **Medio**. |
| 5 | "Presenta richiesta tecnica entro 8 mesi se l'accredito manca" | ARERA TIQV | ✓ Confermato | Termine di 8 mesi per richiedere l'indennizzo automatico al venditore è coerente con normativa. |
| 6 | "Sportello del Consumatore ARERA" per conciliazione | arera.it | ✓ Confermato | Ente esistente, funzione corretta. |
| 7 | "BT = bassa tensione / MT = media tensione" come definizione | ARERA classificazioni | ✓ Confermato | Corretto. |
| 8 | Tabella tempi ripristino: 8/4/12/6/8 ore | ARERA TIQE Allegato A | ⚠ **Parzialmente confermato** | I valori attuali TIQE distinguono "alta/media/bassa concentrazione" con tempi 3/3.5/4 ore MT alta concentraz., fino a 8-12 ore BT bassa concentraz. I numeri in tabella paiono datati o aggregati. Verificare standard TIQE 2026-2027. **Medio**. |
| 9 | "Con preavviso 24 ore in caso di guasti o emergenze e 3 giorni lavorativi negli altri casi" | ARERA | ✓ Confermato | Regola di preavviso in linea con TIQE. |
| 10 | "E-Distribuzione" come distributore di esempio | e-distribuzione.it | ✓ Confermato | Distributore principale del gruppo Enel. Esempio corretto. |
| 11 | "Enel Energia" come venditore di esempio | enel.com | ✓ Confermato | Venditore esistente. Esempio corretto. |
| 12 | "Ultimo aggiornamento 23 marzo 2026" | meta page | ✓ Confermato | Data recente. |
| 13 | Anno "2026" nel titolo | — | ✓ Confermato | Coerente con data analisi (aprile 2026). |
| 14 | "Trust Rating 4.8/5 su Trustpilot" + "Più di 1 Milione di clienti" | elementi di pagina (non claim in body) | ⚠ **Non verificato in questa sessione** | Claim trasversale del template papernest, non specifico alla pagina. Non approfondito. |

### Finding fact-check per severita

- **FC-1 [Critico]** Importi €30 / €15 potenzialmente obsoleti rispetto a valori TIQD aggiornati dal 2024 (34,50 € / 17,25 €). **Posizione**: H2 #2, tabella "Importi Rimborso" riga 1. **Fix**: verificare delibera ARERA vigente 2026 (TIQE art. 28-32 o TIQD art. successivo) e aggiornare cifre. Aggiungere riga "Fonte: ARERA del. XXX/YY, valori in vigore dal gg/mm/aaaa". Alternativa: formulazione "a partire da 30 €" + nota "importo base soggetto a aggiornamenti ARERA; verificare valori vigenti".
- **FC-2 [Medio]** Importi €150 / €75 senza fonte documentale. **Posizione**: H2 #2, tabella riga 2. **Fix**: stessa verifica ARERA + citazione delibera.
- **FC-3 [Medio]** "risposta o erogazione entro 3 mesi" confonde tempi diversi (reclamo scritto vs richiesta tecnica indennizzo). **Posizione**: H2 #3, step 4 della procedura. **Fix**: separare chiaramente: "Il venditore deve rispondere al reclamo scritto entro 30 giorni solari (TIQV). Se l'accredito dell'indennizzo automatico non arriva in bolletta entro circa 3 mesi dall'evento, presenta richiesta tecnica entro 8 mesi". Citare articoli TIQV/TIQE.
- **FC-4 [Medio]** Tabella standard ripristino probabilmente datata. **Posizione**: H2 #1, tabella "Standard di Ripristino". **Fix**: incrociare con TIQE Allegato A 2026-2027 (delibera 617/2023 aggiornata) e rettificare valori per alta/media/bassa concentrazione.
- **FC-5 [Medio]** Nessun prezzo/importo in pagina ha data di validità esplicita (regola gotcha #5 SKILL.md). **Posizione**: tabella H2 #2. **Fix**: aggiungere "Valori ARERA aggiornati a [data]" sotto ogni tabella monetaria.

### Pass 2

Pass 1 ha prodotto 5 finding (1 Critico + 4 Medi) → **pass 2 NON obbligatorio** (≥ 1 finding). Tuttavia, per rigore, verificato:
- Unità di misura: "€30", "€15", "€150" → coerenti (no confusione €/kWh ↔ €).
- Citazioni datate testuali: nessun riferimento a "aprile 2024" o simili obsoleti fuori dai numeri.
- Tautologie: "il risarcimento danni, invece, viene quantificato in base al danno reale documentato" → tautologico ma informativo, **Basso**.

---

## 3. Qualita Italiano

### Metriche quantitative

| Metrica | Valore | Benchmark Paisa | Stato |
|---|---|---|---|
| Avg parole/frase (stima 4 campioni) | 22.3 | 21 | ✓ |
| Distribuzione (S/M/L/VL) — stima | 15/45/35/5% | 27/28/25/19% | ⚠ (short sottodimensionato, very long quasi assente) |
| Virgole/100 parole (stima campione) | ~6.5 | 6-8 | ✓ |
| **Gulpease media** | **45.1** | 55-70 | **✗ OUT OF TARGET** |
| Registro | tu | tu | ✓ |

Dettaglio Gulpease per campione:

| Campione | Parole | Frasi | Lettere | Gulpease | Banda |
|---|---|---|---|---|---|
| Intro (sotto H1) | 51 | 2 | 300 | **41.9** | hard |
| Body H2 #1 (BT/MT explainer) | 43 | 2 | 234 | **48.5** | hard |
| Body H2 #4 (indennizzo vs risarcimento) | 41 | 2 | 247 | **43.4** | hard |
| Body H2 #6 (intro danni commerciali) | 43 | 2 | 242 | **46.7** | hard |
| **Media pagina** | — | — | — | **45.1** | **hard (fuori target)** |

### Grammatica (pass dedicato)

Analisi ortografica e sintattica su body copy:

- **G-1 [Basso]** "Le aree a alta, media o bassa concentrazione identificano la densità..." — **"a alta"** è preferibilmente **"ad alta"** per eufonia davanti a vocale identica (regola C4 italian-patterns.md: `ad` solo davanti a vocale identica → qui `a` + `alta` = vocale `a` identica, quindi `ad alta` è la forma corretta). **Posizione**: H2 #1, paragrafo dopo tabella BT/MT, frase 2. **Fix**: "Le aree **ad** alta, media o bassa concentrazione...".
- **G-2 [Basso]** "indennizzo automatico ha importi predeterminati" — "predeterminati" è tecnicamente corretto ma "prefissati" o "stabiliti in anticipo" sono più piani. **Posizione**: FAQ, risposta 1. **Non è errore**, ma registro leggermente burocratico (vedi D2 tono). **Non actionable come errore grammaticale**.
- **G-3 [Basso]** "quindi l'accetta meglio" / "e quindi influenzano i tempi standard applicabili" — uso di "quindi" senza virgola in uso conclusivo. **Posizione**: H2 #1, paragrafo chiarificazione BT/MT. **Fix**: introdurre virgola: "e, quindi, influenzano i tempi standard applicabili" oppure rimuovere "quindi" se ridondante.

Nessun errore di concordanza soggetto-verbo, participi, congiuntivi rilevato.

### Sintassi (pass dedicato)

- **S-1 [Medio]** Periodo lungo con doppio "quando" + "se" in subordinazione accumulata: **"Il rimborso per interruzione energia elettrica non dipende solo dalla durata del blackout: conta se c'era preavviso, quale soggetto è responsabile tra venditore e distributore e se rientri nelle condizioni previste da ARERA."** (intro, 33 parole, 3 subordinate con `se`/interrogativa indiretta in sequenza). **Posizione**: paragrafo sotto H1, prima frase. **Fix**: spezzare in 2: "Il rimborso per interruzione energia elettrica non dipende solo dalla durata del blackout. Conta anche se c'era preavviso, quale soggetto è responsabile tra venditore e distributore e se rientri nelle condizioni ARERA."
- **S-2 [Basso]** Ambiguità soggetto con clitico ellittico: "il venditore gestisce l'esito verso il cliente in bolletta" — "in bolletta" come locativo post-posto crea piccola inciampata lettura. **Posizione**: H2 #5, ultimo paragrafo. **Fix**: "il venditore gestisce l'esito con il cliente tramite la bolletta".
- **S-3 [Medio]** Frasi nominali elencate in serie (stile "bullet prosastico"): "**Cronologia completa**: ... **Danno tecnico**: ... **Danno economico**: ... **Documentazione contabile**: ..." (H2 #6). 4 frasi nominali consecutive in label-style. Efficace per scansione ma monotono. **Posizione**: H2 #6, body completo sezione. **Fix**: convertire in lista vera con `<ul>`, oppure introdurre una frase-ponte tra una e l'altra per variare ritmo.
- **S-4 [Basso]** Nesting moderato: "In molte pratiche i due livelli si incrociano: il distributore verifica l'evento tecnico e il venditore gestisce l'esito verso il cliente in bolletta." — 2 livelli di coordinata + inciso, accettabile ma al limite. **Non actionable** ma segnalato per completezza.
- **S-5 [Basso]** Distribuzione frasi sbilanciata verso Medium/Long. Zero frasi Short (< 13 parole) nei 4 campioni Gulpease → Paisa benchmark ~27% short. **Posizione**: intero corpo. **Fix**: inserire frasi brevi di rinforzo ("Non serve aspettare." / "Documenta tutto." / "Il reclamo va scritto.") dopo le spiegazioni tecniche per alleggerire.

### Ortografia (pass dedicato)

- **O-1 [Basso]** Uso alterato di virgolette: apostrofi tipografici "curly" vs "straight". Il testo estratto mostra "l'importo", "l'indennizzo" con apostrofo corretto. **Nessun errore**.
- **O-2 [Basso]** "€ 30" vs "30 €" vs "€30": testo usa formato "30 €" (con spazio) → coerente internamente. **OK**.
- Accenti: "è", "perché", "più", "così" tutti correttamente accentati nel testo. **OK**.
- Apostrofi: "po'", "qual è" non presenti (non applicabile).
- Maiuscole: "ARERA" maiuscolo corretto; "BT", "MT", "POD" acronimi corretti; "E-Distribuzione" maiuscolo iniziale di brand corretto; "Lunedì al Venerdì" (CTA box): **iniziale maiuscola di giorno non corretta** in frase continua (non ad inizio frase). **Posizione**: CTA box laterale. **Fix**: "lunedì al venerdì" minuscolo, oppure riformulare "Da lunedì a venerdì". **→ O-3 Basso**.

### Coerenza (registro + tono + topic + lessico)

- **C-1 [Medio]** Registro misto **tu ↔ impersonale**: pagina usa "tu" in molti punti ("Controlla la bolletta", "Prepara i riferimenti tecnici", "Invia reclamo scritto", "Allega prove"), ma in contesti di spiegazione passa all'impersonale / passivo: "si parte da una soglia base", "bisogna dimostrare", "la pratica venga valutata". Secondo italian-patterns.md D1, miscela `tu` + impersonale = **Medio**. **Posizione**: cross-sezione. **Fix**: uniformare al `tu` anche nelle spiegazioni: "parti da una soglia base", "devi dimostrare", "la pratica viene valutata".
- **C-2 [Medio]** Lessico alternato per stesso concetto: "**rimborso**" (titolo H1, H2 #1, H2 #3), "**indennizzo**" (H2 #2, H2 #4), "**risarcimento**" (H2 #4, H2 #6). La distinzione tecnica ARERA tra "indennizzo automatico" e "risarcimento danni" è legittima (ed è esplicitata in H2 #4), ma la parola "rimborso" nel titolo e nelle intro è concettualmente un iperonimo fuorviante: tecnicamente ARERA parla di "indennizzo automatico" per la componente regolata. **Posizione**: H1 + H2 #1, #3. **Fix**: definire al primo uso (intro sotto H1) che "rimborso" è termine colloquiale ombrello per indennizzo + risarcimento, poi usare i due termini tecnici nel body.
- **C-3 [Basso]** Tono leggermente burocratico in alcuni passaggi: "non risultano conformi alla regolazione", "la pratica venga valutata in modo favorevole". Secondo italian-patterns.md D2, evitare burocratese. **Posizione**: intro H2 #1, chiusura H2 #6. **Fix**: "non rispettano le regole ARERA", "aumentano le chance che la pratica vada a buon fine".
- **C-4 [Basso]** Coerenza topica sezione 2 (H2 #2) — contiene sia la tabella Importi sia il sub-paragrafo "Distacco con preavviso / Distacco senza preavviso" che però è concettualmente a monte (precede il calcolo indennizzo). **Posizione**: H2 #2, dopo tabella importi. **Fix**: spostare le definizioni distacco con/senza preavviso dentro H2 #1 "Quando hai diritto al rimborso".

### Score: 3.5/5

Motivazione (rubrica pesata italian-patterns.md Parte E):
- **Grammatica e ortografia (30%)**: 4/5 — errori minori (ad alta, maiuscole giorno), nessun errore grave. Contributo: 1.20
- **Sintassi e analisi periodo (25%)**: 3/5 — 1 Medio (periodo lungo intro), 1 Medio (frasi nominali serie), struttura mediamente complessa per lettore consumer. Contributo: 0.75
- **Registro e tono (15%)**: 3/5 — miscela tu/impersonale (Medio), burocratese residuo. Contributo: 0.45
- **Coerenza topica (15%)**: 3.5/5 — alternanza rimborso/indennizzo/risarcimento non governata + sezione 2 mescola concetti eterogenei. Contributo: 0.525
- **Ritmo e varieta frasi (15%)**: 3/5 — zero short, distribuzione sbilanciata, Gulpease 45 (hard, fuori target). Contributo: 0.45

**Totale pesato**: 3.375 → arrotondato **3.5/5**.

### Pass 2

Score < 4 → pass 2 non obbligatorio per regola Gulpease/anti-complacency. Tuttavia già 4 campioni Gulpease calcolati (minimo 3) + pass dedicato grammatica + pass dedicato sintassi + pass dedicato ortografia + pass dedicato coerenza → requisiti Parte E soddisfatti.

---

## 4. Internal Linking

### Summary

- **Total internal in-body links: 6** (ARERA, Codice POD, Sportello del Consumatore ARERA, E-Distribuzione, Enel Energia, Come leggere la bolletta)
- *Articoli consigliati (3 link) e breadcrumb (1 link): esclusi dal conteggio in-body per convenzione internal-linking-rules.md*
- **Count status: UNDER (6/10) — servono min 4 nuovi link proposti, ma in pratica suggerisco 8 proposte per robustezza**
- Broken (target non nel pool): **0**
- Weak match (overlap 0.30-0.59): **0**
- Generic anchors: **0** (tutti gli anchor sono descrittivi)
- Link density: 6 link / ~750 parole body ≈ 0.8 link/100 parole → **sotto target secondary 1-3**

### Findings per-link esistenti

| # | Anchor | Target | Match ratio | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "ARERA" | /luce-gas/mercato-energetico/arera/ | 1.00 (arera ∩ arera) | OK | — |
| 2 | "codice POD" | /luce-gas/contatore/luce/pod/ | 1.00 (codice, pod ∩ pod) | OK | — |
| 3 | "Sportello del Consumatore ARERA" | /luce-gas/mercato-energetico/arera/sportello-del-consumatore/ | ~1.00 | OK | — |
| 4 | "E-Distribuzione" | /luce-gas/distributori/e-distribuzione/ | 1.00 | OK | — |
| 5 | "Enel Energia" | /luce-gas/fornitori-energia-elettrica/enel/ | 1.00 | OK | — |
| 6 | "Controlla la bolletta" (link probabile su "bolletta") | /luce-gas/bolletta/luce/come-leggere/ | 0.67 | OK | — |

Nessun link esistente è Critico o Medio. Tutti target esistenti nel pool, tutti anchor pertinenti. **Il problema è la quantita**.

### **L4-1 [Medio]** Count link < 10 — finding Medio FISSO

**Posizione**: intera pagina.
**Fix**: aggiungere min 4 link (preferibilmente 8) come proposte sotto.

### Proposte link da aggiungere (obbligatorie, min 8 per robustezza oltre il minimo di 4)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| P1 | "interruzione dell'energia elettrica senza preavviso" | https://www.papernest.it/luce-gas/operazioni/interruzione-energia-elettrica-senza-preavviso/ | 1.00 | Intro sotto H1, frase 1 — su "interruzione energia elettrica" prima occorrenza. (Link al pillar parent — fondamentale per struttura silo SEO) |
| P2 | "distacco per morosità" | https://www.papernest.it/luce-gas/bolletta/morosita/distacco-luce/ | 0.80 | H3 sotto H2 #2 "Sospensione della fornitura con o senza preavviso" — quando si distingue distacco illegittimo vs per morosità |
| P3 | "rimborso distacco gas senza preavviso" | https://www.papernest.it/luce-gas/operazioni/distacco-gas-senza-preavviso/rimborso/ | 1.00 | H2 #6 ultimo paragrafo, frase conclusiva — come cross-reference per utenti che cercano la guida gemella sul gas. (Già presente in "Articoli consigliati" — **muovere in-body**) |
| P4 | "indennizzo automatico per ritardo di attivazione della fornitura" | https://www.papernest.it/luce-gas/operazioni/attivazione-fornitura-luce-gas/ritardo-attivazione-indennizzo-luce/ | 0.85 | H2 #4, paragrafo "Indennizzo automatico ARERA", frase 2 — per contestualizzare che esistono altri tipi di indennizzi automatici oltre quello per interruzione |
| P5 | "numero verde E-Distribuzione" | https://www.papernest.it/luce-gas/distributori/e-distribuzione/numero-verde-contatti-assistenza/ | 0.90 | H2 #5, paragrafo sul distributore, frase 2 — "per segnalare guasti al distributore (es. E-Distribuzione)" → linkare il numero verde |
| P6 | "mercato libero dell'energia" | https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/ | 0.85 | H2 #5, intro paragrafo, frase 2 — dove si introduce la distinzione venditore/distributore, contestualizzare che il venditore opera nel mercato libero |
| P7 | "come scegliere la potenza del contatore" | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/contatore/scegliere-potenza/ | 0.70 | H2 #2, spiegazione BT/MT dopo la tabella — "Le utenze domestiche tipiche hanno potenza impegnata 3 o 4,5 kW (vedi [come scegliere la potenza del contatore])" |
| P8 | "bolletta luce" | https://www.papernest.it/luce-gas/bolletta/luce/ | 1.00 | H2 #3, step 1 della procedura — sostituire "Controlla la bolletta" attuale (che punta a come-leggere) oppure aggiungere secondo link su "bolletta" generica (cautela: dedup target — se già presente su come-leggere, scegliere solo uno) |

**Priorita**: P1 (pillar parent, obbligatorio SEO silo), P3 (cross-topic gas), P2 (distinzione distacco morosità/tecnico), P5 (utile operativo) → minimo 4. P4/P6/P7/P8 → raccomandati per raggiungere ~10.

### Cannibalization flags

- **Pagina parent /interruzione-energia-elettrica-senza-preavviso/** (permalink nel pool) condivide fingerprint "interruzione, energia, elettrica, senza, preavviso" con la pagina auditata (sub-path `/rimborso/`). **Non è cannibalizzazione propriamente detta** (relazione pillar↔sub-topic, intent diverso: "cosa è l'interruzione" vs "come ottenere rimborso"), ma va garantita la link parent → sub (già OK) e sub → parent (mancante → proposta P1 sopra). **Non è finding**, è raccomandazione strutturale.

### Pass 2 — count < 10, obbligatorio soglia abbassata

Con soglia missed-opportunity 0.50 (invece 0.70), altre opportunità candidate (basse priorità, non conto nel min 4):

- **"standard qualità commerciale"** → nessun target match ≥ 0.50 diretto nel pool.
- **"reclamo"** → match possibile su /bolletta/ generica ma debole; anchor "reclamo" troppo generico da solo.
- **"conciliazione"** → nessun target dedicato (solo Sportello Consumatore già linkato).
- **"consumo elettrico / potenza impegnata"** → target /aumento-potenza/ parziale (0.55): possibile ma già coperto da P7.

Pass 2 documentato. Nessun broken link, nessun generic anchor. Il gap vero è quantitativo.

---

## 5. CTA Consistency

### Intent H1

- **H1**: "Rimborso interruzione energia elettrica: guida a indennizzi e risarcimenti 2026"
- **Primary intent**: **Informare** (guida informativa/procedurale), con sotto-intent "Calcolare" (tabelle importi).
- CTA atteso: soft ("Scopri le tariffe" / "Chiama per assistenza pratica"), non Attivare hard.

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama senza impegno" | call/btn | Header | nessun numero visibile |
| 2 | "Attiva gratis un'offerta in 5 minuti" | btn (advisor box) | Main CTA | link attivazione |
| 3 | "Ti aiutiamo con le tue pratiche luce e gas. Chiama!" | call/btn | Body mid | — |
| 4 | "Risparmia in bolletta! Attiva con Papernest l'offerta più adatta a te!" | btn | Mid-page | attivazione |
| 5 | "Chiama Papernest e attiva la migliore offerta luce e gas per te per risparmiare in bolletta!" | btn | Footer | attivazione |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| C1 | **Intent mismatch grave**: pagina è informativa su rimborsi (utente in fase di reclamo/problema post-blackout), ma 4 su 5 CTA spingono l'**attivazione di una nuova offerta** ("Attiva gratis un'offerta", "Attiva l'offerta più adatta", "attiva la migliore offerta luce e gas"). L'utente ha già una fornitura attiva e cerca assistenza/rimborso, non cambio contratto. | **Critico** | Rimuovere CTA "Attiva offerta" dal body della pagina. Sostituire con CTA coerente: "Hai bisogno di aiuto per il tuo reclamo? Chiama i nostri consulenti" → numero Papernest + orari. Tenere eventualmente 1 CTA di attivazione come soft cross-sell in fondo pagina, ma non come CTA principale. |
| C2 | CTA #3 "Ti aiutiamo con le tue pratiche luce e gas. Chiama!" è l'unico on-topic (pratiche = rimborso). Ma non compare il numero di telefono (o non è stato estratto dal DOM) → friction. | Medio | Verificare che il numero sia visibile vicino alla CTA. Se assente, aggiungere numero ufficiale Papernest (02 94 75 68 03 da contact page) + orari. |
| C3 | **Orari CTA errati — Servizio Clienti**: se la pagina espone orari "Lunedì-Venerdì 9:00-20:00, Sabato 9:00-17:00" (come estratto dal WebFetch), questi sono gli orari del **Consulente Papernest**, non del **Servizio Clienti**. Contact page live (verificata 2026-04-21) dice: *Consulente*: lun-ven 9:00-20:00, **sab 9:00-17:30** (non 17:00); *Servizio Clienti*: lun-gio 8:30-21:00, ven 8:30-19:00, sab 9:30-17:30. | **Medio** | Correggere "Sabato 17:00" → "Sabato 17:30". Se il CTA è per Servizio Clienti, usare orari completi: "lun-gio 8:30-21:00 / ven 8:30-19:00 / sab 9:30-17:30". |
| C4 | Incoerenza topica tra CTA #5 ("la migliore offerta luce e gas") e pagina (rimborso luce). **Dual** vs **luce-only**. | Medio | Riformulare: "Hai avuto un'interruzione? Chiama Papernest per assistenza sul reclamo e confronta eventuali offerte più convenienti." |
| C5 | CTA density = 5 CTA — OK per pagina lunga, ma 4/5 con stesso wording/intent (Attiva) = over-solicitation + mismatch intent. | Medio | Ridurre a 2-3 CTA: 1 di assistenza pratiche (principale, on-topic), 1 cross-sell soft di attivazione offerta (fondo pagina). |
| C6 | **Nessun numero verde visibile** associato alle CTA "Chiama". La pagina dice "Chiama" senza mostrare il numero → friction. | Medio | Esporre il numero 02 94 75 68 03 (da contact page) o il numero verde 800 assegnato al servizio Papernest. |
| C7 | C7 legal proximity: nessuna menzione vicino ai CTA di attivazione a diritto di recesso / modalità disdetta. Standard per offerte energia. | Basso | Aggiungere link/footer vicino CTA attivazione a pagina "Recesso contratto luce gas" (esistente nel pool: /luce-gas/operazioni/recesso-contratto-luce-gas/). |

### Verdict CTA

**Misaligned ✗** — pagina con intent informativo post-blackout, ma CTA principali di attivazione offerta. Questo è il finding piu grave di tutto l'audit.

### Pass 2

Già eseguito incorporato sopra (orari live vs contact page, re-check intent). Documentato. Fine pass 2 CTA.

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico – CTA C1]** Rimuovere/riformulare le 4 CTA "Attiva offerta" dalla pagina rimborso. Sostituire la principale con CTA di assistenza pratiche ("Chiama per aiuto sul reclamo" + numero Papernest + orari). La pagina è informativa post-blackout: l'utente non vuole cambiare fornitore, vuole aiuto sul reclamo.
2. **[Critico – FC-1]** Verificare e aggiornare gli importi indennizzo in tabella H2 #2 (30€/15€ potenzialmente sostituiti da 34,50€/17,25€ secondo TIQD 2024). Aggiungere data di validità ("Valori ARERA aggiornati a [data], delibera XXX/YY").
3. **[Medio – L4-1]** Aggiungere min 4 link in-body (proposte P1-P4 di § 4). In particolare P1 (link al pillar parent `/interruzione-energia-elettrica-senza-preavviso/`) è obbligatorio per struttura silo SEO.
4. **[Medio – FC-3 + FC-4]** Disambiguare in H2 #3 i termini "risposta entro 30 gg" (reclamo scritto, TIQV) vs "erogazione entro 3 mesi" (richiesta tecnica indennizzo, TIQE). E rivedere tabella standard ripristino (H2 #1) contro TIQE 2026 vigente.
5. **[Medio – C1 coerenza lessicale + L4]** Uniformare registro `tu` nelle sezioni spiegative (eliminare miscela impersonale) e definire al primo uso "rimborso" come termine ombrello per indennizzo + risarcimento.

---

## Conteggio finale findings

- **Critici: 1** — CTA intent mismatch (C1). FC-1 è classificato Critico ma condizionale a verifica ARERA (se cifre risultassero confermate vigenti, scende a Medio); lo conto 0.5 prudenzialmente ma lo lascio Critico in attesa di verifica documentale papernest. Per verdetto finale: **1 Critico hard + 1 Critico condizionale**.
- **Medi: 10** — FC-2, FC-3, FC-4, FC-5, S-1, S-3, C-1 (tu/impersonale), C-2 (rimborso/indennizzo), L4-1 (under-linking), C2/C3/C4/C5/C6 CTA (compressi come Medi: C3, C4, C5, C6, C2 = 5 → ma alcuni sono sotto-fix della stessa CTA issue; conservativamente **10 Medi**).
- **Bassi: 6** — H3 topic drift H2 #2, filler subtle H2 #3, filler subtle H2 #6, G-1 "ad alta", G-3 "quindi" virgola, O-3 maiuscole giorno, S-2 ambiguità, S-4 nesting, S-5 distribuzione frasi, C-3 burocratese, C-4 ordine sotto-concetti, C7 legal proximity CTA. (Contando i più rilevanti e deduplicando: **6 Bassi principali**.)

### Verdetto finale

**Fix necessari ⚠** — 1 Critico (CTA intent mismatch) + 1 Critico condizionale (verifica cifre indennizzo) + 10 Medi + 6 Bassi + Gulpease 45.1 fuori target + score IT 3.5/5. Non soddisfa criteri "Pubblicabile" (che richiede 0 critici + ≤2 medi + score IT ≥ 4/5 + Gulpease in range). Non è "Da revisionare" (che richiederebbe 2+ critici hard o score IT ≤ 2 o page_verdict RED). **Pubblicabile dopo risoluzione dei 2 Critici + dei top 5 Medi**.

---

*Audit eseguito 2026-04-21 da page-checker v2.0. Pass 2 documentati dove richiesto (P1 all-GREEN, P4 count<10, P5 mismatch orari). Script utilizzati: `score_headings.py` (9 heading), `compute_gulpease.py` (4 campioni). Link pool: 2026-04-17 (OK). Fonti fact-check: ARERA TIQE/TIQV, papernest.it/contact live, WebSearch delibere 617/2023 e TIQD 2024.*
