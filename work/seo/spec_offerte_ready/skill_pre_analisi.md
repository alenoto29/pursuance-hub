---
name: keyword-pre-analysis
description: "Pre-analisi keyword e differenziazione contenuti per schede offerta energia papernest.it. Input: nome offerta + 5 keyword target. Output: Differentiation Report che guida la generazione HTML per evitare duplicazione di heading, FAQ e wording tra le landing page del cluster offerte. Esegui questa skill PRIMA di skill_offerta.md per ogni nuova pagina. Attiva quando l'utente menziona: pre-analisi, keyword check, differenziazione, analisi cannibalizzazione offerta, oppure vuole preparare il terreno prima di generare una scheda offerta."
---

# Skill Pre-Analisi Keyword + Differenziazione Contenuti

Pre-processore che produce un **Differentiation Report** consumato da `skill_offerta.md`. Senza questo step, tutte le landing page convergono su H2/H3/FAQ identici.

**Input**: nome offerta + 5 keyword target (dall'utente in chat)
**Output**: Differentiation Report strutturato

---

## Posizione nel pipeline

```
skill_pre_analisi.md → Differentiation Report → [validazione Claude] → skill_offerta.md → HTML
```

Questa skill si esegue SEMPRE prima di `skill_offerta.md`. Il report prodotto viene validato da Claude e poi passato come input al generatore.

---

## Agentic Design Patterns applicati

### 1. Prompt Chaining (Cap.1) — Pipeline a 5 fasi

```
Fase 0 (Keyword validation) → Fase 1 (GSC cannibalization) → Fase 2 (Pattern extraction) → Fase 3 (SERP analysis) → Fase 4 (Report generation + self-eval)
```

Gate di validazione tra ogni fase. Se una fase fallisce, STOP e segnala.

### 2. Reflection (Cap.4) — Auto-valutazione report

Dopo la generazione del report (Fase 4), auto-critica su 5 criteri quantitativi. Se un criterio fallisce, revisione automatica (max 3 iterazioni).

### 3. Tool Use (Cap.5) — Strumenti per raccolta dati

| Tool | Uso | Quando |
|---|---|---|
| **File Read** (GSC CSV) | Check cannibalizzazione keyword | Fase 1 |
| **File Read** (HTML pagine) | Estrazione pattern H2/H3/FAQ/link | Fase 2 |
| **File Read** (page_registry.md) | Stato cross-pagina | Fase 2 |
| **Grep** (pattern extraction) | Estrazione rapida heading/link da HTML | Fase 2 |
| **WebSearch** | Analisi SERP, PAA, title tag competitor | Fase 3 |
| **Bash / subagent** (`query.py suggest_links`) | Selezione link interni diversificati | Fase 4 |

### 4. Parallelization (Cap.3) — Lettura simultanea

In Fase 2, leggere TUTTI i file `codice_testo.html` esistenti in parallelo (non sequenzialmente).

### 5. Evaluation (Cap.19) — Scoring quantitativo

5 criteri misurabili con soglie. Il report non procede finche non passa tutti i criteri.

### 6. Human-in-the-Loop (Cap.13) — Approvazione report

Il report viene mostrato all'utente per approvazione prima di essere passato a `skill_offerta.md`.

---

## Input

```
Dall'utente (in chat):
  1. Nome offerta (es. "Iren Web Self Luce Prezzo Fisso")
  2. 5 keyword target con volume (es. "iren web self luce | vol: 320")

Automatico (recuperato dalla skill):
  3. data/gsc/Queries.csv — query GSC cluster fornitori
  4. data/gsc/Pages.csv — pagine GSC cluster fornitori
  5. data/template/*/codice_testo.html — tutte le pagine gia generate
  6. data/page_registry.md — registro cross-pagina
  7. references/codice_testo_reference.html — template Fixa Time
  8. work/seo/skills/internal-linking/query.py — API link interni (NON leggere .md direttamente)
```

---

## Pipeline di esecuzione

### Fase 0 — Validazione keyword

**Obiettivo**: verificare che le 5 keyword siano utilizzabili e bilanciate.

**Step:**
1. Ricevi le 5 keyword dall'utente
2. Classifica ciascuna per intent:
   - **Branded**: contiene il nome esatto dell'offerta o del fornitore (es. "iren web self luce")
   - **Informational**: domanda o ricerca generica (es. "offerte luce prezzo fisso 2026")
   - **Commercial**: confronto o valutazione (es. "migliore offerta luce casa")
   - **Comparison**: confronto diretto (es. "iren vs edison luce")
3. Valida il mix:
   - Almeno 1 keyword branded (OBBLIGATORIO)
   - Almeno 1 keyword informational o commercial (OBBLIGATORIO)
   - Se manca uno dei due: suggerisci correzione all'utente
4. Identifica la **keyword primaria** (quella branded con volume piu alto o piu specifica per l'offerta)

**Gate**: mix validato → procedi. Se non bilanciato → suggerisci e attendi conferma.

---

### Fase 1 — Check cannibalizzazione (GSC)

**Obiettivo**: verificare che le keyword target non siano gia coperte da pagine papernest esistenti.

**Step:**
1. Leggi `data/gsc/Queries.csv`
2. Per ogni keyword target, cerca match esatto o parziale nelle query GSC
3. Per ogni match trovato, identifica:
   - La query GSC corrispondente
   - Click, Impressions, CTR, Position
4. Leggi `data/gsc/Pages.csv`
5. Cross-reference: per le query matchate, quali pagine papernest gia rankano?
6. Classifica rischio per keyword:

| Rischio | Condizione | Azione |
|---------|-----------|--------|
| **LOW** | Nessun match in GSC, o match con pagine fuori cluster /fornitori/ | Procedi |
| **MEDIUM** | Match con pagina dello stesso fornitore (hub, recensioni, contatti) | Procedi con nota: differenziare H1/title dalla pagina che gia ranka |
| **HIGH** | Match con altra pagina /offerte/ dello stesso cluster | STOP: suggerisci keyword alternativa o strategia di differenziazione esplicita |

**Gate**: nessun rischio HIGH non risolto → procedi.

**Output**: Tabella cannibalizzazione

```
| Keyword | Match GSC | Pagina che ranka | Pos | Clicks | Rischio |
|---------|-----------|-----------------|-----|--------|---------|
| kw1     | ...       | ...             | ... | ...    | LOW     |
```

---

### Fase 2 — Estrazione pattern esistenti

**Obiettivo**: costruire il Pattern Registry — tutto cio che e gia in uso nelle pagine generate.

**Step:**
1. Leggi `data/page_registry.md` per avere lo stato rapido
2. Per conferma e completezza, leggi IN PARALLELO tutti i file `codice_testo.html` in `data/template/*/`
3. Leggi il reference template `references/codice_testo_reference.html`
4. Per ogni pagina, estrai:
   - Testi H2 esatti (9 per pagina con FAQ, 8 senza)
   - Testi H3 esatti
   - Domande FAQ esatte (7 per pagina)
   - URL link interni usati
   - Anchor text usati
   - Titoli profile card (SEZ.7)
   - Wording step attivazione (SEZ.8)
   - Frasi bold di apertura sezione
5. Costruisci il **Pattern Registry**: lista deduplicata di tutto cio che e gia stato usato

**Pattern Registry format:**

```
PATTERN IN USO (aggiornato al [data])
Pagine analizzate: [N]

H2 GIA USATI:
  - "Fixa Time: tutte le informazioni sull'offerta" → Fixa Time
  - "Energia PuntoFisso di ENGIE: tutte le informazioni sull'offerta" → Engie
  ...

H3 GIA USATI:
  - "Durata, rinnovo e diritto di recesso" → Fixa Time, Engie
  ...

FAQ GIA USATE:
  - "Quanto costa l'Energia PuntoFisso di ENGIE al mese?" → Engie
  ...

LINK GIA USATI:
  - /luce-gas/mercato-energetico/mercato-libero/ → Fixa Time, Engie
  ...

PROFILE CARD TITLES GIA USATI:
  - "Single o coppia" → Fixa Time, Engie
  ...

CONTENT ANGLES GIA USATI:
  - "Quota fissa piu bassa" → Fixa Time
  - "Prezzo kWh piu basso" → Engie
```

**Gate**: Pattern Registry completo → procedi.

---

### Fase 3 — Analisi SERP

**Obiettivo**: raccogliere dati reali dalla SERP per ottimizzare heading e FAQ.

**Step:**
1. Per ciascuna delle 5 keyword target, esegui WebSearch
2. Per ogni SERP, estrai:
   - **Title tag** dei primi 5-10 risultati (pattern di formulazione)
   - **People Also Ask** (tutte le domande visibili)
   - **Featured snippet** (se presente: tipo e struttura)
   - **Meta description** dei top 3 (angoli editoriali usati dai competitor)
3. Aggrega i risultati:
   - Deduplica le PAA cross-keyword
   - Classifica ogni PAA per tema: prezzo / attivazione / confronto / condizioni / bolletta / altro
   - Identifica gli angoli editoriali dominanti (cosa enfatizzano i competitor?)
4. Cross-reference PAA con FAQ gia usate (dal Pattern Registry):
   - Segnala le PAA che sono gia coperte da FAQ di altre pagine
   - Prioritizza le PAA non ancora coperte

**Gate**: almeno 8 PAA raccolte e classificate → procedi.

**Output**: Analisi SERP

```
ANALISI SERP — [Nome Offerta]
==============================

KW: "[keyword]"
  Title patterns: [top 5 formule titolo]
  PAA: [domande trovate]

PAA AGGREGATE (deduplicate, [N] totali):
  1. [domanda] — tema: prezzo — gia coperta da: [nessuna / nome pagina]
  2. [domanda] — tema: attivazione — gia coperta da: [nessuna / nome pagina]
  ...

ANGOLI COMPETITOR:
  - [Sito X]: focus su [prezzo/servizio/green/digitale/flessibilita]
  - [Sito Y]: focus su [...]
```

---

### Fase 4 — Generazione Differentiation Report

**Obiettivo**: produrre il report strutturato che guida la generazione HTML.

Il report ha 9 sezioni.

#### 4.1 — Cannibalization Check
Tabella rischio keyword dalla Fase 1.

#### 4.2 — Pattern da EVITARE
Lista esplicita di:
- H2 gia usati da altre pagine (NON riusare lo stesso pattern per la stessa sezione)
- H3 gia usati identici (variare il wording)
- FAQ gia usate (non ripetere la stessa domanda tra pagine diverse)
- Link interni gia molto usati (preferire URL freschi dal pool)

#### 4.3 — H2 Directives

Per ciascuna delle 9 sezioni, scegliere il testo H2 esatto usando il **sistema di rotazione** (vedi sezione dedicata sotto). Regole:
- **MAI riusare un H2 identico o quasi-identico a una pagina già generata** — anche se il pattern (lettera) è diverso, il wording finale deve essere percepibilmente unico. Obiettivo: evitare l'effetto copia-incolla tra pagine dello stesso cluster.
- MAI lo stesso pattern gia usato da piu di 2 pagine per la stessa sezione
- Se una keyword target ha alto volume e si inserisce naturalmente nell'H2, preferire quella variante — l'unicità del wording NON deve sacrificare l'ottimizzazione SEO/keyword
- Il testo H2 deve essere naturale e grammaticalmente corretto in italiano

#### 4.4 — H3 Directives

Testi H3 per le sezioni che li richiedono:
- **SEZ.2**: 2-3 H3 (durata/rinnovo, energia verde, + eventuale H3 specifico dell'offerta)
- **SEZ.5**: 2-3 H3 (funzionamento prezzo, eventuale bioraria/monoraria, esempio calcolo)

Regole di variazione H3:
- Se l'H3 "Durata, rinnovo e diritto di recesso" e gia usato da 3+ pagine, usare variante (es. "Scadenza e rinnovo: cosa succede dopo [N] mesi")
- L'H3 specifico dell'offerta (es. "Domiciliazione obbligatoria" per Engie) deve essere UNICO per l'offerta

#### 4.5 — FAQ Directives

7 FAQ totali:
- **4 FAQ da PAA reali** (dalla Fase 3), selezionate con priorita:
  1. PAA non ancora coperte da nessuna pagina (massima priorita)
  2. PAA con tema diverso dalle FAQ gia usate
  3. PAA che contengono keyword target
- **3 FAQ di nicchia**, specifiche per QUESTA offerta:
  - Almeno 1 sulla scadenza/rinnovo
  - Almeno 1 sul calcolo bolletta con dati specifici
  - 1 su una caratteristica unica dell'offerta

**Blacklist FAQ**: elenco esplicito delle FAQ gia usate da altre pagine. Nessuna FAQ del report puo avere la stessa struttura di domanda (cambio nome offerta non conta come diversa).

Esempio blacklist:
```
NON USARE (gia presenti in altre pagine):
  - "Quanto costa [Offerta] al mese?" → gia usata da Engie (pattern identico)
  - "[Fornitore] conviene come fornitore luce e gas?" → gia usata da Engie

ALTERNATIVE SUGGERITE:
  - Invece di "Quanto costa X al mese?" → "Qual e la spesa mensile stimata con X?"
  - Invece di "Y conviene?" → "Perche scegliere Y rispetto alla maggior tutela?"
```

#### 4.6 — Internal Links

Selezionare 12-15 URL usando il modulo `work/seo/skills/internal-linking/query.py`. NON leggere `work/seo/internal-linking-database.md` direttamente. Chiamare `suggest_links(source_url=<scheda_url>, topic_keywords=<keywords_fase>, k=5)` per ogni categoria, con queste priorità:
1. **Link specifici del fornitore** (hub, offerte, recensioni, contatti) — 4-5 link
2. **Guide tematiche** pertinenti all'offerta — 3-4 link
3. **Pagine comparazione** — 2-3 link
4. **Pagine operative** (cambio fornitore, voltura, etc.) — 2-3 link

Regole di diversificazione:
- Almeno il 70% degli URL NON deve essere presente nelle altre pagine
- Gli anchor text devono essere TUTTI diversi tra loro e da quelli usati nelle altre pagine
- Mai "clicca qui", "scopri di piu", "leggi qui" (tranne bottoni CTA)
- Includere keyword nell'anchor quando naturale

#### 4.7 — Content Angle

Un paragrafo che definisce l'angolo editoriale unico di questa pagina. Deve essere:
- Diverso dagli angoli gia usati (dal Pattern Registry)
- Basato su una caratteristica reale e differenziante dell'offerta
- Applicabile a SEZ.2, SEZ.5, SEZ.7, SEZ.8 (tone of voice e focus)

Esempi di angoli (non esaustivi):
- "Leadership prezzo": offerta col prezzo kWh o quota fissa piu bassa
- "Digital-first": gestione 100% online, app, area clienti avanzata
- "Green energy": 100% rinnovabile, compensazione CO2, certificazioni
- "Flessibilita": prezzo variabile, adattamento al mercato, per consumatori consapevoli
- "Semplicita": offerta base senza fronzoli, attivazione rapida, pochi step
- "Famiglia": focus su dual fuel, consumi medi-alti, risparmio su scala
- "Innovazione": tecnologia, smart meter, programmi fedelta, gamification

#### 4.8 — Competitor Table Setup

3 competitor per la tabella confronto (SEZ.6):
- Scegliere competitor realmente confrontabili (stessa tipologia di offerta)
- Diversificare rispetto ai competitor usati nelle altre pagine quando possibile
- Includere il nome offerta specifico del competitor (non solo il brand)

#### 4.9 — Self-Evaluation

Dopo aver generato il report, auto-valutazione su 5 criteri:

| Criterio | Descrizione | Soglia | Come misurare |
|----------|-------------|--------|---------------|
| **H2 Uniqueness** | Nessuno dei 9 H2 e identico (stesso pattern) a un H2 usato da un'altra pagina per la stessa sezione | 100% | Confronto pattern-per-pattern col Pattern Registry |
| **FAQ Novelty** | Almeno 5 delle 7 FAQ hanno struttura diversa da qualsiasi FAQ esistente | >= 5/7 | Confronto strutturale (ignorando solo il nome offerta) |
| **Keyword Integration** | Tutte e 5 le keyword target compaiono almeno 1 volta nelle direttive (H2, H3, FAQ, o angle) | 5/5 | Ricerca testuale nel report |
| **Link Diversity** | >= 70% dei link suggeriti NON sono presenti in nessun'altra pagina | >= 70% | Cross-check con Pattern Registry link |
| **Angle Differentiation** | L'angolo editoriale e chiaramente diverso da quelli gia usati | PASS/FAIL | Confronto qualitativo con content angles nel registry |

**Se un criterio fallisce**: revisione mirata e re-scoring. Max 3 iterazioni.
**Se dopo 3 iterazioni ancora fallisce**: segnalare all'utente quale criterio non passa e perche.

---

## Sistema di rotazione H2

5 varianti (A-E) per sezione. La skill sceglie la variante in base a:
1. Pattern gia usati (dal registry) — evitare quelli usati da 2+ pagine
2. Keyword target — se una kw entra naturalmente nella variante, preferirla
3. Dati SERP — se i title tag della SERP suggeriscono una formulazione specifica

### Matrici di rotazione

**SEZ.1 — Tabella informativa:**
- A: "[Offerta]: tutte le informazioni sull'offerta"
- B: "Prezzi e condizioni [Offerta] [Anno]: la scheda completa"
- C: "[Offerta] di [Fornitore]: costi, durata e dettagli"
- D: "Quanto costa [Offerta]? Prezzi e condizioni [Anno]"
- E: "Scheda [Offerta]: prezzi aggiornati [mese] [Anno]"

**SEZ.2 — Condizioni contrattuali:**
- A: "Condizioni contrattuali e garanzie dell'/della [Offerta]"
- B: "Cosa prevede il contratto [Offerta]?"
- C: "Durata, recesso e garanzie: il contratto [Offerta]"
- D: "[Offerta]: termini contrattuali e diritti del consumatore"
- E: "Come funziona il contratto [Offerta] di [Fornitore]"

**SEZ.3 — Opinioni clienti:**
- A: "Opinioni clienti sulla/sull' [Offerta]"
- B: "Recensioni [Offerta]: cosa dicono i clienti"
- C: "Esperienza clienti con [Offerta] di [Fornitore]"
- D: "[Offerta]: le recensioni di chi l'ha attivata"
- E: "Cosa pensano i clienti della [Offerta]?"

**SEZ.4 — Altre offerte fornitore:**
- A: "Altre offerte [Fornitore] luce e gas [Anno]"
- B: "Le offerte [Fornitore] a confronto [Anno]"
- C: "[Fornitore]: tutte le offerte luce e gas disponibili"
- D: "Alternative [Fornitore]: le altre tariffe [Anno]"
- E: "Offerte [Fornitore] [Anno]: quale scegliere?"

**SEZ.5 — Cos'e l'offerta:**
- A: "Cos'e l'offerta/la tariffa [Offerta]?"
- B: "[Offerta]: come funziona e cosa include"
- C: "Come funziona [Offerta] di [Fornitore]?"
- D: "Tutto quello che devi sapere sulla [Offerta]"
- E: "[Offerta] spiegata: prezzo, calcolo e vantaggi"

**SEZ.6 — Confronto competitor:**
- A: "[Offerta] vs migliori offerte luce a prezzo fisso [Anno]"
- B: "Confronto [Offerta] con le tariffe piu convenienti [Anno]"
- C: "[Offerta] conviene? Il confronto con i competitor"
- D: "Migliori offerte luce [Anno]: dove si posiziona [Offerta]"
- E: "[Offerta] a confronto: prezzi e vantaggi vs competitor"

**SEZ.7 — Per chi e adatta:**
- A: "Per chi e adatta la/l' [Offerta]?"
- B: "A chi conviene la/l' [Offerta]?"
- C: "[Offerta]: i profili di consumo ideali"
- D: "Chi dovrebbe scegliere [Offerta]?"
- E: "[Offerta]: per quali famiglie conviene davvero"

**SEZ.8 — Come attivare:**
- A: "Come attivare la/l' [Offerta]"
- B: "Attivazione [Offerta]: la guida passo passo"
- C: "Come passare a [Offerta] di [Fornitore]"
- D: "[Offerta]: come attivarla in [N] step"
- E: "Guida all'attivazione della [Offerta]"

**SEZ.9 — FAQ:**
- A: "Domande frequenti sulla/sull' [Offerta]"
- B: "[Offerta]: le risposte alle domande piu comuni"
- C: "FAQ [Offerta]: tutto quello che devi sapere"
- D: "[Offerta] di [Fornitore]: domande e risposte"
- E: "Hai dubbi sulla [Offerta]? Ecco le risposte"

### Regola di rotazione

- MAI usare lo stesso pattern (stessa lettera) per la stessa sezione se gia usato da 2+ pagine
- Se tutte le varianti di una sezione sono gia usate almeno 2 volte: creare una variante F ad hoc basata sui dati SERP
- I dati SERP possono sovrascrivere la rotazione se una keyword ad alto volume entra naturalmente in una variante specifica

---

## Output — Differentiation Report

```
=====================================================
DIFFERENTIATION REPORT — [Nome Offerta] di [Fornitore]
Data: [data]
Target keywords: [kw1], [kw2], [kw3], [kw4], [kw5]
Pagine nel registry: [N]
=====================================================

1. CANNIBALIZATION CHECK
   | Keyword | Match GSC | Pagina che ranka | Pos | Clicks | Rischio |
   |---------|-----------|-----------------|-----|--------|---------|
   | ...     | ...       | ...             | ... | ...    | ...     |

2. PATTERN DA EVITARE
   H2 gia usati per SEZ.1: [lista]
   H2 gia usati per SEZ.2: [lista]
   ...
   FAQ gia usate: [lista completa]
   Link piu usati: [top 5 URL piu ricorrenti]

3. H2 DIRECTIVES
   SEZ.1 [pattern X]: "[testo esatto H2]"
   SEZ.2 [pattern X]: "[testo esatto H2]"
   SEZ.3 [pattern X]: "[testo esatto H2]"
   SEZ.4 [pattern X]: "[testo esatto H2]"
   SEZ.5 [pattern X]: "[testo esatto H2]"
   SEZ.6 [pattern X]: "[testo esatto H2]"
   SEZ.7 [pattern X]: "[testo esatto H2]"
   SEZ.8 [pattern X]: "[testo esatto H2]"
   SEZ.9 [pattern X]: "[testo esatto H2]"

4. H3 DIRECTIVES
   SEZ.2:
     H3a: "[testo]"
     H3b: "[testo]"
     H3c: "[testo]" (se specifico offerta)
   SEZ.5:
     H3a: "[testo]"
     H3b: "[testo]" (se bioraria/monoraria applicabile)
     H3c: "[testo]"

5. FAQ DIRECTIVES
   FAQ.1 (PAA): "[domanda esatta]" — tema: [X] — fonte: [keyword da cui e stata estratta]
   FAQ.2 (PAA): "[domanda esatta]" — tema: [X]
   FAQ.3 (PAA): "[domanda esatta]" — tema: [X]
   FAQ.4 (PAA): "[domanda esatta]" — tema: [X]
   FAQ.5 (niche): "[domanda esatta]" — focus: [scadenza/rinnovo]
   FAQ.6 (niche): "[domanda esatta]" — focus: [calcolo bolletta]
   FAQ.7 (niche): "[domanda esatta]" — focus: [caratteristica unica]

   BLACKLIST FAQ (da non usare):
   - "[domanda]" → gia in [pagina]
   - ...

6. INTERNAL LINKS
   | # | URL | Anchor text suggerito | Sezione target | Usato da altre pagine? |
   |---|-----|----------------------|----------------|----------------------|
   | 1 | /luce-gas/fornitori-energia-elettrica/[fornitore]/recensioni/ | [anchor] | SEZ.2 | No |
   | 2 | ... | ... | ... | ... |
   ...

   Diversity score: [X]% URL non usati da altre pagine

7. CONTENT ANGLE
   Angolo: "[nome angolo]"
   [Paragrafo di 2-3 frasi che descrive come questo angolo influenza
   il tone of voice delle sezioni editoriali (SEZ.2, SEZ.5, SEZ.7, SEZ.8)]

   Angoli gia assegnati:
   - Fixa Time: [angolo]
   - Engie PuntoFisso: [angolo]
   - ...

8. COMPETITOR TABLE
   | # | Fornitore | Offerta | Perche scelto |
   |---|-----------|---------|---------------|
   | 1 | [nome] | [offerta] | [motivazione: tipologia simile / competitor diretto / diverso da altre pagine] |
   | 2 | ... | ... | ... |
   | 3 | ... | ... | ... |

   Competitor gia usati nelle altre pagine: [lista]

9. SELF-EVALUATION
   | Criterio | Risultato | Soglia | Status |
   |----------|-----------|--------|--------|
   | H2 Uniqueness | [X/9] pattern unici | 9/9 | PASS/FAIL |
   | FAQ Novelty | [X/7] FAQ nuove | >= 5/7 | PASS/FAIL |
   | Keyword Integration | [X/5] kw presenti | 5/5 | PASS/FAIL |
   | Link Diversity | [X]% URL freschi | >= 70% | PASS/FAIL |
   | Angle Differentiation | [descrizione] | Qualitativo | PASS/FAIL |

   OVERALL: APPROVED / NEEDS REVISION (iterazione [N]/3)
=====================================================
```

---

## Output Contract → skill_offerta.md

Questo è il contratto tra `skill_pre_analisi.md` e `skill_offerta.md`. Il Differentiation Report DEVE contenere queste 9 sezioni con i campi specificati. `skill_offerta.md` valida la presenza di ogni sezione PRIMA di partire.

| # | Sezione | Campi obbligatori | Formato |
|---|---------|-------------------|---------|
| 1 | CANNIBALIZATION CHECK | Tabella con colonne: Keyword, Match GSC, Pagina che ranka, Pos, Clicks, Rischio | Markdown table |
| 2 | PATTERN DA EVITARE | H2 per sezione, FAQ già usate, link più usati | Lista raggruppata |
| 3 | H2 DIRECTIVES | 9 H2 esatti (SEZ.1–SEZ.9) con pattern letter [A-F] | `SEZ.N [pattern X]: "testo"` |
| 4 | H3 DIRECTIVES | H3 per SEZ.2 (2-3) e SEZ.5 (2-3) | `H3a/b/c: "testo"` |
| 5 | FAQ DIRECTIVES | 7 FAQ (4 PAA + 3 niche) + blacklist | Lista numerata + blacklist |
| 6 | INTERNAL LINKS | 12-15 URL con anchor, sezione target, flag "usato da altre pagine?" | Markdown table |
| 7 | CONTENT ANGLE | Nome angolo + paragrafo 2-3 frasi + lista angoli già assegnati | Testo strutturato |
| 8 | COMPETITOR TABLE | 3 competitor con nome offerta + motivazione | Markdown table |
| 9 | SELF-EVALUATION | 5 criteri con risultato, soglia, status PASS/FAIL + OVERALL | Markdown table + riga OVERALL |

**Regola di validazione**: `skill_offerta.md` conta le 9 sezioni nel report. Se ne manca anche solo una → STOP con errore: "Differentiation Report incompleto: manca sezione [N]. Rieseguire skill_pre_analisi.md."

---

## Dopo l'approvazione del report

1. **Claude valida** il report: verifica che la self-evaluation sia APPROVED
2. **Claude mostra** il report all'utente per approvazione
3. **Se approvato**: Claude procede con `skill_offerta.md` passando il report come input supplementare
4. **Se l'utente chiede modifiche**: Claude aggiorna il report e ri-esegue la self-evaluation
5. **Dopo la generazione HTML**: Claude aggiorna `data/page_registry.md` con i dati della nuova pagina

---

## Cosa questa skill NON fa

1. **Non genera HTML** — Questo e compito di `skill_offerta.md`
2. **Non raccoglie dati ARERA** — Lo fa `skill_offerta.md` nella sua Fase 0
3. **Non inventa dati di traffico** — Usa solo GSC reale e SERP reale
4. **Non sovrascrive il page_registry senza conferma** — L'aggiornamento avviene dopo la generazione HTML
5. **Non forza una variante H2 se i dati SERP suggeriscono diversamente** — La rotazione e una guida, non un vincolo rigido

---

## File di riferimento

| File | Contenuto |
|---|---|
| `data/gsc/Queries.csv` | Query GSC cluster fornitori (1000 righe) |
| `data/gsc/Pages.csv` | Pagine GSC cluster fornitori (1000 righe) |
| `data/page_registry.md` | Registro cross-pagina (H2, H3, FAQ, link, angoli per ogni pagina generata) |
| `data/template/*/codice_testo.html` | Pagine HTML gia generate |
| `references/codice_testo_reference.html` | Template Fixa Time (gold standard) |
| `work/seo/skills/internal-linking/query.py` | API link interni (auto-gen da SF crawl, ADR 2026-05-26). Funzioni: `get_anchors`, `suggest_links`, `url_exists`, `canonicalize` |
