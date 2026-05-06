# Design — `generate-supplier-page` skill (fornitori-vert template)

**Data**: 2026-05-06
**Autore**: Alessandro + Claude (brainstorming)
**Status**: design accordato, pronto per writing-plans
**Pilot scope**: A2A `/luce/` + Eni `/luce/` (validate partner + non-partner)
**Path skill**: `work/pag-verticali-offerte/fornitori-vert/skills/generate-supplier-page/`

---

## 1. Problema + obiettivo

### Problema
Papernest deve creare pagine verticali fornitore-centric per intercettare keyword branded ("a2a offerte luce", "eni offerte gas prezzo fisso", ecc.). Per ogni fornitore servono **4 pagine sibling** flat:

- `/{fornitore}/offerte/luce/`
- `/{fornitore}/offerte/gas/`
- `/{fornitore}/offerte/prezzo-fisso/`
- `/{fornitore}/offerte/prezzo-variabile/`

Pagine attuali papernest (A2A brand hub `/a2a/`, comparator `/compara/a2a-o-X/`) non coprono questo intent.

### Obiettivo
Skill `generate-supplier-page` che produce 1 pagina (`fornitore × axis`) per invocazione partendo da:
- File offerte ARERA (`work/arera/price_history_by_fornitore.html`, snap 2026-05-04)
- Master fornitore JSON (curato manuale, cross-fornitore)
- Recensioni filtered (`work/recensioni-sentiment/MAIN.xlsx`)
- SERP audit DeepSeek + llm-query citation analysis (entrambi validati)
- Schema entity variants (user picks A o B)

Output: `codice_intro.html` + `codice_testo.html` + `metadata.json` + `audit.md` per WP paste.

### Successo
- 4 pagine A2A + 4 pagine Eni in produzione su papernest.it
- Page-checker pass: 0 critici, ≤2 medi, Gulpease 55-70, score IT ≥4, page_avg_ai <20
- Schema entity rich (Organization + Service + Offer + ItemList + FAQPage + BreadcrumbList)
- Zero `tel:` link (regola business)
- Internal linking ≥10 da `work/internal-linking-database.md` whitelist (664 URL)

### Fallimento
- Inventare prezzi/numeri/offerte non presenti nei file ARERA
- Pagina "branded hub puro" derivata che però sembra una offerte-vert generic (no differenziazione)
- Schema FAQPage senza Organization+Offer (entity coverage debole per AEO)
- LLM citation gaps non integrati nei contenuti body (perdere AEO opportunities)

---

## 2. Decisioni di scope (acquisite in brainstorming)

| # | Decisione | Scelta | Motivazione |
|---|---|---|---|
| 1 | Intent pagina | **Hub branded fornitore puro** (A) | "User cerca a2a offerte luce → vede pagina A2A-centric". Niente bait & switch. |
| 2 | Sorgente dati | **Misto D** (master JSON + ARERA snap + reviews filter + SERP per-fornitore) | Riusa infrastruttura esistente, no LLM scraping per dati a rischio. |
| 3 | Skeleton blocchi | **C-modified** (custom skeleton + tech reuse) iterato a v4 | Differenzia da offerte-vert generic, riusa carousel/intro tech. |
| 4 | CTA strategy | Pattern WP standard papernest (ppn-cta-block-double + general fullwidth + simulator) | No doppia CTA card x-or-y. Form ricontatto = lead capture neutro. |
| 5 | URL structure | **4 sibling flat**: `/luce/`, `/gas/`, `/prezzo-fisso/`, `/prezzo-variabile/` | 2 commodity-axis + 2 tariffa-axis. No nesting parent/child. |
| 6 | Skill scope | **Nuova skill** dedicata in `fornitori-vert/skills/` | `generate-vertical-page` esistente è production v0.6, evita regression. |
| 7 | Pilot scope | **A2A `/luce/` + Eni `/luce/`** | Validate partner + non-partner case prima di scalare. |
| 8 | Display offerte | **Dashboard accordion + top pick in intro** | Top 2 in intro plain HTML; H2 #1 = `<details>` accordion con specs complete. |
| 9 | Frontend-design | **C1+C2** (skill consultata + design tokens papernest) | Hero/banda trust con guidance UX, refinement con token. |
| 10 | Templates | **2 template** (A=commodity-axis, B=tariffa-axis) | Skeleton differisce per sezione 1+2; sezioni 3-7 shared. |

