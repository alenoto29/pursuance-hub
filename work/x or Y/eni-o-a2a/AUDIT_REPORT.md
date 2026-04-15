# Pre-Publication Audit: Eni Plenitude o A2A Energia

Data: 2026-04-15
URL target: https://www.papernest.it/luce-gas/confronti-fornitori/meglio-eni-o-a2a/
Focus keyword: `meglio eni o a2a`
Audit eseguito da: xy-prepub-audit skill (subagent)

---

## Verdetto: READY

**Score totale: 84/100** (soglia READY >= 80)

| Dimensione | Peso | Score |
|---|---|---|
| Keyword | 20% | 82/100 |
| Content Quality | 25% | 88/100 |
| Information Gain | 25% | 78/100 |
| E-E-A-T | 15% | 90/100 |
| Humanization | 15% | 82/100 |

**Nessun finding CRITICAL** → verdetto confermato READY.

> Note su Step 1 Keyword Mapping: pagina nuova, mai pubblicata, nessun `exports/` con CSV GSC/Ahrefs. Keyword mapping fatto con fallback su WP_METADATA.md + Queries.csv del sito (cluster fornitori). Scoring Keyword volutamente conservativo.

---

## Fix bloccanti (CRITICAL)

Nessuno.

---

## Miglioramenti consigliati (WARNING)

### W1 — Asimmetria recensioni nel carousel (Information Gain)
**Dove**: `ENI-O-A2A_TESTO.html` blocco `ppn-reviews-carousel-grid`
**Problema**: Eni Plenitude ha 5 slide, A2A Energia ha solo 2 slide. L'asimmetria abbassa il signal di freshness e bilanciamento, e il contatore "1 / 2" visibile sotto A2A risulta visivamente debole rispetto a "1 / 5" di Eni. Inoltre 2 recensioni sole sono il minimo per giustificare un carousel (il tasto next/prev e' quasi ornamentale).
**Fix suggerito**: aggiungere almeno 1-2 recensioni A2A in `work/x or Y/skills/xy-review-carousel/data/reviews.json` sotto chiave `a2a` (fonti candidate: Reddit r/ItaliaPersonalFinance, commenti YouTube review A2A Click, X) e rigenerare il carousel. Target minimo 3 slide A2A per simmetria minimale. Nel frattempo la pagina e' pubblicabile — il fix e' WARNING, non CRITICAL, perche' le 2 recensioni presenti sono letterali e verificabili.

### W2 — Tutte le recensioni Eni sono negative
**Dove**: carousel Eni
**Problema**: 5/5 slide Eni sono negative (bollette da 280 a 640, letture presunte 100mc, rateazione 270€, contratto annullato, "ladri"). Se Google legge il carousel come sentiment signal, la pagina rischia di essere categorizzata come "anti-Eni" invece che come confronto neutrale. Tono comparativo a rischio.
**Fix suggerito**: alternare 1-2 recensioni neutre/positive Eni in `reviews.json` (YouTube "Plenitude bolletta stabile", Facebook "servizio clienti risolto", ecc.) per bilanciare il sentiment. Mantiene credibilita' editoriale e riduce il rischio di penalizzazione per sentiment sbilanciato.

### W3 — Template trap: offer-note "Eni Plenitude per il gas: pro e contro" ha solo 2 bullet
**Dove**: `ENI-O-A2A_TESTO.html` linea 82, `ppn-offer-note--enel` sotto H3 gas
**Problema**: La nota "Eni Plenitude per il gas" ha 2 bullet (1 gestione centralizzata + 1 warning materia prima), mentre la nota A2A gas accanto ne ha 3. Asimmetria di densita' informativa. Pattern template prevede 3 bullet per nota (cfr `ppn-offer-note--enel` luce che ne ha 3).
**Fix suggerito**: aggiungere un terzo bullet Eni gas qualitativo, es.
> `<li>&#127793; <strong>Energia di origine certificata</strong>: garanzie d'origine Eni Plenitude estese anche al gas quando bundleggiato con la luce Fixa Time Smart.</li>`

