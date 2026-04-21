# Page Check Report

**URL**: https://www.papernest.it/luce-gas/guida/impianto-elettrico/quadro-elettrico-casa-schema/
**Data analisi**: 2026-04-21
**Link pool version**: `data/link_pool.json` 2026-04-17 (4 giorni — OK, non stale)
**Verdetto**: Fix necessari ⚠

---

## Riepilogo

**2 critici | 10 medi | 8 bassi**

Score italiano: 3/5  |  Gulpease media: 46.2 (OUT OF TARGET, banda `hard`)  |  page_avg_ai: 0.6  |  page_avg_spam: 4.4

Pass 2 eseguiti: P1 sì (page all-GREEN), P2 sì (0 finding pass 1 → pass 2 con date-check + normativa), P3 no (già >3 finding), P4 no (già >3 finding), P5 no (già >3 finding)

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Quadro elettrico casa: schema, componenti e normativa 2026" | 58 | 8 | 0 | 15 | GREEN | kw_heavy:density=0.38 |
| H2 #1: "Cos'è e a cosa serve il centralino di casa?" | 43 | 10 | 0 | 0 | GREEN | — |
| H2 #2: "I componenti e i moduli del quadro elettrico: come è composto" | 61 | 11 | 0 | 0 | GREEN | — |
| H2 #3: "Quadro elettrico a norma 2026: i requisiti di sicurezza (CEI 64-8)" | 66 | 12 | 0 | 0 | GREEN | — |
| H2 #4: "Schema Quadro Elettrico: come dividere le linee di casa" | 55 | 9 | 0 | 0 | GREEN | — |
| H2 #5: "Differenze tra lo schema per 3 kW e 6 kW" | 40 | 10 | 0 | 0 | GREEN | — |
| H2 #6: "Quando sostituire il quadro elettrico di casa?" | 46 | 7 | 5 | 15 | GREEN | query_like_start, kw_heavy:density=0.43 |
| H2 #7: "Quanto costa rifare o aggiornare il quadro elettrico?" | 53 | 8 | 0 | 0 | GREEN | — |
| H2 #8: "FAQ" | 3 | 1 | 0 | 10 | GREEN | too_short:3ch |

### Aggregates
- page_avg_ai: 0.6
- page_avg_spam: 4.4
- page_verdict: GREEN
- repeated_h2_starter: null

### Rewrite proposte
Nessun heading YELLOW/RED — nessuna rewrite obbligatoria.

### Pass 2 (obbligatorio: pass 1 all-GREEN)

Controlli eseguiti con soglie abbassate:

| Controllo | Risultato |
|---|---|
| Filler subtle ("guida completa", "strumento utile", "soluzione efficace") | Nessun match negli H2 |
| Rhythm monotony (H2 tutti stessa lunghezza ±3 char) | Lunghezze: 43/61/66/55/40/46/53/3 → varianza sana |
| Topic drift H2 vs H1 | Tutti gli H2 gravitano attorno al topic "quadro elettrico" |
| Near-duplicate H2 (primi 5 token) | Nessun duplicato |
| Hierarchy skip (H2→H4 senza H3) | Nessun skip: gerarchia H2>H3 corretta |
| Casing inconsistente su H2 | **H2 #4 "Schema Quadro Elettrico"** usa Title Case mentre gli altri H2 usano sentence case (H2 #1-3, #5-7). Finding Basso |

### Finding P1

| # | Finding | Severità | Posizione | Fix |
|---|---|---|---|---|
| H1.1 | Title Case incoerente: `Schema Quadro Elettrico` mentre gli altri H2 hanno sentence case | Basso | H2 #4 | Rewrite: "Schema del quadro elettrico: come dividere le linee di casa" |
| H1.2 | H2 #8 "FAQ" troppo corto (3 char), non descrittivo né SEO-friendly | Basso | H2 #8 | Rewrite: "Domande frequenti sul quadro elettrico di casa" |

---

## 2. Fact-Check

