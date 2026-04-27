# Page Check Report

**URL**: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/semplice-gas-e-luce/numero-verde-contatti-assistenza/
**Data analisi**: 2026-04-24
**Link pool version**: `data/link_pool.json` 2026-04-17 13:21 (7 giorni, OK — < 30 gg)
**Verdetto**: **Fix necessari** ⚠

---

## Riepilogo

**2 critici | 9 medi | 6 bassi**

Score italiano: **3/5**  |  Gulpease medio: **51.35** (hard — OUT OF TARGET)  |  page_avg_ai: **1.7**  |  page_avg_spam: **6.7**  |  page_verdict H2: **GREEN**

Pass 2 eseguiti: P1 **si**, P2 no (finding al pass 1), P3 no, P4 no, P5 no.

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading (output `score_headings.py`)

| # | Heading | Chars | Words | ai | spam | Verdict | Reasons |
|---|---|---|---|---|---|---|---|
| H1 | Numeri verdi di Semplice Gas e Luce: tutti i contatti utili | 59 | 11 | 0 | 0 | GREEN | — |
| H2-1 | Numeri verdi di Semplice Gas e Luce | 35 | 7 | 0 | 15 | GREEN | kw_heavy (density 0.43) |
| H2-2 | Quali sono gli orari migliori per chiamare il numero verde di Semplice Gas e Luce? | 82 | 15 | 5 | 25 | GREEN | query_like_start, superlative:migliori, too_long:82ch |
| H2-3 | Altri contatti dell'assistenza Semplice Gas e Luce: email e PEC | 63 | 11 | 0 | 0 | GREEN | — |
| H2-4 | Come inviare un reclamo a Semplice Gas e Luce: canali disponibili | 65 | 11 | 5 | 0 | GREEN | query_like_start |
| H2-5 | Recensioni Semplice Gas e Luce: cosa pensano i clienti | 54 | 9 | 0 | 0 | GREEN | — |

### Aggregates
- page_avg_ai: **1.7**
- page_avg_spam: **6.7**
- page_verdict: **GREEN**
- repeated_h2_starter: null
- H3 presenti: 2 ("Emergenze e guasti...", "Tieni la bolletta a portata di mano!") entrambi sotto H2-2. Nessun salto di gerarchia.

### Findings strutturali

| # | Finding | Severita | Fix |
|---|---|---|---|
| H-1 | H2-2 spam_score 25 con "migliori" (superlativo) + 82 char (too long) — ancora GREEN ma ai limiti della YELLOW; H2 meno pulita del set | Basso | Rewrite (vedi sotto) |
| H-2 | H2-1 ("Numeri verdi di Semplice Gas e Luce") e H1 ("Numeri verdi di Semplice Gas e Luce: tutti i contatti utili") condividono i **primi 6 token** identici → near-duplicate rispetto a regola "two H2s with same first 5 words" estesa a H1/H2-1 | Medio | Differenziare H2-1 (es. "Recapiti telefonici: numero verde e cellulare") |
| H-3 | H1 al plurale "**Numeri verdi**" ma la pagina elenca un solo numero verde (800 069 750) — il secondo è un numero geografico (011 012 2502), non un numero verde. Mismatch tra titolo e contenuto | Medio | H1 al singolare: "Numero verde Semplice Gas e Luce: tutti i contatti utili" |

### Rewrite proposte

**Original H2-2** (ai=5 spam=25 GREEN, ma al limite):
"Quali sono gli orari migliori per chiamare il numero verde di Semplice Gas e Luce?" (82ch)
Reasons: query_like_start, superlative:migliori, too_long

**Rewrite H2-2** (stimato ai=0 spam=0 GREEN):
"Orari consigliati per chiamare il servizio clienti Semplice Gas e Luce" (69ch)
Changes: rimosso "migliori" (superlative), accorciato a 69ch, persa forma interrogativa ma coerente con tono informativo.

**Original H2-1** (near-dup con H1):
"Numeri verdi di Semplice Gas e Luce"

**Rewrite H2-1**:
"Recapiti telefonici: numero verde 800 069 750 e cellulare 011 012 2502" (oppure senza numeri: "Numero verde Semplice Gas e Luce e contatto da cellulare")

