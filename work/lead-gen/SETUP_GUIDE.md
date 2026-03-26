# Setup Guide — B2B Lead Generation Engine

> Tutto quello che devi fare per configurare e lanciare una run, passo per passo.

---

## Step 0 — Setup una tantum (solo la prima volta)

### MCP Servers
Servono due MCP server per lo scraping. Da terminale:

```bash
# Apify — scraping Google Maps, LinkedIn Company
claude mcp add apify -- npx -y @apify/actors-mcp-server

# Firecrawl — scraping siti aziendali
claude mcp add firecrawl -- npx -y @firecrawl/mcp
```

### Python dependency
Serve solo `openpyxl` per generare l'Excel:
```bash
pip install openpyxl
```

### Verifica crediti API
Controlla che i crediti siano attivi in [data/api_budget.json](data/api_budget.json):
- Apify: $5/mese free tier
- Firecrawl: 500 pagine/mese free tier
- Hunter.io: 25 verifiche/mese free tier

---

## Step 1 — Compilare gli input (per ogni run)

Devi creare/aggiornare 3 file nella cartella `input/`. Di seguito cosa scrivere in ognuno.

### 1.1 — `input/product_spec.md` (Scheda prodotto)

```markdown
# Product Spec

## product_name
[Nome del prodotto/servizio]

## what
[Cosa è. 2-5 frasi. Cosa fa concretamente, come funziona.]

## target_audience
[A chi è rivolto. Ruoli specifici, settori, tipo di azienda.]

## value_proposition
[Perché il cliente lo compra. 1-3 frasi concrete con beneficio misurabile.]
Es: "Riduce il tempo di analisi da 2 settimane a 2 ore"

## differentiator
[Cosa lo distingue dalla concorrenza. 1-2 frasi.]

## pricing (opzionale)
[Fascia di prezzo o modello — se lo sai]

## case_study (opzionale)
[Un esempio di cliente soddisfatto — se ce l'hai]

## competitors (opzionale)
[Prodotti/servizi concorrenti diretti]
```

### 1.2 — `input/icp_definition.md` (Profilo cliente ideale)

```markdown
# ICP Definition

## decision_maker_role
[Lista di job title del decision maker che vuoi raggiungere]
Es: Energy Manager, CFO, Head of Procurement, Direttore Acquisti

## seniority_range
[Livello di seniority target]
Es: Director, VP, C-level
Valori possibili: C-level, VP, Director, Manager, Individual Contributor

## company_sector
[Settori target con codici ATECO se li conosci]
Es: Manifatturiero (ATECO 10-33), Energia (ATECO 35), Commercio ingrosso (ATECO 46)
I codici ATECO validi sono in data/ateco_codes.json.

## company_size
[Range numerico — dipendenti O fatturato]
Es: 50-500 dipendenti
Es: fatturato 2M-50M€

## buying_triggers
[Cosa scatena l'acquisto — segnali osservabili]
Es: Rinnovo contratto energia, crescita >20%, nuovo stabilimento, hiring energy manager

## negative_personas (opzionale)
[Ruoli da escludere]
Es: Stagisti, consulenti esterni, freelancer

## pain_points_known (opzionale)
[Problematiche già note del target — se le conosci]
Es: Bollette energetiche in aumento, difficoltà a confrontare fornitori
```

### 1.3 — `input/target_params.md` (Parametri di ricerca)

```markdown
# Target Params

## geography
[Area geografica target]
Es: tutta Italia
Es: Lombardia, Veneto, Emilia-Romagna

## ateco_codes
[Codici ATECO numerici — devono esistere in data/ateco_codes.json]
Es: 10, 20, 22, 24, 25, 28, 35, 46

## min_companies
[Minimo società da trovare]
Es: 30
Default: 30. Con free tier, consigliato max 80.

## score_threshold
[Soglia ICP score per qualificazione, scala 1-10]
Es: 6
Default: 6. Più alta = meno lead ma più qualificati.

## seed_companies (opzionale)
[Aziende che DEVONO comparire nei risultati — per validazione]
Es:
- Enel Energia
- Edison
- A2A

## negative_filters (opzionale)
[Aziende o settori da escludere]
Es:
- Escludi: aziende con meno di 10 dipendenti
- Escludi settore: pubblica amministrazione (ATECO 84)

## max_companies (opzionale)
[Massimo società da processare — per controllare il budget API]
Es: 80

## regions_priority (opzionale)
[Regioni con priorità alta nella ricerca]
Es: Lombardia, Piemonte, Veneto
```

---

## Step 2 — Configurare la matrice affinità (per ogni run)

Il file [data/industry_product_affinity.json](data/industry_product_affinity.json) viene compilato automaticamente dalla Fase 1 (Input Composer), MA puoi pre-compilarlo manualmente se vuoi più controllo.

**Cosa contiene**: regole che dicono "se l'azienda è in settore X e ha dimensione Y → il bisogno è Z/5".

**Perché serve**: rende il 90% dello scoring deterministico. Più regole scrivi che coprono i settori target, meno il sistema deve chiedere all'AI.

**Come funziona**:
- Ogni regola ha: settore ATECO + range dimensione → score affinità 1-5
- Ci sono anche bonus per segnali (pagina sostenibilità, certificazioni, etc.)
- Se nessuna regola matcha → fallback all'AI (ma con peso ridotto)

