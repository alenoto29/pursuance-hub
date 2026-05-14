# CLAUDE.md — progetto `entity`

## Scopo

Ottimizzazione SEO tecnica e semantica di papernest.it. Visione finale: una dashboard
live auto-aggiornante con dati strutturati, codice e backend testati, pubblicabile open
source su GitHub. Il lavoro procede step-by-step.

## Stato

Step corrente: **mappatura IA fornitori + hop depth** (step 1).
Step futuri: operatori e altri cluster, knowledge graph link/topic/cluster, integrazione
layer GSC, audit schema.org, dashboard live.

Contesto storico e decisioni: vedi `RECAP.md`.
Design + plan step 1: `docs/superpowers/specs/2026-05-14-entity-fornitori-ia-mapping-design.md`
e `docs/superpowers/plans/2026-05-14-entity-fornitori-ia-mapping.md`.

## Struttura cartella

```
work/entity/
├── CLAUDE.md            ← questo file
├── RECAP.md             ← storia/contesto
├── export/              ← export grezzo sito (xlsx), robots.txt, sitemap.xml
├── data/                ← input v1 + output JSON pipeline
├── scripts/             ← pipeline tool numerati + tests/
├── reports/             ← report markdown findings
├── viz/                 ← visualizzazioni HTML statiche
└── .tmp/                ← checkpoint tra step (non committato)
```

## Convenzioni

- Pipeline di tool numerati (`00_*.py` → `05_*.py`), checkpoint in `.tmp/`.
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