### Pass 2
Non eseguito: H2-2 produce finding Basso e il near-duplicate H1/H2-1 produce finding Medio al pass 1. Non ricorre la condizione "0 finding" che triggera il pass 2.

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| F-1 | Numero verde 800 069 750 | semplicegaseluce.it/contatti | ✓ Confermato | Match 1:1 |
| F-2 | Orari numero verde Lun-Ven 8:45-13:00 / 14:00-17:45 festivi esclusi | semplicegaseluce.it/contatti | ✓ Confermato | |
| F-3 | Numero da cellulare 011 012 2502 (Torino) | semplicegaseluce.it/contatti | ✓ Confermato | Sul sito ufficiale il numero è scritto "011 0122502" (stessa cifra, formattazione diversa) |
| F-4 | Orari cellulare Lun-Ven 9:00-13:00 / 14:00-18:00 | Non disponibile sul sito ufficiale | ⚠ Non confermato | Sito ufficiale non pubblica orario specifico per il numero da cellulare → rischio dato inventato / derivato da comparatore terzo |
| F-5 | Email servizioclienti@semplicegaseluce.it | semplicegaseluce.it/contatti | ✓ Confermato | |
| F-6 | Email info@semplicegaseluce.it | semplicegaseluce.it/contatti | ✓ Confermato | |
| F-7 | Email reclami@semplicegaseluce.it | semplicegaseluce.it (non elencata in /contatti principale) | ⚠ Non confermato | Pagina contatti ufficiale elenca solo servizioclienti + info. Verificare se reclami@ è attiva o se va usato servizioclienti@ |
| F-8 | PEC semplicegaseluce@pec.it | Sito ufficiale | ⚠ Non confermato | Da verificare su visura/footer legale |
| F-9 | Sede legale "Via San Quintino 3 – 10121 Torino (TO)" | Public records / footer ufficiale | ⚠ Non confermato | Controllare contro registro imprese o footer sito ufficiale; "Via San Quintino 3" va verificato |
| F-10 | "Per i reclami scritti il fornitore deve rispondere entro 30 giorni solari" | Codice di condotta ARERA (delibera 413/2016 + standard qualità commerciale) | ✓ Confermato | Standard ARERA conferma 30gg per reclamo scritto |
| F-11 | Orari Papernest CTA intro: "dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00" | papernest.it/contact/ (live 2026-04-24): "Da lunedì a venerdì dalle 9:00 alle 20:00 e il sabato dalle 9:00 alle **17:30**" | ✗ Errato | Sabato sbagliato: 17:00 vs 17:30 reali |
| F-12 | "Più di 1 Milione di clienti si rivolgono a noi" (Papernest) | Claim di marketing senza fonte | ⚠ Non confermato | Nessuna data/fonte a supporto. Medio: claim senza data/fonte |
| F-13 | Page "Ultima modifica il 16 marzo 2026 alle ore 14:47" | Page meta | ✓ OK (ma pagina è a 5+ settimane di distanza dal check 2026-04-24 — OK se orari restano live) | |
| F-14 | Claim "numero verde in genere gratuito da rete fissa; da cellulare il costo dipende dal tuo piano tariffario" | AGCOM / convenzione 800 | ✓ Confermato | Corretto |
| F-15 | Review "Giuseppina Torzoni", "Sara Imperatrice", "Loris M" | Trustpilot/Google — non documentate in pagina con link alla fonte | ⚠ Non confermato | Non c'è link alla fonte originale → credibilità ridotta; inoltre la policy interna (memoria) dice di usare YouTube/Reddit/Facebook/X, mai Trustpilot → se le review vengono da Trustpilot, finding Medio |

### Findings fact-check

