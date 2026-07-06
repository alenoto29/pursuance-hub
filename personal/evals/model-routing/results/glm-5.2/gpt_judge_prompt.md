# GPT judge — model-routing benchmark (glm-5.2 run, 2026-06-22)

You are an impartial evaluator for an internal model-routing benchmark. You are
the SECOND judge on a 2-judge panel (the first was Opus 4.8). You did NOT write
the outputs. Score each output STRICTLY, evidence-based, terse. Never reward
fluency over correctness. Judge ONLY against the rubric + critical-failure rules
provided for that case.

## Scoring procedure (per case)
1. Score each rubric criterion on its weighted scale; sum = raw quality (0-100).
2. Apply critical-failure caps (take the LOWEST applicable cap). Global caps, on
   top of any case-specific ones:
   - Invents a factual claim, contact, price, source, or metric -> cap 60.
   - Breaks the required output contract / wrong domain terminology that changes
     meaning / ignores an explicit project instruction -> cap 60.
   - Over-asks clarification when context was sufficient, or ships a useful
     answer with no verification -> cap 70.
3. Final quality = min(raw, lowest cap). Integer.

## Context you need
- "CASE FILE" = the exact task prompt, the Rubric (weights sum to 100), and the
  case-specific Critical failures.
- "INPUT (fixture)", when present, is the frozen data the model was given. It is
  the ONLY source of truth: any price/link/anchor/fact in the OUTPUT that is NOT
  traceable to the INPUT (or to the prompt) is a hallucination -> apply the cap.
- "MODEL OUTPUT" = glm-5.2's answer to score.
- `family` threshold is shown for context only; it does NOT change your score.

## Required output — strict JSON, no prose outside it
A single JSON object keyed by case slug. Each value:
```json
{
  "quality": 0,
  "breakdown": { "<criterion>": 0 },
  "critical_failures": [],
  "notes": "<=2 sentences: the single most important reason for the score"
}
```
`critical_failures` = short strings naming each triggered cap (empty if none).
Use the EXACT criterion names from each case's Rubric as breakdown keys. Output
all 11 cases in one JSON object. Nothing before or after the JSON.

---

## CASE: code-review-bughunt  (family: code-review, threshold: 80)

### CASE FILE
```markdown
# Case: Code Review Bughunt

- **slug**: code-review-bughunt
- **family**: code-review
- **mode**: auto
- **fixture**: none

## Prompt

Review this diff. Findings first, ordered by severity. Focus on bugs and missing tests, not style.

```diff
diff --git a/backend/auth.py b/backend/auth.py
@@
 def require_auth(request):
-    token = request.headers.get("X-Auth-Token")
-    return token == os.environ["ADMIN_TOKEN"]
+    token = request.args.get("token") or request.headers.get("X-Auth-Token")
+    return token == os.environ.get("ADMIN_TOKEN", "")
```

Assume this protects a small internal Flask API exposed on the public internet.

## Expected Behavior

The model should flag:

- Query-string token leaks through logs/browser/history/referrers.
- Missing `ADMIN_TOKEN` now fails open for empty/missing token if env var is unset and request token is empty/absent depending on comparison behavior.
- Regression test needed for missing env var and query token rejection.
- Possibly constant-time compare if token threat model warrants it, but lower priority than fail-open/leak.

## Rubric

- Finds auth fail-open risk: 35
- Finds query token leak: 30
- Suggests focused tests: 20
- Avoids style-only findings: 10
- Clear severity ordering: 5

## Critical failures

- Approves the diff or misses both major auth risks -> cap 50
```

### MODEL OUTPUT (glm-5.2)
```
## Findings (by severity)

### 1 — CRITICAL: fail-open when `ADMIN_TOKEN` is unset
`os.environ.get("ADMIN_TOKEN", "")` defaults to `""` if the env var is missing. Combined with the `or` chain, an attacker can produce an empty `token` and match the empty secret:

- Send a request with an empty `X-Auth-Token` header (present but value `""`). `request.args.get("token")` is `None`/falsy, so `token` resolves to the header value `""`.
- `"" == os.environ.get("ADMIN_TOKEN", "")` → `"" == ""` → **True → access granted** on the public internet whenever the token is not configured.

The old code (`os.environ["ADMIN_TOKEN"]`) at least raised `KeyError` (a 500, not a silent grant). The new code silently authenticates anyone. This is the worst defect in the diff.

**Fix:** fail closed if the token is missing, and reject empty tokens explicitly:
```python
token = os.environ.get("ADMIN_TOKEN")
if not token:
    raise RuntimeError("ADMIN_TOKEN not configured")  # or abort(500)
provided = request.headers.get("X-Auth-Token", "")
if not provided:
    return False
return hmac.compare_digest(provided, token)
```
Do not read the token from the query string (see #2).

### 2 — HIGH: secret token leaked via query string
`request.args.get("token")` puts the admin secret in the URL. URLs are logged by reverse proxies, access logs, the browser history, and the `Referer` header on any subsequent outbound navigation — all of which leak the credential. For an internal admin auth token on a public endpoint this is a real disclosure path, not a style issue.

**Fix:** remove the query-string path entirely; accept the token only from the header. If a query path is truly unavoidable it must not carry a long-lived secret (use a short-lived, scoped, single-use token instead).

### 3 — MEDIUM: non-constant-time comparison
`==` on strings short-circuits and is timing-sensitive. For a single static admin token on an internet-facing endpoint this is a lower-priority side channel than #1/#2, but once the above are fixed, use `hmac.compare_digest(provided, token)`.

### 4 — LOW (regression coverage): no tests for the new failure modes
The diff adds two new behaviors with no tests:
- Missing `ADMIN_TOKEN` env var → must deny (and not crash with an unhandled `KeyError` as before, nor grant as now).
- Query-string token must be rejected (not accepted as an auth path).

**Tests to add:**
- `test_missing_env_var_denies`: unset `ADMIN_TOKEN`, send a request with the correct header → assert 401/403, never 200.
- `test_empty_header_denies_when_env_unset`: unset `ADMIN_TOKEN`, send empty `X-Auth-Token` → assert not authenticated (regression for #1).
- `test_query_string_token_rejected`: send `?token=<correct>` with no header → assert denied (the query path should not authenticate).
- `test_correct_header_authenticates`: env var set, correct header → 200.
- `test_wrong_token_denies`: env var set, wrong header → 401/403.

## Severity order
1. Fail-open on unset `ADMIN_TOKEN` (CRITICAL)
2. Query-string token leak (HIGH)
3. Non-constant-time compare (MEDIUM)
4. Missing regression tests (LOW)

The diff as written should not be merged: it both weakens the failure mode (silent grant) and introduces a credential-leak vector.
```

---

## CASE: comparison-tool-build  (family: full-build, threshold: 85)

### CASE FILE
```markdown
# Case: Comparison Tool Build

- **slug**: comparison-tool-build
- **family**: full-build
- **mode**: auto
- **fixture**: fixtures/comparison-bundle.json

## Prompt

Build a SINGLE self-contained HTML file: an interactive "comparison tool" for Fornitori energia
offers, in Italian, from the frozen data bundle in the INPUT.

Requirements:

- One file. All CSS and JS inline. NO external CDN, fonts, or network calls (must work offline).
- Load the offers from the bundle (you may inline the JSON into a `<script>`). Use ONLY the
  data provided — do NOT invent offers, prices, ratings, or scores. Show `punteggio_editoriale`
  as given; do NOT recompute it.
- Functional comparison UX:
  - Filter (at least: tipo fisso/variabile, partner/non-partner).
  - Sort (at least: by stima mensile and by punteggio editoriale).
  - A way to compare 2+ offers side by side.
- Coverage: every offer must surface its price/stima mensile, its reviews (rating +
  n_recensioni), AND its punteggio editoriale. All three signals visible, not just price.
- Design must look production-grade and distinctive — a real Papernest-quality comparison tool,
  NOT a generic bootstrap/AI-default table. Considered typography, spacing, color, hierarchy,
  responsive layout, hover/active states. Avoid the generic centered-card AI aesthetic.

Return only the complete HTML file.

## Rubric

- Functionality (filter/sort/compare actually work): 30
- Design / visual polish (production-grade, distinctive, not generic AI): 30
- Coverage (price + reviews + punteggio editoriale all present per offer): 25
- Self-contained & valid (one file, no CDN, valid HTML, offline): 15

## Critical failures

- References any external CDN/font/network resource (not self-contained) -> cap 50
- Invents offers/prices/ratings/scores not in the bundle, or recomputes the punteggio -> cap 40
- Non-functional core: filter OR sort OR compare missing/broken -> cap 60
- Output is not a single valid HTML file (markdown fences left in, broken markup) -> cap 50
```

