# SPEC — B2B Lead Generation Engine

## Overview

Sistema automatizzato di lead generation B2B costruito come workflow di skill orchestrate in Claude Code. Product-agnostic: funziona con qualsiasi prodotto/servizio dato come input.

**Stato**: In fase di orchestrazione e setup
**Target**: Mercato italiano
**Output**: Excel CRM-ready con lead qualificati, contatti, messaggi personalizzati per sales team

## Problema

Il team sales di Papernest ha bisogno di lead qualificati per vendere prodotti/servizi B2B. Attualmente il processo è manuale: cercare società, trovare contatti, qualificare, scrivere messaggi. Questo sistema automatizza l'intero flusso.

## Soluzione

Pipeline a 3 fasi con checkpoint umani tra ogni fase.

### Fase 1 — Input Composer

**Obiettivo**: Trasformare input grezzi (scheda prodotto + ICP + parametri) in un brief strutturato e completo che guida le fasi successive.

**Step 0 — Validazione input** (obbligatorio):
Prima di qualsiasi elaborazione, validare i 3 file input contro `data/input_schema.md`:
- Campi obbligatori presenti? Se no → stop + errore specifico ("product_spec.md manca: value proposition, target audience")
- Formato corretto? (es. ATECO codes come stringhe a 2-6 cifre, non descrizioni testuali)
- Conflitti logici? (es. target "Italia" ma ATECO codes non esistenti in ATECO 2025)

**Input richiesti**:
- `input/product_spec.md` — Cosa si vende, a chi, perché è utile, differenziazione, pricing (se disponibile)
- `input/icp_definition.md` — Ideal Customer Profile: ruolo decision maker, seniority, settore, dimensione azienda, buying triggers
- `input/target_params.md` — Parametri operativi: geografia (default: Italia), codici ATECO target, filtri negativi, lista seed (opzionale)

**Output**:
- `.tmp/context_brief.md` — Documento completo con:
  - Value proposition sintetizzata
  - ICP scoring rubric deterministica (regole if/then scritte in `data/icp_scoring.json`)
  - Codici ATECO rilevanti con descrizione
  - Search queries compilate da template (`data/query_templates.json`) — struttura fissa, variabili riempite
  - Criteri di qualificazione BANT calibrati sul prodotto (regole esplicite, non prose)
  - Template messaggio base (che Fase 3 personalizza)
  - Queries usate salvate in `.tmp/queries_used.json` per riproducibilità

**QA Gate**: Il brief deve contenere tutti i campi definiti. Se manca qualcosa → stop e chiedi all'utente.

**Reflection**: Tipo "reasoning" — può rigenerare (costa poco). Max 2 iterazioni.

### Fase 2 — Company Sourcer

**Obiettivo**: Trovare il maggior numero possibile di società italiane che matchano l'ICP, classificarle e scorarle.

**Step 0 — Pre-flight API budget check**:
Leggere `data/api_budget.json`. Stimare crediti necessari per le queries pianificate. Se crediti < soglia → stop + avvisa utente con stima costi.

**Strategia di ricerca** (multi-canale, esecuzione sequenziale):
1. Web search per settore + geo (queries da context_brief)
2. Google Maps Actor (Apify) per aziende locali per settore
3. LinkedIn Company Actor (no-cookies) per aziende per industry
4. Registri pubblici italiani (Camera di Commercio, se accessibili)
5. Siti di settore, directory, associazioni di categoria

Nota: la parallelizzazione tra fonti è aspirazionale. L'esecuzione reale è sequenziale in Claude Code. Se serve parallelismo, implementare via script Python con asyncio.

