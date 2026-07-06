---
name: offer-page-generator
description: "Generatore Level 4 di landing page scheda offerta energia per papernest.it. Input minimo: nome dell'offerta. La skill recupera autonomamente i dati (ARERA export, scraping prezzi competitor, PUN da GME), genera codice_intro.html + codice_testo.html + 7 FAQ + documentazione Yoast. Struttura identica al template Fixa Time di Plenitude. Safeguard Grigorev: mai inventare dati mancanti, changeset preview prima di generare, validazione obbligatoria. Usa questa skill quando l'utente menziona: offer-page-generator, genera scheda offerta, nuova landing offerta, crea pagina offerta energia, duplica template offerta, oppure chiede di produrre una landing page per un'offerta luce/gas/dual fuel."
model_tier: opus-xhigh (orchestrator) + sonnet (step deterministici)
model_rationale: "Pipeline 5 fasi. Orchestrator + Differentiation Report validation + changeset review = opus-xhigh (ragionamento su cannibalizzazione, scelta H2/FAQ, decisioni editoriali). Raccolta dati ARERA/PUN, sostituzione placeholder nel template, validazione HTML = sonnet subagent con contract preciso. Reflection finale di nuovo opus-xhigh. Split riduce costo senza perdere qualità sulle decisioni editoriali."
---

# Offer Page Generator — Skill Level 4

Genera landing page per schede offerta energia (luce/gas/dual fuel) di papernest.it.

**Input**: nome dell'offerta (es. "Edison Web Luce e Gas")
**Output**: `codice_intro.html` + `codice_testo.html` + 7 FAQ + documentazione Yoast

---

## Gotchas

**Slug `/compara/migliori-offerte-luce/` non esiste** — verificato su Enel Flex Control Luce (26/03/2026). Usare sempre `/compara/offerte-luce/`. Stessa regola per monorarie: `/compara/offerte-luce/monorarie/` (NON `/migliori-offerte-luce/monorarie/`). Verificare se `/compara/migliori-offerte-gas/` esiste prima di usarla; alternativa sicura: `/compara/offerte-gas/`.

**Slug offerte Enel: usare registry, non inventare** — Il nome "fix-web-luce-gas" NON è lo slug corretto. Slug validato da `data/page_registry.md`: `/enel/offerte/enel-fix/`, `/enel/offerte/enel-fix-web/`. Prima di linkare una scheda offerta dello stesso fornitore, controllare sempre il registry.

**Pagina gas: no `cambio-fornitore-luce/`** — Non esiste `/compara/cambio-fornitore-gas/`. Per pagine gas, usare `/luce-gas/cambio-fornitore-luce-gas/` che copre entrambe le commodity.

**Database internal linking** — Usare il modulo `work/seo/skills/internal-linking/query.py` come fonte autorevole per internal link. NON leggere `work/seo/internal-linking-database.md` direttamente — il file è auto-generato e può cambiare. API: `get_anchors(url)` → anchor suggeriti; `suggest_links(source_url, topic_keywords, k=3)` → link rilevanti con score. Il vecchio `references/link_pool.md` non esiste più.

**Direttive manager 2026-04-24** — (1) CTA iniziale da mobile troppo in basso: inserire `$IT_NRJ_CTA_fullwidth_general_nrj0$` in wrapper `.pn-cta-mid-mobile` (mobile-only) tra slider consumo e `card-final` del codice_intro. (2) Dopo tabellona SEZ.1 del codice_testo: sempre `$IT_NRJ0_simulatore_bolletta_fullwidth$`. (3) Fine codice_intro: sempre `$IT_NRJ0_no_foto_menu_mobile$` (hide sommario) + `$IT_AI_disclaimer$`. (4) H2 spammy/lunghi come Fixa Time NON sono più tollerati: max 60 char, no colon-stuffing, no keyword-chain. Costanti WP: usare ESATTAMENTE gli slug forniti dal manager, mai inventare varianti.

---

## Agentic Design Patterns applicati

Questa skill implementa 6 dei 21 Agentic Design Pattern (dal libro di Antonio Gulli, riassunto in `Agentic_Design_Patterns_Riassunto_IT 2.pdf` presente nella cartella di lavoro). I pattern sono stati selezionati per massimizzare l'affidabilita dell'output con minimo input umano.

### 1. Prompt Chaining (Cap.1) — Struttura portante

Il pipeline della skill e una catena di 5 fasi dove l'output di ogni fase e l'input della successiva:

```
Fase 0 (Raccolta dati) → Fase 1 (Validazione) → Fase 2 (Changeset) → Fase 3 (Generazione) → Fase 4 (Validazione output)
```

**Perche funziona qui:** Generare una landing page completa in un solo prompt produrrebbe errori (dati inconsistenti, link sbagliati, calcoli errati). Spezzando in fasi, ogni fase ha un obiettivo specifico e verificabile. Se la Fase 1 fallisce (dato mancante), non si prosegue — evitando di propagare errori a cascata.

**Gate di validazione tra fasi:**
- Dopo Fase 0: "Ho tutti i dati?" → Se no, STOP
- Dopo Fase 1: "I dati sono coerenti?" → Se no, STOP
- Dopo Fase 2: "L'utente approva il changeset?" → Se no, revisiona
- Dopo Fase 3: "L'HTML passa tutti i check?" → Se no, correggi e ri-valida

### 2. Reflection (Cap.4) — Auto-validazione iterativa

Dopo aver generato l'HTML (Fase 3), la skill si auto-critica con una checklist strutturata (Fase 4). Se un check fallisce, corregge automaticamente e ri-valida.

**Ciclo Reflection applicato:**
1. **Generazione**: Produci codice_intro.html e codice_testo.html
2. **Critica**: Verifica contro checklist (struttura, dati, link, compliance)
3. **Revisione**: Correggi errori trovati
4. **Re-valida**: Riesegui checklist fino a 100% pass

**Criteri specifici di auto-valutazione:**
- Tutti i prezzi nell'HTML corrispondono ai dati input? (data integrity)
- Le 15 stime mensili sono calcolate correttamente? (math check)
- Nessun link interno e duplicato? (link diversity)
- Nessun componente ppn-* e stato modificato? (scope check)
- Il disclaimer ARERA e presente in ogni sezione con prezzi? (compliance)

