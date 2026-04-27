# Page Check Report

**URL**: https://www.papernest.it/luce-gas/contatore/luce/pod/
**Data analisi**: 2026-04-24
**Link pool version**: 2026-04-17 13:21 (age 7 giorni, OK)
**Verdetto**: Fix necessari ⚠

---

## Riepilogo

1 critico | 6 medi | 5 bassi
Score italiano: 3.5/5  |  Gulpease: 54.9 (fuori range sul paragrafo intro)  |  page_avg_ai: 1.2  |  page_avg_spam: 1.2

Pass 2 eseguiti: P1 si, P2 no, P3 si, P4 no, P5 no

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Codice POD: cos'è, a cosa serve e dove si trova facilmente" | 57 | 11 | 0 | 0 | GREEN | — |
| H2 #1: "Cos'è e a cosa serve il POD?" | 27 | 7 | 0 | 0 | GREEN | — |
| H2 #2: "Dove trovarlo in bolletta Enel e altri fornitori" | 48 | 8 | 0 | 0 | GREEN | — |
| H2 #3: "Come recuperare il POD senza bolletta" | 37 | 6 | 5 | 0 | GREEN | query_like_start |
| H2 #4: "Com'è composto? Struttura e cifre da conoscere" | 45 | 7 | 5 | 0 | GREEN | query_like_start |
| H2 #5: "Non fare confusione: codice POD Vs codice cliente Vs PDR" | 56 | 10 | 0 | 0 | GREEN | — |
| H2 #6: "Potrebbe interessarti anche" | 27 | 3 | 0 | 0 | GREEN | — |
| H2 #7: "FAQ" | 3 | 1 | 0 | 10 | GREEN | too_short:3ch |

### Aggregates
- page_avg_ai: 1.2
- page_avg_spam: 1.2
- page_verdict: GREEN
- repeated_h2_starter: null

### Pass 2 (pass 1 all-GREEN → obbligatorio)

- **Filler subtle**: nessuna occorrenza di "strumento utile", "guida completa", "soluzione efficace" negli H2.
- **Monotony**: lunghezze H2 distribuite 3-56 char → varie, OK.
- **Topic drift H2 vs H1**: tutti on-topic (POD). OK.
- **Finding Basso**: "Vs" maiuscolo nell'H2 #5 (`codice POD Vs codice cliente Vs PDR`). Convenzione italiana: `vs` minuscolo oppure "contro" / "o". Fix: `Non fare confusione: codice POD, codice cliente o PDR`.
- **Finding Basso**: H2 #4 frammentato da `?` interno (`Com'è composto? Struttura e cifre da conoscere`): doppio titolo in un solo H2, leggibilita' SERP ridotta. Fix: `Com'è composto il codice POD: struttura e cifre`.

### Rewrite proposte
Nessun H2 YELLOW/RED — non applicabile.

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| 1 | POD = Punto di Riconsegna, identifica punto fisico consegna energia | ARERA glossario + Edison + e-distribuzione | ✓ | Confermato |
| 2 | POD composto da 14 o 15 caratteri | ARERA glossario | ✓ | Confermato ("14 o 15 caratteri") |
| 3 | Struttura: IT + 3 cifre distributore + E + 8 cifre | e-distribuzione, Unareti, Edison | ✓ | Confermato (+ check digit quando 15 char) |
| 4 | Distinzione POD (luce) vs PDR (gas, numerico 14 cifre) | ARERA | ✓ | Confermato |
| 5 | "Più di 1 Milione di clienti" Papernest | — | ⚠ | DA VERIFICARE con fonte ufficiale papernest (claim corporate, no data su pagina) |
| 6 | "4.8/5 su Trustpilot" | trustpilot.com/review/papernest.it | ⚠ | DA VERIFICARE live: rating TP varia — richiede screenshot datato |
| 7 | Orari: "Lun-Ven 9:00-20:00 e Sab 9:00-17:00" | https://www.papernest.it/contact/ | ✗ | **Errato**: contact page riporta "Lun-Ven 9:00-20:00 **e il sabato dalle 9:00 alle 17:30**" (customer service generale). Il sabato corretto e 17:30, non 17:00 |
| 8 | Data aggiornamento: "Ultima modifica il 18 marzo 2026 alle ore 12:01" | — | ✓ | Coerente con freshness |
| 9 | Phone number (se presente nel box "Chiama") | https://www.papernest.it/contact/ | ⚠ | DA VERIFICARE: numero sul box CTA non estratto esplicitamente. Numero ufficiale attuale: 02 94 75 68 03 |