| # | Finding | Severita | Fix |
|---|---|---|---|
| F-F1 | Orari Papernest sbagliati (Sab 17:00 vs 17:30 ufficiali) | **Critico** | Correggere "Sabato dalle 9:00 alle 17:30" — testo intro sotto H1 |
| F-F2 | Orario numero cellulare Semplice (9:00-13:00 / 14:00-18:00) non confermato da fonte ufficiale | Medio | Rimuovere orario specifico se non documentato sul sito fornitore, o scrivere "stessi orari del numero verde" |
| F-F3 | Email reclami@semplicegaseluce.it + PEC semplicegaseluce@pec.it non verificate sul sito ufficiale | Medio | Verificare su pagina contatti/footer legale del sito Semplice; se non attive rimuoverle e indirizzare reclami a servizioclienti@ |
| F-F4 | Sede "Via San Quintino 3" non verificata contro registro imprese | Medio | Verificare su visura camerale / footer legale ufficiale e correggere se diverso |
| F-F5 | Claim "Più di 1 Milione di clienti" senza data né fonte | Basso | Aggiungere "al [mese 2026]" + fonte interna, o rimuovere |
| F-F6 | 3 recensioni citate senza link alla fonte — se da Trustpilot viola policy interna (solo YouTube/Reddit/FB/X) | Medio | Sostituire con recensioni reperibili da Facebook ufficiale "Semplice Gas & Luce" o Reddit r/energia, oppure eliminare carousel review |
| F-F7 | Pagina aggiornata 16 marzo 2026 — 5+ settimane fa, OK ma riverificare annualmente orari/numero | Basso | Inserire un audit ricorrente trimestrale sul flusso contatti fornitori |

### Pass 2
Non eseguito: 7 finding al pass 1. Non ricorre la condizione "0 finding".

---

## 3. Qualita Italiano

### Metriche quantitative

| Metrica | Valore (pagina) | Benchmark Paisa | Stato |
|---|---|---|---|
| Avg parole/frase (sui 4 campioni) | 18.4 | 21 | ≈ OK |
| Gulpease medio (4 campioni) | 51.35 | 55-70 | ⚠ OUT OF TARGET (hard) |
| Registro | tu (implicito, anche "ti consigliamo", "puoi", "hai a portata di mano") | tu | ✓ |
| Tono | informativo-pratico con slip marketing ("senza compromessi", "le migliori offerte per te") | informativo-pratico | ⚠ |
| Subordinate (che / se / quando) | presenti, distribuzione ragionevole | — | ✓ |

**Gulpease per campione** (`scripts/compute_gulpease.py`):

| Campione | Posizione | Index | Banda | Note |
|---|---|---|---|---|
| 1 | Intro sotto H1 (2 frasi — prima frase 23 parole con 4 subordinate sospese: "Se sei cliente... è importante conoscere i canali...") | 48.4 | hard | Frase iniziale troppo lunga + media word length 5.34 |
| 2 | H2-3 intro (email e PEC) | 55.1 | hard | Appena dentro soglia |
| 3 | H2-4 reclami | 52.2 | hard | avg_sent_len 16.8 OK, ma avg word len 5.46 alza difficoltà |
| 4 | H2-2 (orari + H3 bolletta) | 49.7 | hard | avg_sent_len 21.75 alta |

Media: **51.35** → out of target (papernest target 55-70).

### Grammatica (pass dedicato)

| # | Finding | Posizione | Severita | Fix |
|---|---|---|---|---|
| G-1 | "servizio **semplice**, veloce e senza compromessi" — "semplice" è anche il nome del fornitore. Ambiguità | Intro CTA Papernest | Basso | Riformulare: "servizio rapido, chiaro e senza compromessi" |
| G-2 | "consultare **l'Area Clienti** di Semplice **Luce e Gas**" — nome invertito (il fornitore è "Semplice Gas e Luce", non "Luce e Gas") | Sotto H2-2 | Medio | Correggere: "l'Area Clienti di Semplice Gas e Luce" |
| G-3 | "ed il Sabato dalle 9:00" — `ed` davanti a consonante (`il`) = errore ortografico (Parte C4) | Intro CTA | Basso | "e il Sabato" |
| G-4 | "**il Lunedì**... **il Sabato**" con maiuscola — giorni settimana vanno minuscoli (Parte C3) | Intro CTA | Basso | "lunedì... sabato" |
| G-5 | "Più di 1 Milione di clienti" — "Milione" maiuscolo fuori contesto (non è nome proprio) | Intro CTA | Basso | "più di 1 milione di clienti" |
| G-6 | "le migliori offerte per te" — superlativo marketing, registro fuori tono informativo; plus "migliori" come AI/spam filler | CTA mid | Basso | "offerte adatte al tuo profilo di consumo" |

### Sintassi (pass dedicato)