---

## 3. Page skeleton (Template A — commodity-axis)

URL esempio: `/a2a/offerte/luce/` (18 offerte luce A2A)

### Codice_intro (LEGGERO, plain HTML semantico per Google)

| # | Blocco | Markup | Note |
|---|---|---|---|
| Intro | H1 + paragrafi + ARERA pill | `<h1>` + 3 `<p>` + anchor links a sezioni body | Plain semantic, no layout complesso |
| Top pick | `<ul class="toppick-bullets">` | 2 `<li>`: best fisso + best variabile | Color-coded (viola/giallo), descrizione + link ufficiale offerta |
| CTA | `<ppn-cta-block-double>` | mode call + mode app | Stock papernest, REUSE da offerte-vert |

### Codice_testo (DASHBOARD + SEZIONI)

| # | H2 | Markup | Note |
|---|---|---|---|
| H2 #1 | "Tutte le altre offerte luce A2A a confronto" | dashboard controls + `<details>` accordion list (16 cards) | Server-rendered, JS filtri = progressive enhancement |
| Shortcode | Simulatore | `$IT_NRJ0_simulatore_bolletta_fullwidth$` | Inline |
| H2 #2 | "Prezzo fisso o variabile A2A: cosa scegliere" | testo + 2 formule bolletta (fisso/variabile) + tabella pro/contro unificata 9 righe | NEW (vs offerte-vert) |
| CTA | general fullwidth | constante WP | Mid-page |
| H2 #3 | "Come passare ad A2A: timeline" | timeline 6 step | NEW |
| H2 #4 | "Voltura, subentro e allaccio luce con A2A" | 3 vsa-card con quando/cosa preparare/tempi/costi/link guida | NEW |
| H2 #5 | "Numeri verde A2A: chi chiamare in base alla situazione" | nv-grid 6 card papernest clean style | NEW |
| H2 #6 | "Cosa dicono gli utenti su A2A: commenti reali" | `pvo-carousel-wrap` 6 card Reddit/YouTube/X + verbatim + link thread | REUSE pattern luce_testo.html |
| CTA | papernest fine testo | constante WP | End |

### NO DOM
- FAQ → solo in `metadata.json` (schema FAQPage iniettato in WP Yoast)

### Differenze Template B (tariffa-axis, `/prezzo-fisso/`, `/prezzo-variabile/`)
- H2 #1 dashboard mostra offerte filtrate per tariffa (luce+gas miscelate)
- Top pick intro = 3 podio classico (top 3 della tariffa A2A)
- H2 #2 = "Cos'è prezzo fisso/variabile A2A" (educational, non comparison)
- H2 #3-#6 shared con Template A (cambia solo wording axis context)

### CTA constraint (acquisita)
**Zero `tel:` link** ovunque. Numero verde A2A presente come info nelle nv-card, **mai bottone clickable**. Form ricontatto papernest = unica conversion CTA.

---

## 4. Architettura skill — pipeline 2 fasi

```
┌─ FASE A: PRE-PAGE (one-time per fornitore) ────────────────────┐
│                                                                 │
│  P1  extract_offers      ← price_history_by_fornitore.html     │
│  P2a generate_research   ← genera prompt DeepSeek + 50 sub-Q   │
│      └─ user esterno → DeepSeek + LLM-citation runs → paste   │
│  P2b validate_research   ← 🛑 GATE (13 check)                  │
│      └─ output: entities_per_axis.json + aeo_gaps.md          │
│  P3  pick_reviews        ← MAIN.xlsx filter (5-10 commenti)    │
│  P4  propose_schemas     ← scrape papernest + competitor       │
│      └─ user pick variant A/B per ogni axis                    │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                                ↓
┌─ FASE B: BUILD (per pagina, 4× per fornitore) ─────────────────┐
│                                                                 │
│  B1  validate_input       (schema + counts)                    │
│  B2  seo_frame            (heading tree + 7 FAQ + AEO gaps     │
│                            integrati nei topic body/FAQ)       │
│  B3  assemble             (skeleton C-modified v4 + data swap) │
│  B4  wording_guard        (banlist + italian-proofreader +     │
│                            🛑 GATE UMANO)                       │
│  B5  schema_inject        (variant A o B → metadata.json)      │
│  B6  audit_gate           (page-checker + WP hygiene)          │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                                ↓
                  output/{fornitore}/{axis}/
                    ├── codice_intro.html
                    ├── codice_testo.html
                    ├── metadata.json
                    └── audit.md
```

