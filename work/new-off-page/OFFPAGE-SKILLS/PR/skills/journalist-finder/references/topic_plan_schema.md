# topic_plan_schema — piano per-topic (output Opus)

Il piano e prodotto **da Opus una volta per topic** e congela ogni decisione editoriale,
cosi l'esecuzione (Sonnet) resta deterministica. Vive in `<TOPIC>/PLAN/<topic>_plan.json`.

## Schema

```json
{
  "topic": "Nucleare",
  "run_date": "2026-05-29",
  "writing_angle": "nucleare generale in Italia legato all'energia",

  "topic_core": ["nucleare", "energia nucleare", "reattori", "SMR", "atomo"],
  "topic_expansion": ["transizione energetica", "mix energetico", "rinnovabili",
                       "decarbonizzazione", "politica energetica", "fabbisogno elettrico"],

  "seed_publishers": ["corriere.it", "ilsole24ore.com", "qualenergia.it", "..."],

  "scoring_weights": {
    "on_topic_articles": 35,
    "headline_match": 25,
    "recency": 20,
    "author_page": 10,
    "topic_focus": 10
  },

  "thresholds": {
    "dr_floor": 50,
    "target_floor": 40,
    "cap_total": 30,
    "per_publisher": 1
  },

  "email_pattern_hints": {
    "ilsole24ore.com": "first.last",
    "rcs.it": "finitial+surname",
    "money.it": "first.last"
  }
}
```

## Campi

- **topic_core**: termini che pesano sullo score (on_topic_articles, headline_match, focus).
- **topic_expansion**: allargano il recall in discovery, ma NON pesano sul core dello score.
- **seed_publishers**: subset di `data/seed_publishers_it.json` pertinente al topic.
- **scoring_weights**: passati a `01_scoring.py` (default = questi se assenti).
- **thresholds**: `dr_floor` (discovery aperta), `target_floor` (esclusione + QA),
  `cap_total` (max righe), `per_publisher` (max giornalisti per testata).
- **email_pattern_hints**: `dominio -> alias formato` per `02_email_patterns.py`. Alias
  validi: `first.last`, `finitial+surname`, `firstlast`, `last.first`, `finitial.surname`,
  `surname`. Oppure template esplicito con `{first}{last}{f}`.

## Regola

Il piano NON contiene email ne giornalisti: solo strategia. La scoperta dei nominativi
e delle email avviene in esecuzione (FASE 2), mai nel piano.