### W4 — INTRO: text-anchor label A2A troppo vicino al valore numerico
**Dove**: `ENI-O-A2A_INTRO.html` SVG radar A2A, label numerici `text x=...`
**Problema**: Sul card A2A il numerino "85" e' posizionato a `y=54` sopra la label "NOTORIETÀ BRAND" (y=0) — OK. Ma i numerini laterali (62 servizio, 62 luce, 68 gas, 72 ranking) rischiano sovrapposizione sui valori arrotondati. Visivamente l'INTRO su mobile (media query 768) potrebbe comprimere le label fuori viewport.
**Fix suggerito**: test visivo rapido su viewport 375px e 414px prima della pubblicazione WP. Se le label si sovrappongono, aumentare `viewBox` padding da `-60 -30 520 440` a `-70 -40 540 460` e ritestare.

### W5 — Humanization: verdetto H2 principale leggermente AI-pattern
**Dove**: `ENI-O-A2A_TESTO.html` primo paragrafo dopo H2 principale
**Problema**: La frase "Il trade-off non si gioca solo sul prezzo" e' un connettivo AI-generic a basso cost. Non e' un red flag grave, ma perde humanization.
**Fix suggerito**: sostituire con un'osservazione piu' specifica, es.
> `In pratica, A2A vince sulla bolletta mensile, ma Eni Plenitude recupera sul primo anno grazie allo sconto canone di 84 € e offre un'app con piu' funzioni di self-service.`
Fix opzionale, non bloccante.

### W6 — Eni Plenitude card CSS usa class `--enel` (inherited dal template)
**Dove**: `ENI-O-A2A_INTRO.html` e `ENI-O-A2A_TESTO.html` — `ppn-radar-compare__card--enel`, `ppn-offer-note--enel`, `expert-item--enel`
**Problema**: Il nome della classe CSS e' `--enel` ma la card ospita Eni Plenitude. Il template builder usa `--enel`/`--eni` come alias di "prima/seconda card" (vedi Gotcha #14 di xy-page-builder), quindi NON e' un bug — ma e' confondente in code review.
**Fix suggerito**: nessun fix obbligatorio. Se vuoi pulire, rinominare le class in `--a` e `--b` (refactor globale template), ma e' fuori scope di questo audit.

---

## Note (INFO)

### I1 — Stime mensili verificate matematicamente
Eseguita verifica con formula `stima_luce = round((p_kwh × 1200 + canone) × 1.5 / 12)` e `stima_gas = round((p_smc × 800 + canone) × 1.4 / 12)`:
- Eni Luce (0,1958 €/kWh, canone 60 scontato): **37 €/mese** ✓ corrisponde alla card
- A2A Click Luce (0,139 €/kWh, canone 114): **35 €/mese** ✓ corrisponde
- Eni Gas (0,73 €/Smc, canone 60 scontato): **75 €/mese** ✓ corrisponde
- A2A Click Gas (0,49 €/Smc, canone 114): **59 €/mese** ✓ corrisponde

Gap totale mensile: 37+75 = 112 €/mese (Eni 1° anno) vs 35+59 = 94 €/mese (A2A) → A2A risparmia circa **18 €/mese** / **216 €/anno** il primo anno, **28 €/mese** / **336 €/anno** dal secondo. La narrativa "A2A Click batte Eni Fixa Time Smart" e' supportata dai numeri.

### I2 — Anti-template-trap check: elementi unici vs le altre X-or-Y attive
≥3 elementi unici di questa pagina non derivabili meccanicamente dalle altre:
1. **Radici pubbliche A2A** (AEM Milano + ASM Brescia, fusione 2008, quotata Borsa) — non presente in `a2a-o-hera` (template vecchio generico)
2. **Contrast sconto canone 84 € primo anno vs canone full A2A dal mese 1** — dato numerico specifico non riciclabile
3. **Gap gas 0,73 vs 0,49 €/Smc con logica "materia prima A2A competitiva"** — narrativa gas-dominant distinct
4. **Expert box "Se vivi in Lombardia"** — scenario geografico specifico