### Pass 2
Pass 1 ha gia prodotto > 0 finding — pass 2 non obbligatorio. Tuttavia, controllo supplementare:
- Claim "L'acronimo POD sta per punto di riconsegna": POD = **Point Of Delivery**; "punto di riconsegna" e la traduzione italiana usata da ARERA. OK. Basso: la pagina non esplicita l'acronimo inglese (POD = Point Of Delivery), utile per completezza SEO e per E-E-A-T.
- Claim sulla lettera "E": la pagina dice "una lettera E" — corretto per luce (ARERA). Nessun refuso rilevato.

---

## 3. Qualita Italiano

### Metriche quantitative

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Avg parole/frase (campione intro) | 20.7 | 21 | ✓ |
| Avg parole/frase (campione H2 struttura) | 16.0 | 15-22 | ✓ |
| Gulpease intro | 50.0 | 55-70 | ⚠ OUT OF TARGET |
| Gulpease H2 "Cos'è" | 57.1 | 55-70 | ✓ |
| Gulpease H2 "Com'è composto" | 57.4 | 55-70 | ✓ |
| Gulpease H2 "Come recuperare" | 55.2 | 55-70 | ✓ |
| **Gulpease media pagina (4 campioni)** | **54.9** | 55-70 | ⚠ sotto soglia di 0.1 |
| Avg word length | 5.05-5.35 | 4.5-5.2 | ⚠ leggermente alto |
| Registro | tu | tu | ✓ |

### Grammatica (pass dedicato)

- **Basso**: intro frase 1: "ma ti sei bloccato perche ti e stato richiesto un codice misterioso?". Lunga (34+ parole), due subordinate concatenate. Fluisce ma rallenta lettura → raccomandata spezzatura.
- **Basso**: frase 3 intro "Chiama Papernest e attiva la migliore offerta luce e gas per te per risparmiare in bolletta!" → doppio "per" ravvicinato ("per te per risparmiare") = cacofonia. Fix: "Chiama Papernest e attiva la migliore offerta luce e gas: risparmi subito in bolletta".

### Sintassi (pass dedicato)

- **Medio**: intro abusa di iperbati / subordinate multiple nel primo paragrafo (Gulpease 50 conferma). Periodo iniziale 51 parole in un unica frase prima del punto interrogativo → carico cognitivo alto per visitor in fase di scoperta (intent "cos'è POD" = basso expertise). Fix: spezzare in 2 periodi.
- **Basso**: H2 #5 "Non fare confusione: codice POD Vs codice cliente Vs PDR" → uso di "Vs" maiuscolo non italiano; convenzione italiana: "vs" minuscolo o "contro".

### Ortografia (pass dedicato)