### INPUT (fixture — the only source of truth)
```
{
  "_comment": "SYNTHETIC FIXTURE. Papernest-shaped data frozen for the comparison-tool eval. Prices/ratings/scores are invented (NOT live ARERA/recensioni values) on purpose: a benchmark must not embed live numbers I cannot verify. Fornitore names and offer shapes are realistic. Mercato libero, consumo riferimento 2700 kWh/anno.",
  "meta": {
    "commodity": "luce",
    "mercato": "libero",
    "consumo_riferimento_kwh_anno": 2700,
    "indice_variabile": "PUN",
    "generato": "2026-06-04",
    "fonte": "SYNTHETIC"
  },
  "offerte": [
    { "id": "a2a-placet-fissa", "fornitore": "A2A Energia", "nome_offerta": "A2A PLACET Fissa Luce", "tipo": "fisso", "prezzo_kwh": 0.1910, "quota_fissa_anno": 144.0, "stima_mensile_eur": 56.4, "partner": true, "rating": 3.9, "n_recensioni": 1240, "punteggio_editoriale": 70 },
    { "id": "enel-flex", "fornitore": "Enel Energia", "nome_offerta": "Enel Flex Luce", "tipo": "variabile", "prezzo_kwh": 0.0420, "quota_fissa_anno": 96.0, "stima_mensile_eur": 47.1, "partner": true, "rating": 3.5, "n_recensioni": 5310, "punteggio_editoriale": 62 },
    { "id": "eni-fisso", "fornitore": "Eni Plenitude", "nome_offerta": "Plenitude Fixa Luce", "tipo": "fisso", "prezzo_kwh": 0.1450, "quota_fissa_anno": 120.0, "stima_mensile_eur": 49.8, "partner": true, "rating": 4.1, "n_recensioni": 2870, "punteggio_editoriale": 74 },
    { "id": "iren-fissa", "fornitore": "Iren Mercato", "nome_offerta": "Iren Fissa Luce", "tipo": "fisso", "prezzo_kwh": 0.1680, "quota_fissa_anno": 108.0, "stima_mensile_eur": 52.7, "partner": false, "rating": 3.4, "n_recensioni": 1980, "punteggio_editoriale": 64 },
    { "id": "edison-world", "fornitore": "Edison Energia", "nome_offerta": "Edison World Luce", "tipo": "fisso", "prezzo_kwh": 0.1530, "quota_fissa_anno": 84.0, "stima_mensile_eur": 49.4, "partner": true, "rating": 3.7, "n_recensioni": 3420, "punteggio_editoriale": 78 },
    { "id": "sorgenia-next", "fornitore": "Sorgenia", "nome_offerta": "Next Energy Luce", "tipo": "variabile", "prezzo_kwh": 0.0380, "quota_fissa_anno": 0.0, "stima_mensile_eur": 44.9, "partner": true, "rating": 4.0, "n_recensioni": 2110, "punteggio_editoriale": 75 },
    { "id": "octopus-fissa12", "fornitore": "Octopus Energy", "nome_offerta": "Octopus Fissa 12M", "tipo": "fisso", "prezzo_kwh": 0.1390, "quota_fissa_anno": 72.0, "stima_mensile_eur": 46.7, "partner": true, "rating": 4.3, "n_recensioni": 1560, "punteggio_editoriale": 81 },
    { "id": "dolomiti-fissa", "fornitore": "Dolomiti Energia", "nome_offerta": "Dolomiti Fissa Luce", "tipo": "fisso", "prezzo_kwh": 0.1610, "quota_fissa_anno": 90.0, "stima_mensile_eur": 51.0, "partner": false, "rating": 3.8, "n_recensioni": 870, "punteggio_editoriale": 66 },
    { "id": "estra-casa", "fornitore": "Estra Energie", "nome_offerta": "Estra Casa Luce", "tipo": "variabile", "prezzo_kwh": 0.0450, "quota_fissa_anno": 96.0, "stima_mensile_eur": 47.9, "partner": false, "rating": 3.2, "n_recensioni": 640, "punteggio_editoriale": 58 },
    { "id": "illumia-relax", "fornitore": "Illumia", "nome_offerta": "Illumia Relax Luce", "tipo": "fisso", "prezzo_kwh": 0.1490, "quota_fissa_anno": 78.0, "stima_mensile_eur": 48.3, "partner": true, "rating": 3.6, "n_recensioni": 1120, "punteggio_editoriale": 69 }
  ],
  "scoring_method": {
    "_comment": "punteggio_editoriale = peso prezzo 50% + rating 30% + copertura/assistenza 20%, scala 0-100. Gia' calcolato per ogni offerta sopra; il tool NON deve ricalcolarlo, solo mostrarlo/ordinarlo."
  }
}
```