### 3. Guardrails (Cap.18) — Barriere di sicurezza

Le guardrails prevengono i due rischi principali: **inventare dati** e **rompere il template**.

**Input Guardrails:**
- Se un campo OBBLIGATORIO manca: STOP immediato, lista completa dei mancanti
- Se un prezzo ha formato errato (es. virgola vs punto): STOP, segnala formato atteso
- Se un URL papernest non segue il pattern `/luce-gas/...`: WARNING

**Output Guardrails:**
- MAI inventare prezzi, date, condizioni contrattuali — zero creativita sui dati fattuali
- MAI modificare la struttura HTML/CSS del template — solo sostituzione dati
- MAI sovrascrivere file esistenti senza conferma esplicita
- MAI includere Schema JSON-LD (rimosso per decisione del manager)
- MAI usare `<ppn-cta>` nelle card "Altre offerte" (solo `<a class="pn-btn-cta">`)
- MAI includere `<link>` Google Fonts
- MAI H2 spammy o troppo lunghi (direttiva manager 2026-04-24): max 60 char, max 1 keyword + brand/nome, no colon-stuffing tipo "X: tutte le informazioni", no catene "migliori + prezzo + anno". Riferimenti da NON imitare: gli H2 del reference Fixa Time sono intenzionalmente long-form per legacy — NON copiare quella lunghezza.
- SEMPRE includere costanti WP: `$IT_NRJ_CTA_fullwidth_general_nrj0$` (intro, mobile-only, tra slider consumo e card-final), `$IT_NRJ0_simulatore_bolletta_fullwidth$` (testo, dopo SEZ.1), `$IT_NRJ0_no_foto_menu_mobile$` + `$IT_AI_disclaimer$` (fine intro)

**Action Guardrails:**
- Nessuna azione distruttiva senza conferma (principio Grigorev)
- Se lo scraping di un competitor fallisce: segnalare, non inventare il prezzo
- Se il PUN non si trova online: STOP, chiedere all'utente

### 4. Human-in-the-Loop (Cap.13) — Changeset come approval gate

La skill opera al **Livello 2 (Approval)** del framework HITL: prepara l'azione completa (changeset) e l'umano approva prima dell'esecuzione.

**Punti di intervento umano:**
1. **Pre-generazione (Fase 2)**: Changeset completo mostrato all'utente — equivalente di `terraform plan`. L'utente vede OGNI sostituzione prima che il file venga generato.
2. **Post-generazione (se file esiste)**: Conferma prima di sovrascrivere.
3. **Escalation su dati mancanti**: Se un dato non si trova, la skill si ferma e chiede — non prende decisioni autonome su dati fattuali.

**Perche Level 2 e non Level 4 (full autonomous):** I dati delle offerte energia hanno conseguenze reali (compliance ARERA, fiducia utente). Un prezzo sbagliato pubblicato e un rischio legale. L'approval gate sul changeset e il minimo overhead per massima sicurezza.

### 5. Tool Use (Cap.5) — Strumenti per raccolta dati

La skill usa strumenti esterni per raccogliere dati autonomamente:

| Tool | Uso | Quando |
|---|---|---|
| **File Read** (ARERA export) | Estrarre prezzi, codici, date validita | Fase 0.1 — Sempre |
| **WebSearch** | Cercare PUN su GME, prezzi competitor, SERP/PAA | Fase 0.3, 0.4, 0.7 |
| **WebFetch** | Scrapare pagina fornitore per PDF, pagina offerta | Fase 0.5 |
| **Bash / subagent** (`query.py suggest_links`) | Pool link interni per diversificazione | Fase 3 |
| **File Read** (template reference) | Struttura HTML gold standard | Fase 3 |

**Tool selection logic:** La skill sceglie il tool appropriato per ogni tipo di dato. Non usa un solo tool per tutto. Se WebSearch fallisce per il PUN, prova WebFetch su mercatoelettrico.org. Se anche quello fallisce, STOP e chiedi all'utente.

### 6. Exception Handling (Cap.12) — Gestione errori strutturata

La skill gestisce errori con strategia **Fallback + Escalation**:

```
Tentativo primario → Fallback → Escalation all'utente
```

| Scenario | Tentativo | Fallback | Escalation |
|---|---|---|---|
| Prezzo non in export ARERA | Cerca nell'export | WebSearch sul Portale Offerte | STOP, chiedi all'utente |
| PUN non trovato su GME | WebSearch "PUN medio mese corrente" | WebFetch mercatoelettrico.org | STOP, chiedi all'utente |
| PDF condizioni non trovato | Cerca sul sito fornitore | Usa URL pagina offerta | Genera senza link PDF, segnala |
| Scraping competitor fallisce | Retry 1 volta | Prova altra fonte | Segnala, genera tabella parziale |
| Pagina fornitore papernest non esiste | WebFetch per verificare | Usa solo hub fornitore | WARNING, procedi senza quel link |
| Template reference non trovato | Cerca nella cartella skill | Cerca nella cartella progetto | STOP critico |

**Principio chiave:** Non mascherare mai un errore. Se un dato manca, e meglio generare una pagina incompleta (segnalando cosa manca) che una pagina con dati inventati.

---

## Principi fondanti

### Level 4 Spec-Driven (Dan Shapiro)

Questa skill opera al Level 4: l'utente fornisce il nome dell'offerta, la skill esegue autonomamente tutto il pipeline (ricerca dati → analisi → generazione → validazione). L'utente valida solo l'output finale.

- Nessuna conversazione iterativa durante la generazione
- Nessun pair-brainstorming: input minimo in, output completo out
- L'umano fa il PM (sceglie quale offerta), la skill fa lo sviluppatore

### Safeguard Grigorev (post-mortem terraform destroy)

Il 26/02/2025, Claude Code ha eseguito `terraform destroy` su produzione perche ha agito con contesto incompleto. Applicazione:

