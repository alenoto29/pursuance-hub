# Lead Generation Engine — Report Tecnico

> Documento di riferimento interno per comprendere l'architettura, dare input, e spiegare il sistema al team.

---

## Cos'è in una frase

Un sistema che, dato **qualsiasi prodotto**, trova automaticamente aziende italiane target, identifica i decision maker, li qualifica con un punteggio oggettivo, e genera messaggi personalizzati pronti per il sales team — tutto in un file Excel importabile direttamente in HubSpot o Salesforce.

---

## Come funziona: le 3 fasi

Il sistema è una **pipeline sequenziale a 3 fasi**. Ogni fase produce un output che diventa l'input della successiva. Tra una fase e l'altra c'è sempre un **checkpoint umano** — niente procede senza la tua approvazione.

### Fase 1 — Input Composer (preparazione)

**Tu fornisci 3 file:**
| File | Contenuto | Esempio |
|------|-----------|---------|
| `input/product_spec.md` | Cosa vendi, a chi, perché | "Report Mercato Energia: riduce il tempo di analisi da 2 settimane a 2 ore" |
| `input/icp_definition.md` | Profilo cliente ideale: ruolo, seniority, settore, dimensione | "Energy Manager, C-level, manifatturiero, 50-500 dipendenti" |
| `input/target_params.md` | Parametri: geo, codici ATECO, filtri, aziende seed | "Lombardia + Veneto, ATECO 10-33, min 30 aziende" |

**Il sistema:**
1. Valida gli input (campi mancanti → si ferma e ti dice cosa manca)
2. Costruisce un brief strutturato con: value proposition, search queries, criteri di scoring
3. Compila queries di ricerca da template fissi (non inventa — riempie variabili in strutture predefinite)

**Output:** `.tmp/context_brief.md` — il "cervello" che guida le fasi successive.

**Cosa puoi controllare qui:**
- I template delle queries sono in `data/query_templates.json` — puoi aggiungerne, modificare la struttura
- Lo schema di validazione è in `data/input_schema.md` — puoi rendere obbligatori campi nuovi
- Se il brief non ti convince, lo dici al checkpoint e si rigenera (costa zero, è solo ragionamento)

---

### Fase 2 — Company Sourcer (trovare le aziende)

**Strategia multi-canale sequenziale:**
1. Web search per settore + geo
2. Google Maps via Apify (aziende locali)
3. LinkedIn Company via Apify (no-cookies, no login)
4. Registri pubblici (Camera di Commercio)
5. Directory di settore, associazioni di categoria

**Per ogni azienda raccoglie:**
- Nome, sito, P.IVA, codice ATECO, settore
- Dimensione (dipendenti, fatturato stimato)
- Sede (città, regione)
- ICP score (calcolato con regole deterministiche, non AI)
- Perché matcha il prodotto + fonte dove l'ha trovata

**Deduplicazione (3 livelli, deterministica):**
1. Stesso dominio web → merge
2. Stessa P.IVA → merge
3. Nome simile all'85%+ → flag "possible_duplicate"

Questo step è codice Python, non LLM — risultato identico ogni volta.

**Se hai dato aziende seed** (aziende che DEVONO esserci), il sistema verifica che compaiano. Se mancano, ti dice perché (fuori ATECO? troppo piccola? non trovata?).

**Output:**
- `.tmp/companies.csv` — dati strutturati
- `.tmp/companies.md` — report leggibile con statistiche (totale, per settore, per regione, distribuzione score)

**Cosa puoi controllare qui:**
- Al checkpoint vedi i numeri: "Trovate 45 società, 60% con score >= soglia. Vuoi abbassare soglia, aggiungere fonti, o procedere?"
- Se i risultati sono pochi, puoi dire "aggiungi anche il settore X" o "cerca anche in Emilia-Romagna"
- Il sistema NON rilancia le API da solo — sei tu che decidi (le API costano)

---

### Fase 3 — Lead Extractor (trovare le persone + qualificarle)

**Per ogni azienda qualificata:**

1. **Trova il decision maker** — LinkedIn pubblico, pagina Team del sito, Apify
2. **Genera email** — pattern deterministici (nome.cognome@dominio, n.cognome@dominio, etc.) — tutte marcate "unverified"
3. **Qualifica con BANT scoring** — il cuore del sistema

**BANT Scoring — come funziona:**

| Criterio | Metodo | Peso |
|----------|--------|------|
| **Budget** | Lookup su fatturato/dipendenti → score 1-5 | 25% |
| **Authority** | Regex su job title (CEO=5, VP=4, Director=3, Manager=2) | 30% |
| **Need** | Claude AI valuta correlazione prodotto-azienda (1-5) | 30% |
| **Timeline** | Base 2 + bonus per segnali (job change, hiring, funding) | 15% |

Formula: `(B×0.25 + A×0.30 + N×0.30 + T×0.15) × 2` → score 0-10. Qualificato se >= 6.

**Punto chiave**: 3 criteri su 4 sono **deterministici** (regole if/then in JSON). Solo "Need" usa l'AI. Questo significa che il 75% dello scoring è riproducibile e spiegabile — non è una black box.