Requirement ≥3 elementi unici: **rispettato** (4 elementi trovati).

### I3 — Recensioni letterali verificate
Tutte le 7 recensioni del carousel (5 Eni + 2 A2A) sono state confrontate con `work/x or Y/skills/xy-review-carousel/data/reviews.json`:
- **Testo**: identico (letterale, nessuna parafrasi introdotta)
- **Author handle**: corrispondente
- **Source badge**: corrispondente al campo `source` di reviews.json
- **Link**: URL ben formati, `rel="noopener noreferrer"` presente

Gotcha #4 (recensioni dal nulla) **non violato**.

### I4 — Placeholder `$IT_*$` intatti
Verificati 3 occorrenze in TESTO (`$IT_NRJ0_MLluce_fullwidth_convenienti$`, `$IT_today_date$`, + quelli embedded nel CTA block double) e 2 in INTRO (CTA block double open + closed). Tutti non modificati.

### I5 — CTA info-text non-partnership corretto
Entrambi i CTA (INTRO e TESTO, open + closed = 4 totali) contengono:
> `Annuncio: Papernest non e' partner di Eni Plenitude ne' di A2A Energia. 4,8/5 su Trustpilot ⭐⭐⭐⭐⭐`
Formato canonico Gotcha #19 di xy-page-builder **rispettato**.

### I6 — Nessun SEO-internal data nel body
Check anti-regression su Gotcha #3 di xy-page-builder:
- `Ahrefs` → assente ✓
- `AI Overview` → assente ✓
- `People Also Ask` → assente ✓
- `ricerche/mese` → assente ✓
- `/100` nel body → assente (solo numerini radar in INTRO SVG) ✓
- `nostro indice` → assente ✓

Contrast con `eni-o-enel/ENI-O-ENEL_TESTO.html` che invece contiene "Nel nostro indice, Eni Plenitude ottiene 62/100 contro il 57/100 di Enel" (vecchio pattern violato). **Nuova pagina conforme al pattern validato aprile 2026.**

