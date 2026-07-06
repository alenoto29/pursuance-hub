---
name: report-visual-draft
description: "Stage 4 della pipeline report off-page. Consuma draft1.docx + feedback/draft1.md, applica il feedback, aggiunge grafici matplotlib branded (SOLO da numeri già calcolati allo stage 3) embeddati, passa il gate italian-proofreader, e produce draft2.docx + appendice domande/commenti aggiornata. Usare quando Alessandro scrive 'secondo draft report', 'aggiungi grafici al report', 'stage 4 report'. NON introdurre numeri nuovi non calcolati."
model_tier: opus-xhigh
model_rationale: "Opus applica il feedback editoriale + decide quali analisi meritano un grafico e di che tipo (giudizio non delegabile). I grafici sono renderizzati da charts.py deterministico su numeri già calcolati: nessun dato nuovo dal modello."
---

# report-visual-draft (stage 4)

Consuma `draft1.docx` + `feedback/draft1.md`, applica le risposte di Alessandro, aggiunge i
**grafici** (matplotlib branded, embeddati) costruiti **solo** sui numeri già calcolati allo
stage 3, passa il gate **italian-proofreader**, e produce `draft2.docx` con appendice aggiornata.

> Pipeline: stage 3 `report-deep-draft` → **stage 4 (questa)** → stage 5 `report-final-draft`.

## Intent
- **Obiettivo:** draft1 + feedback → `draft2.docx` con grafici buoni + italiano corretto.
- **Ottimizza per:** chiarezza visiva (grafici quotabili) + qualità linguistica.
- **Sacrifica:** nuove analisi (lo scope numeri è fissato allo stage 3).
- **Successo:** ogni grafico mappa un numero calcolato; proofreader passato; appendice presente.
- **Fallimento:** un grafico con un dato non calcolato; proofreader saltato; feedback ignorato.

## Gotchas
- **I grafici non creano numeri.** `charts.py` visualizza SOLO ciò che `compute.py` ha già prodotto. Serve un dato non calcolato → calcolalo con un tool o flagga `[DA CALCOLARE]` e ometti il grafico.
- **STOP se manca `feedback/draft1.md`.** Lo stage 4 dipende dal gate dello stage 3; senza, non partire.
- **Proofreader non è opzionale.** Gate obbligatorio prima di salvare il docx (registro "tu", accenti, frasi < 25 parole).
- **Grafici branded, non default.** Usa `references/brand.py` via `charts.py`; niente palette matplotlib di default. Regole = `../../references/report_guidelines.md` §5 (una signature chart, self-explanatory, fonte in footer).
- **Riusa i risultati, non ricalcolare a mente** — i numeri stanno già in `pick.json` / risultati stage 3.

## Runtime Rules
- Leggi `draft1.docx` (o il suo modello) + `feedback/draft1.md`; STOP se il feedback manca.
- Applica le risposte di Alessandro al contenuto prima di rigenerare.
- Grafici SOLO da numeri calcolati (stage 3 / `compute.py`); zero numeri nuovi dal modello.
- Genera PNG con `tools/charts.py` (branded); opzionale sidecar CSV/JSON in `<TOPIC>/charts/`.
- Gate `italian-proofreader` obbligatorio; applica i fix prima di salvare.
- `draft2.docx` chiude con appendice "Domande per continuare" + "Commenti finali" aggiornata.
- Trascrivi le risposte **verbatim** in `feedback/draft2.md`.

## Test Prompt
1. Con `draft1.docx` + `feedback/draft1.md` ("taglia analisi 5, aggiungi grafico al pass-through") → `draft2.docx` con il grafico pass-through e senza l'analisi 5.
2. `feedback/draft1.md` assente → STOP.
3. Feedback chiede un grafico su un dato non calcolato → la skill calcola col tool o flagga `[DA CALCOLARE]` e omette, mai inventa la serie.

## Input
- `<TOPIC>/draft1.docx` + `<TOPIC>/pick.json` + `<TOPIC>/feedback/draft1.md` (gate stage 3).
- Numeri calcolati allo stage 3 (risultati `compute.py`).

## Workflow
```
1  Leggi <TOPIC>/feedback/draft1.md (STOP se manca) + pick.json + il contenuto di draft1.
2  Applica il feedback al modello report (taglia/espandi/riformula come richiesto).
3  Per le analisi che meritano visual: costruisci un chart spec dai numeri calcolati →
       tools/charts.render_chart(spec, "<TOPIC>/charts/<id>.png", sidecar=True).
4  tools/docx_writer.build_report(model con sezioni['charts']=[png...], appendix={...})
       → <TOPIC>/draft2.docx.
5  GATE italian-proofreader (work/seo/team-kit/skills/italian-proofreader/SKILL.md) sul testo;
       applica i fix; ri-salva draft2.docx.
6  GATE umano: Alessandro risponde → trascrivi VERBATIM → <TOPIC>/feedback/draft2.md. STOP.
```

## Output
- `<TOPIC>/draft2.docx` — report con grafici embeddati + testo proofread + appendice.
- `<TOPIC>/charts/` — PNG branded (+ sidecar CSV/JSON opzionale).
- `<TOPIC>/feedback/draft2.md` — risposte/commenti verbatim → input stage 5.

## Output Contract (→ report-final-draft)
- `draft2.docx` esiste, contiene i grafici e l'appendice.
- `feedback/draft2.md` esiste, verbatim.
- Nessun numero nuovo non tracciabile rispetto allo stage 3.

## QA Gates (pre-consegna draft 2)
1. Ogni grafico mappa un numero calcolato (no dati nuovi inventati).
2. Gate `italian-proofreader` eseguito e fix applicati.
3. Grafici branded (palette/font papernest), embeddati come PNG.
4. Appendice "Domande per continuare" + "Commenti finali" presente.
5. Feedback dello stage 3 applicato in modo verificabile.