| # | Claim | Fonte verifica | Stato | Note |
|---|---|---|---|---|
| F1 | Normativa riferimento **CEI 64-8** | CEI, ABB, Vimar, Hager | ✓ Confermato | Normativa tecnica corretta per impianti utilizzatori in bassa tensione |
| F2 | "Almeno il **15%** del centralino deve restare libero" (riserva spazio) | CEI 64-8 8° ed. 2021, Vimar, nt24.it | ✗ **Errato** | L'8° edizione (vigente 2026) prescrive **30% di spazio libero** con minimo 2 moduli, non 15%. Il 15% era presente in vecchie varianti (V3) |
| F3 | FAQ: "per un impianto base **Livello 1** sono necessari almeno **due interruttori differenziali**" | ElettricoMagazine, Celio Impianti | ⚠ Parzialmente corretto | La norma richiede "protezione differenziale su almeno 2 circuiti indipendenti" — si può realizzare con 1 differenziale multipolare che serve 2 circuiti separati o con 2 differenziali. La formulazione è ambigua |
| F4 | "Un quadro elettrico ha una vita utile di circa **20-25 anni**" | Consenso settore | ⚠ Non confermato fonte specifica | Stima plausibile ma non normata. Accettabile come guideline pratica — aggiungere "secondo gli elettricisti" o fonte |
| F5 | H2 "Quadro elettrico a norma **2026**" | Stato normativo 2026 | ✓ Confermato | CEI 64-8 8° ed. è in vigore nel 2026 |
| F6 | Livello 1 richiede potenza di dimensionamento **6 kW** | ElettricoMagazine | ⚠ Omessa | La pagina non cita che Livello 1 ha come requisito impianto 6 kW — informazione rilevante mancante (vedi P3/P4 linguistica + completezza) |
| F7 | Costi 2026: componenti €250–500, manodopera €250–450, DiCo €80–150, totale €580–1.100 | Preventivi di mercato | ⚠ Non confermato (no fonte) | Range plausibile ma senza fonte. Manca data validità esplicita ("stima dei costi medi nel 2026" è generico) |
| F8 | Cavo montante: 3 kW → min 6 mm², 6 kW → consigliato 10 mm² | Pratica elettrotecnica | ⚠ Da contestualizzare | I 6 mm² per 3 kW sono oversized rispetto ai valori tipici (2,5 mm² per contatore 3 kW è comune nelle norme di installazione). Il 6 mm² riferito probabilmente al cavo montante dal contatore al quadro, non all'intera distribuzione. La pagina non lo chiarisce |
| F9 | Interruttore generale: 3 kW → 25 A, 6 kW → 32 o 40 A | CEI/IEC | ✓ Plausibile | 3 kW ≈ 13 A reali → magnetotermico 16 A sarebbe più tipico; 25 A come generale è accettabile. 6 kW ≈ 26 A → 32 A generale è corretto. Nota tecnica: valori sono indicativi, dipende dall'installazione |
| F10 | Autore: **Daniele Pjetri, Responsabile Operativo Energia** | Biografia papernest | ⚠ Non verificato | Nome presente. Ruolo da confermare interno |
| F11 | "Ultima modifica il **6 marzo 2026**" | Timestamp pagina | ✓ Confermato (data coerente) | 6 settimane dall'analisi — data recente |

### Pass 2 P2 (soglie abbassate)

Aggiunti controlli:

- **Date obsolete**: nessuna citazione "aprile 2025" o date fuori range → OK
- **Unità misura**: "kW" per contratto e "kWh" per consumo — uso coerente. Nessun errore MW/kW → OK
- **Claim tautologici**: "Un quadro aggiornato è la base fondamentale..." (intro) — retorico ma non falso
- **Numeri tondi sospetti**: €580–1.100 range ampio (quasi 2x) — tipico dei preventivi, accettabile ma manca break-down per caso base vs caso complesso (Basso)

### Finding P2