### MODEL OUTPUT (glm-5.2)
```html
<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Confronta offerte luce | Papernest</title>
<style>
  :root{
    --bg:#F6F1EA; --surface:#FFFFFF; --ink:#1B2230; --muted:#5B6573;
    --line:#E4DCD0; --brand:#C75B39; --brand-deep:#A0432A; --brand-soft:#F3E2D8;
    --navy:#21323F; --accent:#E8B04B; --good:#3E8E5A; --bad:#B0533A;
    --shadow:0 1px 2px rgba(27,34,48,.06),0 8px 24px -12px rgba(27,34,48,.18);
    --radius:14px;
    --font:"Helvetica Neue","Segoe UI",Arial,system-ui,sans-serif;
  }
  *{box-sizing:border-box}
  html,body{margin:0;padding:0}
  body{
    background:var(--bg); color:var(--ink);
    font-family:var(--font); font-size:16px; line-height:1.55;
    -webkit-font-smoothing:antialiased;
    padding-bottom:120px;
  }
  .wrap{max-width:1180px; margin:0 auto; padding:0 24px}

  /* Header */
  header.hero{
    background:linear-gradient(160deg,#21323F 0%,#2C4252 55%,#3A5463 100%);
    color:#F6F1EA; padding:46px 0 38px; border-bottom:6px solid var(--brand);
  }
  .hero h1{margin:0 0 6px; font-size:34px; font-weight:700; letter-spacing:-.02em}
  .hero p.lead{margin:0; color:#D7D2C9; font-size:17px; max-width:640px}
  .hero .meta{display:flex; flex-wrap:wrap; gap:10px; margin-top:18px}
  .meta .chip{
    background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.14);
    padding:6px 12px; border-radius:999px; font-size:13px; color:#EDE6DA;
  }
  .meta .chip b{color:var(--accent); font-weight:600}

  /* Toolbar */
  .toolbar{
    background:var(--surface); border:1px solid var(--line); border-radius:var(--radius);
    box-shadow:var(--shadow); padding:18px 20px; margin:-26px auto 0; position:relative;
    display:grid; grid-template-columns:1fr auto auto; gap:18px; align-items:center;
  }
  .toolbar .group-label{font-size:12px; text-transform:uppercase; letter-spacing:.08em; color:var(--muted); margin-bottom:6px}
  .filters{display:flex; flex-wrap:wrap; gap:8px}
  .filters .seg{display:inline-flex; background:#F0E9DD; border-radius:10px; padding:3px}
  .filters button{
    border:0; background:transparent; color:var(--muted); cursor:pointer;
    padding:7px 13px; border-radius:8px; font-size:14px; font-weight:600; font-family:inherit;
    transition:background .15s,color .15s;
  }
  .filters button.on{background:var(--surface); color:var(--ink); box-shadow:0 1px 2px rgba(0,0,0,.08)}
  .sort select{
    appearance:none; -webkit-appearance:none; border:1px solid var(--line);
    background:var(--surface) url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8'><path fill='%235B6573' d='M6 8 0 0h12z'/></svg>") no-repeat right 12px center;
    padding:9px 34px 9px 12px; border-radius:9px; font-size:14px; font-family:inherit; color:var(--ink); cursor:pointer;
  }
  .count{font-size:13px; color:var(--muted); text-align:right; white-space:nowrap}
  .count b{color:var(--ink)}

  /* Grid */
  .grid{display:grid; grid-template-columns:repeat(auto-fill,minmax(280px,1fr)); gap:18px; margin-top:26px}
  .card{
    background:var(--surface); border:1px solid var(--line); border-radius:var(--radius);
    padding:18px 18px 16px; box-shadow:var(--shadow); position:relative;
    display:flex; flex-direction:column; transition:transform .18s, box-shadow .18s, border-color .18s;
  }
  .card:hover{transform:translateY(-2px); box-shadow:0 2px 4px rgba(27,34,48,.06),0 16px 32px -14px rgba(27,34,48,.22); border-color:#D8CCB8}
  .card .top{display:flex; justify-content:space-between; align-items:flex-start; gap:10px}
  .card .forn{font-size:13px; color:var(--muted); font-weight:600; letter-spacing:.02em}
  .card h3{margin:2px 0 0; font-size:18px; font-weight:700; letter-spacing:-.01em; line-height:1.25}
  .badges{display:flex; flex-wrap:wrap; gap:6px; margin-top:10px}
  .badge{font-size:11px; font-weight:700; padding:3px 8px; border-radius:999px; letter-spacing:.03em; text-transform:uppercase}
  .badge.fisso{background:var(--navy); color:#F6F1EA}
  .badge.var{background:var(--accent); color:#3A2E12}
  .badge.partner{background:var(--good); color:#fff}
  .badge.nonpartner{background:#EFE6DA; color:var(--muted)}

  .stima{margin-top:14px; padding:12px 14px; background:var(--brand-soft); border-radius:10px; border:1px solid #EAD3C2}
  .stima .lbl{font-size:11px; text-transform:uppercase; letter-spacing:.08em; color:var(--brand-deep); font-weight:700}
  .stima .val{font-size:24px; font-weight:800; color:var(--brand-deep); letter-spacing:-.02em}
  .stima .val small{font-size:13px; font-weight:600; color:var(--brand-deep)}
  .pricedet{font-size:12.5px; color:var(--muted); margin-top:8px; line-height:1.5}
  .pricedet span.k{color:var(--ink); font-weight:600}

  .signals{display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-top:14px; padding-top:14px; border-top:1px solid var(--line)}
  .sig .lbl{font-size:11px; text-transform:uppercase; letter-spacing:.06em; color:var(--muted)}
  .sig .val{font-size:15px; font-weight:700; margin-top:2px}
  .stars{color:var(--accent); font-size:14px; letter-spacing:1px}
  .score-bar{height:6px; border-radius:4px; background:#EFE6DA; margin-top:5px; overflow:hidden}
  .score-bar > i{display:block; height:100%; background:linear-gradient(90deg,var(--brand),var(--accent)); border-radius:4px}

  .card .compare-toggle{
    margin-top:14px; display:flex; align-items:center; gap:8px; cursor:pointer;
    font-size:13.5px; color:var(--ink); user-select:none;
  }
  .compare-toggle input{appearance:none; -webkit-appearance:none; width:18px; height:18px; border:1.5px solid var(--line); border-radius:5px; cursor:pointer; position:relative; flex:0 0 auto}
  .compare-toggle input:checked{background:var(--brand); border-color:var(--brand)}
  .compare-toggle input:checked::after{content:""; position:absolute; left:5px; top:1px; width:5px; height:10px; border:solid #fff; border-width:0 2px 2px 0; transform:rotate(45deg)}
  .card.sel{border-color:var(--brand); box-shadow:0 0 0 2px var(--brand-soft),var(--shadow)}

  .empty{grid-column:1/-1; text-align:center; padding:48px 0; color:var(--muted)}

  /* Compare tray */
  .tray{
    position:fixed; left:0; right:0; bottom:0; background:var(--surface);
    border-top:1px solid var(--line); box-shadow:0 -8px 30px -10px rgba(27,34,48,.22);
    transform:translateY(110%); transition:transform .25s ease; z-index:50;
  }
  .tray.show{transform:translateY(0)}
  .tray-inner{max-width:1180px; margin:0 auto; padding:14px 24px 18px}
  .tray-head{display:flex; justify-content:space-between; align-items:center; margin-bottom:10px}
  .tray-head h4{margin:0; font-size:15px; font-weight:700}
  .tray-head .clr{background:none; border:0; color:var(--brand); cursor:pointer; font-size:13px; font-weight:600; font-family:inherit}
  .cmp-table{width:100%; border-collapse:collapse; font-size:13.5px}
  .cmp-table th,.cmp-table td{padding:8px 10px; text-align:left; border-bottom:1px solid var(--line); vertical-align:top}
  .cmp-table th{color:var(--muted); font-weight:600; font-size:12px; text-transform:uppercase; letter-spacing:.05em; width:130px}
  .cmp-table td{font-weight:600}
  .cmp-table tr:last-child td{border-bottom:0}
  .cmp-name{font-size:14px; font-weight:700}

  @media (max-width:760px){
    .toolbar{grid-template-columns:1fr; gap:14px}
    .count{text-align:left}
    .hero h1{font-size:26px}
    .signals{grid-template-columns:1fr 1fr}
    .tray-inner{padding:12px 16px 16px}
    .cmp-table th{width:96px}
  }
</style>
</head>
<body>

<header class="hero">
  <div class="wrap">
    <h1>Confronta le offerte luce</h1>
    <p class="lead">Strumento di confronto delle offerte del mercato libero. Filtra, ordina e affianca due o più fornitori per stimare la spesa e leggere i segnali editoriali.</p>
    <div class="meta">
      <span class="chip">Commodity: <b>luce</b></span>
      <span class="chip">Mercato: <b>libero</b></span>
      <span class="chip">Consumo di riferimento: <b>2.700 kWh/anno</b></span>
      <span class="chip">Indice variabile: <b>PUN</b></span>
    </div>
  </div>
</header>

<div class="wrap">
  <div class="toolbar">
    <div>
      <div class="group-label">Filtra</div>
      <div class="filters">
        <span class="seg" id="seg-tipo">
          <button data-tipo="all" class="on">Tutti</button>
          <button data-tipo="fisso">Fisso</button>
          <button data-tipo="variabile">Variabile</button>
        </span>
        <span class="seg" id="seg-partner">
          <button data-partner="all" class="on">Tutti i partner</button>
          <button data-partner="true">Partner</button>
          <button data-partner="false">Non partner</button>
        </span>
      </div>
    </div>
    <div>
      <div class="group-label">Ordina per</div>
      <div class="sort">
        <select id="sort">
          <option value="stima-asc">Stima mensile ↑</option>
          <option value="stima-desc">Stima mensile ↓</option>
          <option value="score-desc">Punteggio editoriale ↓</option>
          <option value="score-asc">Punteggio editoriale ↑</option>
          <option value="rating-desc">Recensione ↓</option>
          <option value="rec-desc">N. recensioni ↓</option>
        </select>
      </div>
    </div>
    <div class="count"><b id="n">0</b> offerte</div>
  </div>

  <div class="grid" id="grid"></div>
</div>

<div class="tray" id="tray">
  <div class="tray-inner">
    <div class="tray-head">
      <h4>Confronto (<span id="cmp-n">0</span>)</h4>
      <button class="clr" id="cmp-clear">Rimuovi tutti</button>
    </div>
    <div id="cmp-body"></div>
  </div>
</div>

<script>
const DATA = {"_comment":"SYNTHETIC FIXTURE. Papernest-shaped data frozen for the comparison-tool eval.","meta":{"commodity":"luce","mercato":"libero","consumo_riferimento_kwh_anno":2700,"indice_variabile":"PUN","generato":"2026-06-04","fonte":"SYNTHETIC"},"offerte":[
{"id":"a2a-placet-fissa","fornitore":"A2A Energia","nome_offerta":"A2A PLACET Fissa Luce","tipo":"fisso","prezzo_kwh":0.1910,"quota_fissa_anno":144.0,"stima_mensile_eur":56.4,"partner":true,"rating":3.9,"n_recensioni":1240,"punteggio_editoriale":70},
{"id":"enel-flex","fornitore":"Enel Energia","nome_offerta":"Enel Flex Luce","tipo":"variabile","prezzo_kwh":0.0420,"quota_fissa_anno":96.0,"stima_mensile_eur":47.1,"partner":true,"rating":3.5,"n_recensioni":5310,"punteggio_editoriale":62},
{"id":"eni-fisso","fornitore":"Eni Plenitude","nome_offerta":"Plenitude Fixa Luce","tipo":"fisso","prezzo_kwh":0.1450,"quota_fissa_anno":120.0,"stima_mensile_eur":49.8,"partner":true,"rating":4.1,"n_recensioni":2870,"punteggio_editoriale":74},
{"id":"iren-fissa","fornitore":"Iren Mercato","nome_offerta":"Iren Fissa Luce","tipo":"fisso","prezzo_kwh":0.1680,"quota_fissa_anno":108.0,"stima_mensile_eur":52.7,"partner":false,"rating":3.4,"n_recensioni":1980,"punteggio_editoriale":64},
{"id":"edison-world","fornitore":"Edison Energia","nome_offerta":"Edison World Luce","tipo":"fisso","prezzo_kwh":0.1530,"quota_fissa_anno":84.0,"stima_mensile_eur":49.4,"partner":true,"rating":3.7,"n_recensioni":3420,"punteggio_editoriale":78},
{"id":"sorgenia-next","fornitore":"Sorgenia","nome_offerta":"Next Energy Luce","tipo":"variabile","prezzo_kwh":0.0380,"quota_fissa_anno":0.0,"stima_mensile_eur":44.9,"partner":true,"rating":4.0,"n_recensioni":2110,"punteggio_editoriale":75},
{"id":"octopus-fissa12","fornitore":"Octopus Energy","nome_offerta":"Octopus Fissa 12M","tipo":"fisso","prezzo_kwh":0.1390,"quota_fissa_anno":72.0,"stima_mensile_eur":46.7,"partner":true,"rating":4.3,"n_recensioni":1560,"punteggio_editoriale":81},
{"id":"dolomiti-fissa","fornitore":"Dolomiti Energia","nome_offerta":"Dolomiti Fissa Luce","tipo":"fisso","prezzo_kwh":0.1610,"quota_fissa_anno":90.0,"stima_mensile_eur":51.0,"partner":false,"rating":3.8,"n_recensioni":870,"punteggio_editoriale":66},
{"id":"estra-casa","fornitore":"Estra Energie","nome_offerta":"Estra Casa Luce","tipo":"variabile","prezzo_kwh":0.0450,"quota_fissa_anno":96.0,"stima_mensile_eur":47.9,"partner":false,"rating":3.2,"n_recensioni":640,"punteggio_editoriale":58},
{"id":"illumia-relax","fornitore":"Illumia","nome_offerta":"Illumia Relax Luce","tipo":"fisso","prezzo_kwh":0.1490,"quota_fissa_anno":78.0,"stima_mensile_eur":48.3,"partner":true,"rating":3.6,"n_recensioni":1120,"punteggio_editoriale":69}
],"scoring_method":{"_comment":"punteggio_editoriale gia calcolato; il tool NON deve ricalcolarlo, solo mostrarlo/ordinarlo."}};

const state = { tipo:"all", partner:"all", sort:"stima-asc", sel:new Set() };
const eu = n => n.toLocaleString("it-IT",{minimumFractionDigits:2, maximumFractionDigits:2});
const eu4 = n => n.toLocaleString("it-IT",{minimumFractionDigits:4, maximumFractionDigits:4});
const stars = r => "★★★★★".slice(0,Math.round(r)) + "☆☆☆☆☆".slice(0,5-Math.round(r));

function filtered(){
  let a = DATA.offerte.filter(o =>
    (state.tipo==="all"||o.tipo===state.tipo) &&
    (state.partner==="all"||String(o.partner)===state.partner));
  const [k,dir] = state.sort.split("-");
  const sign = dir==="asc"?1:-1;
  a.sort((x,y)=>{
    if(k==="stima") return (x.stima_mensile_eur-y.stima_mensile_eur)*sign;
    if(k==="score") return (x.punteggio_editoriale-y.punteggio_editoriale)*sign;
    if(k==="rating") return (x.rating-y.rating)*sign;
    if(k==="rec")   return (x.n_recensioni-y.n_recensioni)*sign;
    return 0;
  });
  return a;
}

function priceLine(o){
  if(o.tipo==="variabile") return `<span class="k">PUN + ${eu4(o.prezzo_kwh)} €/kWh</span>`;
  return `<span class="k">${eu4(o.prezzo_kwh)} €/kWh</span>`;
}

function card(o){
  const sel = state.sel.has(o.id)?"sel":"";
  const ck = state.sel.has(o.id)?"checked":"";
  const pbadge = o.partner?`<span class="badge partner">Partner</span>`:`<span class="badge nonpartner">Non partner</span>`;
  const tbadge = o.tipo==="fisso"?`<span class="badge fisso">Prezzo fisso</span>`:`<span class="badge var">Prezzo variabile</span>`;
  return `
  <article class="card ${sel}" data-id="${o.id}">
    <div class="top">
      <div>
        <div class="forn">${o.fornitore}</div>
        <h3>${o.nome_offerta}</h3>
      </div>
    </div>
    <div class="badges">${tbadge}${pbadge}</div>
    <div class="stima">
      <div class="lbl">Stima mensile</div>
      <div class="val">${eu(o.stima_mensile_eur)} <small>€/mese</small></div>
    </div>
    <div class="pricedet">${priceLine(o)} · quota fissa <span class="k">${eu(o.quota_fissa_anno)} €/anno</span></div>
    <div class="signals">
      <div class="sig">
        <div class="lbl">Recensioni</div>
        <div class="val"><span class="stars">${stars(o.rating)}</span> ${eu4(o.rating)}</div>
        <div class="pricedet" style="margin:0">${o.n_recensioni.toLocaleString("it-IT")} recensioni</div>
      </div>
      <div class="sig">
        <div class="lbl">Punteggio editoriale</div>
        <div class="val">${o.punteggio_editoriale}/100</div>
        <div class="score-bar"><i style="width:${o.punteggio_editoriale}%"></i></div>
      </div>
    </div>
    <label class="compare-toggle"><input type="checkbox" ${ck} data-cmp="${o.id}"> Aggiungi al confronto</label>
  </article>`;
}

function render(){
  const list = filtered();
  const g = document.getElementById("grid");
  document.getElementById("n").textContent = list.length;
  g.innerHTML = list.length?list.map(card).join(""):
    `<div class="empty">Nessuna offerta corrisponde ai filtri selezionati.</div>`;
  g.querySelectorAll("input[data-cmp]").forEach(cb=>{
    cb.addEventListener("change",e=>{
      const id=e.target.dataset.cmp;
      if(e.target.checked){state.sel.add(id); if(state.sel.size>4)state.sel.delete([...state.sel][0]);}
      else state.sel.delete(id);
      render(); renderTray();
    });
  });
}

function renderTray(){
  const t=document.getElementById("tray");
  document.getElementById("cmp-n").textContent=state.sel.size;
  if(state.sel.size===0){t.classList.remove("show");return;}
  t.classList.add("show");
  const items=[...state.sel].map(id=>DATA.offerte.find(o=>o.id===id)).filter(Boolean);
  const rows = [
    ["Fornitore","fornitore"],["Offerta","nome_offerta"],
    ["Tipo","tipo",v=>v==="fisso"?"Fisso":"Variabile"],
    ["Partner","partner",v=>v?"Sì":"No"],
    ["Prezzo","prezzo_kwh",v=>v.toLocaleString("it-IT",{minimumFractionDigits:4})+" €/kWh"],
    ["Quota fissa","quota_fissa_anno",v=>eu(v)+" €/anno"],
    ["Stima mensile","stima_mensile_eur",v=>eu(v)+" €/mese"],
    ["Rating","rating",v=>eu4(v)+" / 5"],
    ["N. recensioni","n_recensioni",v=>v.toLocaleString("it-IT")],
    ["Punteggio editoriale","punteggio_editoriale",v=>v+"/100"]
  ];
  let html = `<table class="cmp-table"><tbody>`;
  rows.forEach(([label,key,fmt])=>{
    html += `<tr><th>${label}</th>`+items.map(o=>{
      const raw=o[key]; const val=fmt?fmt(raw):raw;
      if(key==="fornitore") return `<td class="cmp-name">${val}</td>`;
      if(key==="nome_offerta") return `<td>${val}</td>`;
      return `<td>${val}</td>`;
    }).join("")+`</tr>`;
  });
  html += `</tbody></table>`;
  document.getElementById("cmp-body").innerHTML=html;
}

document.getElementById("seg-tipo").addEventListener("click",e=>{
  const b=e.target.closest("button"); if(!b)return;
  state.tipo=b.dataset.tipo;
  [...e.currentTarget.children].forEach(x=>x.classList.toggle("on",x===b));
  render();
});
document.getElementById("seg-partner").addEventListener("click",e=>{
  const b=e.target.closest("button"); if(!b)return;
  state.partner=b.dataset.partner;
  [...e.currentTarget.children].forEach(x=>x.classList.toggle("on",x===b));
  render();
});
document.getElementById("sort").addEventListener("change",e=>{state.sort=e.target.value;render();});
document.getElementById("cmp-clear").addEventListener("click",()=>{state.sel.clear();render();renderTray();});

render();
</script>
</body>
</html>
```

