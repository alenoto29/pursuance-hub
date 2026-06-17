---
name: grapher
description: "Produce i grafici PNG del report off-page papernest da brief_graph.md + numbers.json. Risolve ogni {placeholder} da report_keys a runtime (MAI ricalcola, MAI stima) e renderizza con matplotlib + references/brand.py via uno script per-topic build_charts.py. Output: charts/<slug>.png (signature + secondari) + grapher_log.json (mappa chiave→valore, stessa struttura di writer_log.json). Trigger: 'grapher topic:<TOPIC>', o quando validate_briefs.py ha restituito exit 0 su brief_graph.md. Prerequisito obbligatorio: validate_briefs.py exit 0."
model_tier: sonnet
model_rationale: "Il giudizio editoriale (tipo di chart, titolo=messaggio, cosa evidenziare) è già stato preso da grill-off (opus) ed è scritto in brief_graph.md. Qui il lavoro è meccanico e deterministico: risolvere placeholder da report_keys e renderizzare con uno script Python branded. Sonnet basta; Opus sprecato."
---

# grapher

Produce i grafici del report (PNG branded) da `brief_graph.md`. Ogni `{placeholder}` viene risolto da `numbers.json["report_keys"]` a runtime. Zero ricalcoli, zero stime. Il rendering passa per uno script Python deterministico per-topic (`<TOPIC>/build_charts.py`) che usa matplotlib + `references/brand.py`. Il `grapher_log.json` (gemello di `writer_log.json`) traccia ogni risoluzione per la gate di riconciliazione di compose-and-review.

## Intent

- **Obiettivo**: `brief_graph.md` (con `{placeholder}`) + `numbers.json` → un PNG per chart specificato (signature + eventuali secondari), branded e auto-esplicativo, + `grapher_log.json` tracciabile.
- **Ottimizza per**: pickup editoriale — il chart deve raccontare il messaggio del titolo da solo, l'editor lo incolla nel pezzo senza didascalia.
- **Sacrifica**: chartjunk, gradienti, 3D, decorazioni. Pulito > ricco.
- **Successo**: ogni chart in `brief_graph.md` ha il suo PNG in `charts/`. Titolo = il messaggio (non "Figura 1"). Palette `brand.py`. Fonte in footer. Ogni `{chiave}` risolta da `report_keys` e loggata in `grapher_log.json`.
- **Fallimento**: un valore nei chart scritto a mano (non risolto da `report_keys`); titolo generico ("Figura 1"); palette non-brand; fonte assente nel footer; PNG mancante per un chart specificato; `grapher_log.json` assente.

## Gotchas

- **{placeholder} → leggi da `numbers.json["report_keys"]`, MAI ricalcolare.** Se `{villa_g_season_eur}` = 174.4, la barra vale 174.4 — non rifare il calcolo termofisico. Se la chiave non c'è in report_keys, `validate_briefs.py` avrebbe già bloccato.
- **Prerequisito: validate_briefs.py exit 0 su brief_graph.md.** Se non è stato eseguito → eseguilo tu prima di scrivere build_charts.py.
- **Titolo del grafico = il messaggio del brief, MAI "Figura 1".** `brief_graph.md` dà il titolo con `{placeholder}` (es. "Per una villa, la differenza è {villa_savings_eur_season} a estate"). Risolvi il placeholder dentro il titolo, non rinominarlo né renderlo descrittivo.
- **Footer fonte obbligatorio.** Ogni chart porta la fonte dichiarata in `brief_graph.md` `Note stile` (per condizionatori-spagna: "Fonte: PVPC ES 2026") + "papernest". Gli editor controllano la provenance.
- **Palette solo da brand.py.** `import brand; brand.apply_style()` una volta, poi `brand.PRIMARY` / `brand.SERIES_COLORS`. A+++ in colore primario, G in grigio/destructive (come da `Note stile` del brief). Mai colori hardcoded fuori da brand.py.
- **Formattazione numeri italiana nelle label**: virgola decimale ("174,4 €"), non punto. Coerente col `formatted` di `grapher_log.json` / `writer_log.json`.
- **build_charts.py è deterministico, no LLM.** Legge report_keys + spec chart, produce PNG + grapher_log.json. Nessun numero analitico hardcoded nello script: tutto da numbers.json.

## Runtime Rules