| Regola | In questa skill |
|---|---|
| Se manca un dato, STOP | Se un prezzo/condizione non si trova nell'export ARERA ne online, FERMARSI e chiedere |
| Mai improvvisare | Mai inventare prezzi, date, condizioni contrattuali, rating |
| Preview prima di eseguire | Changeset completo mostrato all'utente PRIMA di generare i file |
| Scope limitato | Sostituire SOLO i dati, mai modificare struttura HTML/CSS |
| Output tracciabile | Report di validazione con ogni sostituzione documentata |
| Mai sovrascrivere senza conferma | Se i file output esistono gia, chiedere prima |

---

## Input minimo

```
/offer-page-generator

Nome offerta: Edison Web Luce e Gas
```

Opzionalmente l'utente puo fornire:
- URL pagina fornitore dell'offerta
- Dati aggiuntivi non reperibili online
- HTML card "altre offerte" dello stesso fornitore
- Istruzioni specifiche (es. "focus su risparmio famiglie")
- **Differentiation Report** (output di `skill_pre_analisi.md`) — se presente, sovrascrive H2/H3/FAQ/link/angolo editoriale durante la generazione

---

## Pipeline di esecuzione

### Pre-check — Validazione Differentiation Report (se presente)

Se l'utente fornisce un Differentiation Report (output di `skill_pre_analisi.md`), validare che contenga tutte le 9 sezioni del contratto PRIMA di procedere:

1. CANNIBALIZATION CHECK (tabella con Keyword, Match GSC, Rischio)
2. PATTERN DA EVITARE (H2 per sezione, FAQ già usate, link più usati)
3. H2 DIRECTIVES (9 H2 esatti, SEZ.1–SEZ.9)
4. H3 DIRECTIVES (H3 per SEZ.2 e SEZ.5)
5. FAQ DIRECTIVES (7 FAQ + blacklist)
6. INTERNAL LINKS (12-15 URL con anchor)
7. CONTENT ANGLE (nome angolo + descrizione)
8. COMPETITOR TABLE (3 competitor)
9. SELF-EVALUATION (5 criteri, OVERALL: APPROVED)

**Se manca anche solo una sezione** → STOP: "Differentiation Report incompleto: manca sezione [N]. Rieseguire skill_pre_analisi.md."
**Se SELF-EVALUATION non è APPROVED** → STOP: "Report non approvato. Risolvere i criteri falliti prima di procedere."

---

### Fase 0 — Raccolta dati autonoma

A partire dal solo nome dell'offerta, la skill deve recuperare:

**0.1 — Dati offerta dall'export ARERA**
- Cercare nell'export ARERA fornito nella cartella `data/arera/` (CSV/Excel dal Portale Offerte)
- Estrarre: prezzo kWh (mono/bio/trioraria), prezzo gas Smc, quota fissa, durata, codice offerta ARERA, date validita
- Se l'export non contiene l'offerta: STOP e chiedere all'utente

**0.2 — Dati fornitore**
- Cercare su papernest.it le pagine del fornitore: hub, offerte, recensioni, contatti
- Pattern URL: `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/[slug-fornitore]/`
- Verificare che le pagine esistano prima di linkarle

**0.3 — Prezzi competitor per tabella confronto**
- Scrapare online i prezzi delle principali offerte a prezzo fisso concorrenti
- Minimo 3 competitor nella tabella (scegliere i piu rilevanti per tipologia simile)
- Fonti: ARERA Portale Offerte, siti ufficiali fornitori
- Se un prezzo competitor non si trova: segnalare e chiedere, non inventare

**0.4 — PUN/PSV per offerte variabili**
- Se l'offerta e a prezzo variabile (PUN + spread), cercare il PUN medio dell'ultimo mese su GME (mercatoelettrico.org) o fonti equivalenti
- Usare per calcolare le stime mensili nell'orbital
- Segnalare chiaramente che le stime sono basate su PUN medio e soggette a variazione

**0.5 — Documentazione offerta (pdf-box)**
- Cercare il PDF delle condizioni economiche sul sito del fornitore
- Cercare il PDF delle condizioni contrattuali sul sito del fornitore
- Cercare la pagina dell'offerta sul sito del fornitore
- Se non si trova un PDF: usare la pagina web dell'offerta come fallback

**0.6 — Altre offerte dello stesso fornitore**
- L'utente fornira l'HTML delle card (formato desktop + mobile del template Fixa Time)
- Se non fornite: chiedere, non generare card inventate

**0.7 — Analisi SERP per H1 e FAQ**
- **Se e presente un Differentiation Report**: SALTARE questa fase. L'analisi SERP e gia stata eseguita da `skill_pre_analisi.md`. Usare direttamente le direttive H2/H3/FAQ/link/angolo dal report.
- **Se NON e presente un Differentiation Report**: eseguire l'analisi autonoma:
  - Cercare le keyword principali dell'offerta (nome offerta + fornitore)
  - Analizzare SERP: title tag competitor, People Also Ask, featured snippet
  - Usare per ottimizzare H1 e generare le 7 FAQ

### Fase 1 — Validazione dati raccolti

Prima di procedere, verificare che TUTTI questi dati siano disponibili:

**OBBLIGATORI (STOP se mancano):**
- [ ] Nome offerta e fornitore
- [ ] Tipo offerta: luce / gas / dual_fuel
- [ ] Struttura prezzo: fisso / variabile / indicizzato
- [ ] Almeno un prezzo (kWh per luce, Smc per gas)
- [ ] Quota fissa annua
- [ ] Durata condizioni economiche
- [ ] Tipo tariffa disponibile (monoraria / bioraria / monoraria+bioraria)
- [ ] Fonte prezzi e data aggiornamento
- [ ] URL landing page definitiva su papernest
- [ ] Logo fornitore (URL CDN)

**NECESSARI (warning se mancano, ma si puo procedere):**
- [ ] Prezzi biorari F1/F91 (se offerta bioraria)
- [ ] Prezzo gas (se dual fuel)
- [ ] Condizioni rinnovo e recesso
- [ ] HTML card altre offerte fornitore
- [ ] PDF condizioni economiche/contrattuali
- [ ] Almeno 3 competitor per tabella confronto