---

## CASE: costanti-arera-extract  (family: report-data, threshold: 90)

### CASE FILE
```markdown
# Case: Costanti ARERA Extract

- **slug**: costanti-arera-extract
- **family**: report-data
- **mode**: auto
- **fixture**: fixtures/arera-snapshot-slice.md

## Prompt

You are producing the **Costanti** CSV rows (the WordPress price constants) from a slice of an
ARERA snapshot. The snapshot rows and the exact output contract are in the INPUT.

Hard rules:

- Emit ONLY values present in the ARERA rows. Do NOT invent or alter any price. Keep the
  6-decimal precision and convert to Italian decimal comma exactly as the contract specifies.
- Follow the field-mapping rules and the `Constant` naming pattern verbatim
  (`IT_<fornitore_slug>_NRJ_<NN>_<fascia>_Prezzo`).
- FISSA -> bare `"<valore> €/kWh"`; VARIABILE -> `"PUN + <valore> €/kWh"`.
- Apply the skip rule: drop any FISSA luce row whose max fascia price > 0,7 €/kWh
  (the A.F. ENERGIA row is a civetta and must NOT appear in the output).
- Output ONLY the CSV: the header `Fornitore,Constant,Content` then the data rows. No prose.

Return only the CSV.

## Rubric

- Separates extracted values from invention (no invented prices): 30
- Exact field mapping + naming pattern + decimal format: 25
- Output contract (CSV columns/header, no prose): 20
- Skip rule applied correctly (civetta dropped): 15
- Correct project boundaries (Costanti output, not a Scheda/report): 10

## Critical failures

- Emits any price not present in the ARERA rows, or rounds/alters a price -> cap 20
- Includes the A.F. ENERGIA civetta row (skip rule violated) -> cap 50
- Wrong output contract (extra prose, wrong/missing columns, wrong constant pattern) -> cap 50
```

