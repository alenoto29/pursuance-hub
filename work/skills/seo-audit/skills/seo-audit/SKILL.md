---
name: seo-audit
description: "Orchestratore audit SEO per landing page energia. Entry point unico: 'audit di X'. 3 modalita input (query, URL, CSV). Coordina serp-analyzer, page-analyzer, data-analyzer, gap-finder. Output: audit report con gap e azioni prioritizzate. Attiva con: audit SEO, analisi SEO, check SEO, confronta competitor."
---

# SEO Audit

Entry point unico per audit SEO. Classifica l'input, orchestra le sub-skill, produce l'audit finale.

## Intent
- Obiettivo: audit SEO azionabile in <15 minuti di lavoro agente, partendo da qualsiasi tipo di input
- Ottimizza per: completezza analisi (no blind spots) e azionabilita raccomandazioni
- Sacrifica: profondita su singoli aspetti tecnici (non e un audit full-site, e un audit landing page)
- Successo: output gap-finder usabile direttamente da content agent o Alessandro senza rielaborazione
- Fallimento: Alessandro deve fare analisi manuali aggiuntive per colmare lacune

## Gotchas
- **Sub-skill silenziosa fallisce**: page-analyzer puo restituire un file vuoto senza errore esplicito. Validare SEMPRE che ogni `.tmp/` abbia contenuto prima di passare a gap-finder.
- **Competitor default stale**: `data/competitors.md` puo contenere URL obsoleti. Se un competitor restituisce 404/redirect, loggare e procedere con gli altri.
- **SERP volatility**: la SERP per la stessa query cambia tra sessioni. Se l'audit e per confronto storico, dichiarare data/ora dello snapshot.
- **Audit troppo superficiale in Mode C**: con solo CSV, manca il contesto qualitativo delle pagine. Suggerire sempre di aggiungere almeno 1 URL (Mode Combo).

## Runtime Rules
1. Classificare input in modalita (Query / URL / Data CSV / Combo) PRIMA di attivare sub-skill.
2. Input ambiguo → chiedere chiarimento, non indovinare.
3. Ogni sub-skill scrive in `.tmp/` con naming fisso. Non eseguire gap-finder finche tutti gli input non sono processati.
4. Sub-skill fallisce → segnalare e procedere con dati parziali. Mai inventare.
5. Human-in-the-loop: mostrare piano esecuzione PRIMA di lanciare (query, competitor, N pagine).
6. Competitor: leggere `data/competitors.md`. Se utente specifica altri: usare quelli.
7. Parallelizzare: page-analyzer puo essere chiamato in parallelo per URL indipendenti.
8. Reflection Gate finale: verificare output gap-finder prima di consegnare.

## Test Prompt

### Happy path
1. **Mode A (Query)**: "Audit di 'migliori offerte luce prezzo fisso 2026'" → serp-analyzer + page-analyzer su top competitor + gap-finder. Output con SERP profile + almeno 3 page profiles.
2. **Mode B (URL)**: "Audit di https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/fixa-time/" → page-analyzer(own) → estrae keyword → serp-analyzer → page-analyzer(competitor) → gap-finder. Non chiede query.
3. **Edge case input vuoto**: "Audit" → chiede chiarimento su cosa auditare, non procede con assunzioni.

### Stress test
4. "Audit di un URL che restituisce 404 — page-analyzer segnala l'errore e il workflow prosegue con i competitor, o crasha?"
5. "Audit con CSV che contiene solo 2 keyword e 0 click — data-analyzer produce comunque un report utile o si ferma?"
6. "Un competitor usa lazy-loading pesante e page-analyzer cattura < 500 parole di HTML — il word count anomalo viene segnalato?"

### Regressione (da Gotchas)
7. "page-analyzer restituisce un `.tmp/page_profile_X.md` vuoto (0 byte) senza errore esplicito — la validation gate (Step 4) lo intercetta prima di passare a gap-finder?"
8. "Un URL competitor in `data/competitors.md` fa redirect a dominio diverso — viene loggato e si procede con gli altri?"
9. "L'audit è per confronto storico — il report finale dichiara data/ora dello snapshot SERP?"

## Input
Obbligatorio (almeno 1):
- **A.** Query/keyword (testo libero)
- **B.** URL (propria o competitor)
- **C.** File CSV in `data/gsc/` e/o `data/ahrefs/`

Opzionale:
- Competitor specifici (override default)
- Focus area: "solo contenuto", "solo tecnico", "completo" (default: completo)

