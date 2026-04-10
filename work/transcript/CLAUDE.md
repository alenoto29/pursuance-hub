# CLAUDE.md — transcript

Analisi multi-agent di ~200 registrazioni call center papernest (~150k parole, media 28 min ciascuna) per identificare pattern IVR ad alto potenziale di conversione.

## Pipeline

Multi-agent pipeline:
1. **Transcript specialist** — estrae intent pattern dalle trascrizioni
2. **Market analyst** — cross-reference con dati Google Search Console (domanda reale)
3. **Ranker** — classifica output per probabilità di conversione

Output: 10 nuove scelte IVR ranked con evidence (quote verbatim, conteggio trascrizioni a supporto, confidence level).

## Risultati

4 scelte IVR implementate e profitable (CM3 > 0). Hanno contribuito al raggiungimento dei PPs (prospect qualificati) più alti degli ultimi 6 mesi.

## Struttura

```
multi_agent_ivr_choice_pipeline.py   -> pipeline principale IVR
multi_agent_tr_pipeline.py           -> pipeline transcript analysis
outputs_multi_agent_ivr/             -> output pipeline (report, rank analysis, PDF)
```

## Output principali

- `paperless_ivr_multi_agent_report.json` / `.pdf` — report finale IVR
- `papernest_ivr_report_codex.md` — report formato markdown
- `outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v3_reflection_consistent/` — ultima versione rank analysis con reflection

## Note

- Le trascrizioni raw non sono nel repo (troppo grandi + dati sensibili)
- Ogni raccomandazione include: probabilità conversione stimata, livello di confidenza, quote verbatim da chiamate specifiche