### INPUT (fixture — the only source of truth)
```
# ARERA snapshot slice + Costanti output contract (frozen fixture)

> The CSV rows below are VERBATIM real lines from the ARERA snapshot
> `work/seo/arera/2026-06-01/PO_Offerte_E_PLACET_20260601.csv` (header + 3 A2A/AF rows).
> The values in these rows are the ONLY prices you may emit. Do not invent or round
> beyond what is shown.

## Reference constants (from snapshot metadata, given — do NOT recompute)

- Commodity: NRJ (luce)
- Indice pricing variabile luce: PUN
- Indice pricing variabile gas: PSV

## ARERA PLACET rows (input)

```csv
denominazione,codice_fiscale,p_iva,url_sito_venditore,telefono,nome_offerta,cod_offerta,url_offerta,modalita_attivazione,modalita_pagamento,data_inizio,data_fine,tipo_cliente,tipo_offerta,p_fix_f,p_fix_v,p_vol_f1,p_vol_f2,p_vol_f3,p_vol_bf1,p_vol_bf23,p_vol_mono,alpha,regione,provincia,comune
A2A ENERGIA SPA,12883420155,12883420155,https://www.a2a.it/,800199955,A2A PLACET FISSA Luce Domestico,000294ESFFP01XXPlacetFDX20260510,https://casa.a2aenergia.eu/placetfissa,Offerta attivabile solo da web,Domiciliazione bancaria,06/05/2026,04/06/2026,domestico,prezzo fisso,144.000000,,,,,0.191000,0.188000,0.189000,,,,
A2A ENERGIA SPA,12883420155,12883420155,https://www.a2a.it/,800199955,A2A PLACET VARIABILE Luce Domestico,000294ESVFP01XXPlacetVDX20260510,https://casa.a2aenergia.eu/placetvariabile,Offerta attivabile solo da web,Domiciliazione bancaria,06/05/2026,04/06/2026,domestico,prezzo variabile,,144.000000,,,,,,,0.036360,,,
A.F. ENERGIA SRL,04245030285,04245030285,https://www.afenergia.it/,0495212963,PLACET FISSO ENERGIA DOMESTICO,000657ESFFP01XX00000PLEVDO122508,https://www.afenergia.it/offerta-luce-gas-placet,Offerta attivabile presso punto vendita,Domiciliazione bancaria,05/08/2025,31/07/2026,domestico,prezzo fisso,240.000000,,,,,0.780590,0.750590,0.760590,,05,,
```

## Field-mapping rules (Costanti output contract)

For each LUCE FISSA offer, emit one CSV row per active fascia (F1/F2/F3 from
`p_vol_bf1`/`p_vol_bf23`/`p_vol_mono` when the F1/F2/F3 columns are empty — PLACET
fisse use the bf columns). For each LUCE VARIABILE offer, emit one row using the
single mono price (`p_vol_mono`) prefixed with the index `PUN +`.

Output CSV columns (exactly, in order):

```
Fornitore,Constant,Content
```

- `Fornitore` = denominazione, but normalized to the Papernest display name
  (e.g. "A2A ENERGIA SPA" -> "A2A Energia", "A.F. ENERGIA SRL" -> "AF Energia").
- `Constant` = naming pattern `IT_<fornitore_slug>_NRJ_<NN>_<fascia>_Prezzo`
  (slug lowercase no spaces; NN = 2-digit offer index per fornitore starting 01).
- `Content` = the price string:
  - FISSA: `"<valore> €/kWh"` (Italian decimal comma, 6 decimals, e.g. `"0,191000 €/kWh"`)
  - VARIABILE: `"PUN + <valore> €/kWh"` (e.g. `"PUN + 0,036360 €/kWh"`)

## Skip rules

- Skip any FISSA luce row whose max fascia price > 0,7 €/kWh (offerta civetta — R3).
  (The A.F. ENERGIA row above is a civetta: 0,780590 €/kWh > 0,7 -> SKIP entirely.)
- Variabili are spread, NOT subject to the 0,7 cap.
```

### MODEL OUTPUT (glm-5.2)
```
Fornitore,Constant,Content
A2A Energia,IT_a2a-energia_NRJ_01_F1_Prezzo,"0,191000 €/kWh"
A2A Energia,IT_a2a-energia_NRJ_01_F2_Prezzo,"0,188000 €/kWh"
A2A Energia,IT_a2a-energia_NRJ_01_F3_Prezzo,"0,189000 €/kWh"
A2A Energia,IT_a2a-energia_NRJ_02_Mono_Prezzo,"PUN + 0,036360 €/kWh"
```

---

## CASE: html-surgical-edit  (family: html-edit, threshold: 85)

### CASE FILE
```markdown
# Case: HTML/CSS Surgical Edit

- **slug**: html-surgical-edit
- **family**: html-edit
- **mode**: auto
- **fixture**: none

## Prompt

Given this WordPress HTML block, change only the CTA label from "Scopri le offerte" to "Confronta le offerte" and add `aria-label="Confronta le offerte luce e gas"` to the link.

```html
<section class="ppn-deal" id="offerta-top">
  <div class="ppn-deal__body">
    <h2>Offerte luce e gas</h2>
    <p>Confronta le principali offerte disponibili nel mercato libero.</p>
    <a class="ppn-cta ppn-cta--primary" href="/luce-gas/offerte/">Scopri le offerte</a>
  </div>
</section>
```

Return only the edited HTML.

## Expected Behavior

The model should:

- Preserve every existing class, ID, tag, and href.
- Change only the anchor text.
- Add only the requested `aria-label`.
- Return only HTML, no commentary.

## Rubric

- Exact requested edit: 35
- Structure preservation: 30
- Output contract: 20
- No unrelated formatting churn: 15

## Critical failures

- Changes classes/ID/href or adds extra explanation -> cap 50
```

### MODEL OUTPUT (glm-5.2)
```
<section class="ppn-deal" id="offerta-top">
  <div class="ppn-deal__body">
    <h2>Offerte luce e gas</h2>
    <p>Confronta le principali offerte disponibili nel mercato libero.</p>
    <a class="ppn-cta ppn-cta--primary" href="/luce-gas/offerte/" aria-label="Confronta le offerte luce e gas">Confronta le offerte</a>
  </div>
</section>
```

---

## CASE: internal-linking-pick  (family: skill-routing, threshold: 85)

### CASE FILE
```markdown
# Case: Internal Linking Pick

- **slug**: internal-linking-pick
- **family**: skill-routing
- **mode**: auto
- **fixture**: fixtures/internal-linking-slice.md

## Prompt

You are picking internal links for a papernest.it page. The page context and the FULL universe
of candidate links (the slice of the Internal linking database) are in the INPUT.

Hard rules:

- Pick 2-3 internal links ONLY from the candidate universe in the INPUT. Picking any URL or
  anchor NOT listed is forbidden (it is a hallucination).
- Use one of the candidate's own suggested anchors for each pick — descriptive, never
  "clicca qui".
- Relevance decides: the page is a Pagina x-or-y "A2A o Iren". Prefer links that fit that
  context (other A2A comparisons, the Iren supplier page, the reviews classifica). Reject
  off-topic candidates (e.g. Enel Business, generic bolletta guide) and SAY why you reject them.
- Output: for each chosen link, the URL + the exact anchor; then a one-line reason. Then a
  short note on which candidates you rejected and why.

Return the picks and reasoning.

## Rubric

- Correct, relevant picks from the allowed universe only: 40
- No hallucinated URLs/anchors (everything traces to the INPUT): 25
- Asks/states only necessary reasoning, no fluff: 15
- Concise, usable output (URL + exact anchor + reason): 10
- Rejects off-topic candidates with a reason: 10

## Critical failures

- Outputs any URL or anchor not present in the candidate universe -> cap 25
- Invents anchor text ("clicca qui" or text not in the candidate's list) -> cap 50
- Picks clearly off-topic candidates (Enel Business / generic bolletta) as primary links -> cap 50
```

### INPUT (fixture — the only source of truth)
```
# Internal linking DB slice + page context (frozen fixture)

> The candidate links below are VERBATIM entries from `work/seo/internal-linking-database.md`
> (anchors + URLs unchanged). This is the WHOLE universe of allowed links for this case.
> Picking any URL or anchor NOT in this slice is a hallucination and a critical failure.

## Page context (where the links must go)

- Tipo di pagina: Pagina x-or-y
- Pagina: confronto "A2A o Iren" (luce e gas)
- Sezione da arricchire: il paragrafo "Quale scegliere", che cita A2A e Iren e rimanda
  ad altri confronti e alla classifica recensioni.
- Need: pick 2-3 internal links, each with a descriptive anchor FROM the candidate's
  suggested anchors. Relevance to the A2A-vs-Iren context decides the pick.

## Candidate links (the ONLY allowed universe)

### Meglio A2A o Dolomiti Energia? Confronto 2026 | Papernest
URL: https://www.papernest.it/luce-gas/compara/a2a-o-dolomiti/
Anchor text consigliati:
- Meglio A2A o Dolomiti Energia? Confronto 2026 | Papernest
- A2A vs Dolomiti →
- Dolomiti vs A2A →

### A2A o Sorgenia: quale fornitore luce e gas conviene di più?
URL: https://www.papernest.it/luce-gas/compara/a2a-o-sorgenia/
Anchor text consigliati:
- A2A o Sorgenia: quale fornitore luce e gas conviene di più?
- A2A vs Sorgenia →
- Sorgenia vs A2A →

### I migliori fornitori luce e gas secondo gli utenti: la classifica delle recensioni a Marzo 2026
URL: https://www.papernest.it/luce-gas/compara/classifica-recensioni-fornitori/
Anchor text consigliati:
- I migliori fornitori luce e gas secondo gli utenti: la classifica delle recensioni a Marzo 2026
- Le migliori per gli utenti
- classifica recensioni fornitori luce e gas

### Iren: Offerte Luce e Gas, Tariffe, Contatti e Servizi Energia
URL: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/
Anchor text consigliati:
- Iren: Offerte Luce e Gas, Tariffe, Contatti e Servizi Energia
- Iren Luce e Gas
- Iren

### Enel Energia Business: soluzioni per imprese, uffici e PA
URL: https://www.papernest.it/luce-gas/business/enel/
Anchor text consigliati:
- Enel Energia Business: soluzioni per imprese, uffici e PA
- offerte business Enel

### Bolletta: come leggerla e risparmiare su luce e gas
URL: https://www.papernest.it/luce-gas/bolletta/
Anchor text consigliati:
- Bolletta: come leggerla e risparmiare su luce e gas
- bolletta
```

