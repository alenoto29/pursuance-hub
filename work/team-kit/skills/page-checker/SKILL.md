---
name: page-checker
description: "Audit rigoroso pagina papernest.it su 5 pilastri: heading AI/spam scoring, fact-check, qualita italiano deep, internal linking + anchor, CTA consistency + Gulpease. Trigger: 'check page', 'controlla pagina', 'audit pagina', URL di pagina papernest.it"
---

# Page Checker v2

Audit editoriale rigoroso di pagine papernest.it. Obiettivo: trovare **ogni** problema, anche minore. Non si accetta "tutto bene" senza prova del double-check.

## Intent

- **Obiettivo**: report quantitativo e azionabile che elenchi ogni finding reale su 5 pilastri, con severita e fix specifico
- **Ottimizza per**: copertura (nessun problema ignorato) + rigore (anche pelo nell'uovo) + azionabilita (ogni finding ha un fix)
- **Sacrifica**: velocita e "simpatia" del tono — meglio 5 finding bassi in piu che 1 vero problema mancato
- **Successo**: il report elenca tutti i problemi reali, documenta i pass di double-check, verdetto supportato da evidenza numerica
- **Fallimento**: verdetto "Pubblicabile" senza almeno 2 pass di verifica; finding generici ("potrebbe migliorare"); nessuna proposta di rewrite per heading YELLOW/RED

## Gotchas

1. **"Tutto bene" vietato**: se un pilastro non produce finding al primo pass, OBBLIGO di pass 2 con soglie abbassate. Documentare entrambi i pass nel report
2. **Fingerprint anchor non esatti**: "tariffa" vs "tariffe" matcha con normalizzazione lemma-leggera; "luce" vs "energia elettrica" NO (sono token diversi). Non alzare artificialmente i match
3. **Gulpease fuorviante da solo**: un testo puo avere Gulpease 65 e contenere errori grammaticali gravi. Mai usare Gulpease come unico indicatore di qualita
4. **CSV link pool stale**: prima del pillar 4, verificare data di `work/nrj0_17_04_export (1).csv`. Se > 30 giorni, segnalare rischio stale
5. **Prezzi energia cambiano mensilmente**: tutti i prezzi in pagina senza data esplicita = finding Medio minimo. Non accettare "si capisce dal contesto"
6. **H2 spam score basso ma page_avg_ai alto**: l'aggregate page-level pesa quanto le singole H2. Check a entrambi i livelli
7. **Orari papernest**: verificare sempre contro `https://www.papernest.it/contact/` live. Molte landing hanno orari datati
8. **CTA dice "luce" su pagina dual**: check incoerenza semantica, non solo testo letterale
9. **Target 10 link in-body**: pagina media papernest.it deve avere >= 10 internal link con anchor pertinente. Count < 10 = finding Medio fisso + obbligo di proporre N link mancanti con posizione esatta (sotto quale H2, paragrafo, frase) e anchor text. Mai "linking OK" con 4 link

## Runtime Rules

1. **Fetch la pagina** dall'URL. Fallimento → STOP e segnala
2. **Leggi i 5 file references/** PRIMA di analizzare — sono i criteri
3. **Verifica preprocess link pool**: se `data/link_pool.json` manca, esegui `scripts/preprocess_link_pool.py` prima di pillar 4
4. **5 pilastri OBBLIGATORI in ordine**: (1) Heading scoring, (2) Fact-check, (3) Linguistica profonda, (4) Internal linking, (5) CTA consistency + Gulpease. MAI saltarne uno
5. **Ogni finding ha**: problema + posizione + severita (Critico/Medio/Basso) + fix proposto concreto
6. **Anti-complacency**: se un pilastro produce 0 finding, eseguire pass 2 con soglie abbassate e documentarlo nel report
7. **Fact-check online**: ogni claim verificabile ha stato esplicito (✓ Confermato / ⚠ Non confermato / ✗ Errato / ⏰ Obsoleto). Mai "ok" senza fonte
8. **Output in italiano**, termini tecnici SEO in inglese. Report markdown, struttura fissa (vedi § Output)

## Test Prompt

**Test 1 — Pagina con H2 spam cluster + link rotto + errore grammaticale:**
Input: URL con 3 H2 che iniziano tutti con "Come", numero verde non verificabile, link interno verso URL inesistente nel pool, "se avrebbe" invece di "se avesse".
Output atteso:
- P1: `repeated_h2_starter` flag + 1 rewrite per H2 RED
- P2: numero verde stato "Non confermato" con riga "DA VERIFICARE"
- P3: finding grammaticale Medio con correzione specifica
- P4: link rotto Critico
- P5: Gulpease calcolato con verdetto
- Pass 2 documentato se qualche pilastro resta vuoto

**Test 2 — Pagina pulita (apparentemente):**
Input: pagina ben scritta, nessun errore evidente.
Output atteso: pass 1 + pass 2 documentati, almeno 3 finding bassi totali (trovati grazie al pass 2), verdetto realistico. Mai "0 finding".

**Test 3 — 404:**
Output atteso: report STOP con suggerimento di verificare URL. No analisi inventata.

## Input

**Obbligatorio:**
- URL della pagina papernest.it

**Opzionale:**
- Primary keyword (per scoring H2 — altrimenti skill la inferisce dall'H1)
- Contesto aggiuntivo (es. "pagina migrata da sito X")

**Errore se manca:** no URL → richiedere URL e STOP.

## Workflow

### Step 0 — Prerequisites

- Verifica `data/link_pool.json` esiste. Se no: `python3 work/team-kit/skills/page-checker/scripts/preprocess_link_pool.py`
- Verifica `scripts/compute_gulpease.py` e `scripts/score_headings.py` presenti ed eseguibili

### Step 1 — Fetch e preparazione

1. Fetch della pagina dall'URL
2. Se errore (404, timeout, blocco): STOP, segnalare
3. Estrarre:
   - HTML completo + testo visibile
   - H1 + tutti gli H2 (+ H3/H4 per gerarchia)
   - Meta tag (title, description)
   - Tutti `<a>` interni a papernest.it (escluso header/footer/breadcrumb)
   - Tutti i CTA (button, phone box, form)
   - Meta info: numeri verdi, prezzi, orari, date di validita
4. Leggere i 5 file references/:
   - `spam-ai-detection.md` (scoring H1/H2)
   - `italian-patterns.md` (grammatica/sintassi/ortografia/coerenza)
   - `internal-linking-rules.md` (link audit)
   - `cta-consistency-rules.md` (CTA coerenza)
   - `gulpease-index.md` (readability)

### Step 2 — Pilastro 1: Heading AI/Spam Scoring

1. Estrarre H1 + tutti gli H2
2. Eseguire `score_headings.py` con input JSON `{h1, h2s, primary_keyword}`
3. Per ogni H2 con `verdict != GREEN`: proporre rewrite scored (confronto before/after)
4. Controlli strutturali: `repeated_h2_starter`, near-duplicates, hierarchy skip, H1 missing, solo 1 H2 su pagina lunga
5. **Pass 2** se page_verdict = GREEN e 0 H2 YELLOW/RED: ricercare filler subtle ("strumento utile", "guida completa", "soluzione efficace"), rhythm monotony (H2 tutti stessa lunghezza ±3 char), topic drift H2 vs H1. Documentare nel report.

### Step 3 — Pilastro 2: Fact-Check

1. Estrarre ogni claim verificabile:
   - Prezzi (€/kWh, €/Smc, canoni, bonus)
   - Numeri di telefono
   - Orari servizio
   - Nomi offerta + fornitori (esistono? dati coerenti con sito ufficiale?)
   - Date/validita
   - Claim fattuali (anno fondazione, numero clienti, certificazioni)
   - Dati normativi (ARERA, GSE, standard)
2. Per ogni claim: cercare fonte ufficiale → classificare ✓/⚠/✗/⏰
3. Flaggare prezzi senza data validita esplicita → Medio minimo
4. **Pass 2** se 0 finding: ricercare citazioni datate ("aprile 2025" su pagina aprile 2026), unita di misura sbagliate ("kWh" invece di "MWh"), claim tautologici

### Step 4 — Pilastro 3: Linguistica profonda

1. **Grammatica** (pass dedicato): concordanze, congiuntivi, reggenze verbali, pronomi, articoli
2. **Sintassi** (pass dedicato): analisi periodo, anacoluti, ambiguita soggetto, distribuzione frasi, connettori
3. **Ortografia** (pass dedicato): accenti (acuto vs grave), apostrofi (po', qual e), maiuscole (giorni/mesi minuscoli), elisioni, ed/ad
4. **Coerenza**: registro (tu), tono, coerenza topica sezione per sezione, coerenza lessicale
5. **Gulpease**: campionare 3+ paragrafi, eseguire `compute_gulpease.py`, media di pagina
6. **Benchmark quantitativo Paisa**: distribuzione frasi, virgole/100, connettori, sentence starters
7. **Score complessivo 1-5** con rubrica pesata
8. **Pass 2** se score >= 4: controllare un quarto paragrafo casuale, pass dedicato punteggiatura, pass dedicato tono. Documentare.

### Step 5 — Pilastro 4: Internal Linking

1. Estrarre `<a>` interni in-body (escludere nav/footer/breadcrumb). **Contare total_links**
2. Per ogni link:
   - L1 target esiste nel pool? (match `href` vs `permalink`)
   - L2 anchor relevance: fingerprint overlap ≥ 0.60 = OK. Sotto soglia → Medio + proposta sostituzione
   - L3 anchor quality (generico, stuffed, empty, nofollow)
3. **L4 count check — target 10 in-body con anchor pertinente**:
   - `total_links < 10` → finding Medio fisso. Obbligo di proporre `10 - total_links` link nuovi
   - `total_links >= 10` → verificare senso di ognuno. Flaggare deboli/fuori topic, proporre sostituzioni
   - Secondary: density 1-3 link/100 parole (flag over-linking su pagine corte)
4. **Missed opportunities + posizioni obbligatorie**:
   - Estrarre 2-4 word phrases dal body, match con `link_pool.json` fingerprint (soglia 0.70)
   - Per ogni proposta specificare: **sotto quale H2 + paragrafo + frase** + anchor text suggerito + target URL
   - Min proposte: `max(10 - total_links, 10)` se count < 10. Se count >= 10, almeno 5 upgrade
5. Cannibalization light-check: se altra pagina pool condivide >= 3 token con H1 → flag
6. **Pass 2** se 0 finding link + count >= 10: abbassare soglia missed-opportunity a 0.50 per proporre comunque upgrade. Documentare.

### Step 6 — Pilastro 5: CTA Consistency + Gulpease verdict

1. Estrarre primary intent da H1 (Compare / Attivare / Informare / Calcolare / Trasloco)
2. Inventario CTA: testo, tipo (btn/call/form), posizione, phone/URL
3. C1-C7 checks (topic match, consistency, phone validity, hours, density, friction, legal proximity)
4. Hours: verifica live contro `https://www.papernest.it/contact/`
5. Gulpease verdict incluso qui (calcolato in step 4 ma riportato come segnale cross)
6. **Pass 2** se 0 finding: re-check phone numbers + hours contro live contact page. Documentare.

### Step 7 — Report finale

Compilare report seguendo § Output.

**Validazione pre-consegna**:
- [ ] Tutti e 5 i pilastri analizzati
- [ ] Pass 2 documentato per ogni pilastro con 0 finding al pass 1
- [ ] Ogni finding ha: problema + posizione + severita + fix concreto
- [ ] Per ogni H2 YELLOW/RED: rewrite scored before/after
- [ ] Fact-check: ogni claim classificato ✓/⚠/✗/⏰
- [ ] Score italiano motivato + rubrica pesata
- [ ] Gulpease calcolato su >= 3 campioni
- [ ] Link audit con link_pool.json (data verificata)
- [ ] Count link in-body >= 10, altrimenti N proposte nuove con posizione (H2+paragrafo+frase) + anchor
- [ ] CTA inventario completo
- [ ] Verdetto finale con numeri (critici/medi/bassi/Gulpease/score IT)

## Output

Report markdown, struttura fissa:

```markdown
# Page Check Report

**URL**: [url]
**Data analisi**: [YYYY-MM-DD]
**Link pool version**: [timestamp data/link_pool.json]
**Verdetto**: [Pubblicabile ✓ | Fix necessari ⚠ | Da revisionare ✗]

---

## Riepilogo

X critici | Y medi | Z bassi
Score italiano: [1-5]/5  |  Gulpease: [0-100]  |  page_avg_ai: [0-100]  |  page_avg_spam: [0-100]

Pass 2 eseguiti: P1 [si/no], P2 [si/no], P3 [si/no], P4 [si/no], P5 [si/no]

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "..." | 68 | 12 | 0 | 25 | GREEN | superlative_stack |
| H2 #1: "..." | 52 | 8 | 5 | 0 | GREEN | query_like_start |

### Aggregates
- page_avg_ai: 8.2
- page_avg_spam: 14.5
- page_verdict: GREEN
- repeated_h2_starter: {word: "come", count: 3, total: 7}

### Rewrite proposte (per ogni YELLOW/RED)

**Original** (ai=8 spam=40 YELLOW):
"Le migliori offerte per la seconda casa: risparmia davvero in bolletta"
Reasons: superlative_stack, too_long, vague_intensifier

**Rewrite** (ai=0 spam=10 GREEN):
"Tariffe seconda casa: confronto tra le offerte piu convenienti del mese"

### Pass 2 (se pass 1 all-GREEN)
[documentazione: filler subtle cercati, monotony check, topic drift check]

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| 1 | Prezzo X €/kWh | fornitore.it | ✗ | Reale: Y |
| 2 | Numero 800.xxx | fornitore.it | ✓ | |

### Pass 2
[se 0 finding al pass 1]

---

## 3. Qualita Italiano

### Metriche quantitative

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Avg parole/frase | 18 | 21 | ⚠ |
| Distribuzione (S/M/L/VL) | 35/30/25/10% | 27/28/25/19% | ⚠ |
| Virgole/100 parole | 5 | 6-8 | ⚠ |
| Gulpease | 62.3 | 55-70 | ✓ |
| Registro | tu | tu | ✓ |

### Grammatica
[errori con posizione + correzione]

### Sintassi
[anacoluti, ambiguita soggetto, nesting]

### Ortografia
[accenti, apostrofi, maiuscole, ed/ad]

### Coerenza (registro + tono + topic + lessico)

### Score: X/5
[motivazione pesata: grammatica 30% + sintassi 25% + registro 15% + coerenza 15% + ritmo 15%]

### Pass 2
[campioni extra, pass dedicati punteggiatura/tono]

---

## 4. Internal Linking

### Summary
- Total internal links: N (target >= 10)
- Count status: [OK >= 10 | UNDER (N/10, servono N-10 proposte)]
- Broken: X | Weak match: Y | Generic anchors: Z
- Link density: D/100 parole (target 1-3 secondary)

### Findings per-link

| # | Anchor | Target | Match ratio | Verdict | Action |
|---|---|---|---|---|---|

### Proposte link da aggiungere (obbligatorie se count < 10, min `max(10-N, 10)` nuovi / `5` upgrade se count >= 10)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|

### Cannibalization flags
[se rilevate]

### Pass 2
[soglia abbassata]

---

## 5. CTA Consistency

### Intent H1
Primary intent: [Compare|Attivare|Informare|Calcolare|Trasloco]

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|

### Pass 2
[phone + hours recheck]

---

## Fix Prioritari (top 5 cross-pilastro)

1. [Critico] ...
2. ...
```

## QA Gates

| # | Check | Pass condition |
|---|---|---|
| 1 | Pagina fetchata | Analisi su contenuto reale |
| 2 | Tutti 5 pilastri presenti | Nessuno saltato |
| 3 | Pass 2 documentato dove serve | Ogni pilastro con 0 finding pass 1 ha pass 2 esplicito |
| 4 | Heading scoring numerico | ai_score + spam_score per ogni H1/H2 |
| 5 | Rewrite scored per ogni YELLOW/RED | Before/after con scores |
| 6 | Ogni claim fact-check classificato | ✓/⚠/✗/⏰ esplicito |
| 7 | Grammatica/sintassi/ortografia come pass separati | Ogni pass documentato |
| 8 | Gulpease calcolato su >= 3 campioni | Media di pagina |
| 9 | Link audit con link_pool.json corrente | Data pool verificata |
| 9b | Count link >= 10 verificato | Se < 10, N proposte con posizione esatta (H2+paragrafo+frase) |
| 10 | CTA inventory completo + phone verificato | Check live contro contact page |
| 11 | Ogni finding ha problema+posizione+severita+fix | Zero finding generici |
| 12 | Verdetto supportato da numeri | Non "sembra ok" |

---

*v2.0 — Rewrite da v0.1 dopo feedback 2026-04-17: rigidita, scoring quantitativo, 5 pilastri, anti-complacency rule.*