**Non devi farlo a mano** — la Fase 1 lo compila per te basandosi sugli input. Ma se vuoi aggiungere regole specifiche o aggiustare gli score, puoi editare il file direttamente.

---

## Step 3 — Configurazione scoring (opzionale, per calibrare)

Il file [data/icp_scoring.json](data/icp_scoring.json) controlla tutto lo scoring BANT.

**Cosa potresti voler cambiare:**

| Parametro | Dove | Default | Quando cambiarlo |
|-----------|------|---------|-----------------|
| Soglia qualificazione | `qualification_threshold` | 6 | Se vuoi più o meno lead qualificati |
| Pesi BANT | `bant_weights` | B:25% A:30% N:30% T:15% | Se per il tuo prodotto conta di più il budget o l'authority |
| Range fatturato | `budget_rules.ranges` | 5 fasce da micro a grande | Se il tuo prodotto è solo per aziende grandi, alza gli score bassi |
| Pattern job title | `authority_rules.title_patterns` | 5 pattern (C-level → IC) | Se cerchi ruoli specifici non coperti (es. "Procurement") |
| Segnali timeline | `timeline_rules.signals` | 5 segnali | Se ci sono segnali specifici per il tuo prodotto |

---

## Step 4 — Lanciare la run

### Fase 1 — Input Composer
Dì a Claude:
> "Lancia la Fase 1 del lead-gen"

Cosa succede:
1. Valida i 3 file input (se manca qualcosa, si ferma e ti dice cosa)
2. Analizza il prodotto e costruisce il brief
3. Compila la matrice affinità settore-prodotto
4. Genera le search queries dai template
5. Ti mostra il brief per approvazione

**Tu dici**: "ok, procedi" oppure "cambia X nel brief"

### Fase 2 — Company Sourcer
Dì:
> "Lancia la Fase 2"

Cosa succede:
1. Controlla budget API
2. Cerca aziende su 5 canali
3. Deduplica
4. Scora con ICP scoring
5. Ti mostra report: "Trovate N aziende, X% con score >= soglia"

**Tu dici**: "ok, procedi" oppure "aggiungi anche settore X" / "cerca anche in regione Y" / "abbassa soglia a 5"

### Fase 3 — Lead Extractor
Dì:
> "Lancia la Fase 3"

Cosa succede:
1. Per ogni azienda: trova decision maker, genera email, calcola BANT, predice pain point, scrive script cold calling
2. Checkpoint ogni N aziende (se si interrompe, riparte da dove era)
3. Ti mostra report finale: "N lead trovati, X qualificati, Y con email, Z con script"

**Tu dici**: "ok, genera Excel" oppure "rifai le aziende X, Y, Z"

### Output
File Excel in `output/leads_YYYYMMDD.xlsx` con:
- **Sheet "Leads"**: tutti i dati + script cold calling
- **Sheet "Import Instructions"**: come importare in HubSpot/Salesforce

---

## Step 5 — Dopo la run

1. **Aggiorna budget API**: il sistema lo fa automaticamente, ma verifica `data/api_budget.json`
2. **Feedback sullo scoring**: se troppi lead non qualificati o troppo pochi, aggiusta soglia/pesi
3. **Pattern email nuovi**: se scopri pattern email di un'azienda, aggiungilo a `data/email_patterns.json`
4. **Gotchas**: se qualcosa è andato storto, aggiungilo ai Gotchas della skill coinvolta

---

## Riepilogo file e cosa controllano

| File | Cosa | Quando lo tocchi |
|------|------|-----------------|
| `input/product_spec.md` | Il prodotto che vendi | Ogni run |
| `input/icp_definition.md` | Chi vuoi raggiungere | Ogni run |
| `input/target_params.md` | Dove e quanto cercare | Ogni run |
| `data/icp_scoring.json` | Pesi e regole scoring BANT | Per calibrare |
| `data/industry_product_affinity.json` | Matrice affinità settore-prodotto | Auto-compilato dalla Fase 1, editabile |
| `data/query_templates.json` | Template search queries | Per aggiungere fonti |
| `data/email_patterns.json` | Pattern email italiane + blacklist | Per aggiungere pattern |
| `data/ateco_codes.json` | Codici ATECO 2025 | Raro |
| `data/api_budget.json` | Crediti API rimasti | Controllare prima di ogni run |
| `references/gdpr_basis.md` | Base legale GDPR | Reference, non editare |

---

## Costi

| Servizio | Free tier | Cosa ci fai | Per run da 30 aziende |
|----------|----------|-------------|----------------------|
| Apify | $5/mese | Google Maps + LinkedIn Company scraping | ~$1.50 |
| Firecrawl | 500 pagine/mese | Scraping siti aziendali (team page, contatti) | ~60-90 pagine |
| Hunter.io | 25 verifiche/mese | Validazione email (bonus, non primario) | 25 max (free) / $49/mese per 500 |
| Claude Code | Incluso nel piano | Orchestrazione + Need scoring + script writing | Incluso |
| Python openpyxl | Free | Generazione Excel | Free |

**Costo totale per run (free tier)**: ~$1.50 di Apify. Il resto è incluso o gratuito.