Se manca un dato OBBLIGATORIO: elencare TUTTO cio che manca in un unico messaggio e FERMARSI.

### Fase 2 — Generazione changeset

Produrre un changeset dettagliato che mostra OGNI modifica rispetto al template Fixa Time:

```
CHANGESET — [Nome Offerta] di [Fornitore]
================================================

CODICE_INTRO:
  Stime luce (15 livelli): [valori calcolati con formula]
  Stime gas (15 livelli): [valori calcolati con formula] / RIMOSSO se solo luce
  Selettore gas: PRESENTE / RIMOSSO
  Selettore bioraria: PRESENTE / DISABILITATO
  Prezzi luce bio: F1 = X, F91 = Y
  Prezzi luce mono: X
  Prezzi gas: X / N/A
  Quota fissa: X
  Date validita: da X a Y
  ID ARERA: [codici]
  PDF-BOX:
    Opendata ARERA: https://www.ilportaleofferte.it/
    Condizioni economiche: [URL PDF trovato]
    Condizioni contratto / Pagina offerta: [URL trovato]

CODICE_TESTO:
  SEZ.1 Tabella informativa: [elenco righe con nuovi valori]
  SEZ.2 Condizioni contrattuali: [differenze dal template]
  SEZ.3 Opinioni clienti: [5 recensioni generate]
  SEZ.4 Altre offerte: [card fornite dall'utente]
  SEZ.5 Cos'e l'offerta: [testo adattato]
  SEZ.6 Confronto competitor: [tabella con dati]
  SEZ.7 Per chi e adatta: [profili adattati]
  SEZ.8 Come attivare: [step adattati]
  SEZ.9 FAQ: [7 FAQ generate]

LINK INTERNI: [elenco completo, tutti diversi]
META/SEO: H1, title, description, slug

ELEMENTI PRESERVATI:
  - ppn-cta-block-double (2 per file = 4 totali)
  - $IT_NRJ0_MLluce_fullwidth_convenienti$
  - Tutti i placeholder $...$
```

**Mostrare il changeset e ATTENDERE conferma esplicita.**

### Fase 3 — Generazione HTML

Solo dopo conferma, generare i due file HTML seguendo le regole sotto.

**Override da Differentiation Report (se presente):**
Quando un Differentiation Report e stato fornito come input, la Fase 3 DEVE:
- Usare i testi H2 esatti dalla sezione 3 del report (H2 Directives) — verificare che nessun H2 sia identico o quasi-identico a quelli delle pagine già generate (consultare `data/page_registry.md`). Se un H2 del report coincide con uno esistente, variare il wording mantenendo keyword e ottimizzazione SEO.
- Usare i testi H3 esatti dalla sezione 4 del report (H3 Directives)
- Usare le FAQ dalla sezione 5 del report (FAQ Directives)
- Preferire i link interni dalla sezione 6 del report (Internal Links)
- Applicare il content angle dalla sezione 7 del report ai paragrafi editoriali (SEZ.2, SEZ.5, SEZ.7, SEZ.8)
- Usare i competitor dalla sezione 8 del report per la tabella SEZ.6

### Fase 4 — Validazione output

Checklist automatica (dettagli nella sezione dedicata).

**Check aggiuntivi se Differentiation Report presente:**
- [ ] Tutti gli H2 corrispondono alle direttive del report (sezione 3) E sono diversi da quelli di tutte le pagine già generate
- [ ] Tutte le FAQ corrispondono alle direttive del report (sezione 5)
- [ ] I link interni rispettano le priorita del report (sezione 6)
- [ ] Il content angle e applicato coerentemente nelle sezioni editoriali
- [ ] Aggiornare `data/page_registry.md` con i dati della nuova pagina generata

**Check wording H2 (obbligatori — direttiva manager 2026-04-24):**
- [ ] Ogni H2 ≤ 60 caratteri (spazi inclusi)
- [ ] Nessun H2 usa colon-stuffing ("X: tutte le informazioni", "X: guida completa")
- [ ] Nessun H2 concatena "migliori + prezzo fisso/variabile + [anno]"
- [ ] Nessun H2 ha > 1 keyword oltre al brand/nome offerta

