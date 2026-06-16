# Design: optimize-report-outreach-discovery

> Lockato in grill-me 2026-06-16 con Alessandro. 10 decisioni (D1-D10) risolte.

## Context

`report-outreach` produce la lista outreach finale per un report. Pipeline attuale:

```
00_fetch_dashboard → (FASE 3: Sonnet discovery via WebSearch+WebFetch) → 01..08 Python
```

La FASE 3 oggi è model-driven e fa fetch in-contesto. Evidenza costo (eval 2026-06-15, `runs/*/cost.json`):

| run | fetch model | msg | cache_read | fetch $ | tot $ |
|---|---|---|---|---|---|
| A/consumo-condizionatori | haiku | 82 | 4,78M | 1,00 | 3,00 |
| **D/consumo-condizionatori** | **sonnet** | **296** | **24,78M** | **11,70** | **13,33** |
| C/* (haiku fetch) | haiku | 20-83 | 0,7-4,4M | 0,27-0,72 | 0,85-1,36 |

Diagnosi: il costo è `cache_read` quadratico perché ogni `WebFetch` mette l'HTML pieno in contesto e lo si rilegge ogni turno. NON è un problema di rete: è cosa vive nel contesto del modello.

Vincoli (grill-me): gratis assoluto (no key paid), Claude Code locale (Desktop app), no backend, manutenzione Alessandro, deve essere "100% provato" prima dell'handover team.

## Goals / Non-Goals

**Goals:**
- Tagliare il costo discovery ~10× (fetch stage → ~$0 modello) mantenendo la quality.
- Soluzione permanente: il team non può rigenerare il blowup (guard strutturale).
- Zero costo monetario, zero API key, zero backend.
- Provato su eval (12 run) + review umana prima del deploy.

**Non-Goals:**
- Backend/servizio hosted (escluso esplicitamente).
- API search a pagamento (Exa/Tavily-paid/Serper).
- Modifiche ai tool Python 01→08 o allo schema `candidates.json`.
- Article-evidence corpus cache (#5) → phase 2.
- Fine-tune di modello (i modelli Claude sono frozen; "finetuning" = tuning config + review umana).

## Approcci valutati (5)

| # | Approccio | Esito |
|---|---|---|
| 1 | Search API clean-snippet (Exa/Tavily/Serper) | **Scartato**: i migliori sono paid (viola vincolo gratis). Idea buona, backend sbagliato. |
| 2 | **Harvester Python out-of-context** | **SCELTO** (D3). Unico che uccide davvero il blowup quadratico ed è gratis. |
| 3 | Subagent isolation per-fetch | Fallback per siti che crawl4ai non parsa. Riduce ma non azzera il costo per-fetch. |
| 4 | Bounded budget + caps | Solo backstop/floor. Band-aid, non fix della causa. |
| 5 | Corpus persistente | **Phase 2**. Il DB dashboard fornisce già il corpus contatti; resta solo cache article-evidence. |

Repo valutati su richiesta: **Agent-Reach** (non è un outreach engine; utili solo Jina Reader + RSS come building block free), **crawl4ai** (estrattore deterministico free, no key, Playwright, cache, schema CSS, BM25 — adottato come motore di estrazione).

## Decisions (lockate in grill-me)

### D1 — Runtime: Claude Code locale, no backend
Il team esegue la skill in **Claude Code via Desktop app** (tool completi: Bash, Python, subagent). Nessun backend/servizio. Repo clonato in locale. Manutenzione e debug = Alessandro; il team fa solo i 2 gate umani (plan + CSV). Questo riapre #2/#3/#4 (Python e subagent disponibili in locale).

### D2 — Tutto gratis, nessuna API key a pagamento
Vincolo assoluto. Esclude Exa/Tavily-paid/Serper. Backend search ammessi: **WebSearch nativo** (free in Claude Code), ddgs/Google-News-RSS/seed-RSS (free, no key), Jina Reader (free, no key). Nuova key paid = vietata.

### D3 — Architettura (a): harvester full out-of-context
Il fetch+estrazione esce dal contesto del modello: Python (crawl4ai) scarica le pagine, estrae 4 campi, scrive JSON compatto. Il modello NON vede mai l'HTML. Solo il JUDGE legge il JSON compatto, una volta. È l'unico approccio che rende il `cache_read` **piatto** invece che quadratico, e l'unico gratis che attacca la causa. (b)/(c) scartati come soluzione primaria.

### D4 — Hybrid search: WebSearch nativo URLs-only
Il villain di costo era `WebFetch` (HTML pieno), NON `WebSearch` (solo titoli+URL, piccolo). Quindi si **tiene WebSearch nativo** per la reach (miglior recall = il rischio principale contro la quality bar) ma la discovery raccoglie **solo URL**, mai fetch. La lista URL va all'harvester. Fully-Python (ddgs/RSS) resta come fallback se l'eval mostra che la reach free basta — ma non si baratta recall per determinismo.

### D5 — Guard strutturale: tool allowlist sul subagent discovery
La discovery gira in un subagent spawnato con tools = **`[WebSearch, Write]`** — `WebFetch` rimosso. Dumpare HTML in contesto diventa **impossibile per costruzione**, non solo vietato da prompt. Belt-and-suspenders col prompt URLs-only. Questo è ciò che rende sicuro l'handover al team.

### D6 — crawl4ai come motore di estrazione
`crawl4ai` (Apache-2.0, free, no key): URL → markdown pulito / JSON via schema CSS (`JsonCssExtractionStrategy`), trim rumore BM25, cache su disco built-in. Zero token modello. Usa Playwright (browser headless, install one-time); per pagine statiche modo HTTP più leggero. Fallback: Jina Reader (`r.jina.ai/<url>`, free) per estrazione testo, o subagent isolation (#3) per siti ostici. Cache disco crawl4ai = puro locale, zero token modello (≠ cache modello).

### D7 — Judge model = variabile dell'eval
Con il fetch a ~$0, lo step `complete` (giudizio on_topic/in_headline/authority su JSON compatto) è l'unico costo modello rimasto. È classificazione bounded → tipicamente Haiku tiene. Ma le `ratings.json` sono ancora tutte null (quality mai votata). Quindi: **default Sonnet** (floor sicuro), **prova Haiku** head-to-head sui 12 run; se Haiku resta dentro la bar (D8) → ship Haiku (5× più economico, pipeline a centesimi).

### D8 — Quality bar (gate pre-deploy)
Per ognuno dei report eval, l'output harvester deve raggiungere:
- **QA gate `06` = PASS** (binario, formato).
- **overlap@25 ≥ 0,8** vs golden = output scenario **A** (opus/haiku/sonnet, il riferimento di quality più alto già girato). Recupera ≥80% dei pick che la discovery live costosa trovava.
- **rating umano ≥ (rating A) − 0,5** (perde al più mezzo punto su 10).
- **costo ≤ $0,50/report**.
Sotto 0,8 overlap → tuning prima del deploy, non dopo. Metriche = guardrail; il giudizio umano (D10) = verità.

### D9 — Corpus persistente (#5) → phase 2
Il DB dashboard `outreach-publishers` è già un corpus contatti che cresce (07_push_dashboard) + 50% di ogni run è dashboard-sourced + crawl4ai cacha gli URL. Un #5 pieno aggiunge solo la cache dell'article-evidence cross-report: win marginale su una pipeline già a centesimi. Rinviato finché il volume non lo giustifica. Niente scope creep su pipeline non ancora provata.

### D10 — Eval (12 run) + finetuning = loop qualitativo umano
- **Eval set**: 6 report di `run_spec.json` × {Haiku, Sonnet} judge = **12 run**. Golden = scenario A. Nessun report nuovo da generare.
- **Finetuning ≠ solo metriche**. Alessandro legge TUTTI i 12 output e dà critiche concrete ("questo pick è sbagliato perché X", "non mi piace come hai giudicato Y", "questo why_picked è debole"). Ogni critica → un cambio concreto:
  | critica | cambio |
  |---|---|
  | "preso un sito newswire PR, non un giornalista" | blacklist add / regola authority del judge |
  | "manca il tizio ovvio del Corriere" | seed RSS add / tweak query WebSearch |
  | "on_topic troppo largo" | tighten prompt judge |
  | "why_picked non dice nulla" | fix template why_picked |
- Loop = repo pattern `fallimento → Gotcha update → fix → commit`. Re-run affetti → re-review → lock quando Alessandro è soddisfatto E le metriche tengono.

## Architettura risultante

```
00_fetch_dashboard.py                 (invariato) → .tmp/dashboard_shortlist.json
                │
DISCOVERY subagent  tools=[WebSearch, Write]   ← guard strutturale (D5), no WebFetch
   • per ogni contatto shortlist: WebSearch articoli recenti → URL
   • discovery aperta: WebSearch su topic_core + seed_publishers → URL
   → .tmp/urls.json   (SOLO url + minimal meta, nessun HTML)
                │
00c_harvest.py  (crawl4ai, Python)             ← unico path di fetch (D3/D6), out-of-context
   • scarica ogni URL, estrae byline/data/titolo, schema CSS + BM25 trim, cache disco
   → .tmp/raw_candidates.json   (compatto)
                │
JUDGE subagent  (DEFAULT Sonnet, EVAL Haiku — D7)
   • on_topic / in_headline / authority / dedup / email hints su JSON compatto
   → .tmp/candidates.json   (schema invariato, consumato da 01)
                │
01 → 01b → 02 → 03 → 04 → 05 → 06     (invariati)
```

Costo modello: fetch $11,70 → ~$0; resta solo il judge su un file compatto letto una volta.

## Rischi

- **Recall free-search** < live discovery → overlap < 0,8. Mitigato da D4 (WebSearch nativo tenuto per reach) + seed RSS + tuning query (D10).
- **Estrazione byline fragile** su molti siti IT. Mitigato da RSS-first (strutturato) + Jina/subagent fallback (D6) + schema CSS per-publisher tunabili.
- **Playwright install** = step setup non banale per l'handover. Mitigato: documentato in SKILL.md, Alessandro prova end-to-end prima di consegnare; modo HTTP leggero per pagine statiche.
- **Non-determinismo** del WebSearch loop. Accettato: la bar è overlap@0,8 + review umana, non byte-identical (il determinismo vale per i tool Python a valle).

## Migration / Rollout

1. Build harvester + discovery URLs-only + guard (feature, non tocca 01→08).
2. Eval 12 run, golden A, dashboard cost+overlap.
3. Finetuning (review umana → fix).
4. Re-eval: metriche tengono + Alessandro soddisfatto.
5. Deploy: SKILL.md (workflow + gotcha WebFetch-banned), requirements.txt, handover team.
Rollback: la vecchia FASE 3 in-context resta nel git history; si può ripristinare se l'harvester fallisse la bar.
