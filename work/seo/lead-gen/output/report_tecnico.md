# Lead Generation Engine — Report Tecnico

> Documento di riferimento interno per Alessandro. Contiene l'architettura completa, come dare input, e come il sistema funziona.

---

## Cos'e' in una frase

Un sistema a 2 fasi che, dato **qualsiasi prodotto o contenuto**, costruisce un database di entita' target (aziende, publisher, partner), le arricchisce con contatti qualificati e messaggi personalizzati, e permette attivazione rapida (~2h) quando serve distribuire contenuto in tempo reale.

---

## Architettura: 2 fasi

```
FASE A — Build Database (asincrona, una tantum + refresh periodico)
  Input → Orch1 (Input Composer) → Orch2 (Entity Sourcer) → Orch3 (Contact Enricher) → Database

FASE B — Activate (reattiva, quando esce notizia, target 2h)
  Notizia → Filtra entita' rilevanti dal database → Lista distribuzione → Outreach
```

La Fase A e' la pipeline pesante (scraping, scoring, arricchimento). Si esegue una volta e si aggiorna periodicamente.
La Fase B e' leggera: filtra dal database gia' pronto e genera la lista di distribuzione.

---

## Fase A — Come funziona

### Step 1 — Input Composer (preparazione)

**Tu fornisci 3 file:**
| File | Contenuto | Esempio publisher | Esempio B2B |
|------|-----------|-------------------|-------------|
| `input/product_spec.md` | Cosa distribuisci/vendi, a chi, perche' | "Report energia: analisi mensile mercato, da distribuire a testate per ottenere backlink" | "Report Mercato Energia: riduce il tempo di analisi da 2 settimane a 2 ore" |
| `input/icp_definition.md` | Profilo target ideale | "Editor/giornalista, testata online, topic energia/economia, DR > 20" | "Energy Manager, C-level, manifatturiero, 50-500 dip." |
| `input/target_params.md` | Parametri: geo, filtri, seed list | "Italia + stranieri, DR min 20, traffico min 5K/mese" | "Lombardia + Veneto, ATECO 10-33, min 30 aziende" |

**Il sistema:**
1. Valida gli input (campi mancanti → si ferma e ti dice cosa manca)
2. Seleziona il **modello di scoring** appropriato (publisher_outreach vs b2b_sales) in base alla product_spec
3. Costruisce un brief strutturato con: value proposition, search queries, criteri di scoring
4. Compila queries di ricerca da template fissi (non inventa — riempie variabili in strutture predefinite)

**Output:** `.tmp/context_brief.md` — il "cervello" che guida gli step successivi.