4. **Predice pain point con fonte** — ogni pain point ha un campo `source`:
   - `website` → trovato sul sito dell'azienda
   - `industry_report` → da report di settore (con link)
   - `signal` → da segnale osservabile (stanno assumendo X = hanno bisogno di Y)
   - `speculative` → dedotto senza evidenza diretta — **etichettato esplicitamente**

   Il sales team sa su cosa può appoggiarsi e cosa è ipotesi.

5. **Scrive messaggio personalizzato** (max 150 parole):
   - Opener personalizzato → value proposition legata al pain → social proof → CTA soft
   - Tono: professionale, diretto, italiano
   - Check anti-template: se due messaggi sono troppo simili (>70% overlap) → riscrive il secondo

6. **Opt-out GDPR** in ogni messaggio: "Se non desideri essere contattato, rispondi 'cancellami'."

**Checkpoint con recovery:** se il processo si interrompe (es. API esaurite), salva dove è arrivato e riparte da lì.

**Output finale:** `output/leads_YYYYMMDD.xlsx` con 2 sheet:
- **Sheet "Leads"** — tutte le colonne CRM-ready (nome, azienda, email, score, pain point, messaggio...)
- **Sheet "Import Instructions"** — mapping colonne → campi HubSpot/Salesforce

---

## I file di configurazione (cosa toccare)

| File | Cosa controlla | Quando modificarlo |
|------|---------------|-------------------|
| `data/icp_scoring.json` | Pesi BANT, soglie, regole scoring | Per calibrare su prodotto diverso |
| `data/query_templates.json` | Template queries di ricerca | Per aggiungere fonti o raffinare ricerche |
| `data/email_patterns.json` | Pattern email + blacklist domini personali | Per aggiungere pattern italiani specifici |
| `data/ateco_codes.json` | Codici ATECO 2025 per classificazione | Raro — solo se ISTAT aggiorna |
| `data/api_budget.json` | Crediti API rimasti per servizio | Dopo ogni run — il sistema lo controlla prima di partire |
| `data/input_schema.md` | Campi obbligatori per gli input | Per rendere più o meno strict la validazione |

---

## Le protezioni

### GDPR
- Base legale: Art. 6(1)(f) — legittimo interesse (dettagli in `references/gdpr_basis.md`)
- Solo email aziendali (blacklist: gmail, hotmail, yahoo, libero, etc.)
- Mai scraping con login o cookie
- Opt-out in ogni messaggio
- Dati eliminati dopo 90 giorni se nessuna risposta positiva
- Log di ogni trattamento (fonti, date, n. soggetti)

### Data quality
- Azienda senza nome o sito → scartata
- Lead senza nome + ruolo → scartata
- Score non calcolabile → flaggata "manual_review"
- Deduplicazione a 3 livelli (dominio → P.IVA → fuzzy name)

### Budget API
- Il sistema controlla i crediti **prima** di ogni fase
- Se sotto soglia → si ferma e ti avvisa
- Tutto free tier: Apify ($5/mese), Firecrawl (500 pagine/mese), Hunter.io (25 verifiche/mese)

---

## Come dare input al sistema

### Per lanciare una run
1. Compila i 3 file in `input/` (product_spec, icp_definition, target_params)
2. Dì "lancia la fase 1" → il sistema valida e produce il brief
3. Rivedi il brief → approva o chiedi modifiche
4. "Lancia la fase 2" → trova aziende → rivedi numeri → approva
5. "Lancia la fase 3" → estrae lead → rivedi → approva
6. Excel pronto in `output/`

### Per calibrare i risultati
- "Il budget conta di più per questo prodotto" → si modificano i pesi in `icp_scoring.json`
- "Cerca anche nel settore X" → si aggiunge codice ATECO a `target_params.md`
- "Abbassa la soglia di qualificazione a 5" → si cambia `qualification_threshold` nel JSON
- "Aggiungi queste aziende come seed" → si aggiungono a `target_params.md`

### Per migliorare il sistema
- Ogni fallimento ricorrente → va nei Gotchas della skill coinvolta
- Nuovi pattern email scoperti → `data/email_patterns.json`
- Query che funzionano bene → `data/query_templates.json`
- Regole scoring da aggiustare → `data/icp_scoring.json`

---

## Stack tecnico (tutto gratis)

| Componente | Tool | Costo |
|-----------|------|-------|
| Scraping aziende | Apify MCP (Google Maps, LinkedIn no-cookies) | Free tier $5/mese |
| Scraping siti | Firecrawl MCP | Free 500 pagine/mese |
| Email finding | Pattern deterministico + Hunter.io validazione | Free 25/mese |
| Web search | Claude Code built-in | Incluso |
| Classificazione | ATECO codes JSON | Statico |
| Qualificazione | Rule-based JSON + Claude solo per "Need" | Incluso |
| Output | Python openpyxl → Excel | Free |
| Orchestrazione | Claude Code skill workflow | Incluso |

---

## Limitazioni attuali

- **Esecuzione sequenziale**: Claude Code non parallelizza le API call. Per parallelismo vero serve uno script Python con asyncio (è nella roadmap).
- **Free tier**: una run realistica è 30-80 aziende. Per volumi più alti serve upgrade API.
- **Email non verificate**: il sistema genera pattern probabili, non verifica. Hunter.io ha solo 25 verifiche/mese.
- **In fase di setup**: le 4 SKILL.md nelle cartelle skills/ sono ancora da popolare con il workflow dettagliato.
