# plan_schema — piano per-report (output Sonnet, gate umano obbligatorio)

Il piano è prodotto **da Sonnet una volta per report** (D7: legge `report.docx` + topic
+ angle) e congela ogni decisione editoriale. Vive in `<run-dir>/PLAN/<slug>_plan.json`.
**Gate umano 1**: Alessandro approva il piano PRIMA che parta la discovery (D10).

Estende `journalist-finder/references/topic_plan_schema.md` con i campi report-specifici.

## Schema

```json
{
  "report_name": "Simulazione bollette 2026",
  "report_type": "TOP",
  "topic": "caro bollette",
  "angle": "le famiglie italiane pagano X in più rispetto a...",
  "market": "IT",
  "run_date": "2026-06-15",

  "topic_core": ["bollette", "caro energia", "prezzo luce", "tariffe"],
  "topic_expansion": ["mercato libero", "ARERA", "PUN", "fornitori energia"],
  "headline_hooks": [
    "famiglia tipo paga 312 euro in più nel 2026",
    "divario nord-sud del 18% sulle bollette"
  ],

  "seed_publishers": ["corriere.it", "ilsole24ore.com", "qualenergia.it"],

  "scoring_weights": {},
  "email_pattern_hints": { "ilsole24ore.com": "{first}.{last}" },
  "publisher_email_domain": { "corriere.it": "rcs.it" }
}
```

## Campi nuovi rispetto al topic plan

- **report_name**: nome del report (slug del CSV finale + nome campagna mark_sent).
- **report_type**: `TOP` | `MID` (obbligatorio, dal trigger). Governa il gate DR in `01b`:
  TOP tiene `DR >= 50`, MID tiene `DR <= 80`; DR 50–80 passa in entrambi; DR sconosciuto
  esente. Mancante o diverso da TOP/MID = errore hard (come `run_date`).
- **angle**: angolo del report (dal trigger).
- **headline_hooks**: numeri/claim notiziabili estratti DAL REPORT da Sonnet. Servono
  alla discovery per cercare giornalisti che hanno coperto storie simili e al pitch.
  MAI inventati: ogni hook deve esistere nel report.docx.
- **scoring_weights**: override dei blocchi `config/weights.json` (`topic_correlation`,
  `authority`, `recency`, `history`). Vuoto = default v1.
- **publisher_email_domain**: mapping dominio sito → dominio email reale (es. Corriere
  usa `@rcs.it`). `03_resolve_emails.py` risolve domain-search/pattern/finder sul
  dominio email mappato, non sul dominio del sito.

## Regole

1. Il piano NON contiene email né giornalisti: solo strategia (regola topic_plan).
2. `run_date` obbligatoria: gli script NON leggono la data di sistema (determinismo).
3. Hook senza fonte nel report = piano respinto al gate 1.
4. `report_type` (TOP | MID) obbligatorio: dal trigger, congelato al gate 1.