**Cosa puoi controllare qui:**
- I template delle queries sono in `data/query_templates.json` — puoi aggiungerne, modificare la struttura
- Lo schema di validazione e' in `data/input_schema.md` — puoi rendere obbligatori campi nuovi
- Se il brief non ti convince, lo dici al checkpoint e si rigenera (costa zero, e' solo ragionamento)

---

### Step 2 — Entity Sourcer (trovare le entita')

Le fonti cambiano in base al tipo di target:

**Per publisher (primo caso d'uso):**
1. Ahrefs — Content Explorer per topic + filtro DR/traffico
2. Google News — testate che coprono il settore
3. Web search — "blog energia Italia", "media economia"
4. LinkedIn — profili editoriali
5. Directory editoriali

**Per aziende B2B (futuro):**
1. Web search per settore + geo
2. Google Maps via Apify (aziende locali)
3. LinkedIn Company via Apify (no-cookies, no login)
4. Registri pubblici (Camera di Commercio)
5. Directory di settore

**Per ogni entita' raccoglie:**
- Nome, sito, settore/nicchia, paese
- Per publisher: DR, traffico stimato, tipo testata, topic coperti
- Per aziende: P.IVA, ATECO, dimensione, fatturato
- Score qualificazione + perche' matcha + fonte

**Deduplicazione (3 livelli, deterministica):**
1. Stesso dominio web → merge
2. Stessa P.IVA (se presente) → merge
3. Nome simile all'85%+ → flag "possible_duplicate"

**Se hai dato entita' seed**, il sistema verifica che compaiano. Se mancano, ti dice perche'.

**Output:**
- `.tmp/entities.csv` — dati strutturati
- `.tmp/entities.md` — report leggibile con statistiche

**Cosa puoi controllare qui:**
- Al checkpoint vedi i numeri: "Trovate 45 testate, 60% con score >= soglia. Vuoi abbassare soglia, aggiungere fonti, o procedere?"
- Il sistema NON rilancia le API da solo — sei tu che decidi

---

### Step 3 — Contact Enricher (trovare le persone + qualificarle)

**Per ogni entita' qualificata:**

1. **Trova il contatto giusto**
   - Per publisher: editor, content manager, giornalista di settore
   - Per B2B: decision maker (CEO, VP, Director)
   - Fonti: LinkedIn pubblico, pagina Team/Chi siamo del sito, Apify

2. **Genera email** — pattern deterministici (nome.cognome@dominio, n.cognome@dominio, editor@, redazione@) — tutte marcate "unverified"

3. **Qualifica con scoring configurabile** — il cuore del sistema

**Scoring Publisher Outreach:**

| Criterio | Metodo | Peso |
|----------|--------|------|
| **Reach** | DR Ahrefs + traffico → regole fisse (1-5) | 30% |
| **Authority** | Chi decide di pubblicare → regole su ruolo (1-5) | 25% |
| **Relevance** | Match topic testata-contenuto → regole + AI fallback (1-5) | 30% |
| **Timeliness** | Frequenza pubblicazione, velocita' → segnali osservabili (1-5) | 15% |

**Scoring B2B Sales (futuro):**

| Criterio | Metodo | Peso |
|----------|--------|------|
| **Budget** | Fatturato/dipendenti → regole fisse (1-5) | 25% |
| **Authority** | Job title → regex (CEO=5, VP=4, Director=3, Manager=2) | 30% |
| **Need** | Correlazione prodotto-azienda → regole + AI fallback (1-5) | 30% |
| **Timeline** | Base 2 + bonus per segnali (hiring, funding) | 15% |

Formula: `(D1×w1 + D2×w2 + D3×w3 + D4×w4) × 2` → score 0-10. Qualificato se >= 6.

**~75% dello scoring e' deterministico** (regole if/then in JSON). L'AI interviene solo come fallback sulla dimensione "Relevance"/"Need" per entita' non coperte dalla matrice di affinita'.

4. **Predice pain point / hook con fonte**:
   - `website` → trovato sul sito dell'entita'
   - `industry_report` → da report/articolo di settore (con link)
   - `signal` → da segnale osservabile
   - `speculative` → dedotto senza evidenza diretta — **etichettato esplicitamente**

   Per publisher: il "pain point" diventa un "hook" — perche' questa testata dovrebbe ripubblicare il report (topic match, pubblico in target, gap editoriale).

5. **Scrive messaggio personalizzato** (max 150 parole):
   - Per publisher: proposta di partnership editoriale, non vendita
   - Per B2B: opener personalizzato → value prop → social proof → CTA soft
   - Check anti-template: se due messaggi sono troppo simili (>70% overlap) → riscrive il secondo

6. **Opt-out** in ogni messaggio: "Se non desideri essere contattato, rispondi 'cancellami'."

**Checkpoint con recovery:** se il processo si interrompe, salva dove e' arrivato e riparte da li'.

**Output:**
- `output/leads_YYYYMMDD.xlsx` con 2 sheet (Leads + Import Instructions)
- Push automatico a Google Sheet (database persistente)

---

## Fase B — Attivazione rapida

Quando esce una notizia rilevante:

1. **Filtra** dal database: seleziona publisher per topic match, DR, velocita' di pubblicazione
2. **Genera lista distribuzione**: nome, email, hook personalizzato per questa notizia specifica
3. **Output per outreach**: CSV / lista pronta per il tool di invio del team off-page

La Fase B e' leggera — il database e' gia' pronto dalla Fase A. Target: **2 ore** da notizia a distribuzione.

---

## I file di configurazione (cosa toccare)

| File | Cosa controlla | Quando modificarlo |
|------|---------------|-------------------|
| `data/icp_scoring.json` | Modelli scoring (publisher + B2B), pesi, soglie | Per calibrare su target diverso |
| `data/query_templates.json` | Template queries di ricerca | Per aggiungere fonti o raffinare ricerche |
| `data/email_patterns.json` | Pattern email + blacklist domini personali | Per aggiungere pattern specifici (editor@, redazione@) |
| `data/ateco_codes.json` | Codici ATECO 2025 per classificazione | Raro — solo se ISTAT aggiorna |
| `data/industry_product_affinity.json` | Matrice affinita' settore-prodotto | Compilata da Orch 1 per ogni nuovo prodotto |
| `data/api_budget.json` | Crediti API rimasti per servizio | Dopo ogni run — il sistema lo controlla prima di partire |
| `data/input_schema.md` | Campi obbligatori per gli input | Per rendere piu' o meno strict la validazione |
| `data/publishers_schema.json` | Schema CSV per output Orch 2 (publisher) | Da creare — schema formale per passaggio dati |
| `data/excel_output_schema.json` | Schema colonne Excel finale | Da creare — per coerenza output |

## Guida operativa

La guida completa step-by-step per setup e run e' in `SETUP_GUIDE.md`. Copre:
- Setup una tantum (MCP servers, Python deps, verifica crediti API)
- Come compilare i 3 file input (con template completi ed esempi)
- Come configurare matrice affinita' e scoring (opzionale, Fase 1 lo fa auto)
- Come lanciare le 3 fasi con comandi esatti e cosa aspettarsi
- Costi per run (~$1.50 Apify per 30 aziende, resto free)
- Post-run: aggiornare budget, feedback scoring, gotchas

---

## Dashboard operativa

**Stack deciso**: Google Sheets (backend) + Google Apps Script Web App (frontend)

Dettagli architetturali in `dashboard/REPORT.md`. Preview statica in `dashboard/preview.html`.

| Pagina | Contenuto | Interazione |
|--------|-----------|-------------|
| **Welcome** | 4 KPI live + funnel conversione + card navigazione | Sola lettura |
| **Lead Attivi** | Filtri (prodotto, score, settore, regione) + tabella CRM-ready + messaggio sales espandibile (5 blocchi) | Sola lettura |
| **Storico** | Filtri (data, status, azienda) + tabella con dropdown status editabili | Sales aggiorna status |

Condizioni non negoziabili: auth Google Workspace, sanitizzazione XSS, feedback salvataggio, integrazione pipeline→Sheet.

---

## Preparazione meeting CMO (31 marzo)

7 domande strategiche preparate per allineare: chi scrive il report, target numerico, mercati (IT/stranieri), KPI dashboard, budget tool, timeline, scenario preferito.

Forecast 4 tier (€0-100/mese) calcolati senza AI per produzione report:

| | €0-10 | €25 | €50 | €100 |
|---|---|---|---|---|
| Publisher trovabili/mese | 10-15 | 20-35 | 40-60 | 80-120 |
| Pubblicazioni stimate/mese | 2-4 | 5-9 | 9-16 | 15-25 |

35 domande strutturate per la collega off-page in `dashboard/DOMANDE_COLLEGA_OFFPAGE.md` (7 sezioni: publisher attuali, workflow, metriche, tool, contenuti, pain point, dashboard design).

---

## Le protezioni

### GDPR
- Base legale: Art. 6(1)(f) — legittimo interesse (dettagli in `references/gdpr_basis.md`)
- **Publisher outreach**: proposta di partnership editoriale (non cold sales) — balancing test diverso, da aggiornare
- Solo email professionali (blacklist: gmail, hotmail, yahoo, libero, etc.)
- Per publisher: accettate anche email di ruolo (editor@, redazione@)
- Mai scraping con login o cookie
- Opt-out in ogni messaggio
- Dati eliminati dopo 90 giorni se nessuna risposta positiva
- Log di ogni trattamento (fonti, date, n. soggetti)

### Data quality
- Entita' senza nome o sito → scartata
- Contatto senza nome + ruolo → scartato
- Score non calcolabile → flaggato "manual_review"
- Deduplicazione a 3 livelli (dominio → P.IVA → fuzzy name)

### Budget API
- Il sistema controlla i crediti **prima** di ogni step
- Se sotto soglia → si ferma e ti avvisa
- Tutto free tier: Apify ($5/mese), Firecrawl (500 pagine/mese), Hunter.io (25 verifiche/mese)

---

## Come dare input al sistema

### Per lanciare la Fase A (build database)
1. Compila i 3 file in `input/` (product_spec, icp_definition, target_params)
2. "Lancia step 1" → il sistema valida e produce il brief
3. Rivedi il brief → approva o chiedi modifiche
4. "Lancia step 2" → trova entita' → rivedi numeri → approva
5. "Lancia step 3" → arricchisce contatti → rivedi → approva
6. Database pronto in Google Sheet + Excel in `output/`

### Per lanciare la Fase B (attivazione rapida)
1. "Notizia: [descrizione evento]" → il sistema filtra publisher rilevanti dal database
2. Rivedi la lista → approva
3. Lista distribuzione pronta per outreach

### Per calibrare i risultati
- "La reach conta di piu'" → si modificano i pesi nel modello scoring
- "Cerca anche testate di economia" → si aggiunge a `target_params.md`
- "Abbassa la soglia di qualificazione a 5" → si cambia `qualification_threshold` nel JSON
- "Aggiungi queste testate come seed" → si aggiungono a `target_params.md`

### Per migliorare il sistema
- Ogni fallimento ricorrente → va nei Gotchas della skill coinvolta
- Nuovi pattern email scoperti → `data/email_patterns.json`
- Query che funzionano bene → `data/query_templates.json`
- Regole scoring da aggiustare → `data/icp_scoring.json`

---

## Divisione lavoro

| Chi | Cosa fa | Tool |
|-----|---------|------|
| **Alessandro** (20%) | Architettura, configurazione, esecuzione pipeline, quality check | Claude Code Max, repo |
| **Collega off-page** (50%) | Ricerca publisher (Ahrefs), compilazione Google Sheet, outreach, relazioni | Ahrefs, Google Sheet, tool outreach, free tier Claude |

**Flusso operativo:**
1. Collega cerca publisher su Ahrefs e compila il Google Sheet template
2. Alessandro importa i dati come seed list nel sistema
3. Il sistema arricchisce, qualifica e produce il database completo
4. Collega usa il database per l'outreach quotidiano
5. Quando esce notizia → Fase B → lista distribuzione → collega invia

---

## Stack tecnico (tutto gratis)

| Componente | Tool | Costo |
|-----------|------|-------|
| Ricerca publisher | Ahrefs (gia' in uso) + web search | Gia' pagato |
| Scraping siti | Firecrawl MCP | Free 500 pagine/mese |
| Scraping entita' | Apify MCP (Google Maps, LinkedIn no-cookies) | Free tier $5/mese |
| Email finding | Pattern deterministico + Hunter.io validazione | Free 25/mese |
| Web search | Claude Code built-in | Incluso |
| Classificazione | ATECO codes JSON / regole settore | Statico |
| Qualificazione | Rule-based JSON + Claude solo per fallback | Incluso |
| Output | Python openpyxl → Excel + Google Sheets (gspread) | Free |
| Database persistente | Google Sheets | Free |
| Dashboard | Google Sheets + Apps Script (architettura decisa, preview pronta) | Free |
| Orchestrazione | Claude Code skill workflow | Incluso |

---

## Limitazioni attuali e punti critici

- **Skill non ancora scritte**: le 4 SKILL.md in `skills/` sono da popolare dopo il brief CMO di lunedi' 31 marzo
- **Schema intermedi da formalizzare**: `publishers_schema.json` e `excel_output_schema.json` da creare
- **GDPR basis da estendere**: `references/gdpr_basis.md` e' scritto per B2B sales, va aggiunta sezione per publisher outreach (partnership editoriale — balancing test diverso)
- **Scoring ~75% deterministico** (non 90%): dipende dalla copertura della matrice di affinita'. Per prodotti nuovi, il fallback AI puo' essere maggiore
- **Dashboard**: architettura decisa, preview statica pronta. Implementazione live (Apps Script + Google Sheets) dopo il primo run con dati reali
- **Free tier**: una run realistica e' 30-80 entita'. Per volumi piu' alti serve upgrade API (vedi forecast 4 tier nel report executive)
- **Email non verificate**: il sistema genera pattern probabili, non verifica. Hunter.io ha solo 25 verifiche/mese
- **Dipende dal meeting CMO (31 marzo)**: budget, KPI, mercati target, chi scrive i report — tutto da confermare. Il sistema e' pronto architetturalmente ma i parametri operativi dipendono dalle risposte
- **Interview collega non ancora fatta**: le 35 domande sono pronte (`DOMANDE_COLLEGA_OFFPAGE.md`), le risposte definiranno i requisiti reali del workflow e della dashboard

---

*Documento aggiornato il 2026-03-30 — Lead Generation Engine v1.2*