| # | Finding | Severità | Posizione | Fix |
|---|---|---|---|---|
| F2.1 | **Riserva spazio 15% errata**: la norma CEI 64-8 8° ed. 2021 prescrive 30% con minimo 2 moduli | **Critico** | H2 "Quadro elettrico a norma 2026", bullet #3 "Spazio residuo" | Correggere: "almeno il 30% del centralino deve restare libero (minimo 2 moduli)" |
| F2.2 | Claim vita utile 20-25 anni senza fonte | Basso | H2 "Quando sostituire il quadro elettrico di casa?", frase 1 | Aggiungere: "secondo le buone pratiche elettrotecniche" oppure rimuovere range numerico stringente |
| F2.3 | Costi 2026 senza data di validità esplicita + senza fonte | Medio | H2 "Quanto costa rifare o aggiornare il quadro elettrico?" + tabella | Aggiungere nota: "Stima aggiornata a marzo 2026, valori indicativi basati su preventivi medi raccolti su mercato italiano" |
| F2.4 | FAQ "almeno due interruttori differenziali" formulazione ambigua vs norma ("2 circuiti indipendenti") | Medio | FAQ #1 | Rewrite: "La CEI 64-8 impone almeno due circuiti indipendenti protetti da interruttori differenziali, così da garantire che un guasto non lasci l'intera casa al buio" |
| F2.5 | Cavo montante 6 mm² per 3 kW: cifra corretta per montante ma può confondere lettore (altre sezioni dell'impianto usano 2,5 mm²) | Basso | H2 "Differenze tra lo schema per 3 kW e 6 kW", tabella | Aggiungere nota di tabella: "valori riferiti al cavo montante dal contatore al quadro principale" |
| F2.6 | Omessa info: Livello 1 CEI 64-8 è dimensionato per 6 kW minimo — rilevante e non citato | Medio | H2 "Quadro elettrico a norma 2026" | Aggiungere frase: "La norma classifica gli impianti in 3 livelli (1 base, 2 standard, 3 domotico): il Livello 1 richiede una potenza di dimensionamento di 6 kW" |

---

## 3. Qualità Italiano (deep)

### Metriche quantitative

Campioni Gulpease (4):

| Campione | Posizione | Words | Sentences | Gulpease | Banda | Target |
|---|---|---|---|---|---|---|
| C1 | Intro "Cos'è il centralino" p.1 | 79 | 3 | **40.8** | hard | OUT OF TARGET |
| C2 | "Quadro a norma 2026" p.1 | 67 | 3 | **50.2** | hard | OUT OF TARGET |
| C3 | "Differenze 3 kW / 6 kW" p.1 | 77 | 3 | **49.1** | hard | OUT OF TARGET |
| C4 | FAQ #1 risposta | 63 | 2 | **44.7** | hard | OUT OF TARGET |

**Media pagina: 46.2 — banda `hard` — OUT OF TARGET (range ottimo 55-70)**

Distribuzione frasi (stima su campione):

| Categoria | Parole | Target % | Osservato |
|---|---|---|---|
| Short (5-12) | | ~27% | ~15% (sotto) |
| Medium (13-20) | | ~28% | ~25% |
| Long (21-30) | | ~25% | ~35% (sopra) |
| Very long (31+) | | ~19% | ~25% (leggermente sopra) |

Avg parole/frase osservato: ~26 (benchmark 21) — **testo appesantito da frasi lunghe**.

Virgole/100 parole osservato: ~7 (target 6-8) — OK.

Registro: **tu** (es. "la tua abitazione", "potrai riparare", "hai aggiunto", "ti permette") — coerente.

### Grammatica (pass dedicato)

Anomalia ricorrente: **frasi che iniziano con lettera minuscola dopo grassetto**. È un pattern strutturale della pagina — spesso intenzionale per listing, ma in diversi casi dopo punto fermo si ha minuscola.

Esempi di minuscole dopo punto (ortografia, non grammatica stricto sensu — vedi sezione Ortografia C):

| Posizione | Testo osservato |
|---|---|
| Bullet "Il contatore" | "si trova solitamente all'esterno o in un vano tecnico comune. **g**estisce la potenza..." |
| Bullet "Il quadro elettrico" | "è il dispositivo che comanda le singole linee di casa (luci, prese, elettrodomestici). **s**e l'impianto ha un problema..." |
| Bullet "Il modulo" | "immagina il modulo come un 'posto auto' vuoto: un centralino può avere ad esempio 12 o 24 posti..." |
| Bullet "Il componente" | "è l'apparecchio vero e proprio che viene installato nel modulo. **i** componenti principali..." |
| Paragrafo "Salvavita" | "monitora che la corrente in entrata sia uguale a quella in uscita. **s**e rileva una minima differenza..." |
| "Schema Quadro Elettrico" p.1 | "dividere le linee correttamente permette inoltre di..." (inizio frase con minuscola dopo punto) |
| "Quando sostituire" | "Un quadro elettrico ha una vita utile di circa 20-25 anni. **è** necessario pianificare..." (accento minuscolo invece di E maiuscola) |
| "Quanto costa" | "di seguito una stima dei costi medi nel 2026" (inizio paragrafo con minuscola) |
| "Differenze 3/6 kW" — paragrafo "Perché serve l'aiuto di un tecnico?" | "il valore in Ampere (A) della tabella indica..." (inizio paragrafo con minuscola) |
| "Differenze 3/6 kW" — stesso paragrafo | "se mantieni un interruttore da 25A con un contratto da 6 kW..." (inizio frase minuscola) |

Questi sono errori ricorrenti strutturali — 10+ occorrenze stimate. **Finding Medio cumulativo**.

Nessun errore di concordanza/congiuntivo/reggenza rilevato.

### Sintassi (pass dedicato)

| Fenomeno | Esempio | Severità |
|---|---|---|
| Frase lunga con nesting | Intro: "non solo un requisito tecnico, ma la base fondamentale per supportare i nuovi standard di consumo legati a domotica, piani a induzione e mobilità elettrica" — coordinate + subordinate | Basso (accettabile, ma pesa Gulpease) |
| Anacoluto / struttura zoppa | "I requisiti fondamentali oggi includono: un impianto che non rispetta questi criteri non solo è meno sicuro, ma non permette di ottenere la certificazione" — la frase dopo i `:` non contiene "i requisiti", devia su un'altra affermazione | **Medio** — anacoluto tra testata ("I requisiti includono:") e sviluppo (che invece parla di cosa succede a chi NON rispetta) |
| Ambiguità soggetto | "il quadro ha un compito di protezione: monitora costantemente il flusso..." | OK (soggetto chiaro) |
| Coordinate slegate | "**È** necessario pianificare una sostituzione se:" dopo il claim sulla vita utile — frasi brevi e staccate | OK (stile lista) |

### Ortografia (pass dedicato)

| # | Problema | Posizione | Severità |
|---|---|---|---|
| O1 | **Minuscola dopo punto** (vedi Grammatica, >10 occorrenze) | Ricorrente in tutti i bullet list e paragrafi dopo testata | **Medio** |
| O2 | Virgolette miste: "'posto auto' vuoto" (apostrofi dritti), "'altamente immune'" — uso di `'` tipografico misto con `"` | Bullet componenti + bullet Salvavita | Basso |
| O3 | "6 kW" vs "6kW" — coerenza unità con spazio. "25A" (senza spazio) vs "25 A" | Paragrafo "Differenze 3/6 kW" usa "25A" in narrativa ma "25 Ampere" in tabella | Basso |
| O4 | Anglismo "full electric" in corsivo/virgolette assente: andrebbe evidenziato come forestierismo | "una casa moderna e 'full electric'" — apostrofi, non corsivo | Basso |
| O5 | Emoji nelle bullet list (📟, ⚡, 🛋️, 🌙, 🍳, 🛀, ❄️, 👃, 🏠, 🔌, 🛠️, ⚠️) — uso pesante, non in linea con il tono editoriale tecnico | Ricorrente | Basso (stile — segnalare a design/editorial) |
| O6 | "è necessario" come inizio paragrafo con "è" minuscolo invece di "È" maiuscolo accentato | "Quando sostituire" primo paragrafo | Medio |

### Coerenza (registro + tono + topic + lessico)

- **Registro**: tu usato coerentemente (scopri/potrai/hai/ti permette) — OK
- **Tono**: informativo-pratico, tecnico moderato, accettabile per target consumer
- **Coerenza topica**: tutti gli H2 attengono al quadro elettrico. Sezione "Quanto costa" non ha break-down chiaro tra 3 kW e 6 kW → leggero drift (vedi F2.5)
- **Coerenza lessicale**:
  - **"centralino" vs "quadro elettrico"** alternati nella stessa pagina, con H2 #1 che lo equipara. Uso OK (sinonimia dichiarata) ma la sezione "Cos'è..." potrebbe fissare il termine principale e tornarci
  - **"salvavita" vs "differenziale" vs "interruttore differenziale"** — intercambiabili ma la pagina li spiega (OK)
  - "DiCo" (Dichiarazione di Conformità) introdotta in tabella senza expand. In FAQ viene esplicitata. → fissare prima menzione (Medio)

### Score: 3/5

Motivazione pesata:
- Grammatica/ortografia 30% → 2/5 (minuscole dopo punto ricorrenti — Medio strutturale)
- Sintassi 25% → 3/5 (1 anacoluto Medio, qualche frase lunga)
- Registro 15% → 5/5 (tu coerente)
- Coerenza topica/lessicale 15% → 4/5 (DiCo non glossata, costi non linkati a 3/6 kW)
- Ritmo/varietà frasi 15% → 2/5 (Gulpease 46.2, frasi pesanti, avg 26 parole)

Totale pesato: (2×0.30) + (3×0.25) + (5×0.15) + (4×0.15) + (2×0.15) = 0.60 + 0.75 + 0.75 + 0.60 + 0.30 = **3.00/5**

### Pass 2 P3: NON richiesto (>0 finding al pass 1)

### Finding P3

| # | Finding | Severità | Posizione | Fix |
|---|---|---|---|---|
| P3.1 | Minuscole dopo punto ricorrenti (>10 occorrenze) | **Medio** | Bullet list + paragrafi (vedi lista sopra) | Rivedere tutti i bullet e paragrafi: prima lettera dopo `.` sempre maiuscola |
| P3.2 | Anacoluto: "I requisiti fondamentali oggi includono:" non è seguito dai requisiti ma da claim su non conformità | **Medio** | H2 "Quadro elettrico a norma 2026", paragrafo 2 | Riformulare: "I requisiti fondamentali oggi sono tre [lista]. Un impianto che non li rispetta è meno sicuro e non permette di ottenere la DiCo necessaria per vendere o affittare l'immobile" |
| P3.3 | Gulpease fuori target su 4/4 campioni (media 46.2 vs 55-70) | Medio | Pagina nel suo insieme | Spezzare frasi lunghe, specialmente intro e sezioni tecniche. Obiettivo: media ≥ 55 |
| P3.4 | "È" minuscolo a inizio frase/paragrafo | Medio | "Quando sostituire", intro sostituzione | Correggere in maiuscolo accentato "È" |
| P3.5 | Prima menzione "DiCo" in tabella senza glossa | Medio | Tabella "Quanto costa" riga 3 | Prima menzione (tabella) → "Certificazione di Conformità (DiCo)" esteso; in FAQ è già esteso ma va invertito |
| P3.6 | Incoerenza spacing unità (25A vs 25 Ampere) | Basso | "Differenze 3/6 kW" narrativa | Standard: sempre "25 A" con spazio |
| P3.7 | Virgolette miste (apostrofi dritti vs tipografici) | Basso | Bullet componenti + Salvavita | Uniformare su "virgolette" tipografiche per citazioni |
| P3.8 | Frase "Esempio di divisione ideale per il 2026 Suddividere le linee..." senza punto/virgola/salto — titolo fuso con testo | Basso | H2 "Schema Quadro Elettrico" prima della bullet list | Inserire salto di riga o `:` dopo "2026" |

---

## 4. Internal Linking

### Summary

- **Total internal in-body links: 8** (target ≥ 10)
- **Count status: UNDER** (8/10, servono minimo 2 proposte + upgrade)
- Broken: 0 | Weak match: 0 | Generic anchors: 0
- Link pool verificato: 4 giorni (OK)

### Findings per-link

| # | Anchor | Target | Match ratio | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "Impianto Elettrico" | /luce-gas/guida/impianto-elettrico/ | 1.00 | OK | Pillar page, ottimo |
| 2 | "contatore" | /luce-gas/contatore/luce/ | 0.50 (1/2 anchor vs fingerprint "contatore, luce, guida, completa, lettura, consumi, codice, pod") | Weak | Anchor monoparola generica; migliorare |
| 3 | "impianto" | /luce-gas/guida/impianto-elettrico/ | 0.50 | Weak | Stesso target di #1 con anchor diverso e più debole — ridondante |
| 4 | "6 kW" | /luce-gas/compara/offerte-luce-6kw/ | 0.33 (1/3) | Weak | Anchor "6 kW" punta a pagina offerte 6 kW (non informazionale) — intent mismatch: in pagina tecnica, link commerciale |
| 5 | "aumento di potenza" | /luce-gas/contatore/luce/aumento-potenza/ | 0.67 | OK | Anchor descrittivo, target centrato |
| 6 | "Corrente Continua e Alternata" | /luce-gas/guida/impianto-elettrico/differenza-corrente-continua-alternata/ | 0.75+ | OK | Ottimo |
| 7 | "Messa a Terra Impianto" | /luce-gas/operazioni/messa-a-terra/ | 0.67 | OK | OK |
| 8 | "Monofase e Trifase" | /luce-gas/contatore/luce/differenza-monofase-trifase/ | 0.67 | OK | OK |

**Flag ridondanza**: link #1 e #3 → stesso permalink con anchor diversi. Tenerne uno solo.

### Proposte link da aggiungere (obbligatorie — count < 10)

Minimo richiesto: `max(10 - 8, 10) = 10` nuove proposte (spec: «se count < 10, min `max(10-N, 10)`» → serve proporre **10 proposte nuove**, anche se la lacuna numerica è solo di 2, per forzare upgrade qualitativi).

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| N1 | "bolletta della luce" | https://www.papernest.it/luce-gas/bolletta/luce/ | 0.75 | H2 "Cos'è e a cosa serve il centralino" — paragrafo 1, frase 1: "...distribuirla in modo intelligente e sicuro a tutte le stanze, traducendosi poi nei consumi riportati in **bolletta della luce**" |
| N2 | "codice POD e lettura del contatore" | https://www.papernest.it/luce-gas/contatore/luce/ | 0.67 | H3 "La differenza tra quadro elettrico e contatore" — bullet "Il contatore": sostituisce l'attuale link "contatore" con anchor più ricco |
| N3 | "messa a terra dell'impianto elettrico" | https://www.papernest.it/luce-gas/operazioni/messa-a-terra/ | 0.80 | H2 "Cos'è e a cosa serve il centralino" — paragrafo 1, frase "prevenire cortocircuiti, sovraccarichi e scosse elettriche accidentali, grazie anche alla **messa a terra dell'impianto elettrico**" (link contestuale nel body, oltre a quello già in "Altri articoli") |
| N4 | "cucina a induzione" | https://www.papernest.it/luce-gas/cucina-induzione/ | 0.67 | H2 "Schema Quadro Elettrico" — bullet "Cucina: linee dedicate per forno e piano a induzione" → anchor su "piano a **induzione**" |
| N5 | "consumi del condizionatore" | https://www.papernest.it/luce-gas/climatizzazione/condizionatori/ | 0.67 | H2 "Schema Quadro Elettrico" — bullet "Climatizzazione: un interruttore specifico per i **condizionatori**" → anchor su "condizionatori" |
| N6 | "contatore monofase o trifase" | https://www.papernest.it/luce-gas/contatore/luce/differenza-monofase-trifase/ | 0.80 | H2 "Differenze tra lo schema per 3 kW e 6 kW" — paragrafo 1, sostituire solo il link in "Altri articoli" con un link in-body: "...con 6 kW, l'energia che fluisce è maggiore e spesso conviene valutare il passaggio al **contatore trifase**" |
| N7 | "costo del kWh oggi" | https://www.papernest.it/luce-gas/mercato-energetico/costo-kwh/ | 0.75 | H2 "Quanto costa rifare o aggiornare il quadro elettrico?" — paragrafo di chiusura: "Oltre al costo una tantum dei lavori, ricorda che l'impianto rinnovato inciderà anche sul **costo del kWh** della tua bolletta" |
| N8 | "risparmio energetico in casa" | https://www.papernest.it/luce-gas/guida/risparmiare-in-bolletta/ | 0.67 | H2 "Quadro elettrico a norma 2026" — paragrafo 2 (dopo lista requisiti): "Un quadro moderno è anche un alleato del **risparmio energetico in casa** perché evita dispersioni..." |
| N9 | "voltura e subentro del contatore" | https://www.papernest.it/luce-gas/trasloco/voltura-subentro/ | 0.71 | H2 "Quando sostituire il quadro elettrico" — bullet "Impianti datati": "Se stai acquistando una casa degli anni '70 o '80, valuta di pianificare l'aggiornamento insieme alla **voltura del contatore**" |
| N10 | "prese e spine elettriche" | https://www.papernest.it/luce-gas/guida/differenza-prese-spine/ | 0.80 | H2 "I componenti e i moduli del quadro elettrico" — paragrafo 1: "...comanda le singole linee di casa (luci, **prese elettriche**, elettrodomestici)" |

### Cannibalization flags

Nessuna pagina concorrente rilevata nel pool per "quadro elettrico" (1 sola hit = la pagina stessa). **Parent page** `/luce-gas/guida/impianto-elettrico/` è pillar complementare, non competitor. Nessun flag.

### Pass 2 P4: NON richiesto (>0 finding al pass 1)

### Finding P4

| # | Finding | Severità | Posizione | Fix |
|---|---|---|---|---|
| P4.1 | **Total internal in-body links = 8, sotto target 10** | **Medio** | Pagina nel suo insieme | Aggiungere almeno 2 link in-body (vedi proposte N1-N10) |
| P4.2 | Link ridondante: "Impianto Elettrico" e "impianto" → stesso permalink | Medio | H2 "Cos'è il centralino" (anchor #3) + "Altri articoli" (anchor #1) | Tenere solo l'anchor ricco ("Impianto Elettrico"), rimuovere "impianto" generico, sostituire con anchor N3/N10 |
| P4.3 | Anchor "6 kW" punta a pagina commerciale `/compara/offerte-luce-6kw/` in contesto tecnico | Medio | H2 "Differenze 3 kW/6 kW" paragrafo 1 | Mantenere link ma riformulare anchor: "offerte luce 6 kW" oppure spostare link in paragrafo CTA/chiusura |
| P4.4 | 3 link interni vivono solo nel box "Altri articoli che potrebbero interessarti" (chrome-like, non in-body) | Basso | Sezione laterale/footer-contenuto | Portare almeno 2 di quei link dentro il body prose con contesto |
| P4.5 | 0 link verso `/luce-gas/guida/risparmiare-in-bolletta/` e `/luce-gas/bolletta/luce/` — pillar consumer mancanti dal topic cluster | Medio | Intro + H2 "Quanto costa" | Vedi proposte N1 e N8 |
| P4.6 | 0 link verso `/cucina-induzione/` e `/climatizzazione/condizionatori/` pur citandoli testualmente nei bullet "Schema" | Medio | H2 "Schema Quadro Elettrico" bullet cucina + climatizzazione | Vedi proposte N4 e N5 |

---

## 5. CTA Consistency

### Intent H1
- H1: "Quadro elettrico casa: schema, componenti e normativa 2026"
- **Primary intent: Informare** (guida tecnica, non comparazione offerte)

Expected CTA per intent Informare: soft CTA (related read), callback opzionale, no hard-push offerte.

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama senza impegno" | call | (tipicamente box laterale/sticky) | Numero non estratto nel contenuto visibile |
| 2 | "Attiva gratis un'offerta in 5 minuti" | btn | box CTA | URL non estratto |
| — | Trust markers: "4,8/5 su Trustpilot", "Più di 1 Milione di clienti", "Servizio senza costo aggiuntivo" | trust | box CTA | — |
| — | Orari: "dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00" | hours | box CTA | — |

### Findings

| # | Issue | Severità | Fix |
|---|---|---|---|
| C1 | **Orari errati** vs contact page live. Pagina dice "Sab 9:00-17:00"; `papernest.it/contact/` Consulenti dice "Sab 9:00-17:30" | **Medio** | Correggere orario sabato: "dalle 9:00 alle 17:**30**" |
| C2 | CTA #2 "Attiva gratis un'offerta in 5 minuti" su **pagina informazionale** (intent Informare) — mismatch intent: la pagina è guida tecnica sul quadro elettrico, non offre contesto per attivare un'offerta luce/gas | **Critico** | Riformulare: "Hai bisogno di consigli sull'impianto? Parla gratis con un consulente Papernest" — mantenere softness coerente con intent Informare. Oppure spostare CTA sotto FAQ con frame informativo |
| C3 | Numero di telefono non riportato nel contenuto estratto → impossibile fact-check diretto vs contact page | Medio | Verificare numero visualizzato in pagina. Contact page elenca 02 94 75 68 03 (Customer Service) + 351 573 58 11 (Partnership) + 06 66 84 85 82 (Press). La landing dovrebbe usare il numero Consulenti (non estratto da contact page pubblica; verificare DOM live) |
| C4 | "Numero verde" / "gratuiti" — pagina contact afferma "Tutti i nostri numeri sono gratuiti" ✓. Se il CTA box della landing riporta esplicitamente "numero verde" e non è un 800, è Medio. Non verificabile dal contenuto estratto | Da verificare | Ispezionare numero sul DOM e confrontare con prefisso 800/fisso |
| C5 | CTA unico in header/sidebar, nessun CTA contestuale inline con il body (es. a fine H2 "Quanto costa") | Basso | Aggiungere CTA soft sotto sezione costi: "Preventivo non ti convince? Richiedi una consulenza gratuita" |
| C6 | Friction: la pagina parla di lavori elettrici con costi €580-1.100 e la CTA dice "Attiva gratis un'offerta in 5 minuti" (contesto diverso: attivazione contratto luce vs lavori impiantistici) | Medio | Stesso fix di C2 — decouple CTA offerte da pagina su impianti/lavori |

### Pass 2 P5: NON richiesto (>0 finding al pass 1)

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico — Fact-check F2.1]** Correggere "15% spazio residuo" → **30% con minimo 2 moduli** come prescritto da CEI 64-8 8° ed. 2021. Errore normativo grave per pagina che cita la norma come fonte.
2. **[Critico — CTA C2]** Sostituire CTA "Attiva gratis un'offerta in 5 minuti" — incoerente con intent Informare di pagina tecnica su quadro elettrico. Riformulare come CTA di consulenza/softer.
3. **[Medio — P3.1]** Sistemare **minuscole dopo punto** ricorrenti nei bullet list e paragrafi (>10 occorrenze) — pattern strutturale da bulk-fix.
4. **[Medio — P3.2 + F2.4]** Riformulare anacoluto in "Quadro elettrico a norma 2026": "I requisiti fondamentali oggi includono: [claim non pertinente]" → struttura corretta con lista seguita da claim separato; + FAQ #1 "almeno due interruttori differenziali" → "almeno due circuiti indipendenti protetti da differenziali" per aderenza normativa.
5. **[Medio — P4.1 + C1]** Internal linking: aggiungere almeno 2 link in-body dalle proposte N1-N10 + correggere orari CTA sabato 17:00 → 17:30.

---

### Pass documentati

| Pillar | Pass 1 finding | Pass 2 eseguito? | Pass 2 finding |
|---|---|---|---|
| P1 Heading | 0 | Sì (obbligatorio) | 2 basso (casing, FAQ troppo corto) |
| P2 Fact-check | 0 critici al primo screen | Sì (date-check + riserva spazio + unità) | 1 critico (15% vs 30%) + 2 medi + 2 bassi |
| P3 Linguistica | 6+ | No (non richiesto) | — |
| P4 Linking | 6 | No (non richiesto) | — |
| P5 CTA | 3 | No (non richiesto) | — |

**Totali: 2 Critici | 10 Medi | 8 Bassi**
**Score IT: 3/5**, **Gulpease: 46.2** (fuori target), **page_verdict heading: GREEN**

**Verdetto finale: Fix necessari ⚠** — presenti 2 finding Critici (normativa errata + CTA incoerente con intent) e molteplici Medi; score italiano 3/5 sotto soglia Pubblicabile (≥ 4). Richiede revisione prima di pubblicazione.