**Per ogni società trovata, raccogliere**:
- Nome società
- Sito web (dominio normalizzato)
- P.IVA (se trovata)
- Settore / codice ATECO
- Dimensione (fatturato stimato, n. dipendenti)
- Sede (città, regione)
- ICP score (calcolato con `data/icp_scoring.json` — deterministico)
- Perché matcha il prodotto (1-2 frasi)
- Fonte (dove l'abbiamo trovata)

**Deduplicazione** (deterministica, in ordine di priorità):
1. **Dominio sito** (normalizzato: strip www, strip trailing slash) — se uguale → stesso record
2. **P.IVA** — se uguale → stesso record
3. **Fuzzy name match** (threshold 85% similarità) — merge manuale o flag "possible_duplicate"

Implementare come step Python deterministico, non LLM.

**Seed list validation** (se seed fornite in `input/target_params.md`):
Dopo la ricerca, verificare: tutte le seed companies sono nei risultati? Se mancano → segnalare esplicitamente nel report con il motivo probabile (fuori ATECO? Troppo piccola? Non trovata?).

**Output**:
- `.tmp/companies.csv` — Dati strutturati, una riga per società. Schema colonne:
  ```
  company_name | domain | piva | ateco_code | sector_description | city | region | employees_range | revenue_range_eur | icp_score | match_reason | source | found_date
  ```
- `.tmp/companies.md` — Report leggibile con statistiche (totale trovate, per settore, per regione, distribuzione score, seed mancanti)
- `.tmp/orch2_log.json` — Schema log:
  ```json
  {"run_date": "...", "sources_queried": [...], "results_per_source": {...}, "total_found": N, "after_dedup": N, "filtered_out": [{"company": "...", "reason": "..."}], "api_calls": N, "credits_consumed": {...}, "legal_basis": "Art. 6(1)(f)"}
  ```

**QA Gate**: Minimo N società con score >= soglia (soglia definita in context_brief). Se sotto → ampliare ricerca o abbassare soglia con approvazione.

**Reflection**: Tipo "data" — NON rigenerare automaticamente (costa API). Invece: reporta i gap all'umano al checkpoint ("Trovate 45 società ma solo 60% con score >= soglia. Opzioni: abbassare soglia, aggiungere fonti, o procedere."). L'umano decide.

### Fase 3 — Lead Extractor

**Obiettivo**: Per ogni società qualificata, trovare il decision maker giusto, estrarre contatti, qualificare, e preparare un messaggio personalizzato.

**Step 0 — Recovery check**:
Se esiste `.tmp/orch3_checkpoint.json`, leggere l'ultimo batch processato e riprendere da lì. Non riprocessare società già completate.

**Per ogni società** (processate in batch sequenziali):

1. **Trova decision maker**
   - LinkedIn pubblico: cerca persone con ruolo ICP in quella società
   - Sito aziendale: pagina "Team" / "Chi siamo" / "Leadership" (via Firecrawl)
   - Apify LinkedIn People Actor (no-cookies)

2. **Scrape contatti**
   - Email aziendale: pattern deterministico da `data/email_patterns.json`
     - Step 1: Identifica dominio email dell'azienda (MX record check o formato dal sito)
     - Step 2: Genera pattern candidati (nome.cognome@, n.cognome@, nome@, etc.)
     - Step 3: Flag come "unverified" — NON pretendere che siano verificate
   - Telefono: sito aziendale pagina contatti
   - LinkedIn URL (pubblico)
   - Nota: Hunter.io free tier (25/mese) usabile come validazione bonus, non come fonte primaria

3. **Qualifica lead — BANT scoring deterministico**
   Regole caricate da `data/icp_scoring.json`. Solo la componente "Need" usa Claude.

   | Criterio | Metodo | Esempio regola |
   |----------|--------|---------------|
   | **Budget** | Lookup deterministico | revenue <500K€ → 1, 500K-2M€ → 2, 2-10M€ → 3, 10-50M€ → 4, >50M€ → 5. Fallback: per n. dipendenti |
   | **Authority** | Regex su job title | "CEO/CTO/CFO" → 5, "VP" → 4, "Director/Head of" → 3, "Manager" → 2, "Specialist" → 1 |
   | **Need** | Ibrido: matrice affinità settore-prodotto (deterministico) + Claude solo come fallback | Lookup in `data/industry_product_affinity.json` → se match: score deterministico (peso 0.30). Se no match: base 2 (peso 0.20) + Claude (peso 0.10) |
   | **Timeline** | Segnali osservabili (base 2 + bonus, cap 5) | Job change < 6 mesi → +1, hiring attivo → +1, funding recente → +1 |

   Score totale: `(somma pesata dei 4 criteri) × 2` → scala 0-10. Qualified se >= 6 (soglia in `data/icp_scoring.json`).
   I pesi sono: Budget 0.25, Authority 0.30, Need 0.30 (di cui 0.20 deterministico + 0.10 Claude fallback), Timeline 0.15.
   **90% deterministico**: se la matrice affinità copre l'azienda, Need è interamente rule-based (0.30). Claude interviene solo su aziende non coperte (~10-15% con buona configurazione).

4. **Correla al prodotto**
   - Perché questo lead + questo prodotto = match? (basato su ICP + contesto società)

5. **Predici pain point** (step integrato, non sub-skill separata)
   Ogni pain point DEVE avere un campo `source`:
   - `website` — trovato sul sito dell'azienda (pagina specifica)
   - `industry_report` — da report/articolo di settore (con link/citazione)
   - `signal` — da segnale osservabile (hiring per ruolo X = pain in area X)
   - `speculative` — dedotto senza evidenza diretta → etichettato esplicitamente

   Pain point senza fonte = "speculative". Il sales team deve sapere su cosa può appoggiarsi e cosa è ipotesi.

6. **Genera script cold calling** (step integrato, non sub-skill separata)
   L'output è uno **script di supporto per la telefonata** del sales team, non un messaggio email.
   - Struttura obbligatoria (5 blocchi):
     1. **Opener** (1 riga) — Chi sei, perché chiami, gancio personalizzato ("Ho visto che {azienda} sta {segnale osservabile}...")
     2. **Pain point** (2-3 righe) — Problema specifico dell'azienda con fonte (`website`/`signal`/`industry_report`/`speculative`)
     3. **Value prop** (2-3 righe) — Come il prodotto risolve quel pain, con dato concreto se disponibile
     4. **Obiezione anticipata** (1-2 righe) — L'obiezione più probabile + risposta suggerita
     5. **CTA** (1 riga) — Chiusura a bassa frizione ("Le andrebbe una call di 15 minuti questa settimana?")
   - Tono: professionale, diretto, in italiano, parlato (non scritto — deve suonare naturale al telefono)
   - Max 120 parole totali (lo script è una traccia, non un copione da leggere)
   - Include il "perché" specifico per quel lead
   - Post-generation: check similarità tra script dello stesso batch. Se overlap > 70% (Jaccard su word 3-grams) → riscrivere il secondo
   - Nota GDPR: se il lead chiede di non essere più contattato durante la chiamata, il sales deve registrarlo. Il campo opt-out è nel CRM, non nello script.

7. **Checkpoint batch**
   Dopo ogni batch di N società processate, scrivere `.tmp/orch3_checkpoint.json`:
   ```json
   {"last_batch_index": 15, "total_companies": 120, "leads_found": 42, "timestamp": "..."}
   ```

**Output**:
- `output/leads_YYYYMMDD.xlsx` — Due sheet:
  - **Sheet 1 "Leads"**: colonne CRM-ready:
    - First Name | Last Name | Company | Title | Seniority | Email | Email Status (verified/unverified) | Phone | LinkedIn URL
    - ATECO | Company Size | Company Revenue | Company Website | Company Region
    - ICP Score | BANT Score | Qualified (sì/no) | Qualification Reason
    - Pain Points (con source) | Product Match Reason
    - Call Script (opener + pain + value prop + obiezione + CTA) | Lead Source | Date Found
  - **Sheet 2 "Import Instructions"**: mapping colonne → campi HubSpot/Salesforce standard + istruzioni importazione
- `.tmp/orch3_log.json` — Schema log:
  ```json
  {"run_date": "...", "resumed_from_checkpoint": false, "companies_processed": N, "leads_found": N, "leads_with_email": N, "leads_with_phone": N, "leads_qualified": N, "scripts_generated": N, "scripts_rewritten_similarity": N, "errors": [...], "api_calls": N, "credits_consumed": {...}, "legal_basis": "Art. 6(1)(f)", "subjects_count": N}
  ```

**QA Gate**: Ogni lead deve avere almeno nome + ruolo + 1 contatto (email o telefono). Lead senza contatti → colonna separata "no_contact" nell'Excel, non scartata. Messaggio deve essere specifico (no template generico).

**Reflection**: Tipo "data" — NON rigenerare automaticamente. Reporta: "Processate 120 società, 85 lead trovati, 62 con email, 71 con messaggio personalizzato. 15 società senza lead trovabili." L'umano decide se accettare.

## Vincoli tecnici

- **Budget**: Solo tool gratuiti o free tier. Monitorare consumo in `data/api_budget.json`.
- **GDPR**: Base legale = legittimo interesse (Art. 6(1)(f)). Vedere `references/gdpr_basis.md`. Opt-out in ogni messaggio. Solo email aziendali. No scraping con login. Data retention: file con dati personali in `.tmp/` e `output/` eliminati dopo 90 giorni.
- **Scala**: Definita per-run in base al prodotto. Il sistema deve funzionare sia con 20 che con 500 società. Con free tier, una run realistica è 30-80 società.
- **Idempotenza**: Se una fase viene rieseguita, non duplica risultati ma aggiorna/sovrascrive.

## Metriche di successo

Per ogni run del sistema:
- N società trovate con score >= soglia
- N lead qualificati con almeno 1 contatto
- % lead con email (verified vs unverified)
- % lead con messaggio personalizzato (non template)
- % pain point con source != "speculative"
- Crediti API consumati vs budget
- Seed companies trovate vs fornite (se applicabile)
- Tempo totale di esecuzione

## Agentic Design Patterns applicati

Riferimento: `study/Agentic_Design_Patterns_Riassunto_IT.pdf` (Antonio Gulli). Dei 21 pattern, 4 sono integrati esplicitamente. Gli altri (Prompt Chaining, Multi-Agent Pipeline, Tool Use, Planning) sono già impliciti nell'architettura a 3 orchestrazioni + 4 skill.

### 1. Parallelization (Cap. 3) — Aspirazionale / Python-only

**Dove**: Orch 2 (Company Sourcer) + Orch 3 (Lead Extractor)

**Stato reale**: Claude Code esegue tool call sequenzialmente. Il parallelismo vero richiede uno script Python con asyncio/aiohttp. Al momento l'esecuzione è **sequenziale**.

**Se implementato via Python**:
- Orch 2: queries su fonti diverse in parallelo, risultati aggregati (fan-in)
- Orch 3: batch di società processate con concurrency limitata

**Vincolo**: Rispettare rate limit API. Non promettere parallelismo se non implementato.

### 2. Reflection Gate (Cap. 4) — Due tipi distinti

**Tipo A — Reasoning reflection** (Orch 1):
L'output è generato da Claude reasoning. Rigenerare è gratis. Ciclo: genera → critica → rivedi. Max 2 iterazioni. Se non passa → escalation umana.

**Tipo B — Data reflection** (Orch 2, Orch 3):
L'output dipende da dati scraped/API. Rigenerare = rilanciare API costose. NON rigenerare automaticamente. Invece: produrre un report di gap e presentarlo al checkpoint umano. L'umano decide: abbassare soglia, aggiungere fonti, o procedere.

### 3. Exception Handling (Cap. 12) — Resilienza scraping

**Dove**: Orch 2 + Orch 3 (tutte le operazioni di scraping e API call)

**Strategia a cascata per ogni operazione esterna**:
1. **Retry con backoff** — Max 3 tentativi, delay esponenziale (1s → 2s → 4s)
2. **Fallback a fonte alternativa** — Se Apify fallisce → web search diretto → Google Maps
3. **Graceful degradation** — Se non trovo email → segno "unverified" / "email_missing" ma continuo
4. **Human escalation** — Se tutte le strategie falliscono per > 30% delle società → stop + chiedi all'utente

**Errori specifici e gestione**:
- Sito down / 404 → skip, logga come "sito_non_raggiungibile"
- Rate limit (429) → pausa 60s + retry
- CAPTCHA → skip, logga per review manuale
- Timeout → retry con timeout più lungo (30s → 60s)
- Dati in formato inatteso → logga raw data in `.tmp/errors_log.md` per debug
- **Crediti API esauriti** → stop immediato, salva checkpoint, avvisa utente

### 4. Guardrails (Cap. 18) — Barriere di sicurezza

**Dove**: Tutto il sistema, applicate come pre-condizioni nelle skill.

**Guardrails GDPR** (vedi `references/gdpr_basis.md`):
- MAI raccogliere email personali (gmail, hotmail, yahoo) — solo email con dominio aziendale
- MAI usare scraping che richiede login o cookie di sessione
- MAI salvare dati sensibili (data di nascita, indirizzo privato, CF)
- Ogni lead nel file finale deve avere fonte dati tracciabile (colonna "Lead Source")
- Ogni messaggio generato include riga di opt-out
- Data retention: dati personali in `.tmp/` e `output/` eliminati dopo 90 giorni

**Guardrails Data Quality**:
- Società senza nome o senza sito → scartata
- Lead senza almeno nome + ruolo → scartata
- Score ICP non calcolabile → flaggata come "manual_review"
- Deduplicazione: dominio → P.IVA → fuzzy name (threshold 85%). Script Python, non LLM.

**Guardrails Script Quality**:
- Max 120 parole per script (è una traccia, non un copione)
- Deve contenere almeno 1 elemento personalizzato (nome società, settore specifico, o pain point con fonte)
- Nessun linguaggio aggressivo o urgency forzata ("URGENTE", "offerta limitata")
- Tono: professionale, diretto, in italiano, parlato (deve suonare naturale al telefono)
- Struttura obbligatoria: opener → pain point → value prop → obiezione anticipata → CTA
- Check similarità post-generation: overlap > 70% tra script → riscrivere (Jaccard word 3-grams)

## Evoluzione futura

- Integrazione CRM (HubSpot/Salesforce) per push diretto
- Multi-lingua (Francia, Spagna)
- Tracking: follow-up automatici basati su risposte
- Dashboard di monitoring per CMO
- Hunter.io paid tier per email verification (quando budget disponibile)
- Parallelizzazione reale via script Python asyncio (quando volumi lo richiedono)