| # | Finding | Posizione | Severita | Fix |
|---|---|---|---|---|
| S-1 | Intro = 2 frasi, la prima ha 23 parole con 3 coordinate sequenziali ("Se sei... è importante conoscere... L'azienda mette a disposizione... per garantire"). Densità alta che spiega Gulpease 48.4 | Intro | Medio | Spezzare in 2-3 frasi brevi (es. "Se sei cliente Semplice Gas e Luce, conoscere i canali ufficiali è utile. L'azienda mette a disposizione numeri verdi, email, PEC e altri strumenti per l'assistenza clienti.") |
| S-2 | "Cerchi supporto immediato? Affidati ai consulenti Papernest per ricevere assistenza chiara e veloce." seguita immediatamente da "Servizio senza costo aggiuntivo: dal Lunedì..." — salto topico tra domanda retorica e dettaglio orari senza connettore | Intro CTA | Basso | Inserire: "Il nostro servizio è senza costo aggiuntivo ed è attivo dal lunedì al venerdì..." |
| S-3 | "Tempi reclami: cosa sapere In caso di contestazioni..." — due frasi fuse senza punteggiatura dopo "sapere" | Sotto H2-4 | Medio | "Tempi reclami: cosa sapere. In caso di contestazioni..." |
| S-4 | Tre recensioni a paragrafo continuo senza marker visivo (dash del nome a fine) — ambiguità di attribuzione | H2-5 | Basso | Normalizzare con format "Nome Cognome — recensione" o usare blockquote |

### Ortografia (pass dedicato)

Già coperti da G-3 (ed il), G-4 (Lunedì/Sabato), G-5 (Milione). Aggiuntivi:

| # | Finding | Posizione | Severita | Fix |
|---|---|---|---|---|
| O-1 | "Affidati ai consulenti Papernest **per ricevere** assistenza chiara e veloce. Servizio senza costo aggiuntivo:" — uso di `:` dopo frase dichiarativa che non introduce elenco/spiegazione diretta | Intro CTA | Basso | Usare punto: "Servizio senza costo aggiuntivo." |

### Coerenza (registro + tono + topic + lessico)

| # | Finding | Posizione | Severita | Fix |
|---|---|---|---|---|
| C-1 | Nome fornitore alternato: "Semplice Gas e Luce" (corretto) e "Semplice Luce e Gas" (invertito, errato) | Sotto H2-2 (già in G-2) | Medio | Uniformare a "Semplice Gas e Luce" ovunque |
| C-2 | Mix registro tu/impersonale: "ti permetterà" (tu) ↔ "È possibile contattare" (impersonale) ↔ "puoi valutare" (tu) | Sotto H2-2, H2-4 | Basso | Uniformare: "puoi contattare il servizio clienti o consultare l'Area Clienti" |
| C-3 | Tono marketing in intro ("le migliori offerte per te", "senza compromessi", "Più di 1 Milione") contrasta con tono informativo del corpo (factual, numeri, elenchi) | Intro + mid CTA | Medio | Togliere claim marketing, lasciare solo il dato orari + callback informativo |
| C-4 | Domanda H2-2 ("Quali sono gli orari migliori...") promette ranking di fasce orarie; il testo sotto parla di bolletta e pronto intervento (topic drift) — la tabella fasce orarie c'è ma non è testuale, lo sviluppo prosa ignora la domanda del titolo | Sotto H2-2 | Medio | O riscrivere H2 per matchare contenuto (es. "Prima di chiamare: bolletta e pronto intervento"), o aggiungere 2-3 frasi che interpretino la tabella fasce orarie |

### Score: **3/5**
Motivazione pesata:
- Grammatica/ortografia 30%: 2/5 (6 finding di cui 1 medio sul nome fornitore invertito)
- Sintassi 25%: 3/5 (intro pesante, S-3 frase fusa)
- Registro/tono 15%: 3/5 (mix tu/impersonale, tono marketing in intro)
- Coerenza topica 15%: 2/5 (H2-2 topic drift, nome fornitore invertito)
- Ritmo/varietà 15%: 3/5 (Gulpease out of target, intro monolitica)
- Pesata: 2×0.3 + 3×0.25 + 3×0.15 + 2×0.15 + 3×0.15 = 0.6 + 0.75 + 0.45 + 0.30 + 0.45 = **2.55** → arrotondo a **3/5** (conservativo, pagina leggibile ma con errori correggibili).