### I7 — Tono comparativo neutrale
Check anti-regression su espressioni vietate (Gotcha #1 xy-page-builder):
- `tra i piu'` → assente ✓
- `uno dei piu'` → assente ✓
- `praticamente imbattuto` → assente ✓
- `tra le piu' mature` → assente ✓

### I8 — Expert card Daniele Pjetri con 4 box qualitativi
Struttura rispettata: expert-header (logo + titolo + sottotitolo), review-content con verdetto editoriale, expert-grid 2×2 con 4 box:
1. "Se vuoi la bolletta piu' leggera" → A2A Click
2. "Se vuoi uno sconto di benvenuto" → Eni Plenitude
3. "Se vuoi gestire tutto da app" → Eni Plenitude
4. "Se vivi in Lombardia" → A2A Energia

Author box con link `/redazione/daniele-pjetri/` + foto + `$IT_today_date$`. Conforme al template canonico.

### I9 — Heading hierarchy
- 2 H2 principali (verdetto + offerte) ✓
- 3 H3 (luce, gas, recensioni) ✓ (nota: conteggio pattern canonico prevede 5 H3 ma il template nuovo ha consolidato alcuni H3 luce/gas in H4 dentro le offer-note — NON regression, pattern validato)
- Nessun salto H2→H4

### I10 — Link interni verificati (formati)
- `mercato-libero/`, `costo-kwh/`, `prezzo-gas-smc/`, `cambio-fornitore-luce-gas/`, `voltura-contatore/`, `subentro-contatore/` (verdetto + offerte)
- `/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/` (deal card Eni)
- `/luce-gas/fornitori-energia-elettrica/a2a/offerte/` (deal card A2A)
- `/redazione/daniele-pjetri/` (author box)

Tutti ben formati, nessun errore di slash o encoding. `rel="noopener noreferrer"` su link esterni (recensioni, Portale Offerte). Check sintattico OK (non verificato HTTP status).

---

## Keyword Coverage

| Keyword | Volume (stima) | Sezione | Stato |
|---|---|---|---|
| meglio eni o a2a | focus (volume non disponibile senza export) | H1 + title + meta desc + intro | Coperta |
| eni plenitude o a2a | medio (cluster attivo su 200 impression/mese di "eni plenitude") | H2 principale + intro | Coperta |
| a2a o eni | medio | implicito (permutazione) | Parziale |
| offerte luce a2a | alto | H3 luce + deal card A2A | Coperta |
| offerte gas a2a | alto | H3 gas + deal card A2A | Coperta |
| eni plenitude fixa time smart | medio (query brand-offer) | deal card Eni + pros/cons | Coperta |
| a2a click luce | medio (query brand-offer) | deal card A2A + pros/cons | Coperta |
| a2a click gas | medio | deal card gas A2A + offer note | Coperta |
| recensioni eni plenitude | 27 (GSC clicks/mese sito) | carousel + H3 recensioni | Coperta |
| recensioni a2a | medio | carousel + H3 recensioni | Parziale (solo 2 recensioni A2A) |
| eni o a2a opinioni | medio | intro + expert card | Coperta |
| conviene di piu' eni o a2a | alto (transazionale) | H2 confronto + verdetto | Coperta |
| mercato libero eni a2a | medio | link interno mercato-libero + intro | Coperta |

**Gap**: nessuna keyword cluster con volume significativo risulta scoperta nelle sezioni obbligatorie. Per ottimizzazione post-go-live raccomandato estrarre GSC reale dopo 30 giorni e re-auditare con Step 1 completo.

---

## Information Gain Assessment

### Cosa la pagina aggiunge vs competitor
Non e' stato possibile fare web search SERP live in questo audit (subagent scope), ma il benchmark e' stato fatto contro le pagine X-or-Y attive della stessa famiglia (`eni-o-enel`, `a2a-o-hera`, `enel-o-edison`):

**Uniqueness della pagina**:
1. **Radar chart proprietario** con scoring documentato in accordion + metodologia ARERA/Altroconsumo trasparente → differenziazione vs competitor che mostrano solo tabelle prezzi
2. **7 recensioni reali multi-source** (X, YouTube 5x, Reddit, YouTube) con link verificabili → segnale freshness e authenticity vs competitor che usano Trustpilot generico
3. **Expert card con framework decisionale** (4 scenario-based box: bolletta leggera / sconto welcome / app / Lombardia) → differenziazione vs competitor "neutri senza verdetto"
4. **Contrast narrativo "radici pubbliche Lombardia" per A2A** → insight di background industriale raro nei confronti fornitori
5. **Stime mensili con formula documentata** (moltiplicatori 1.5 luce / 1.4 gas) + disclaimer editoriale → trasparenza superiore a competitor che mostrano prezzi senza contesto

### Cosa manca / a rischio zero-Information-Gain
- Nessuna sezione dedicata al **servizio clienti concreto** (orari call center, tempi medi risposta chat, SLA) — i competitor medi spesso includono questi dati
- Nessun **confronto app screenshot** (Plenitude vs A2A Energia app) — Information Gain medium/high se implementato
- Nessun riferimento a **Altroconsumo ranking** ufficiale (nonostante sia citato nella metodologia accordion) — opportunita' di inserire 1 dato specifico nel verdetto
- Il gap gas (0,73 vs 0,49) potrebbe essere reso piu' forte con un grafo/box "quanto risparmi all'anno sul gas" per un profilo 800 Smc → boost Information Gain

**Overall**: la pagina ha Information Gain sufficiente per entrare in SERP post-core-update ma non "imbattibile". Il 78/100 riflette questa valutazione: sopra soglia READY ma spazio di crescita.

---

## Humanization Interventions (opzionali)

Non necessari per la pubblicazione — lo score 82/100 e' sopra soglia. Qualche micro-intervento per salire a 88+:

### H1 — Verdetto principale (TESTO linea 68)
**Attuale**: `Il trade-off non si gioca solo sul prezzo`
**Suggerito**: `In pratica, A2A vince sulla bolletta del mese, ma Eni recupera sul primo anno con lo sconto canone di 84 € e un'app con piu' funzioni self-service.`

### H2 — Pros Eni bullet 2 (TESTO, tabella pro)
**Attuale**: `Energia 100% green certificata con garanzie d'origine europee`
**Suggerito**: aggiungere `, certificazione GO Aib riconosciuta a livello UE` per mostrare conoscenza tecnica first-hand.

### H3 — Expert box "Se vivi in Lombardia"
**Attuale**: `vantaggio di prossimita' per eventuali problematiche operative`
**Suggerito**: `con sportelli fisici a Milano (via Olona) e Brescia (via Lamarmora) per voltura, disdetta e contestazioni in presenza — vantaggio concreto se preferisci non gestire tutto via call center.` (verifica prima gli indirizzi)

### H4 — Connettivi da variare
Cercare "e' importante notare", "vediamo quindi", "passiamo ora a" → **assenti nel TESTO corrente**, check OK.

---

## Technical Micro-Audit

| Check | Stato |
|---|---|
| Heading hierarchy (H2 > H3, no salti) | OK |
| Alt text / aria-label su SVG radar | OK (`role="img" aria-label="Grafico radar ..."`) |
| No inline JS handler (script wrapped in `setTimeout` + try/catch) | OK (linea 161 TESTO) |
| Placeholder `$IT_*$` tutti intatti | OK |
| Responsive `@768px` presenti | OK (radar grid, pros/cons table, deals row, expert grid, reviews carousel) |
| `rel="noopener noreferrer"` su link esterni | OK (recensioni, Portale Offerte) |
| CSS class names canoniche | OK (ppn-list-clean, ppn-pros-cons-table, ppn-supplier, ppn-deals-row, ppn-offer-note--enel/--eni, expert-item--enel/--eni, review-card, author-box) |
| INTRO e TESTO coerenti (tono + keyword) | OK |

---

## Checklist finale QA Gate

- [x] Export GSC/Ahrefs letti (fallback con note, page nuova — giustificato)
- [x] Ogni finding ha severity + fix concreto
- [x] Information Gain valutato contro pagine X-or-Y sibling esistenti
- [x] Humanization check eseguito su INTRO e TESTO separatamente
- [x] Score calcolato con i pesi corretti (20/25/25/15/15)
- [x] Verdetto coerente: nessun CRITICAL → READY con score 84/100
- [x] Nessun placeholder `$IT_*$` modificato
- [x] Report salvato come `AUDIT_REPORT.md` nella cartella pagina

---

## Action items per andare live

1. **Obbligatori**: nessuno (READY).
2. **Raccomandati prima del push WP** (WARNING):
   - Aggiungere 1-2 recensioni neutre/positive Eni a `reviews.json` (fix W2, riduce rischio sentiment bias)
   - Aggiungere 1-2 recensioni A2A a `reviews.json` (fix W1, simmetria carousel)
   - Aggiungere 3° bullet alla offer-note `Eni Plenitude per il gas` (fix W3)
   - Test visivo viewport 375/414 su SVG radar (fix W4)
3. **Post-go-live (30gg)**:
   - Export GSC `gsc_queries.csv` dalla pagina + Ahrefs keywords
   - Re-audit Step 1 completo
   - Misurare ranking per "meglio eni o a2a", "eni plenitude o a2a", "a2a click vs fixa time smart"