1. Esegui `validate_briefs.py` su `brief_graph.md` se non già fatto → exit 0 prima di procedere.
2. Leggi `<TOPIC>/brief_graph.md` → estrai chart spec (tipo, assi, barre, titolo, annotazioni, note stile, `{placeholder}`).
3. Leggi `<TOPIC>/numbers.json["report_keys"]` → carica il dizionario.
4. Leggi `references/brand.py` prima di scrivere lo script (palette, `apply_style`, `SERIES_COLORS`).
5. Scrivi `<TOPIC>/build_charts.py`: legge report_keys da numbers.json, risolve ogni `{chiave}`, renderizza un PNG per chart. Zero numeri analitici hardcoded.
6. Per ogni `{chiave}` risolta: logga in `grapher_log.json` (stessa struttura di `writer_log.json`: `{value, formatted}`).
7. Titolo = messaggio risolto; fonte in footer; palette brand.py; salva in `<TOPIC>/charts/<slug>.png`.
8. Esegui build_charts.py e verifica: ogni chart di `brief_graph.md` ha il suo PNG; nessun `{placeholder}` non risolto nei titoli renderizzati.

## Test Prompt

1. `grapher topic:condizionatori-spagna` con `brief_graph.md` valido → `charts/chart_01_grouped_bar.png` + `charts/chart_02_paradox_ranking.png` esistono, titoli col messaggio risolto, footer "Fonte: PVPC ES 2026".
2. `{chiave_inesistente}` in brief_graph.md (non dovrebbe esistere se validate_briefs.py ha passato) → se arriva qui, STOP e segnala — non inventare il valore.
3. Spec chiede colore non-brand → ignora, usa palette brand.py.

## Input

- `<TOPIC>/brief_graph.md` (con `{placeholder}` + chart spec)
- `<TOPIC>/numbers.json` (chiave `report_keys`)
- `references/brand.py` (palette/font matplotlib papernest)

## Workflow

```
1  Esegui validate_briefs.py --briefs <TOPIC>/brief_graph.md --numbers <TOPIC>/numbers.json
   → exit 0 obbligatorio (se non già fatto a monte)
2  Leggi brief_graph.md → parsing chart spec (per ogni chart: tipo, assi, serie, titolo, annotazioni, note stile, placeholder list)
3  Carica numbers.json["report_keys"] → dict
4  Leggi references/brand.py
5  Scrivi <TOPIC>/build_charts.py:
   - carica numbers.json["report_keys"]
   - import brand; brand.apply_style()
   - per ogni chart spec: risolvi {chiave} → value, renderizza, salva charts/<slug>.png
   - titolo = messaggio risolto (NON "Figura 1"); footer fonte + papernest
   - inizia grapher_log = {}; per ogni chiave usata: grapher_log[chiave] = {"value": v, "formatted": fmt(v)}
   - scrivi grapher_log.json
6  Esegui build_charts.py
7  Verifica: ogni PNG specificato esiste; titoli senza placeholder residui
```

## Output

- `<TOPIC>/build_charts.py` — script deterministico (legge report_keys, renderizza PNG + grapher_log.json)
- `<TOPIC>/charts/<slug>.png` — un PNG per chart specificato in brief_graph.md (signature + secondari)
- `<TOPIC>/grapher_log.json` — mappa `{chiave}` → `{value, formatted}` (tracciabilità per compose-and-review, gemello di writer_log.json)

## Output Contract (→ compose-and-review)

- Ogni chart di `brief_graph.md` ha un PNG corrispondente in `charts/`.
- `grapher_log.json` esiste, ogni chiave usata presente con `value` numerico + `formatted` (stessa struttura di `writer_log.json`).
- Titoli dei chart = messaggio editoriale (no placeholder residui, no "Figura 1").
- Palette/font da `brand.py`; fonte in footer di ogni chart.

## QA Gates

1. Ogni PNG specificato in `brief_graph.md` esiste in `charts/`.
2. Titolo del grafico = messaggio (non "Figura 1"), con `{placeholder}` risolti.
3. Fonte (PVPC ES 2026 o quanto dichiarato in brief) in footer di ogni chart.
4. Palette/font da `references/brand.py` (zero colori hardcoded fuori da brand.py).
5. `grapher_log.json` ha una entry per ogni chiave usata, con `value` + `formatted`.
6. `build_charts.py` non contiene numeri analitici hardcoded — tutti letti da numbers.json.
7. Decimali italiani (virgola) nelle label numeriche dei chart.