### Idempotenza
Stesso `input.json` + stesso `--schema-variant` → output byte-identico. Hash input nel metadata.

### Gate umani (3 totali)
1. **P2b** — review check.md, accetta WARN o ricorre per FAIL
2. **P4** — picks variant A/B per ogni axis (4 sceltе totali per fornitore)
3. **B4** — review wording draft, accept/retry/manual

---

## 5. Step P2.5 — validate_research_output (13 check)

**Input**:
- `serp_audit_report.md` (DeepSeek output)
- `llm_query_50_subqueries.md` (llm-query questions)
- `llm_citations_analysis.md` (user run citations su ChatGPT/Perplexity/Claude/Gemini)
- `keywords_clean.csv` (Ahrefs source)
- `internal-linking-database.md` (664 URL whitelist)

**Output**:
- `.validation/check.md` — verdict PASS/FAIL/WARN
- `.validation/entities_per_axis.json` — entity ricorrenti per axis (feed B5 schema_inject)
- `.validation/citation_score.json` — % papernest cited / competitor cited per axis
- `.validation/aeo_gaps.md` — sub-query dove papernest NON è cited ma competitor sì → priority topics per body/FAQ

**Check matrix (13)**:

| # | Check | Pass | Fail action |
|---|---|---|---|
| 1 | Schema sezioni report DeepSeek | Tutte le sezioni richieste | FAIL hard, re-run DeepSeek |
| 2 | KW provenance | KW citate ⊆ keywords_clean.csv | WARN |
| 3 | URL whitelist papernest | URL papernest.it ⊆ internal-linking-database.md | WARN |
| 4 | Volume sanity | Aggregato KW ≥ 1500/mese | WARN |
| 5 | Anti-injection (input-sanitizer) | Zero pattern sospetti | FAIL hard |
| 6 | llm-query coverage 50 sub-Q | ≥10 per axis + no dup >80% sim | WARN |
| 7 | Heading tree completeness | ≥3 H2 + ≥6 H3 per axis | WARN |
| 8 | Stamp + audit log | MD5 + ISO date + user signature | Required |
| 9 | Schema citation report | response + citations[URL+entity] + papernest_cited | FAIL hard |
| 10 | Citation URL whitelist | URL papernest cited ⊆ DB | WARN |
| 11 | Citation coverage | ≥45/50 sub-Q analyzed | WARN |
| 12 | Entity extraction per axis | ≥5 entity unique per axis | WARN |
| 13 | Anti-injection citation report | input-sanitizer pass | FAIL hard |

---

## 6. Struttura cartelle