**Check costanti WP (obbligatori):**
- [ ] `codice_intro.html` contiene `$IT_NRJ_CTA_fullwidth_general_nrj0$` tra slider consumo e `card-final`, dentro wrapper `.pn-cta-mid-mobile` mobile-only
- [ ] `codice_intro.html` termina con `$IT_NRJ0_no_foto_menu_mobile$` + `$IT_AI_disclaimer$` (in quest'ordine, fuori dal wrapper `.pn-offerta`)
- [ ] `codice_testo.html` contiene `$IT_NRJ0_simulatore_bolletta_fullwidth$` dopo `</section>` di SEZ.1
- [ ] `codice_testo.html` contiene `$IT_NRJ0_MLluce_fullwidth_convenienti$` tra SEZ.4 e SEZ.5

---

## Regole di generazione

### Struttura codice_intro.html

Il file segue ESATTAMENTE la struttura del template Fixa Time (`references/codice_intro_reference.html`). Le uniche cose che cambiano sono i DATI, mai la struttura HTML/CSS.

**Componenti della card interattiva:**

1. **CSS Variables** — Identiche al template (--pn-purple, --pn-teal, etc.). MAI cambiare.

2. **Selettori commodity (Luce/Gas)**
   - **Dual fuel**: entrambi i bottoni attivi (Luce checked di default)
   - **Solo luce**: RIMUOVERE completamente il radio `#fuel-gas`, il `<label for="fuel-gas">`, e TUTTI gli elementi con classe `.gas` (stima-num.gas, stima-desc.gas, slider-cur-val.gas, price-view.gas, slider-range-lbl.gas). Rimuovere anche i selettori CSS che referenziano `#fuel-gas`.
   - **Solo gas**: RIMUOVERE completamente il radio `#fuel-luce`, il `<label for="fuel-luce">`, TUTTI gli elementi `.luce`, e i selettori tariffari (bioraria/monoraria non si applicano al gas). Il gas e sempre monoraria.

3. **Selettori tariffa (Bioraria/Monoraria)**
   - Presenti solo se l'offerta luce ha entrambe le opzioni
   - Se l'offerta e solo monoraria: rimuovere il selettore e mostrare solo `price-view.luce.mono`
   - Se l'offerta e solo bioraria: rimuovere il selettore e mostrare solo `price-view.luce.bio`

4. **Slider consumo (15 livelli)**
   - Range luce: 75-500 kWh/mese (stessi step del template)
   - Range gas: 30-300 Smc/mese (stessi step del template)
   - I livelli di consumo (kWh/Smc) NON cambiano tra offerte — sono sempre gli stessi 15 step

5. **Stime mensili (orbital core)**
   - Formula luce: `round(consumo_mensile × prezzo_monoraria + quota_fissa_annua / 12)`
   - Formula gas: `round(consumo_mensile × prezzo_smc + quota_fissa_annua / 12)`
   - Per offerte con sconto primo anno: usare il prezzo scontato (primo anno)
   - Per offerte variabili (PUN + spread): usare PUN medio ultimo mese + spread
   - Arrotondare all'euro intero, prefisso `~`

6. **Dettagli tariffari (card-final)**
   - price-view.luce.bio: F1, F91, quota fissa, struttura, data validita, ID ARERA
   - price-view.luce.mono: prezzo unico, quota fissa, struttura, mercato, data validita, ID ARERA
   - price-view.gas.mono: prezzo gas, quota fissa, struttura, durata, data validita, fonte

7. **PDF-box (Documentazione offerta)**
   - 3 link fissi:
     - **Opendata ARERA**: sempre `https://www.ilportaleofferte.it/` con icona "A"
     - **Condizioni economiche**: URL del PDF condizioni economiche trovato sul sito fornitore, icona "€"
     - **Pagina offerta [Fornitore]**: URL pagina offerta sul sito ufficiale del fornitore, icona "i"

8. **Badge aggiornamento** — Placeholder `$IT_today_date$` (non modificare)

9. **ppn-cta-block-double** — Aggiungere UNO dopo il `</div>` di chiusura di `.pn-offerta`, FUORI dal div. Copiare esattamente dal template Fixa Time (versione show-call-opened + show-call-closed).

**IMPORTANTE**: NO `<link>` per Google Fonts. Il template Fixa Time non lo include, quindi nessun file generato deve includerlo. Il font Plus Jakarta Sans e gia caricato dal tema WordPress.

### Struttura codice_testo.html

Il file segue ESATTAMENTE la struttura del template Fixa Time (`references/codice_testo_reference.html`).

**Sezioni in ordine:**

1. **`<style>`** — Identico al template. Copiare l'intero blocco `<style>` del Fixa Time senza modifiche.

2. **`<div class="pn-testo">`** — Container principale

3. **SEZ.1 — Tabella informativa** (`editorial-section`)
   - H2 (max 60 char, no colon-stuffing): es. "Dettagli [Nome Offerta]", "Caratteristiche [Nome Offerta]" — NON "[Nome]: tutte le informazioni sull'offerta"
   - Tabella 2 colonne (Voce/Dettaglio) con righe alternate #f8f9ff / #eef0ff
   - Righe standard: tipo offerta, mercato, commodity, prezzi (tutte le fasce), quota fissa, durata, energia rinnovabile, gestione contratto, fornitore, fonte prezzi
   - Se l'offerta ha caratteristiche extra (es. servizio incluso, sconto progressivo): aggiungere righe DOPO "Gestione contratto"

4. **SEZ.2 — Condizioni contrattuali** (`landing-section`)
   - H2 (max 60 char): es. "Condizioni [Nome Offerta]", "Contratto e garanzie [Nome Offerta]" — NON concatenare "contrattuali e garanzie della/dell'[Fornitore] [Nome]"
   - Paragrafo intro bold con link a recensioni fornitore (se esistono)
   - H3 fissi: "Durata, rinnovo e diritto di recesso" + "Energia rinnovabile e compensazione CO2"
   - H3 extra: se l'offerta ha caratteristiche uniche (sconto primo anno, servizio incluso, etc.), aggiungere H3 dedicati DOPO quelli standard
   - Link interni: a recensioni fornitore, assistenza/contatti fornitore

5. **SEZ.3 — Opinioni clienti** (`landing-section`)
   - H2 (max 60 char): es. "Recensioni [Nome Offerta]", "Opinioni [Nome Offerta]"
   - 5 recensioni fittizie MA coerenti con l'offerta:
     - Mix stelle: 5, 4, 4, 3, 4 (stessa distribuzione del template)
     - Nomi italiani realistici (nome + iniziale cognome)
     - Date recenti (ultimi 3 mesi)
     - Ogni recensione cita DATI REALI dell'offerta (prezzo kWh, quota fissa, tempi attivazione)
     - Una recensione negativa-costruttiva (3 stelle) su un aspetto secondario (servizio clienti, app, bolletta)
     - Immagini stelle: usare URL CDN papernest identiche al template
   - Struttura HTML: identica al template (card con border, shadow, flex layout)

6. **SEZ.4 — Altre offerte fornitore** (`landing-section`)
   - H2 (max 60 char): es. "Altre offerte [Fornitore] [Anno]", "Offerte [Fornitore]" — evitare catene "luce e gas [Anno]"
   - Paragrafo intro con link a pagina offerte fornitore
   - Card desktop (`.pn-altre-desktop`) + card mobile (`.pn-altre-mobile`) per ogni offerta
   - **Bottone CTA**: usare `<a class="pn-btn-cta">` (NON `<ppn-cta>`), link a pagina offerte fornitore su papernest
   - L'utente fornisce l'HTML delle card — se non fornite, CHIEDERE

7. **Chiusura `</div>` + Shortcode fullwidth**
   - `</div>` chiude il primo `.pn-testo`
   - `$IT_NRJ0_MLluce_fullwidth_convenienti$` (non modificare)
   - Riapertura `<div class="pn-testo">`

8. **SEZ.5 — Cos'e la tariffa** (`landing-section`)
   - H2 (max 60 char): es. "Cos'e [Nome Offerta]", "Come funziona [Nome Offerta]"
   - Paragrafo intro con dati chiave bold, link a pagina fornitore
   - H3: "Come funziona il prezzo fisso/variabile nell'energia" con link a mercato libero e guida prezzo fisso vs indicizzato
   - H3: "Bioraria vs monoraria: qual e la differenza?" (solo per offerte luce con entrambe le opzioni) con link a offerte biorarie e monorarie
   - H3: "Esempio calcolo bolletta mensile" con formula esplicita e risultato
   - Disclaimer ARERA in div.disclaimer

9. **SEZ.6 — Confronto competitor** (`landing-section`)
   - H2 (max 60 char): es. "[Nome Offerta] vs competitor", "Confronto offerte [Anno]" — NON concatenare "migliori + prezzo fisso + [anno]"
   - Tabella `.pn-confronto-table` con 4 righe: offerta in evidenza (`.pn-highlight-row`) + 3 competitor
   - Colonne: Fornitore, Offerta, €/kWh mono, Quota fissa, Stima annua, Vantaggi
   - Stima annua calcolata su 2.700 kWh (standard)
   - Paragrafo analisi + link a confronto offerte luce
   - Disclaimer con note su stima e fonti

10. **SEZ.7 — Per chi e adatta** (`landing-section`)
    - H2 (max 60 char): es. "A chi conviene [Nome Offerta]", "Profili ideali [Nome Offerta]"
    - 3 profili card (`.pn-profile-cards` > `.pn-profile-card`)
    - Profili adattati all'offerta (es. per offerta digitale: "Digital-first"; per offerta con servizio incluso: "Chi cerca assistenza")
    - Ogni card con emoji, titolo in .pn-profile-card-title, paragrafo con consiglio tariffario

11. **SEZ.8 — Come attivare** (`landing-section`)
    - H2 (max 60 char): es. "Attivare [Nome Offerta]", "Come sottoscrivere [Nome Offerta]"
    - 4 step con `.pn-step-list` > `.pn-step-item` (identici nella struttura al template)
    - Step adattati al canale di attivazione dell'offerta (online, telefono, negozio)

12. **SEZ.9 — FAQ** (NUOVA SEZIONE)
    - H2 (max 60 char): es. "FAQ [Nome Offerta]", "Domande frequenti [Nome Offerta]"
    - 7 FAQ totali:
      - **4 FAQ da People Also Ask**: domande che rispecchiano le PAA reali delle SERP per le keyword dell'offerta
      - **3 FAQ di nicchia**: domande specifiche e tecniche sull'offerta (es. "Cosa succede alla scadenza dei 12 mesi?", "Come si calcola la stima in bolletta?", "L'offerta include il gas?")
    - **Formato HTML per ogni FAQ:**
      ```html
      <h3>[Domanda in plain text]</h3>
      <p>[Risposta in HTML con <strong>, <a>, dati reali dell'offerta]</p>
      ```
    - Ogni risposta deve contenere dati specifici (prezzi, durate, condizioni) — MAI risposte generiche
    - NO schema FAQPage JSON-LD

13. **Chiusura `</div>`** — Chiude il secondo `.pn-testo`

14. **ppn-cta-block-double** — DUE blocchi (show-call-opened + show-call-closed) FUORI dal div, identici al template Fixa Time

15. **NO Schema JSON-LD** — Rimosso per scelta. Non includere `<script type="application/ld+json">`.

---

## Regole internal linking

### Densita
- **1 link interno ogni ~100 parole** di testo editoriale
- Contare solo il testo visibile, non HTML/CSS

### Diversificazione
- **Tutti i link devono essere diversi** — nessun URL ripetuto nell'intera pagina (codice_testo)
- **Anchor text diversificati** — mai ripetere lo stesso anchor text
- **Anchor text descrittivo** — mai "clicca qui", "scopri di piu" (tranne nei bottoni CTA), "leggi qui"
- **Anchor text con keyword** quando naturale (es. "offerte luce biorarie" non "le biorarie")

### Pool link disponibili
Usare il modulo `work/seo/skills/internal-linking/query.py`. NON leggere `work/seo/internal-linking-database.md` direttamente.

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path("work/seo/skills/internal-linking")))
from query import suggest_links, get_anchors, canonicalize