### Pass 2
Non eseguito: 13 finding al pass 1. Condizione "score >= 4" non ricorre.

---

## 4. Internal Linking

### Summary
- **Total internal links in-body**: **4** (obiettivo >= 10) → **UNDER (4/10, servono 6 proposte minime, totale 10)**
- Broken (target non in pool): 0
- Weak anchor match: 0
- Generic anchors: 0
- Link density: 4 / ~630 parole ≈ 0.63 link / 100 parole (sotto target 1-3)

### Findings per-link

| # | Anchor | Target (href) | In pool? | Match fingerprint | Verdict | Action |
|---|---|---|---|---|---|---|
| 1 | "Semplice Gas e Luce" | /luce-gas/fornitori-energia-elettrica/semplice-gas-e-luce/ | ✓ (title "Scopri Semplice Gas e Luce: tutte le tariffe, le recensioni e il numero verde del fornitore") | Overlap ["semplice","gas","luce"] / 3 = 1.00 | OK | — |
| 2 | "Area Clienti di Semplice Luce e Gas" | /luce-gas/fornitori-energia-elettrica/semplice-gas-e-luce/area-clienti/ | ✓ (title "Semplice Gas e Luce Area Clienti: login, registrazione e gestione online") | Overlap ["area","clienti","semplice","luce","gas"] / 7 ≈ 0.71 | OK | Anchor scritto male ("Semplice **Luce e Gas**" invertito — vedi finding G-2/C-1) |
| 3 | "Codice POD" | /luce-gas/contatore/luce/pod/ | ✓ (title "Codice POD: cos'è, a cosa serve e dove si trova facilmente") | Overlap ["codice","pod"] / 2 = 1.00 | OK | — |
| 4 | "codice PDR" | /luce-gas/contatore/gas/pdr/ | ✓ (title "Il codice PDR: cos'è e a cosa serve") | Overlap ["codice","pdr"] / 2 = 1.00 | OK | — |

**Finding count**: **LI-1** (**Medio fisso**) — total_links = 4 < 10. Obbligo di proporre min 6 nuovi link con posizione esatta.

### Proposte link da aggiungere (6 obbligatori per arrivare a 10, 10 proposte qui per margine di scelta)