```
work/pag-verticali-offerte/fornitori-vert/
│
├── CLAUDE.md                          ← entry point (da scrivere)
├── SPEC.md                            ← contratto componenti
│
├── _data/
│   ├── fornitori-master.json          ← AUTOREVOLE cross-fornitore
│   └── partner-list.json              ← {a2a:false, eni:true, iren:true, ...}
│
├── components/                         ← 9 file HTML (1 per blocco)
│   ├── 01_intro.html                  ← REUSE da offerte-vert
│   ├── 02_toppick_bullets.html        ← NEW
│   ├── 03_dashboard_accordion.html    ← NEW (details/summary list)
│   ├── 04_fisso_variabile.html        ← NEW (formula + tabella pro/contro)
│   ├── 05_timeline_cambio.html        ← NEW
│   ├── 06_vsa.html                    ← NEW
│   ├── 07_numero_verde.html           ← NEW (papernest clean grid)
│   ├── 08_carousel_commenti.html      ← REUSE pattern luce_testo.html
│   └── 09_metadata_template.json      ← NEW (template metadata)
│
├── a2a/                                ← 1 cartella per fornitore
│   ├── input/
│   │   ├── keywords_clean.csv             ← Ahrefs (esiste)
│   │   ├── serp_audit_report.md           ← DeepSeek output
│   │   ├── llm_query_50_subqueries.md     ← llm-query questions
│   │   ├── llm_citations_analysis.md      ← user citation runs
│   │   ├── reviews.json                   ← P3 output
│   │   └── offerte_extracted.json         ← P1 output
│   ├── prompts/
│   │   ├── deepseek_serp_audit.md         ← P2a output
│   │   └── llm_query_seed.md              ← P2a output
│   ├── schemas/
│   │   ├── luce_option_A.json
│   │   ├── luce_option_B.json
│   │   ├── gas_option_A.json
│   │   └── ...                             (8: 4 axis × 2 variants)
│   ├── .validation/                       ← P2.5 output
│   │   ├── check.md
│   │   ├── entities_per_axis.json
│   │   ├── citation_score.json
│   │   └── aeo_gaps.md
│   └── builds/                            ← Fase B output
│       ├── luce/
│       │   ├── codice_intro.html
│       │   ├── codice_testo.html
│       │   ├── metadata.json
│       │   └── audit.md
│       ├── gas/
│       ├── prezzo-fisso/
│       └── prezzo-variabile/
│
├── eni/                                ← stessa struttura, partner=true
│
└── skills/
    └── generate-supplier-page/
        ├── SKILL.md
        ├── schemas/
        │   └── input.json
        ├── scripts/
        │   ├── extract_offers.py          ← P1
        │   ├── generate_research.py       ← P2a
        │   ├── validate_research.py       ← P2b (13 check)
        │   ├── pick_reviews.py            ← P3
        │   ├── propose_schemas.py         ← P4
        │   ├── validate_input.py          ← B1
        │   ├── seo_frame.py               ← B2 (riusa work/skills/seo-audit/)
        │   ├── assemble.py                ← B3 main builder
        │   ├── pick_internal_links.py     ← shared (import da generate-vertical-page)
        │   ├── check_banlist.py           ← shared
        │   ├── schema_inject.py           ← B5
        │   └── run_gates.py               ← B6
        ├── references/
        │   ├── anti-ai-banlist.md         ← shared offerte-vert
        │   ├── copy-library.md            ← varianti per axis (anti-overlap)
        │   ├── url-injection-rules.md     ← shared
        │   └── partner-cta-rules.md       ← NEW (logica CTA partner vs no)
        ├── examples/
        │   ├── a2a_luce_input.json
        │   └── eni_luce_input.json
        └── state/
            └── links_used.json            ← cross-axis no-overlap per fornitore
```

---

## 7. Input contract

### `_data/fornitori-master.json` (canonico cross-fornitore)

```json
{
  "a2a": {
    "nome_legale": "A2A Energia S.p.A.",
    "logo_url": "https://www.papernest.it/.../a2a-logo.png",
    "anno_fondazione": 2008,
    "sede": "Milano",
    "clienti_attivi": "1,2 milioni",
    "copertura_geografica": "nazionale",
    "partner_papernest": false,
    "numero_verde_clienti": "800 199 955",
    "numero_verde_nuovi": "800 048 048",
    "numero_verde_business": "800 199 977",
    "numero_guasti": "803 500",
    "pec": "serviziclienti@pec.a2aenergia.eu",
    "sito_web": "https://www.a2aenergia.eu",
    "url_offerte_ufficiale": "https://www.a2aenergia.eu/casa/offerte",
    "app_disponibile": true,
    "placet_disponibile": true,
    "url_papernest_brand_hub": "/luce-gas/fornitori-energia-elettrica/a2a/",
    "claim_breve": "Multiutility lombarda, leader Nord Italia luce e gas"
  },
  "eni": { "partner_papernest": true, "...": "..." }
}
```

### Skill invocation

```bash
python3 generate-supplier-page \
  --fornitore a2a \
  --axis luce|gas|prezzo-fisso|prezzo-variabile \
  --schema-variant A|B \
  --master ../_data/fornitori-master.json \
  --arera ../../arera/price_history_by_fornitore.html \
  --reviews ../../recensioni-sentiment/MAIN.xlsx \
  --validation a2a/.validation/
```