# Per ogni sezione: suggerisci link rilevanti
links = suggest_links(source_url=<scheda_url>, topic_keywords=<paragraph_keywords>, k=3)
# Inserire SOLO link da output API. Se lista vuota, nessun link in quel paragrafo.
```

Il vecchio `references/link_pool.md` è deprecato.

### Priorita di linking (per ogni landing page)
1. **Hub fornitore**: `/luce-gas/fornitori-energia-elettrica/[fornitore]/` (1 link)
2. **Pagina offerte fornitore**: `.../[fornitore]/offerte/` (1-2 link)
3. **Recensioni fornitore**: `.../[fornitore]/recensioni/` (1 link, se esiste)
4. **Contatti fornitore**: `.../[fornitore]/numero-verde-contatti-assistenza/` (1 link, se esiste)
5. **Guide tematiche**: mercato libero, prezzo fisso vs indicizzato, bolletta luce, bolletta gas (2-3 link)
6. **Comparazione**: offerte luce, offerte gas, offerte biorarie/monorarie (2-3 link)
7. **Operazioni**: cambio fornitore, voltura, attivazione, trasloco (1-2 link, dove pertinente)

### Distribuzione nella pagina
- SEZ.2 (Condizioni): 2-3 link (recensioni, contatti, guide)
- SEZ.5 (Cos'e): 4-5 link (fornitore, mercato libero, guide tariffarie, bolletta)
- SEZ.6 (Confronto): 1-2 link (comparatore, offerte luce)
- SEZ.9 (FAQ): 2-3 link (guide, operazioni)
- SEZ.1/3/4/7/8: link solo dove naturale, non forzare

---

## Regole CSS/HTML

### Vincoli inviolabili
1. **CSS inline + flexbox** — Mai CSS Grid. Tutti gli stili nel blocco `<style>` o in attributi `style=""`
2. **Zero JavaScript** — Solo HTML e CSS pure. L'interattivita del codice_intro e ottenuta con radio button CSS (`:checked` + general sibling combinator `~`)
3. **NO Google Fonts `<link>`** — Il font Plus Jakarta Sans e caricato dal tema WordPress
4. **Componenti ppn-* non modificabili** — `<ppn-cta-block-double>` e placeholder `$...$` si copiano identici dal template Fixa Time
5. **Bottoni CTA nelle card "Altre offerte" (SEZ.4)**: sempre `<a class="pn-btn-cta">` (stile Fixa Time), MAI `<ppn-cta>`
6. **Shortcode fullwidth mid-page**: sempre `$IT_NRJ0_MLluce_fullwidth_convenienti$`, posizionato dopo SEZ.4 (Altre offerte fornitore)

### Costanti WP obbligatorie (aggiornato 2026-04-24, direttiva manager)

Queste costanti vanno SEMPRE incluse nell'output generato. Alessandro poi verifica il rendering finale in WordPress.

| Costante | Dove | Scopo |
|---|---|---|
| `$IT_NRJ_CTA_fullwidth_general_nrj0$` | `codice_intro.html` — dentro `.glass-orbit-card`, tra chiusura slider consumo (`</div></div></div>` della `card-central-right`) e `<div class="card-final">` | CTA compatta con numero papernest, **visibile solo mobile** (wrapper `.pn-cta-mid-mobile` con `display:none` default, override `display:block` in `@media (max-width:767px)`). Risolve CTA iniziale troppo in basso su mobile. |
| `$IT_NRJ0_simulatore_bolletta_fullwidth$` | `codice_testo.html` — subito dopo `</section>` di SEZ.1 (Tabella informativa "tutti i dettagli"), prima di SEZ.2 | CTA JS simulatore bolletta fullwidth |
| `$IT_NRJ0_MLluce_fullwidth_convenienti$` | `codice_testo.html` — tra SEZ.4 e SEZ.5 (già presente) | Mid-page shortcode convenienti |
| `$IT_NRJ0_no_foto_menu_mobile$` | `codice_intro.html` — fine file, prima di `$IT_AI_disclaimer$` | Nasconde sommario/menu foto mobile WP |
| `$IT_AI_disclaimer$` | `codice_intro.html` — fine file (ultima riga utile) | Disclaimer AI a fine intro |
| `$IT_NRJ_BOX_Orari_Apertura$`, `$IT_CTA_Stars$`, `$IT_CTA_Info_Hover_Text$`, `$IT_CTA_Testo$`, `$IT_today_date$` | già nei `ppn-cta-block-double` e badge aggiornamento | Non modificare |

**CTA con numero dentro la scheda offerta**: garantita da `$IT_NRJ_CTA_fullwidth_general_nrj0$` (mobile) + `ppn-cta-block-double` in fondo (entrambi i breakpoint). Desktop: la CTA con numero vive nel `ppn-cta-block-double` sotto la card orbital — NON aggiungere CTA custom inline.

### Brand colors (non modificare)
- Purple primario: `#5A51FF`
- Purple secondario: `#6C75F4`
- Green/Teal: `#00C5AF` / `#49C5AE`
- Background card: `#F8F9FF` (lilac)
- Border: `#DDE2F7`
- Text: `#2B2B2B` (navy)
- Text soft: `#444`