Basate sui match fingerprint vs `link_pool.json` per concetti già menzionati nel corpo:

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| 1 | Servizio Conciliazione ARERA | https://www.papernest.it/luce-gas/mercato-energetico/arera/sportello-del-consumatore/ | 0.75 (conciliazione/sportello consumatore ARERA) | Sotto **H2-4 "Come inviare un reclamo"**, paragrafo "Tempi reclami", frase "puoi valutare il Servizio Conciliazione ARERA" → ancorare "Servizio Conciliazione ARERA" |
| 2 | ARERA | https://www.papernest.it/luce-gas/mercato-energetico/arera/ | 1.00 | Sotto **H2-4**, stessa frase sopra (se non si sovrappone con #1, scegliere uno dei due — preferire #1 perché più specifico) |
| 3 | contestare la bolletta | https://www.papernest.it/luce-gas/bolletta/gas/contestazione/ | 0.67 | Sotto **H2-4**, paragrafo "Tempi reclami", frase "In caso di contestazioni, inviare un reclamo scritto..." → ancorare "In caso di contestazioni" o "contestare una bolletta" |
| 4 | bolletta | https://www.papernest.it/luce-gas/bolletta/ | 1.00 | Sotto **H2-2 H3 "Tieni la bolletta a portata di mano!"**, paragrafo 1, frase "ti consigliamo di avere a portata di mano **una bolletta recente**" → ancorare "bolletta recente" su /luce-gas/bolletta/ |
| 5 | offerte luce e gas | https://www.papernest.it/luce-gas/compara/offerte-luce-gas/ | 1.00 | **Intro CTA mid** "Risparmia in bolletta! Attiva con Papernest **le migliori offerte** per te!" → ancorare "le migliori offerte luce e gas" (risolve anche doppio fine: aggiunge link pertinente + remove claim stand-alone) |
| 6 | distacco del gas | https://www.papernest.it/luce-gas/bolletta/morosita/distacco-gas/ | — (contesto: H3 "Emergenze e guasti: odore di gas/fuga") — match concettuale debole, solo se riscritta la sezione | Skippare: fuori topic stretto. NON usare |
| 7 | Pronto Intervento gas | (nessuna pagina dedicata nel pool al Pronto Intervento distributore) | — | N/A — il concetto è menzionato ma non esiste pagina papernest. NON proporre |
| 8 | simulatore bolletta | https://www.papernest.it/luce-gas/compara/simulatore-bolletta-luce-gas/ | 0.75 | **Intro CTA mid** (stessa zona del #5), frase nuova "Con il simulatore bolletta puoi stimare il risparmio prima di cambiare fornitore" |
| 9 | come cambiare fornitore / cambio fornitore | https://www.papernest.it/luce-gas/bolletta/morosita/cambio-fornitore/ | 0.67 | Sotto **H2-5 "Recensioni"** (o come closing), frase nuova "Se vuoi cambiare fornitore, verifica tempi e procedura" → ancorare "cambiare fornitore" |
| 10 | ARERA tariffe (mercato libero/tutelato) | https://www.papernest.it/luce-gas/mercato-energetico/arera/tariffe/ | 0.71 | Sotto **H2-5**, nuova frase finale "Per confrontare le tariffe regolate consulta la pagina **ARERA tariffe**" |
| 11 | Semplice Gas e Luce tariffe/offerte (pagina madre) | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/semplice-gas-e-luce/ (già linkata #1 ma breadcrumb-style) | — | Evitare doppio linking allo stesso URL |
| 12 | voltura contatore | https://www.papernest.it/luce-gas/trasloco/voltura-contatore/ | — | Non menzionata in pagina. Saltare |

**Sintesi proposte utili**: #1, #3, #4, #5, #8, #9, #10 = **7 proposte solide**. Aggiungendole ai 4 attuali → **11 link** (target ≥ 10 OK).

### Cannibalization flags
Nessun rischio rilevato: la pagina target è leaf specifico (numero verde Semplice) vs pagina madre `/semplice-gas-e-luce/` — intent distinto (contatti vs review/offerte fornitore). Intento chiaramente differenziato, OK.

### Pass 2
Non eseguito: finding LI-1 (Medio fisso) al pass 1 + 7 proposte obbligatorie. Non ricorre "0 finding".

---

## 5. CTA Consistency

### Intent H1
- H1: "Numeri verdi di Semplice Gas e Luce: tutti i contatti utili"
- Primary intent: **Informare** (utente cerca contatti del fornitore)
- Secondary intent implicito (per conversione Papernest): **Attivare** (spingere attivazione tramite Papernest)

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama senza impegno" | call (sticky) | Top header | Numero Papernest (non esplicitato nel DOM esposto) |
| 2 | "Attiva gratis un'offerta in 5 minuti" | btn | Top sotto H1 | Form/callback Papernest |
| 3 | "Cerchi supporto immediato? Affidati ai consulenti Papernest per ricevere assistenza chiara e veloce." (+ "dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00") | callout mid | Intro | Servizio Papernest |
| 4 | "Risparmia in bolletta! Attiva con Papernest le migliori offerte per te!" | copy CTA | Mid | Offerte Papernest |
| 5 | "Cerchi supporto immediato? Affidati ai consulenti Papernest..." | callout bottom | Bottom | Servizio Papernest |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| CTA-1 | Orari Sabato CTA intro: "9:00 alle 17:00" vs ufficiale `papernest.it/contact/` "sabato 9:00–17:30" | **Critico** | Aggiornare a "9:00 alle 17:30". Riverificare anche CTA bottom se ripete orari |
| CTA-2 | Intent mismatch: H1 informativo (contatti fornitore) ma CTA 2 ("Attiva gratis un'offerta in 5 minuti") e CTA 4 ("Attiva con Papernest le migliori offerte") pushano attivazione — friction potenziale tra aspettativa (supporto Semplice) e spinta (cambio fornitore). Non è critico ma va attenuato con copy che motivi la scelta | Medio | CTA secondaria tipo "Hai bisogno di assistenza con la tua bolletta Semplice? Chiama Papernest per un confronto gratuito" — trasforma la spinta commerciale in servizio contestuale |
| CTA-3 | CTA 3 e 5 duplicano stesso testo callout in 2 posizioni senza variazione — ripetizione percepita come insistenza | Basso | Variare wording bottom (es. "Vuoi un secondo parere sull'offerta? I consulenti Papernest ti aiutano gratis") |
| CTA-4 | CTA 4 contiene "**migliori offerte**" (superlativo marketing) + pattern AI-signal ("per te") | Basso | Riscrivere: "Confronta le offerte luce e gas con Papernest" |
| CTA-5 | CTA top #1 "Chiama senza impegno" non rende visibile il numero (scoperto solo al click) — friction C6 | Basso | Mostrare numero Papernest visibile in desktop (da contact: 02 94 75 68 03) |
| CTA-6 | CTA 2 "Attiva gratis un'offerta in 5 minuti" — claim "5 minuti" senza date/fonte + senza legal proximity (recesso/opt-out) — C7 | Medio | Aggiungere micro-copy legale vicino al CTA (es. "Attivazione in pochi minuti. Hai 14 giorni per il ripensamento.") |

### Verdict: **Misaligned** ⚠ (orari Sabato sbagliati = critico, più drift di intent secondario)

### Pass 2
Non eseguito: 6 finding al pass 1 (1 Critico). Condizione "0 finding" non ricorre.

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico]** Correggere orari Sabato Papernest nella CTA intro (e ovunque altrove ripetuti): da "9:00 alle 17:00" a "**9:00 alle 17:30**". Fonte live: `https://www.papernest.it/contact/` (pilastro 2 + 5).
2. **[Critico]** Nome fornitore invertito nel link "Area Clienti di Semplice **Luce e Gas**" (corretto: "**Semplice Gas e Luce**") — stesso errore nel testo del paragrafo sotto H2-2. Correggere sia anchor sia body (pilastro 3 + 4).
3. **[Medio]** Aggiungere 6+ internal link in-body per raggiungere il target di 10. Proposte pronte: Servizio Conciliazione ARERA (sotto H2-4), `/luce-gas/bolletta/` (sotto H3 "Tieni la bolletta"), `/offerte-luce-gas/` (intro CTA), `/simulatore-bolletta/`, `/bolletta/contestazione/`, `/arera/tariffe/`. Posizioni esatte nel § 4 (pilastro 4).
4. **[Medio]** Fact-check + correzioni: (a) orario cellulare non confermato → rimuovere o sostituire con "stessi orari del numero verde"; (b) reclami@/PEC non verificate → togliere o confermare; (c) recensioni senza fonte da sostituire con Facebook/Reddit (policy interna no Trustpilot) (pilastro 2).
5. **[Medio]** Riscrivere l'intro pagina per alzare Gulpease ≥ 55 (ora 48.4 hard). Spezzare la prima frase da 23 parole in 2-3 periodi brevi, rimuovere "ed il" → "e il", minuscolare giorni, togliere claim marketing non supportati ("Più di 1 Milione"). Sistemare anche sintassi S-3 ("Tempi reclami: cosa sapere In caso di contestazioni..." manca il punto) (pilastro 3).

---

## Checklist pre-consegna

- [x] Tutti e 5 i pilastri analizzati
- [x] Pass 2 non richiesto: ogni pilastro ha ≥ 1 finding al pass 1 (anti-complacency rule soddisfatta)
- [x] Ogni finding ha: problema + posizione + severità + fix concreto
- [x] H2-2 (con reasons spam) riscritta con score stimato
- [x] Fact-check: ogni claim classificato ✓/⚠/✗/⏰
- [x] Score italiano motivato (rubrica pesata 30/25/15/15/15)
- [x] Gulpease calcolato su 4 campioni (media 51.35)
- [x] Link audit con link_pool.json verificato (2026-04-17, 7 gg, OK)
- [x] Count link in-body = 4 < 10 → 7 proposte con posizione (H2+paragrafo+frase) + anchor
- [x] CTA inventory completo + phone+hours verificati live contro contact page (match/mismatch annotato)
- [x] Verdetto finale supportato da numeri (2 critici / 9 medi / 6 bassi / Gulpease 51.35 / score IT 3/5)
