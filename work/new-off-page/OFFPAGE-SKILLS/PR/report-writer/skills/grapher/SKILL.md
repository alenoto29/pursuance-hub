---
name: grapher
description: "Produce il portfolio chart del report off-page da brief_graph.md + numbers.json. Risolve ogni {placeholder} da report_keys, genera PNG branded via tools/charts.py + sidecar JSON tracciabili. Trigger: 'grapher topic:<TOPIC>', o in parallelo a writer dopo validate_briefs.py exit 0 su brief_graph.md. Prerequisito obbligatorio: validate_briefs.py exit 0 su brief_graph.md."
model_tier: sonnet
model_rationale: "Chart spec è strutturale (quale tipo di grafico, quali assi, quale messaggio nel titolo) — giudizio editoriale limitato. charts.py deterministico rende i dati; Sonnet specifica solo la struttura. Opus solo se la chart spec richiede decisioni editoriali complesse."
---

# grapher

Produce i grafici del report da `brief_graph.md`. Ogni dato viene da `numbers.json["report_keys"]`. Zero valori hardcoded o ricalcolati. Sidecar JSON obbligatorio per la gate di riconciliazione di compose-and-review.

## Intent

- **Obiettivo**: `brief_graph.md` + `numbers.json` → portfolio PNG branded + sidecar JSON tracciabili.
- **Ottimizza per**: chiarezza visiva — un editor guarda 5 secondi e capisce il messaggio senza leggere il testo.
- **Sacrifica**: decorazione. Un grafico auto-esplicativo batte dieci grafici elaborati.
- **Successo**: ogni PNG ha titolo = messaggio (non "Figura 1"), fonte in footer, dati dal sidecar JSON. compose-and-review può riconciliare ogni valore del PNG con `report_keys`.
- **Fallimento**: un valore hardcoded nel chart spec; sidecar JSON mancante; titolo descrittivo invece di assertivo.

## Gotchas

- **Dati SOLO da `numbers.json["report_keys"]`.** Non ricalcolare, non stimare, non usare dati dal brief_graph direttamente come valori. I `{placeholder}` nel brief sono istruzioni (quale chiave usare), non i dati stessi.
- **Prerequisito: validate_briefs.py exit 0 su brief_graph.md.** Se manca → eseguilo prima.
- **Sidecar JSON obbligatorio.** `charts/<id>.json` deve contenere i dati esatti di ogni punto del grafico, con le chiavi `report_keys` corrispondenti. compose-and-review usa questo file per la riconciliazione — se manca, la gate di riconciliazione non può verificare.
- **Titolo grafico = il messaggio, non la descrizione.** "La villa G consuma 14,2× il monolocale A+++" è un titolo. "Confronto consumi per tipo abitazione" non lo è.
- **Max 3 grafici per report.** Più grafici = più tempo composizione, meno chiarezza nel docx. Se il brief ne specifica di più, chiedi quale eliminare.
- **Branded obbligatorio.** Usa `tools/charts.py` con `references/brand.py` (palette/font papernest). Zero matplotlib default colors.

## Runtime Rules

1. Leggi `<TOPIC>/brief_graph.md` → parsing chart spec (tipo, assi, {placeholder}, messaggio titolo).
2. Leggi `<TOPIC>/numbers.json["report_keys"]` → carica dict.
3. Per ogni chart spec:
   a. Risolvi `{placeholder}` → valori da `report_keys`.
   b. Costruisci series/labels da quei valori.
   c. Chiama `tools/charts.py` con spec + brand — NON usare matplotlib direttamente.
   d. Salva PNG in `<TOPIC>/charts/<id>.png`.
   e. Salva sidecar JSON `<TOPIC>/charts/<id>.json` con struttura `{labels, values, report_keys_used, chart_type, title}`.
4. Verifica ogni PNG: titolo assertivo, fonte in footer, leggibile a 800px.
5. Output finale: `<TOPIC>/charts/` con N PNG + N JSON.

## Test Prompt

1. `grapher topic:condizionatori-spagna` con `brief_graph.md` valido (bar chart comparativo stagione_eur per combo) → `charts/01_season_eur.png` branded + `charts/01_season_eur.json` con `report_keys_used: ["villa_g_season_eur", "villa_appp_season_eur", ...]`.
2. Chart spec con `{chiave_inesistente}` → STOP (validate_briefs.py avrebbe già bloccato; se arriva qui segnalare).
3. Titolo descrittivo nel brief → Opus propone titolo assertivo prima di renderare.

## Input

- `<TOPIC>/brief_graph.md` (chart spec con `{placeholder}`)
- `<TOPIC>/numbers.json` (chiave `report_keys`)
- `tools/charts.py` + `references/brand.py`

## Workflow

```
1  Leggi brief_graph.md → lista chart spec [{id, type, x_key, y_keys, title_template, notes}]
2  Carica numbers.json["report_keys"] → dict
3  Per ogni spec:
   a  Risolvi {placeholder}: x_data = [report_keys[k] for k in x_keys]; y_data = ...
   b  Costruisci sidecar = {
        "chart_id": id,
        "chart_type": type,
        "title": title_template (con valori risolti),
        "labels": [...],
        "values": [...],
        "report_keys_used": [lista chiavi usate],
        "source": "numbers.json report_keys"
      }
   c  Chiama tools/charts.render_chart(spec={...}, out="<TOPIC>/charts/<id>.png",
        brand=references/brand.py, sidecar_path="<TOPIC>/charts/<id>.json")
   d  Salva charts/<id>.json
4  Verifica ogni PNG:
   - Titolo = messaggio assertivo (non descrittivo)
   - Fonte in footer ("Fonte: papernest elaborazione dati open")
   - Leggibile (font size adeguato, non troppo affollato)
5  Log: lista chart prodotti + chiavi usate
```

## Output

- `<TOPIC>/charts/<id>.png` — PNG branded per ogni chart
- `<TOPIC>/charts/<id>.json` — sidecar dati (obbligatorio per compose-and-review)

## Output Contract (→ compose-and-review)

- Ogni PNG ha un corrispondente `.json` sidecar.
- Ogni sidecar ha `report_keys_used`: lista delle chiavi di `report_keys` usate.
- Titoli assertivi (il giudice di compose-and-review può verificare il messaggio).
- Zero dati non tracciabili a `report_keys`.

## QA Gates

1. Per ogni PNG: esiste il sidecar JSON corrispondente.
2. Ogni `report_keys_used` nel sidecar: ogni chiave esiste in `numbers.json["report_keys"]`.
3. Titolo grafico assertivo (non "Figura X", non solo descrittivo).
4. Fonte in footer di ogni grafico.
5. Palette da `references/brand.py` (no matplotlib default).
6. Max 3 grafici totali (segnalare se brief ne specifica di più).