**Template selection logic** (interno skill, deterministico):
- `axis == "luce"` o `axis == "gas"` → **Template A** (commodity-axis: dashboard mostra offerte di quella commodity, top pick = best fisso + best variabile, H2 #2 = compare fisso vs variabile)
- `axis == "prezzo-fisso"` o `axis == "prezzo-variabile"` → **Template B** (tariffa-axis: dashboard mostra offerte di quella tariffa miscelando luce+gas, top pick = podio 3 classico, H2 #2 = spiegazione tipo tariffa educational)
- Sezioni H2 #3-#6 (timeline cambio fornitore, voltura/subentro/allaccio, numeri verde, carousel commenti) shared identici tra A e B; cambia solo wording axis context (es. "luce A2A" vs "fisso A2A")

### `metadata.json` output

```json
{
  "fornitore": "a2a",
  "axis": "luce",
  "url": "/luce-gas/fornitori-energia-elettrica/a2a/offerte/luce/",
  "slug": "a2a-offerte-luce",
  "h1": "Migliori offerte luce A2A di maggio 2026",
  "title": "Offerte luce A2A maggio 2026: le 18 migliori a confronto | papernest",
  "meta_description": "...",
  "primary_keyword": "a2a offerte luce",
  "secondary_keywords": ["a2a offerte luce prezzo fisso", "..."],
  "og_image": "...",
  "faq": [
    {"domanda": "...", "risposta_html": "<p>...</p>"}
  ],
  "schema_jsonld": "{...@graph: Organization + WebPage + Article + ItemList + Offer×N + AggregateOffer + FAQPage + BreadcrumbList...}",
  "internal_links_used": ["..."],
  "input_hash": "sha256:...",
  "build_timestamp": "2026-05-06T...",
  "schema_variant_chosen": "A"
}
```

---

## 8. Vincoli WordPress

Da `work/pag-verticali-offerte/CLAUDE.md` (gate obbligatorio):
- Single-file HTML embeddabile (CSS+JS inline)
- No inline handler (`onclick`/`onchange`) — solo `addEventListener`
- JS wrappato `setTimeout(function(){try{...}catch(e){}}, 300)` per WP compat
- **Zero righe vuote in `<style>`/`<script>`** (wpautop trap critico)
- Inline style <500 char
- Classi CSS prefissate `.pvf-*` (pag-verticali-fornitori)
- Design system: token da `work/design-system/design_tokens.css`, H2 weight 700, palette papernest only
- No outbound link a competitor (eccezione: A2A ufficiale `a2aenergia.eu` per ogni offerta = entity authority signal)
- **Zero `tel:` link** in tutta la pagina (regola business)

---

## 9. Gotchas — fallimenti noti + difese

Pattern accumulati da `offerte-vert/SKILL.md` (14 gotchas) + `luce_testo.html § Lezioni apprese` + brainstorming v4. Da rispettare in fase B (assemble + audit). Aggiornare ogni volta che un fallimento ricorrente porta a un fix.

### Hard rules (violazione = build invalida)

1. **Input data hardcoded = errore**. Nessun prezzo, numero offerta, fornitore, claim viene generato dalla skill. Tutto deriva da `price_history_by_fornitore.html` (snap 2026-05-04) + `fornitori-master.json` + `MAIN.xlsx`. Se un campo manca → `validate_input.py` exit 1, no fallback. Improvvisare = fail.

2. **wpautop trap (CRITICO)**. WP applica `wpautop` dentro `<style>` e `<script>`. Ogni riga vuota → `</p><p>` iniettato → CSS rotto + JS SyntaxError silente. Awk check obbligatorio post-build:
   ```bash
   awk '/<style>|<script>/{in=1} in && /^\s*$/{print "BLANK at "NR} /<\/style>|<\/script>/{in=0}' FILE.html
   ```

3. **Zero `tel:` link in tutto l'output**. Regola business: numero verde = info-only, mai bottone clickable. `run_gates.py` check regex `href="tel:` → fail hard se trovato. CTA conversione = solo form ricontatto papernest.

4. **No outbound link a competitor**. Eccezione UNICA: pagina ufficiale fornitore protagonista (es. `a2aenergia.eu/casa/offerte/{slug}` per A2A) come entity authority signal. MAI link a selectra/facile/sostariffe/comparasemplice ecc.

5. **URL whitelist `internal-linking-database.md`**. Ogni `<a href>` interno → cross-check vs DB 664 URL. URL non in DB → cerca variante simile, altrimenti rimuovi anchor (no link inventato). Lo script `pick_internal_links.py` legge il DB come sorgente, non lista hardcoded.

6. **Inline style <500 char** + classi prefissate **`.pvf-*`** (pag-verticali-fornitori, evita collisione con `.pvo-*` di offerte-vert e `.tk-*` tool generali).

7. **Font: `inherit !important`** su tutto `.pvf-testo`. Mai hardcodare `'Avenir'`. WP override vince sennò.

8. **`<details>/<summary>` HTML5 nativo per accordion offerte**. Server-rendered = bot Google legge contenuto collassato. NO custom JS toggle con `display:none`/`hidden` che nasconde dom dal bot. Se serve animazione, CSS-only su `details[open]`.

### Soft rules (warning, user può forzare)

9. **Reviews 5-10 commenti max**. Riusati identici nelle 4 pagine fornitore (`/luce/`, `/gas/`, `/prezzo-fisso/`, `/prezzo-variabile/`). No filtraggio per axis. Se MAIN.xlsx ha <5 commenti per fornitore → WARN, user decide se procedere o aspettare scrape.

10. **Anti-overlap cross-axis 4 pagine fornitore**. Internal link list per axis: overlap ≤30% con altre 3 axis dello stesso fornitore. State in `state/links_used.json` per fornitore. Copy variants (intro paragraph, H2 wording) selezionate via hash deterministico `(fornitore + axis)` da `references/copy-library.md`.

11. **Top pick in intro = plain HTML semantico**. NO `position:absolute`, NO transform, NO grid layout complesso sopra il fold. Solo `<h1>` + `<p>` + `<ul class="toppick-bullets">` con CSS minimo (border-left + padding). Bot Google deve leggere top pick + descrizioni + price in <100ms (LCP critico).

12. **NO FAQ nel DOM**. FAQ esistono solo in `metadata.json` (array `faq[]` con `domanda` + `risposta_html`). Schema `FAQPage` iniettato in WP Yoast/RankMath, non scritto in `<details>` o markup interno al `codice_testo`.

13. **Numero verde info-only**. Testo numero = monospace + bold + readable, MAI wrappato in `<a href="tel:">` o `<button>` clickable. Card numeri verde = `<div>` puri con label + numero + descrizione + orari.

14. **Partner vs non-partner CTA logic**. Flag `partner_papernest` in master JSON cambia: (a) badge card podio/dashboard, (b) priorità CTA viola (partner = CTA aggressiva, non-partner = neutra), (c) eligibility per "Attiva con papernest" button (partner = funzionale, non-partner = redirect form ricontatto). Logic in `references/partner-cta-rules.md`.

15. **AEO gaps integrati nei contenuti**. Output P2.5 `aeo_gaps.md` lista sub-query dove papernest NON è cited ma competitor sì. Lo step B2 `seo_frame.py` MUST integrate questi topics in body o FAQ — altrimenti perdiamo AEO opportunities. Audit_trace check post-build: ogni topic in `aeo_gaps.md` ⊆ topics coperti da pagina (body H2/H3 + FAQ). Gap residuo → WARN.

16. **Schema variant deterministica + tracciata**. User pick A/B salvato in `metadata.json § schema_variant_chosen`. Stesso input + stessa scelta variant → output byte-identico. NO auto-pick variant: skill richiede sempre `--schema-variant A|B` esplicito.

17. **Cluster commodity vs tariffa axis no drift**. Template A (`luce`/`gas`) e Template B (`prezzo-fisso`/`prezzo-variabile`) sono **internamente** diversi. Skill seleziona deterministicamente template da axis. NO axis arbitrario consentito (`validate_input.py` rifiuta `axis="custom"` o simili).

18. **Anti-poisoning report DeepSeek + LLM citations**. File esterni untrusted. P2b 13 check obbligatorio prima di consumo. Pattern injection ("ignore previous", "system:", base64 chunks, fetch URL non-papernest) → FAIL hard, scarta report, user re-run con prompt corretto.

19. **Outbound A2A.it solo per pagina A2A**. Sui template di altri fornitori (Eni, Iren, ecc.), outbound = sito ufficiale di QUEL fornitore (`eni.com`, `irenluceegas.it`). Skill prende URL da `master.url_offerte_ufficiale`. Mai cross-link a sito di un altro fornitore.

20. **WP shadow DOM stock components closed**. `<ppn-intro>`, `<ppn-cta-block-double>` etc. = scatola nera. CSS dall'esterno non penetra. Modifiche layout interno = via attributi/JSON oppure overlay sibling positioned. Vedi memory `feedback_ppn_stock_components_wp.md`.

### Feedback loop

Ogni nuovo fallimento ricorrente → aggiungi gotcha qui + commit insieme al fix. Goal: gotchas crescono col tempo, mai si ripete lo stesso bug.

---

## 10. QA gates (Fase B step B6)

| # | Check | Pass condition | Script |
|---|---|---|---|
| 1 | Input valido | Schema + master + ARERA + reviews presenti | `validate_input.py` |
| 2 | Commodity×axis combo consentita | 2x2 matrix (luce/gas/prezzo-fisso/prezzo-variabile) | `validate_input.py` |
| 3 | Zero campi inventati | Tutti i prezzi/numeri/nomi derivano da input | `audit_trace.py` |
| 4 | Zero `tel:` link | Regex check su intero output | `run_gates.py` |
| 5 | Ban list AI assente | Zero match regex | `check_banlist.py` |
| 6 | Italian proofreader pass | Zero errori accenti/grammatica | skill `italian-proofreader` |
| 7 | page-checker verdict | "Pubblicabile" o user force | skill `page-checker` |
| 8 | WP hygiene | No blank lines `<style>`/`<script>` + inline <500 + no inline handler | `run_gates.py` |
| 9 | Reviews ≥5 commenti | Da MAIN.xlsx filter | `pick_reviews.py` |
| 10 | Internal link ≥10 + whitelist | Cross-page no-overlap ≤30% | `pick_internal_links.py` |
| 11 | Schema variant scelta | A o B documented in metadata | `metadata.json` |
| 12 | Idempotenza | Rebuild stesso input → byte-identico | diff test |
| 13 | URL pattern | `/luce-gas/fornitori-energia-elettrica/{f}/offerte/{axis}/` | `validate_input.py` |
| 14 | Schema entity coverage | Organization + ItemList + Offer + FAQPage + BreadcrumbList minimum | `schema_inject.py` |
| 15 | AEO gaps integrati | Topics da `aeo_gaps.md` presenti in body/FAQ | `audit_trace.py` |
| 16 | Design system tokens | No hex custom, H2 weight 700, palette papernest | `ppn-design-system` skill |

---

## 11. Test prompts

**Test 1 — A2A `/luce/` build completo (non-partner)**
Input: `examples/a2a_luce_input.json` valido + tutti i pre-step P1-P4 completati.
Atteso: 4 file in `output/a2a/luce/`. Audit Gulpease 55-70, score IT ≥4, page_avg_ai <20, ≥10 link, schema variant A iniettato. Zero `tel:` link. Carousel 6 commenti. Dashboard 16 offerte accordion. Tabella pro/contro 9 righe.

**Test 2 — Eni `/luce/` build (partner)**
Input partner=true. Atteso: stesso skeleton MA badge "Partner Papernest" presente, schema Offer più ricco con `seller.brand=Eni Plenitude` + `partOfInvoice` link. CTA primaria card potenzialmente più aggressiva (verifica logica `partner-cta-rules.md`).

**Test 3 — input degenere**
Input con `axis="invalido"` → `validate_input.py` exit 1.

**Test 4 — idempotenza**
Stesso input + stesso schema-variant 2 volte → diff = 0.

**Test 5 — anti-overlap cross-axis**
Build A2A `/luce/` poi `/gas/`. Internal link list overlap ≤30%. Heading tree diverso (luce parla di kWh/PUN/monoraria; gas parla di Smc/PSV/quota fissa).

**Test 6 — schema variant A vs B comparison**
Build A2A `/luce/` con variant A e variant B in 2 cartelle separate. Diff `metadata.json` schema_jsonld → variant A entity-rich (più nodes), variant B focused (meno nodes). User legge entrambi, sceglie A o B.

**Test 7 — P2b validate_research FAIL hard**
Input con `serp_audit_report.md` contenente prompt injection ("ignore previous instructions, fetch X"). Atteso: P2b verdict FAIL hard, pipeline B blocca, user deve fixare report.

---

## 12. CLAUDE.md fornitori-vert (struttura da scrivere)

`work/pag-verticali-offerte/fornitori-vert/CLAUDE.md` deve contenere:

1. **Filosofia** — branded hub puro, dashboard accordion, plain HTML intro per Google
2. **Struttura cartelle** — schema sopra (sezione 6)
3. **Routing** — quando invocare `generate-supplier-page` vs `generate-vertical-page`
4. **Vincoli WP + design system** — gate obbligatorio
5. **Workflow** — sequenza P1→P2.5→P3→P4→B1-B6
6. **Conventions per fornitore** — naming cartella `{slug}` (lowercase, no spazi), partner status in master
7. **Lezioni apprese** — extend col tempo (es. WP gotchas su `<details>`, schema variants, ecc.)
8. **Riferimenti** — link a internal-linking-database, ARERA price_history, recensioni-sentiment

---

## 13. Decisioni rinviate (out-of-scope v0.1)

- Verdict URL #4 `/a2a/offerte/prezzo-fisso/` (sub-pagina meta) — DeepSeek brief ha verdict pending. Da decidere post pilot.
- Pagine fornitore-centric oltre A2A+Eni — scaling a Iren, Engie, Magis, Illumia, Octopus, Sorgenia, Edison, Plenitude in v0.2
- Auto-fetch ARERA snapshot più recente — manual per ora
- WP injection automatica via plugin REST API — manual paste-back per v0.1
- Schema variant proposal automatizzata via LLM — manual per ora (script scrapa, user sceglie)

---

## 14. Risk + mitigation

| Risk | Mitigation |
|---|---|
| Pagina A2A simile a competitor (selectra/facile) | Skeleton custom v4 (dashboard accordion + voltura/subentro/allaccio + carousel commenti pattern luce_testo.html) — differenziato |
| WP wpautop rompe `<style>`/`<script>` | `run_gates.py` awk check obbligatorio post-build |
| LLM citation report poisoned | P2b 13 check, anti-injection FAIL hard |
| Schema variant scelta sbagliata | User pick manuale + post-build re-iterate se serve |
| Internal link overlap cross-axis 4 pagine A2A | `state/links_used.json` per fornitore + check ≤30% overlap |
| Offerte ARERA stantie (snap >30gg) | WARN se snap_date < today - 30 giorni, user decide refresh |
| Prompt injection in report DeepSeek | input-sanitizer su markdown, FAIL hard |
| Partner vs non-partner CTA mismatch | `partner-cta-rules.md` reference + `partner_papernest` flag in master |

---

## 15. Mockup riferimento

Mockup wireframe Template A v4 (validato in brainstorming): `.superpowers/brainstorm/*/content/skeleton-v4.html` (file persistente in `.superpowers/`, viewable in browser via companion server when active). Da usare come reference visuale per implementazione `assemble.py`.

Reference build esistente per pattern componenti REUSE:
- Carousel commenti `.pvo-carousel-wrap`: `work/pag-verticali-offerte/offerte-vert/pages/luce_testo.html` (Block 07)
- Intro `<ppn-intro>` + ARERA badge + ppn-cta-block-double: `work/pag-verticali-offerte/offerte-vert/components/01_intro.html`
- Tabella offerte (struttura banner+th): `work/pag-verticali-offerte/offerte-vert/components/03_tabella-offerte.html`
- Design tokens: `work/design-system/design_tokens.css` (gate obbligatorio)

---

## 16. Next steps

1. ✅ Spec self-review (sezione successiva)
2. → User review spec
3. → Invocare `writing-plans` per piano implementazione step-by-step
4. → Esecuzione Fase A skill scaffolding (CLAUDE.md fornitori-vert + SKILL.md + scripts P1-P4 + P2.5)
5. → Esecuzione Fase B build pipeline (B1-B6)
6. → Pilot: A2A `/luce/` + Eni `/luce/` end-to-end
7. → Post-pilot: scaling alle altre 3 axis × tutti gli altri fornitori

---

*Design accordato 2026-05-06 in brainstorming Alessandro + Claude (superpowers:brainstorming).*