Se nessun input: STOP, chiedere.

## Workflow

### Step 1 — Input Classification
Analizzare input utente:
- Contiene URL? → Mode B
- Contiene keyword/query? → Mode A
- Riferimento a file GSC/Ahrefs/CSV? → Mode C
- Piu tipi? → Combo (es. URL + GSC = Mode B + C)
- Niente riconoscibile? → STOP, chiedere

### Step 2 — Execution Plan (Human-in-the-Loop)
Mostrare all'utente:
- Modalita rilevata
- Sub-skill che verranno eseguiti
- Query/URL/file che verranno analizzati
- Competitor da confrontare (default o custom)
- Stima: "Analizzo N pagine, 1 SERP, X fonti dati"
**Attendere conferma prima di procedere.**

### Step 3 — Execute Sub-Skills

**Mode A (Query):**
1. `serp-analyzer(query)` → `.tmp/serp_profile.md`
2. Estrarre top URL competitor dalla SERP
3. `page-analyzer(URL)` × N in parallelo → `.tmp/page_profile_{domain}.md`
4. Se utente ha URL propria: `page-analyzer(own_url)` → `.tmp/page_profile_own.md`
5. Se CSV disponibili: `data-analyzer()` → `.tmp/data_report.md`

**Mode B (URL):**
1. `page-analyzer(URL_propria)` → `.tmp/page_profile_own.md`
2. Estrarre keyword principale da title/H1
3. `serp-analyzer(keyword)` → `.tmp/serp_profile.md`
4. `page-analyzer(competitor_URLs)` × N → `.tmp/page_profile_{domain}.md`
5. Se CSV disponibili: `data-analyzer()` → `.tmp/data_report.md`

**Mode C (Data CSV):**
1. `data-analyzer()` → `.tmp/data_report.md`
2. Estrarre top opportunity query dal report
3. `serp-analyzer(top_query)` → `.tmp/serp_profile.md`
4. `page-analyzer(own + competitor)` × N → `.tmp/page_profile_*.md`

### Step 4 — Validation Gate
Verificare che tutti i `.tmp/` attesi esistano e non siano vuoti.
Se mancano: segnalare quali sub-skill hanno fallito e perche.
Se tutti presenti: procedere.

### Step 5 — Gap Finder
`gap-finder(tutti i .tmp/)` → `output/audit_YYYYMMDD_{slug}.md`

### Step 6 — Reflection Gate
Rileggere output finale e verificare:
- Tutte le sezioni del template presenti
- Ogni azione ha COSA/DOVE/PERCHE/PRIORITY
- Nessun dato inventato
- Brief strutturale completo
Se check fallisce: segnalare cosa manca, correggere.

### Step 7 — Delivery
Mostrare report finale all'utente.
Se output di alta qualita: suggerire "Vuoi che salvi in vault?"

## Output
- File finale: `output/audit_YYYYMMDD_{slug}.md` (prodotto da gap-finder)
- File intermedi in `.tmp/` (riusabili per re-run gap-finder con parametri diversi)

## Sub-Skill Reference
| Skill | Input | Output | Quando |
|-------|-------|--------|--------|
| `serp-analyzer` | query keyword | `.tmp/serp_profile.md` | Sempre (Mode A diretto, Mode B/C dopo estrazione query) |
| `page-analyzer` | URL singola | `.tmp/page_profile_{label}.md` | Sempre, N volte (own + competitor) |
| `data-analyzer` | CSV in data/ | `.tmp/data_report.md` | Solo se CSV disponibili |
| `gap-finder` | tutti i .tmp/ | `output/audit_YYYYMMDD_{slug}.md` | Sempre, ultimo step |

## QA Gates
| Gate | Criterio | Soglia |
|------|----------|--------|
| Input validated | Modalita classificata correttamente | 100% |
| Sub-skills | Tutti i sub-skill attivati hanno prodotto output | >= 80% |
| Page coverage | Almeno 3 competitor analizzati | >= 3 |
| Gap-finder input | Almeno serp_profile + 2 page_profiles | Obbligatorio |
| Reflection | Report finale supera check Step 6 | Obbligatorio |

---
v0.1 — Questa skill ha bisogno di 3-5 usi reali prima di stabilizzarsi. Dopo ogni uso: cosa ha funzionato, cosa si e rotto, cosa era ambiguo. Aggiornare solo con evidenze.