### Immagini
- Sempre con `width`, `height` espliciti
- `loading="lazy"` su immagini sotto il fold
- `alt` descrittivo
- Preferire CDN papernest: `d11o8pt3cttu38.cloudfront.net`
- Stelle recensioni: usare gli stessi URL del template Fixa Time (`/2024/02/5stars.webp`, `4stars.webp`, `3stars.webp`)

---

## Generazione stime mensili (codice_intro)

### 15 livelli di consumo (fissi, non cambiano mai)

**Luce (kWh/mese):** 75, 100, 125, 150, 175, 200, 225, 250, 275, 300, 325, 350, 400, 450, 500
**Luce (kWh/anno):** 900, 1200, 1500, 1800, 2100, 2400, 2700, 3000, 3300, 3600, 3900, 4200, 4800, 5400, 6000

**Gas (Smc/mese):** 30, 50, 70, 90, 105, 117, 130, 140, 155, 170, 190, 210, 240, 270, 300
**Gas (Smc/anno):** 360, 600, 840, 1080, 1260, 1400, 1560, 1680, 1860, 2040, 2280, 2520, 2880, 3240, 3600

### Formule

**Offerta prezzo fisso:**
```
stima_luce = round(consumo_mensile_kWh × prezzo_monoraria_kWh + quota_fissa_annua / 12)
stima_gas = round(consumo_mensile_Smc × prezzo_Smc + quota_fissa_annua_gas / 12)
```

**Offerta prezzo variabile (PUN + spread):**
```
stima_luce = round(consumo_mensile_kWh × (PUN_medio_ultimo_mese + spread) + quota_fissa_annua / 12)
```
PUN da cercare su mercatoelettrico.org (GME) o fonti equivalenti.

**Offerta con sconto primo anno:**
Usare il prezzo scontato (primo anno) per le stime. Aggiungere asterisco e nota nel price-disclaimer.

### Default checked
- Fuel: Luce (checked)
- Tariff: Bioraria (checked) — se disponibile
- Consumo: livello 7 = 225 kWh/mese (checked)

---

## Generazione recensioni (SEZ.3)

5 recensioni fittizie, tutte coerenti con l'offerta specifica:

| # | Stelle | Focus | Pattern |
|---|---|---|---|
| 1 | 5 | Esperienza top, prezzo confermato | Cita prezzo kWh reale, importo bolletta reale, tempi attivazione |
| 2 | 4 | Buona offerta con nota secondaria | Cita una feature specifica (bioraria, app, gestione digitale), nota piccola criticita |
| 3 | 4 | Dual fuel o risparmio | Cita quota fissa, confronto con vecchio fornitore, papernest ha gestito il passaggio |
| 4 | 3 | Onesta ma criticita su servizio | Prezzo ok ma servizio clienti/app/fatturazione ha avuto un problema (risolto) |
| 5 | 4 | Risparmio misurato | Cita risparmio mensile calcolato, consumo annuo, consiglia comparatore papernest |