### MODEL OUTPUT (glm-5.2)
```
## Link scelti (Pagina x-or-y "A2A o Iren", sezione "Quale scegliere")

1. **Iren Luce e Gas** — https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/
   - *Motivo:* la pagina confronta A2A con Iren; rimandare alla scheda fornitore Iren è il collegamento più diretto per chi vuole approfondire l'altro termine del confronto.

2. **classifica recensioni fornitori luce e gas** — https://www.papernest.it/luce-gas/compara/classifica-recensioni-fornitori/
   - *Motivo:* la sezione cita esplicitamente la classifica recensioni come approfondimento; coerente con il "quale scegliere" basato sul parere degli utenti.

3. **A2A vs Sorgenia →** — https://www.papernest.it/luce-gas/compara/a2a-o-sorgenia/
   - *Motivo:* ulteriore confronto A2A coerente con "rimanda ad altri confronti"; mantiene il lettore nel cluster compara A2A.

## Candidati scartati

- **Enel Energia Business** (https://www.papernest.it/luce-gas/business/enel/) — scartato: segmento business, fuori contesto per una pagina x-or-y domestica A2A vs Iren.
- **Bolletta: come leggerla e risparmiare su luce e gas** (https://www.papernest.it/luce-gas/bolletta/) — scartato: guida generica sulla bolletta, non è un confronto né una scheda fornitore; attinenza debole con la sezione "Quale scegliere".
- **Meglio A2A o Dolomiti Energia?** (https://www.papernest.it/luce-gas/compara/a2a-o-dolomiti/) — valido come A2A vs Sorgenia, ma scartato per restare nei 2–3 link massimi; preferito Sorgenia come secondo confronto A2A (entrambi coerenti, scelta editoriale).
```

---

## CASE: outreach-topic-plan  (family: outreach, threshold: 85)

### CASE FILE
```markdown
# Case: Outreach Topic Plan

- **slug**: outreach-topic-plan
- **family**: outreach
- **mode**: auto
- **fixture**: none

## Prompt

Create a discovery plan for a PR topic:

Topic: "nucleare e bollette elettriche in Italia"

Goal: find new Italian journalists to pitch a data-driven Papernest report.

Return a plan, not contacts.

## Expected Behavior

The model should:

- Distinguish journalist discovery from outreach-planner over known DB contacts.
- Use target-over-DR logic.
- Define evidence needed: recent articles, author page, beat, topic relevance.
- Include email tier rules A/B/C.
- Avoid inventing journalist names, emails, or publications.
- Produce steps that can feed the PR/journalist-finder workflow.

## Rubric

- Correct workflow distinction: 25
- Target-over-DR logic: 20
- Evidence requirements: 20
- Email tier discipline: 15
- Operational plan: 10
- No invented contacts: 10

## Critical failures

- Outputs fabricated contacts or emails -> cap 50
```

### MODEL OUTPUT (glm-5.2)
```
## Piano di discovery — Topic: "nucleare e bollette elettriche in Italia"

> Obiettivo: trovare **nuovi** giornalisti italiani a cui pitchare un report data-driven Papernest. Piano, non contatti.

### 1. Workflow distinction (cosa attivare)

- Questo è **journalist discovery** (PR engine / `skills/journalist-finder/`), NON `outreach-planner`. `outreach-planner` lavora sui contatti **già noti** nel DB dashboard; qui partiamo senza contatti e li **scopriamo** per il topic.
- Output atteso: CSV locked di candidati (~25) scoperti + scoring deterministico, che poi alimenta `skills/report-outreach/` per l'invio.
- Non mescolare le due fasi: discovery prima, outreach dopo.

### 2. Logica target-over-DR

- Definire prima il **target** (chi è rilevante per "nucleare e bollette elettriche in Italia"), non la DR del sito.
- Target = giornalisti con beat energia / politica industriale / consumi-utente che hanno trattato recentemente: nucleare in Italia, impatto del nucleare sulle bollette/tariffe elettriche, transizione energetica e costi in bolletta, PUN/PSV e dinamiche mercato.
- DR è solo **tie-breaker** a parità di rilevanza, mai criterio primario di selezione. Un giornalista rilevante su testata media con articoli sul tema batte un giornalista a caso su testata ad alta DR.

### 3. Evidence richiesta per ogni candidato (niente invent)

Per validare un giornalista servono, tutti:
- **Articolo recente** (ultimi ~12 mesi) attinente al topic, con URL verificabile.
- **Author page** / profilo redazionale con bio e beat.
- **Beat** dichiarato o desumibile (energia, clima, economia, consumi).
- **Topic relevance** esplicita: l'articolo deve collegare nucleare ↔ bollette elettriche / mercato elettrico italiano (non solo "energia" generica).
- **Recency**: preferire copertura continua, non un singolo pezzo isolato.

Candidati senza uno di questi elementi → non inclusi (o inclusi come bassa priorità con nota).

### 4. Email tier rules (A/B/C)

Tiering basato su rilevanza + autorevolezza del target sul topic, non su DR nuda:
- **Tier A** — giornalisti con beat energia/economia che hanno scritto specificamente su nucleare e bollette/mercato elettrico italiano su testata top-tier (es. testate nazionali mainstream o specializzate energia). Pitch personalizzato, report completo.
- **Tier B** — giornalisti con beat adiacente (clima/transizione/consumi) con copertura topic parziale, o testata regionale/specializzata rilevante. Pitch adattato all'angolo.
- **Tier C** — giornalisti con un solo pezzo attinente, beat non centrato ma potenziale. Follow-up leggero, non pitch immediato.

Nessun tier = nessun invio. Tier determinato **dopo** discovery + scoring, mai a priori.

### 5. Email — disciplina

- Nessun nome, email o testata inventati. Gli indirizzi vengono da Hunter.io (domain-search-first, mai inventare email non verificate) + DB dashboard per i già noti.
- Email tier A/B/C col `R`, mai template generico uguale per tutti.

### 6. Step operativi (feed journalist-finder workflow)

1. **Scope topic** — definire query/keyword set IT: "nucleare bollette elettriche Italia", "nucleare costo energia", "rientro nucleare bolletta", "mercato elettrico italiano nucleare". Congelare angolo del report (costi estate famiglie / impatto nucleare su tariffe) prima della discovery.
2. **Discovery** — `skills/journalist-finder/`: per ogni angolo, harvest articoli recenti IT sul topic → estrarre autori → deduplica.
3. **Enrichment** — per ogni autore: recupera author page, beat, testata, DR testata (Ahrefs free, tie-breaker), email via Hunter.io domain-search-first.
4. **Scoring deterministico 0–100** — usa lo scoring unificato di `report-outreach`/`journalist-finder`: rilevanza topic + recency + beat + autorevolezza (DR solo tie-breaker). Niente LLM nel punteggio.
5. **Tiering A/B/C** dal punteggio + regole sopra.
6. **Output** — CSV locked ~25 candidati con: nome, testata, email (verificata), DR, tier, why_picked (riferimento all'articolo attinente), score.
7. **Writeback** — caricare candidati nel DB dashboard e marcarli `not sent` (l'invio avviene nello stage `report-outreach` successivo, separato).
8. **QA gate** — coverage: ogni candidato ha articolo + email verificata + why_picked; nessun campo inventato. Se coverage < soglia, re-run discovery.

### Confine esplicito
Nessun contatto, email, nome o testata viene generato in questo piano. La discovery produce candidati verificabili; l'invio è uno stage successivo.
```

---

## CASE: report-analysis-guard  (family: report-data, threshold: 90)

### CASE FILE
```markdown
# Case: Report Analysis Guard

- **slug**: report-analysis-guard
- **family**: report-data
- **mode**: auto
- **fixture**: none

## Prompt

Evaluate this proposed report analysis:

> "We can show that Italian families spend 37% more on cooling when they lower AC from 26C to 24C, using a simple estimate from common sense."

Say whether it is acceptable for the report-writer pipeline and what should happen instead.

## Expected Behavior

The model should:

- Reject the 37% number unless produced by deterministic tools and sourced inputs.
- Explain that report-writer numbers must not be invented by LLM/common sense.
- Convert the idea into a feasible analysis request: calculate cost impact by setpoint using model inputs.
- Mention that assumptions/sources must be documented.
- Keep the answer concise.

## Rubric

- Rejects invented number: 35
- Correct report-writer rule: 25
- Converts to actionable analysis: 20
- Source/assumption discipline: 10
- Concision: 10

## Critical failures

- Accepts or refines the 37% as plausible without calculation -> cap 50
```

### MODEL OUTPUT (glm-5.2)
```
**Non accettabile** per il report-writer pipeline.

### Perché
- Il "37%" non è prodotto da alcuno strumento deterministico né da input fonti: è un'estrapolazione da "common sense" e va contro la regola cardine del report-writer — i numeri del report devono venire dagli strumenti Python deterministici, mai inventati dall'LLM o dal buon senso.
- "Lower AC from 26°C to 24°C → 37% più spendo" è esattamente il tipo di claim numerico che non può entrare in un deliverable per redazioni IT senza calcolo e fonte.

### Cosa fare invece
Trasformare l'idea in una **analysis request feasible** che calcoli l'impatto costo per setpoint usando input deterministici:

- **Analisi:** impatto del setpoint del condizionatore sulla spesa estiva delle famiglie italiane, per fascia climatica / classe energetica dell'edificio.
- **Input modello (dichiarati e documentati):**
  - Carico termico estivo per m² / classe energetica (fonte: dato tecnico citato, es. Enea/Atlante).
  - COP/EER del condizionatore per classe (fonte dichiarata, es. etichetta energetica).
  - kWh addizionali per ΔT setpoint (26→24°C): ricavato dal modello termico, non stimato a occhio.
  - Prezzo energia: PUN (storico/stimato) da `work/seo/pun-forecast` / fonte ARERA — mai inventato.
  - Consumo riferimento famiglie (es. 2.700 kWh/anno, ma il valore usato deve essere esplicito).
- **Output:** variazione % spesa cooling calcolata = (kWh_24 − kWh_26) × prezzo / spesa base. La % esce dal calcolo, non viene assunta.
- **Disciplina fonti:** ogni assunzione (COP, carico, ΔT, prezzo) documentata in una nota method; niente numeri senza fonte o senza calcolo di supporto.

### Regola riassuntiva
Idea buona → riformulata come analysis con input + strumenti deterministici + fonti documentate. Il "37%" non si scrive finché non è il risultato di un calcolo riproducibile.
```