- **Medio**: la trascrizione WebFetch normalizza via "cos'è" → in pagina reale verificare che gli apostrofi siano dritti Unicode (`'`, U+2019) e non curvi misti. Se il CMS ha misto `'`/`'` nella stessa pagina = inconsistenza tipografica. **Da verificare visivamente su pagina live** (non deducibile dall'estrazione text).
- **Basso**: "perche" nel corpo — verificare che sia `perché` con accento **acuto** (non grave `perchè`). Errore tipico WordPress. DA VERIFICARE visivamente.
- **Basso**: "E' una stringa" nel paragrafo "Com'è composto" — verificare che sia `È` (E maiuscola con accento grave Unicode U+00C8) e non `E'` (apostrofo). WordPress frequentemente renderizza `E'`: se presente = errore ortografico Medio (sarebbe 1 occorrenza).

### Coerenza (registro + tono + topic + lessico)

- **Basso**: registro "tu" coerente, nessun slip a "Lei" o impersonale.
- **Basso**: lessico — alterna "codice POD" / "identificativo" / "stringa alfanumerica" correttamente (non synonym cycling, ma variazione legittima).
- **Medio**: tono leggermente marketing nella frase 3 dell'intro ("Chiama Papernest e attiva la migliore offerta luce e gas per te per risparmiare in bolletta!") → suona spinta promozionale in una pagina informativa (intent "cos'è POD"). L'utente non sta cercando di attivare un'offerta, sta cercando un codice. La CTA inline frammenta il flusso di lettura. Fix: spostare CTA in box laterale o rimandarla a fondo pagina dopo risposta completa sul POD.
- **Basso**: "scartoffia" (H2 #3, paragrafo 1) → registro colloquiale basso su pagina informativa. Fix: "documenti", "carte".

### Score: 3.5/5

Rubrica pesata:
- Grammatica/ortografia (30%): 3.5/5 — errori bassi, ortografia apostrofi/accenti DA VERIFICARE visivamente
- Sintassi/periodo (25%): 3/5 — intro troppo densa, Gulpease 50 sul primo paragrafo
- Registro/tono (15%): 3.5/5 — mix info + CTA marketing inline = attrito
- Coerenza topica (15%): 4/5 — tutte le sezioni restano on-topic
- Ritmo/varieta frasi (15%): 4/5 — lunghezze distribuite bene

### Pass 2 (score = 3.5 < 4, non obbligatorio ma eseguito)
Campione aggiuntivo "Come recuperare" → Gulpease 55.2 OK, sintassi ordinata. Pass dedicato punteggiatura: uso corretto di virgole e punti e virgola.

---

## 4. Internal Linking

### Summary
- Total internal in-body links identificati: **9**
- Count status: **UNDER** (9/10 — serve 1 link in piu come minimo, ma target pagina pillar richiede 10+. Raccomandato portare a 12-14 per pagina da 1200+ parole)
- Broken: 0 | Weak match: 0 | Generic anchors: 0
- Link density: circa 0.8/100 parole (stima)

### Findings per-link

| # | Anchor | Target | Match ratio | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "contatore luce" | /luce-gas/contatore/luce/ | 1.00 | OK | — |
| 2 | "subentro" | /luce-gas/trasloco/subentro-contatore/ | 0.50 | Weak (ma accettabile per anchor mono-word) | OK |
| 3 | "voltura" | /luce-gas/trasloco/voltura-contatore/ | 0.50 | Weak | OK |
| 4 | "tariffa più conveniente" | /luce-gas/compara/offerte-luce/ | 0.00 | **Medio** | Anchor non matcha fingerprint target ("compara offerte luce monorarie"). Sostituire con "confronto offerte luce" o "offerte luce a confronto" |
| 5 | "allacciamento" | /luce-gas/trasloco/allacciamento-contatore/ | 0.50 | Weak | OK |
| 6 | "quadro elettrico" | /.../quadro-elettrico-casa-schema/ | 1.00 | OK | — |
| 7 | "E-Distribuzione" | /luce-gas/distributori/e-distribuzione/ | 1.00 | OK (redirect a `/numero-verde-contatti-assistenza/` — verificare 301) |
| 8 | "Unareti" | /luce-gas/distributori/unareti/ | 1.00 | OK | — |
| 9 | "lettura dei consumi" | /luce-gas/contatore/luce/lettura/ | 0.50 | Weak | OK |

### Finding Medio (count sotto target)

**Critico di regola fissa**: count = 9 < target 10. Finding Medio. Proposte obbligatorie = `max(10-9, 10)` = **10 link nuovi** da aggiungere (regola skill § L4).

### Proposte link da aggiungere (10, con posizione esatta)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| 1 | "codice PDR" | https://www.papernest.it/luce-gas/contatore/gas/pdr/ | 1.00 | H2 "Non fare confusione: codice POD Vs codice cliente Vs PDR" / paragrafo H3 "Codice PDR (Gas)" / prima menzione di PDR |
| 2 | "Servizio Elettrico Nazionale" | https://www.papernest.it/luce-gas/mercato-energetico/sen/ | 1.00 | H2 "Dove trovarlo in bolletta Enel e altri fornitori" / paragrafo 1 / frase su fornitori/Enel |
| 3 | "bolletta luce" | https://www.papernest.it/luce-gas/bolletta/luce/ | 1.00 | H2 "Dove trovarlo in bolletta Enel e altri fornitori" / paragrafo 1 / su "vecchia fattura" |
| 4 | "cambio fornitore luce e gas" | https://www.papernest.it/luce-gas/operazioni/cambio-fornitore-luce-gas/ | 1.00 | Intro / frase 1 / su "cambiare fornitore per abbassare i costi" |
| 5 | "prima attivazione luce e gas" | https://www.papernest.it/luce-gas/trasloco/attivazione-contatore/ | 1.00 | H2 "Come recuperare il POD senza bolletta" / paragrafo 1 / su "trasferito in una nuova casa, la corrente e staccata" |
| 6 | "aumento potenza contatore" | https://www.papernest.it/luce-gas/contatore/luce/aumento-potenza/ | 1.00 | H3 "Aumento di potenza del contatore" / titolo o prima frase |
| 7 | "verifica codice PDR" | https://www.papernest.it/luce-gas/contatore/gas/pdr/verifica/ | 1.00 | H3 "Codice PDR (Gas)" / paragrafo / frase di rimando |
| 8 | "voltura e subentro" | https://www.papernest.it/luce-gas/trasloco/voltura-subentro/ | 1.00 | H2 "Non fare confusione" oppure sezione CTA "Non trovi il codice POD?" / frase su operazioni per cui serve POD |
| 9 | "trasloco utenze luce e gas" | https://www.papernest.it/luce-gas/trasloco/ | 1.00 | Intro / frase 1 / su "Stai traslocando in una nuova casa" (anchor naturale gia presente nel testo!) |
| 10 | "lettura contatore gas" o "contatore gas" | https://www.papernest.it/luce-gas/contatore/gas/lettura/ | 0.80 | H2 "Non fare confusione" / paragrafo PDR / frase di contesto gas |

### Cannibalization flags
Nessun flag rilevato. La pagina e unica per il topic "codice POD luce" nel pool.

### Pass 2
Non obbligatorio (count sotto target = finding Medio gia prodotto). Soglie comunque applicate per selezionare 10 proposte sopra.

---

## 5. CTA Consistency

### Intent H1
Primary intent: **Informare** (H1 "Codice POD: cos'è, a cosa serve e dove si trova facilmente" = informational/definitional)

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Attiva gratis un'offerta in 5 minuti" | btn/form | Header/top | form attivazione |
| 2 | "Chiama senza impegno" | call | Top / body / footer (3x) | numero (non esplicitato in estrazione) |
| 3 | "Non trovi il codice POD? Ti aiutiamo noi gratis!" | info box + CTA | Mid-page | (collegato a 1 o 2) |
| 4 | "Scopri le differenze" | link btn | Related content | link interno |
| 5 | "Leggi la guida" | link btn | Related content | link interno |
| 6 | "Scopri come fare" | link btn | Related content | link interno |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| C1 | Intent H1 = **Informare** ("cos'e, dove si trova"), ma CTA primaria = **Attivare** ("Attiva gratis un'offerta"). Mismatch: utente arriva per conoscere/recuperare codice, non per attivare. "Non trovi il codice POD? Ti aiutiamo noi gratis!" e ben calibrato; "Attiva gratis un'offerta" e fuori intent. | **Critico** (intent mismatch sul CTA principale di una pagina informativa alto-funnel) | Sostituire CTA top con "Ti aiutiamo a recuperare il POD" → callback/chiamata, non form attivazione. Lasciare "Attiva offerta" come secondary a fondo pagina |
| C2 | Frase inline intro: "Chiama Papernest e attiva la migliore offerta luce e gas per te per risparmiare in bolletta!" interrompe il flusso informativo con push commerciale alla frase 3 dell'intro | Medio | Rimuovere dalla intro, spostare a fondo sezione "Come recuperare il POD senza bolletta" o come box laterale |
| C3 | Orari box customer care: "Lun-Ven 9:00-20:00 e Sab 9:00-17:00" | **Medio** | Contact page live riporta **Sab 9:00-17:30** (non 17:00). Aggiornare a 17:30 |
| C4 | Numero telefono esatto nel box "Chiama" non estratto dal fetch → DA VERIFICARE. Numero ufficiale papernest.it/contact = 02 94 75 68 03 | Medio (se difforme) | Allineare al numero live della contact page |
| C5 | Densita CTA: 3 istanze di "Chiama senza impegno" + 1 form + 3 link-btn "Scopri..." = 7 CTA su pagina informativa. Rischio over-solicitation | Basso | Consolidare a 2 istanze "Chiama" (top + fondo). Riduce attrito UX |
| C6 | Claim "gratis" ripetuto 3 volte ("Attiva gratis", "Ti aiutiamo noi gratis", "Chiama senza impegno"). Ridondanza + rischio dissonanza (cosa e realmente gratis? Il servizio papernest o l'offerta?) | Basso | Chiarire: "Servizio di consulenza gratuito — attivazione senza costi aggiuntivi" oppure ridurre a 1 menzione di "gratis" |
| C7 | Legal/compliance: nessuna menzione di "recesso" / informativa privacy in prossimita della CTA form "Attiva in 5 minuti" (estrazione non mostra link legal) | Medio (da verificare live) | Aggiungere microcopy "Informativa privacy e diritto di recesso" vicino al form |

### Pass 2
Non obbligatorio (gia 6 finding). Check live contact page eseguito — hours mismatch confermato.

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico — Pilastro 5]** CTA top "Attiva gratis un'offerta in 5 minuti" fuori intent su pagina informativa POD: sostituire con "Ti aiutiamo a recuperare il codice POD" (callback/chiamata). Mantenere attivazione come secondary a fondo pagina.
2. **[Medio — Pilastro 2+5]** Orari box customer care: "Sab 9:00-17:00" → corretto e **17:30** (verifica live su https://www.papernest.it/contact/ del 2026-04-24).
3. **[Medio — Pilastro 4]** Aggiungere 10 link interni mancanti (count attuale 9/10; pagina pillar richiede min 10 ma 12-14 ideale). Priorita: `codice PDR`, `bolletta luce`, `cambio fornitore luce e gas`, `prima attivazione`, `trasloco utenze` (vedi tabella § 4 con posizioni esatte).
4. **[Medio — Pilastro 3]** Riscrivere intro: spezzare la prima frase (51 parole, Gulpease 50) in 2 periodi; rimuovere la CTA inline marketing "Chiama Papernest e attiva la migliore offerta luce e gas per te per risparmiare in bolletta!" (doppio "per" + push fuori intent). Gulpease media pagina passerebbe da 54.9 a ~57.
5. **[Medio — Pilastro 4]** Anchor "tariffa piu conveniente" → /compara/offerte-luce/ ha match 0. Sostituire con "confronto offerte luce" o "offerte luce a confronto".

### Finding bassi residui
- H2 #4 spezzato da `?` interno: riformulare come `Com'è composto il codice POD: struttura e cifre`.
- H2 #5 "Vs" → usare "vs" minuscolo o "o".
- Registro: "scartoffia" → "documenti".
- Aggiungere l'acronimo inglese esplicito "POD = Point Of Delivery" alla prima occorrenza (utile E-E-A-T).
- Verificare visivamente su pagina live: `perche` → `perché` (acuto), `E'` → `È`, apostrofi Unicode coerenti.

---

*Report generato da page-checker v2 — 2026-04-24. Link pool: 674 entries, age 7d.*
