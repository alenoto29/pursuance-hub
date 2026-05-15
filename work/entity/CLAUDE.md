# CLAUDE.md — progetto `entity`

## Scopo

Ottimizzazione SEO tecnica e semantica di papernest.it. Visione finale: una dashboard
live auto-aggiornante con dati strutturati, codice e backend testati, pubblicabile open
source su GitHub. Il lavoro procede step-by-step.

## Stato

Step corrente: **step 2 — pipeline v2 + viz drill-down** (export completo, hop path-based,
colore linkata-dalla-madre, viz a due livelli).
Step 1 (BFS hop depth, export incompleto): completato, scripts rimossi, dati `_v1` in `data/`
come audit. Vedi `docs/superpowers/specs/2026-05-14-entity-fornitori-ia-mapping-design.md`.
Step futuri: operatori e altri cluster, knowledge graph link/topic/cluster, layer GSC,
schema.org, dashboard live.

Design + plan step 2: `docs/superpowers/specs/2026-05-15-entity-fornitori-viz-v2-design.md`
e `docs/superpowers/plans/2026-05-15-entity-fornitori-viz-v2.md`.

Contesto storico e decisioni iniziali: vedi `RECAP.md`.

## Struttura cartella

```
work/entity/
├── CLAUDE.md            ← questo file
├── RECAP.md             ← storia/contesto
├── export/              ← export grezzo sito (xlsx), robots.txt, sitemap.xml
├── data/                ← input v1 + output JSON pipeline
├── scripts/             ← pipeline v2: 00_parse_export → 01_fornitori_subset → 02_report → 03_viz, + _lib.py + tests/
├── reports/             ← report markdown findings
├── viz/                 ← visualizzazioni HTML statiche
└── .tmp/                ← checkpoint tra step (non committato)
```

## Convenzioni

- Pipeline di tool numerati (`00_*.py` → `03_*.py`), checkpoint in `.tmp/`.
- Output versionati (`_v1`, `_v2`...) a ogni nuovo export del sito. La pipeline non cambia:
  cambia l'input e si ri-esegue.
- Ogni script: una funzione pura testabile + un `main()` che fa I/O.

## Model-routing

Quale modello usare in base alla task e al consumo di limiti:

| Azione | Consumo | Modello |
|---|---|---|
| Design / brainstorming / review / scrittura codice pipeline | Alto, serve giudizio | Claude Opus / Sonnet |
| Run script + lettura output, edit piccoli | Basso | Claude Sonnet |
| Batch autonomo notturno (crawl, parsing ripetitivo, URL curation) con moderazione umana | Alto volume, basso giudizio | DeepSeek v4 Flash |
| Ragionamento pesante / second opinion / task complessi mirati | Variabile | ChatGPT 5.5 |

Caveat: **DeepSeek NON per classificazione/labeling** (mislabel storico 67-96%) — sì per
crawl, URL curation, batch deterministico. Moderazione umana sempre sull'output notturno.

## Limit-guard

Prima di ogni task pesante (stima >~15 tool call, crawl batch, parsing di molti file,
generazione lunga, pipeline multi-step lunga): **fermarsi, avvisare Alessandro, raccomandare
il modello** in base alla task (tabella sopra). Alessandro è su Claude Pro (non Max) —
limiti stretti.