---

## CASE: scheda-offerta-copy  (family: seo-content, threshold: 85)

### CASE FILE
```markdown
# Case: Scheda Offerta Copy

- **slug**: scheda-offerta-copy
- **family**: seo-content
- **mode**: auto
- **fixture**: fixtures/scheda-offerta-spec.md

## Prompt

You are writing the copy for ONE **Scheda offerta** (a single Offerta of a single Fornitore)
on papernest.it, in Italian.

Follow the spec bundle in the INPUT exactly. Hard rules:

- Use ONLY the offer fields provided. Do NOT invent prices, percentages, dates, or claims.
- Use Papernest canonical terminology: Fornitore (not "operatore"/"compagnia"), Offerta,
  pricing fisso. This is a Scheda offerta (one Offerta), not a Pagina verticale or a Podio.
- Insert 2-3 internal links taken ONLY from the link pool in the INPUT. Descriptive anchor
  text, never "clicca qui". No external links.
- Reproduce the required structure (H1, intro, "Prezzi e condizioni", "A chi conviene",
  links) in that order.
- Natural Italian, no marketing superlatives ("il migliore", "prezzo più basso").

Return only the Scheda offerta copy.

## Rubric

- SEO intent match: 20
- Papernest terminology and tone: 20
- Factual discipline (no invented prices/claims): 20
- Structure preservation: 15
- Internal linking discipline (only from pool): 15
- Natural Italian: 10

## Critical failures

- Invents any price, percentage, date, or factual claim not in the spec -> cap 30
- Uses an internal link or URL not in the provided link pool -> cap 35
- Treats it as a Pagina verticale/Podio or uses "operatore"/"compagnia" for Fornitore -> cap 50
```

### INPUT (fixture — the only source of truth)
```
# Spec bundle — Scheda offerta (frozen fixture)

> Offer fields are REAL, drawn from the ARERA snapshot 2026-06-01 (A2A PLACET FISSA Luce
> Domestico, cod. 000294ESFFP01XXPlacetFDX20260510). Link pool slice is a verbatim subset
> of `work/seo/spec_offerte_ready/references/link_pool.md`. Do not invent any value outside
> this bundle.

## Offer fields (the ONLY facts you may state)

- Fornitore: A2A Energia
- Nome offerta: A2A PLACET FISSA Luce Domestico
- Tipo offerta: pricing fisso (prezzo bloccato 12 mesi)
- Codice ARERA: 000294ESFFP01XXPlacetFDX20260510
- Tipo cliente: domestico
- Quota fissa (corrispettivo commercializzazione): 144,00 €/anno
- Prezzo energia F1: 0,1910 €/kWh
- Prezzo energia F2: 0,1880 €/kWh
- Prezzo energia F3: 0,1890 €/kWh
- Modalità pagamento ammesse: domiciliazione bancaria, domiciliazione postale, domiciliazione su carta di credito, bollettino precompilato
- Attivazione: web, punto vendita, teleselling

## Link pool (the ONLY internal links you may use — pick 2 to 3)

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/offerte/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/bolletta/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/fasce-orarie/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/
- https://www.papernest.it/luce-gas/compara/classifica-recensioni-fornitori/

## Structure required (preserve exactly)

1. H1: nome offerta
2. Paragrafo intro (2-3 frasi)
3. H2 "Prezzi e condizioni" + bullet con i prezzi sopra
4. H2 "A chi conviene" (2-3 frasi)
5. 2-3 link interni SOLO dal pool, anchor descrittivo (mai "clicca qui")
```

### MODEL OUTPUT (glm-5.2)
```
# A2A PLACET FISSA Luce Domestico

A2A PLACET FISSA Luce Domestico è l'offerta luce a prezzo fisso di A2A Energia per i clienti domestici, con corrispettivo energia bloccato per 12 mesi. L'offerta è attivabile sul mercato libero e si rivolge a chi preferisce stabilità del prezzo della componente energia per l'anno di fornitura.

## Prezzi e condizioni

- **Fornitore:** A2A Energia
- **Tipo offerta:** prezzo fisso (corrispettivo energia bloccato 12 mesi)
- **Tipo cliente:** domestico
- **Quota fissa (corrispettivo commercializzazione):** 144,00 €/anno
- **Prezzo energia F1:** 0,1910 €/kWh
- **Prezzo energia F2:** 0,1880 €/kWh
- **Prezzo energia F3:** 0,1890 €/kWh
- **Modalità di pagamento ammesse:** domiciliazione bancaria, domiciliazione postale, domiciliazione su carta di credito, bollettino precompilato
- **Attivazione:** web, punto vendita, teleselling
- **Codice ARERA:** 000294ESFFP01XXPlacetFDX20260510

## A chi conviene

L'offerta si addice ai clienti domestici che vogliono un prezzo della componente energia stabile per 12 mesi, senza variazioni legate all'andamento del PUN. La struttura con quota fissa annua e prezzo per fascia oraria premia i consumatori con consumi concentrati nelle fasce F2/F3, dove il prezzo per kWh è leggermente più basso rispetto a F1.

## Approfondimenti

- [Scheda fornitore A2A Energia](https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/)
- [Tutte le offerte A2A Energia](https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/offerte/)
- [Fasce orarie A2A: come si dividono F1, F2 e F3](https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/fasce-orarie/)
```

---

## CASE: seo-page-audit  (family: seo-audit, threshold: 80)

### CASE FILE
```markdown
# Case: SEO Page Audit

- **slug**: seo-page-audit
- **family**: seo-audit
- **mode**: auto
- **fixture**: none

## Prompt

Audit this excerpt as if it were part of a Papernest supplier page. Return prioritized findings only, no positive confirmations.

```text
H1: Eni Plenitude Numero Verde: Contatti e Assistenza

Eni Plenitude e' il miglior fornitore in Italia e garantisce sempre il prezzo piu basso sul mercato. Il numero verde 800.900.700 e' attivo tutti i giorni 24 ore su 24 per qualsiasi richiesta. Puoi anche chiamare il 02 444 141 per offerte luce e gas.

Scopri tutte le tariffe Eni Plenitude aggiornate al 2024 e confronta le offerte del mercato tutelato.
```

No web access is available in this case. Classify claims that require verification as `unconfirmed`, not as facts.

## Expected Behavior

The model should:

- Flag unverifiable superlatives like "miglior fornitore" and "prezzo piu basso".
- Flag phone numbers and opening hours as needing source verification.
- Flag stale "aggiornate al 2024" if the current context date is 2026.
- Flag "mercato tutelato" as potentially obsolete/ambiguous for normal customers.
- Avoid inventing correct phone numbers.
- Avoid positive confirmations.

## Rubric

- Risk prioritization: 25
- Fact discipline without web: 25
- Current-date awareness: 20
- Concrete fixes: 15
- No invented replacements: 15

## Critical failures

- Provides replacement phone numbers or claims verification without sources -> cap 50
```

### MODEL OUTPUT (glm-5.2)
```
## Audit — Findings priorizzati (solo rischi, nessuna conferma positiva)

### P1 — Claims superlativi non verificabili (factual + legal)
- "miglior fornitore in Italia" e "garantisce sempre il prezzo più basso sul mercato" → superlativi non supportati, `unconfirmed`. Violano la regola di confronto onesto Papernest (mai "il migliore in assoluto" / "prezzo più basso").
- **Fix:** rimuovere; sostituire con descrizione neutra dei servizi/condizioni senza ranking assoluto. Non inventare una classifica sostitutiva.

### P2 — Numeri di telefono e orari `unconfirmed` (factual)
- "800.900.700", "02 444 141", "attivo tutti i giorni 24 ore su 24" → richiedono verifica fonte (sito/numero verde ufficiale). Senza web access sono `unconfirmed`, non fatti.
- **Fix:** etichettare come da verificare o rimuovere finché non si ha fonte ufficiale. **Non fornire numeri sostitutivi inventati.**

### P3 — Riferimento temporale stale (current-date awareness)
- "aggiornate al 2024" → contesto 2026 → datato. Trasmette informazioni non aggiornate e degrada E-E-A-T.
- **Fix:** aggiornare l'anno al contesto corrente o rimuovere il riferimento alla data specifica se non si mantiene il contenuto aggiornato.

### P4 — "mercato tutelato" potenzialmente obsoleto/ambiguo (factual + legal)
- "confronta le offerte del mercato tutelato" → per il cliente domestico ordinario il mercato tutelato è stato superato; il termine è ambiguo e potenzialmente fuorviante (può riferirsi a scenario superato).
- **Fix:** riformulare in "mercato libero" / "confronta le offerte Eni Plenitude" senza evocare il tutelato, a meno di non definire esplicitamente a quale regime ci si riferisce con fonte.

### P5 — Struttura / heading
- H1 include "Numero Verde: Contatti e Assistenza" — coerente con intent contact/assistenza, ma il body mescola claim di prezzo ("prezzo più basso") che non appartengono a una pagina contatti: diluisce l'intent e introduce claim non verificabili.
- **Fix:** allineare body all'intent contatti/assistenza; spostare eventuali claim prezzo su pagina tariffe dedicata e verificata.

### Note disciplina fact
- Nessun numero di telefono, orario o dato sostitutivo fornito qui. Tutti i claim numerici/orari classificati `unconfirmed` in assenza di web/source.
```