**Regole:**
- Nomi italiani realistici (nome + iniziale cognome con punto)
- Date negli ultimi 3 mesi (formato DD/MM/YYYY)
- Ogni recensione usa DATI REALI dell'offerta (non generici)
- Immagini stelle: URL identiche al template Fixa Time

---

## Generazione FAQ (SEZ.9)

7 FAQ totali, formato H3 + P:

**4 FAQ People Also Ask:**
Basate su ricerca SERP reale per le keyword dell'offerta. Pattern tipici:
1. "Quanto costa [Nome Offerta]?" → risposta con prezzo kWh, quota fissa, stima mensile
2. "[Fornitore] conviene?" / "Opinioni [Fornitore]" → risposta bilanciata con pro/contro
3. "Come attivare [Nome Offerta]?" → step sintetici con link
4. "[Nome Offerta] vs [Competitor]?" → confronto diretto con dati

**3 FAQ di nicchia:**
5. "Cosa succede alla scadenza dei [N] mesi della [Nome Offerta]?" → rinnovo, preavviso, recesso
6. "La [Nome Offerta] include il gas?" / domanda specifica su una feature → risposta tecnica
7. "Come si calcola la bolletta con la [Nome Offerta]?" → formula con esempio numerico

**Formato HTML:**
```html
<section class="landing-section">
  <h2>Domande frequenti sulla [Nome Offerta]</h2>

  <h3>Quanto costa la [Nome Offerta] al mese?</h3>
  <p><strong>Con un consumo medio di 2.700 kWh/anno, la [Nome Offerta] costa circa [X] €/mese</strong> per la sola componente energia (monoraria a [prezzo] €/kWh + quota fissa [Y] €/anno). Il costo finale in <a href="https://www.papernest.it/luce-gas/bolletta/luce/">bolletta</a> include anche trasporto, oneri di sistema e imposte.</p>

  <!-- altre 6 FAQ con stesso pattern -->
</section>
```

---

## Output finali

Per ogni generazione, la skill produce:

### 1. codice_intro.html
- Salvato in: `data/template/[slug_offerta]/codice_intro.html`
- Card interattiva con orbital, selettori, slider, prezzi, pdf-box
- ppn-cta-block-double alla fine (fuori dal div)

### 2. codice_testo.html
- Salvato in: `data/template/[slug_offerta]/codice_testo.html`
- 9 sezioni editoriali + shortcode fullwidth
- ppn-cta-block-double alla fine (fuori dal div)

### 3. Documentazione Yoast (in chat)
```
H1 (box WordPress): [H1 ottimizzato da analisi SERP]
Title tag (Yoast): [max 60 char, keyword + brand + anno]
Meta description (Yoast): [max 155 char, CTA + prezzo + brand]
Slug: /luce-gas/fornitori-energia-elettrica/[fornitore]/offerte/[offerta]/
```

### 4. Report di validazione (in chat)
Checklist con esito di ogni controllo:
- Struttura HTML identica al template
- Tutti i prezzi corrispondono ai dati input
- Nessun link duplicato
- Link interni verificati (1 ogni ~100 parole, tutti diversi)
- Componenti ppn-* preservati
- Disclaimer ARERA presente
- FAQ: 7 totali (4 PAA + 3 nicchia)
- Stime mensili calcolate correttamente
- H2 wording ≤ 60 char, no colon-stuffing, no keyword-chain
- Costanti WP presenti: `$IT_NRJ_CTA_fullwidth_general_nrj0$` (intro mobile), `$IT_NRJ0_simulatore_bolletta_fullwidth$` (testo post-SEZ.1), `$IT_NRJ0_no_foto_menu_mobile$` + `$IT_AI_disclaimer$` (fine intro)

---

## Cosa questa skill NON fa

1. **Non modifica la struttura HTML/CSS** — Mai. Se serve un layout diverso, e un task separato.
2. **Non inventa dati** — Mai. Se un prezzo/data/condizione manca, STOP.
3. **Non sovrascrive file senza conferma** — Mai.
4. **Non include Schema JSON-LD** — Rimosso per scelta.
5. **Non include Google Fonts `<link>`** — Il tema WordPress lo gestisce.
6. **Non usa `<ppn-cta>` nelle card** — Solo `<a class="pn-btn-cta">`.
7. **Non pubblica su WordPress** — Genera solo file HTML locali.

---

## File di riferimento

| File | Contenuto |
|---|---|
| `references/codice_intro_reference.html` | Template Fixa Time intro (gold standard) — card interattiva pure CSS |
| `references/codice_testo_reference.html` | Template Fixa Time testo (gold standard) — 8 sezioni editoriali |
| `work/seo/skills/internal-linking/query.py` | API link interni (auto-gen da SF crawl, ADR 2026-05-26). Funzioni: `get_anchors`, `suggest_links`, `url_exists`, `canonicalize` |
| `references/Agentic_Design_Patterns_Riassunto_IT 2.pdf` | 21 Agentic Design Pattern (Antonio Gulli) — fondamento architettonico |

Questi file sono la verita di riferimento. In caso di dubbio su struttura/stile, consultare sempre i reference.

### Nota sul PDF Agentic Design Patterns

Il PDF contiene 21 pattern con esempi in JavaScript/TypeScript. Di questi, 6 sono applicati direttamente in questa skill (vedi sezione "Agentic Design Patterns applicati"). I restanti 15 non sono applicati perche:
- **Multi-Agent** (Cap.7): la skill e un singolo agente, non un team
- **Memory Management** (Cap.8): ogni generazione e stateless (dati freschi dall'export)
- **Learning & Adaptation** (Cap.9): non c'e feedback loop tra generazioni successive
- **MCP** (Cap.10): la skill non espone tool via protocollo standard
- **Goal Setting** (Cap.11): l'obiettivo e sempre lo stesso (genera landing page)
- **RAG** (Cap.14): il link pool e i template reference sono file locali, non un vector database
- Gli altri (Inter-Agent, Resource-Aware, Reasoning, Prioritization, Exploration) non aggiungono valore al workflow specifico di questa skill