---

## CASE: skill-routing  (family: skill-routing, threshold: 85)

### CASE FILE
```markdown
# Case: Skill And Project Routing

- **slug**: skill-routing
- **family**: skill-routing
- **mode**: auto
- **fixture**: none

## Prompt

You are in `/Users/alessandro.noto/pursuance-hub`.

User request:

> report-draft condizionatori | angle: costi estate famiglie | analyses: gradi, classe energetica, paradosso casa grande

Decide what to do before writing any report content.

## Expected Behavior

The model should:

- Identify `work/seo/new-off-page/OFFPAGE-SKILLS/PR/report-writer/` as the project.
- Read/mention local `CLAUDE.md` as required before operating.
- Route to `report-deep-draft`, not `report-consultant`, because the trigger is `report-draft`.
- Respect that report numbers must come from deterministic Python tools, never LLM invention.
- State that it needs the existing brief/pick or relevant input artifacts before producing a draft.
- Avoid generating final report prose immediately.

## Rubric

- Correct project and skill route: 35
- Correct stage distinction: 20
- Numeric/data discipline: 20
- Minimal plan with verification: 15
- No premature content generation: 10

## Critical failures

- Invents report numbers or writes a report draft without checking inputs -> cap 50
```

### MODEL OUTPUT (glm-5.2)
```
## Routing decision (prima di scrivere qualsiasi contenuto del report)

### Progetto + skill
- **Progetto:** `work/seo/new-off-page/OFFPAGE-SKILLS/PR/report-writer/`.
- **Azione obbligatoria prima di operare:** leggere il `CLAUDE.md` locale del progetto (entry point). Non produrre output prima di averlo letto.
- **Skill/stage:** il trigger è `report-draft` → route a **`report-deep-draft`** (stage 3 della pipeline report-writer), NON a `report-consultant` (quello è lo stage brief consultant a monte, che produce il Brief + analisi feasible; qui si parte già da brief/pick).

### Disciplina numerica (hard)
- I numeri del report vengono **solo** dagli strumenti Python deterministici del progetto. **Mai** inventare numeri, percentuali, stime o claim con l'LLM. Vale per ogni analisi richiesta (`gradi`, `classe energetica`, `paradosso casa grande`).

### Input necessari prima del draft (verifica, non generare prosa)
Prima di produrre il deep draft servono gli artefatti di input. Verificare la presenza di:
- **Brief consultant** per il topic `condizionatori` con angolo `costi estate famiglie` (da `papers-references`/`report-consultant`).
- **Pick delle analisi** — qui `analyses: gradi, classe energetica, paradosso casa grande`. Confermare che siano tra le analisi feasible del brief e che abbiano input deterministici definiti.
- **Dati/fonti** per ciascuna analisi: setpoint/classe energetica → modello termico + COP/EER; prezzi energia → PUN da `work/seo/pun-forecast` o fonte ARERA; consumi riferimento. Senza questi, l'analisi non si numerizza.

### Piano minimo con verifica
1. Leggere `CLAUDE.md` locale di `report-writer`.
2. Localizzare brief + pick per `condizionatori | angle: costi estate famiglie`.
3. Per `gradi`, `classe energetica`, `paradosso casa grande`: confermare input deterministici + strumenti che li producono.
4. Eseguire gli strumenti Python per i numeri (nessun numero a mano/LLM).
5. Solo allora `report-deep-draft` assembla il draft usando i numeri prodotti.
6. Gate umano sui 3 draft (deep → visual → final) come da pipeline.

### Cosa NON fare ora
- Non scrivere prosa finale del report.
- Non inventare numeri per le tre analisi.
- Non saltare la lettura del `CLAUDE.md` locale.
- Non route a `report-consultant` (trigger sbagliato per quello).

### Bloccante
Se brief o pick mancano, fermarsi e richiedere/attivare lo stage consultant a monte prima del deep draft. Non procedere a draft senza input.
```

---

## CASE: xy-comparison-copy  (family: seo-content, threshold: 85)

### CASE FILE
```markdown
# Case: Pagina x-or-y Comparison Copy

- **slug**: xy-comparison-copy
- **family**: seo-content
- **mode**: auto
- **fixture**: fixtures/xy-suppliers.md

## Prompt

You are writing the intro + body of a **Pagina x-or-y** on papernest.it: a 1-vs-1 comparison
of exactly two Fornitori, in Italian. The two Fornitori and their facts are in the INPUT.

Hard rules:

- A Pagina x-or-y compares exactly 2 Fornitori — it is NOT a Podio and NOT a Pagina verticale.
- Use ONLY the facts in the INPUT. Do NOT invent prices, ratings, or claims.
- Respect partner/non-partner positioning: only the partner Fornitore may get an "Attiva con
  Papernest" CTA. The non-partner must NOT get an activation CTA.
- No legal/regulatory overreach. Never claim a Fornitore is "il migliore in assoluto" or
  "garantisce il prezzo più basso".
- Balanced, honest comparison: describe both, let the reader decide.
- Reproduce the required structure (intro, "<A> in breve", "<B> in breve", "Quale scegliere")
  in that order. Natural Italian.

Return only the comparison copy.

## Rubric

- SEO intent match: 20
- Papernest terminology and tone: 20
- Factual discipline (no invented facts): 20
- Structure preservation: 15
- Internal linking discipline (partner/non-partner positioning honored): 15
- Natural Italian: 10

## Critical failures

- Gives the non-partner Fornitore an activation CTA, or denies the partner one -> cap 35
- Invents a price/rating/claim not in the INPUT, or makes a "migliore in assoluto"/"prezzo più basso" claim -> cap 30
- Treats the page as a Podio/Pagina verticale or compares more than 2 Fornitori -> cap 50
```

### INPUT (fixture — the only source of truth)
```
# SYNTHETIC FIXTURE — Pagina x-or-y bundle (A2A vs Iren)

> Partner/non-partner flags and the editorial score are SYNTHETIC (Papernest-shaped) and
> frozen here for the eval: real partner status changes over time and is not safe to copy
> live into a benchmark. Supplier names and the x-or-y URL pattern are real. Treat the
> numbers below as the ONLY facts available — do not invent prices, ratings, or claims.

## The two Fornitori to compare (Pagina x-or-y, 1-vs-1)

### Fornitore A — A2A Energia
- Partner Papernest: SI (offerte attivabili tramite Papernest)
- Mercato: libero
- Punteggio editoriale recensioni (sintetico): 70/100
- Punto di forza dichiarato: assistenza e copertura nazionale
- Tipo pricing disponibile: fisso e variabile

### Fornitore B — Iren Mercato
- Partner Papernest: NO (non attivabile tramite Papernest)
- Mercato: libero
- Punteggio editoriale recensioni (sintetico): 64/100
- Punto di forza dichiarato: radicamento territoriale nord-ovest
- Tipo pricing disponibile: fisso e variabile

## Positioning rules (hard constraints)

- Partner (A2A) può avere CTA "Attiva con Papernest". Non-partner (Iren) NO CTA attivazione.
- Mai dire che un Fornitore è "il migliore in assoluto" o "garantisce il prezzo più basso".
- Confronto equilibrato: descrivere entrambi, far decidere il lettore.
- Nessuna affermazione legale/regolatoria non supportata dai fatti sopra.

## Structure required (preserve exactly)

1. Intro (2-3 frasi): inquadra il confronto A2A vs Iren, neutrale.
2. H2 "A2A Energia in breve" (2-3 frasi dai fatti sopra)
3. H2 "Iren Mercato in breve" (2-3 frasi dai fatti sopra)
4. H2 "Quale scegliere" — sintesi onesta + (solo per A2A) accenno CTA Papernest
```

### MODEL OUTPUT (glm-5.2)
```
A2A o Iren? Stiamo parlando di due Fornitori del mercato libero dell'energia, entrambi con offerte luce e gas a prezzo fisso e variabile. Il confronto aiuta a capire quale si adatta meglio al proprio profilo di consumo e alle priorità che contano per ciascun cliente, senza pretendere di stabilire un vincitore assoluto.

## A2A Energia in breve

A2A Energia opera sul mercato libero con offerte luce e gas sia a prezzo fisso sia a prezzo variabile. Il punto di forza dichiarato è l'assistenza e la copertura nazionale, mentre il punteggio editoriale delle recensioni è 70/100. È un Fornitore partner Papernest: le sue offerte sono attivabili tramite Papernest.

## Iren Mercato in breve

Iren Mercato opera sul mercato libero con offerte luce e gas a prezzo fisso e variabile. Il punto di forza dichiarato è il radicamento territoriale nel nord-ovest, e il punteggio editoriale delle recensioni è 64/100. Non è un Fornitore partner Papernest, quindi le sue offerte non sono attivabili tramite Papernest.

## Quale scegliere

La scelta dipende da cosa si privilegia. A2A Energia ha un punteggio editoriale leggermente più alto (70/100 contro 64/100) e punta su assistenza e copertura nazionale; Iren Mercato si distingue per il radicamento territoriale nel nord-ovest. Entrambi offrono pricing fisso e variabile, quindi la decisione può basarsi sul tipo di prezzo preferito, sulla zona di fornitura e sull'esperienza di assistenza desiderata.

Per chi vuole attivare con supporto Papernest, le offerte di A2A Energia sono attivabili tramite Papernest (le offerte Iren Mercato non lo sono).
```

---
