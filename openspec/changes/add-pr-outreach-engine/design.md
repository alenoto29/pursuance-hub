# Design — PR outreach engine

## Context

Engine topic-driven, gratis, deterministico. Decisioni architetturali in
`vault/decisions/2026-05-29_pr-outreach-engine-standalone-free.md`. Glossario in
`CONTEXT.md` (termini: Outreach 2-engine, PR progetto, Giornalista in target / Target over
DR, Author page, Email tier A/B/C).

Split modello (vincolo Alessandro): **Opus** pianifica una volta per topic (giudizio
editoriale, costoso), **Sonnet** esegue la checklist rigida (cheap), **Python** fa il lavoro
deterministico (scoring/email/CSV/QA). Discovery NON è Python-puro perché serve un search
engine gratis = i tool nativi `WebSearch`/`WebFetch`.

## Directory layout

```
work/seo/new-off-page/OFFPAGE-SKILLS/PR/
  CLAUDE.MD                      # entry point progetto (oggi vuoto → popolare)
  data/
    dr_lookup.json              # snapshot read-only domain→DR (da dashboard data.json)
    seed_publishers_it.json     # seed list testate IT (validata da Alessandro)
  skills/
    journalist-finder/
      SKILL.md                  # spec rigida eseguita da Sonnet
      tools/
        00_build_dr_lookup.py   # one-shot: data.json → dr_lookup.json
        01_scoring.py           # evidenze → target_score (deterministico)
        02_email_patterns.py    # tier B pattern + validazione formato
        03_write_csv.py         # scrive righe nel formato locked (A–K + R)
        04_qa_gate.py           # blocca righe invalide / email inventate senza flag
      references/
        topic_plan_schema.md    # schema del piano per-topic (output Opus)
        email_tiers.md          # regole tier A/B/C
  NUCLEARE/
    INPUT/
      DB Journalists - 🇮🇹 Nucleare.csv   # CSV locked (target output)
    PLAN/
      nucleare_plan.json        # piano per-topic (prodotto da Opus)
    .tmp/                       # checkpoint discovery (non committato)
```

## Pipeline

```
FASE 0 — setup (one-shot, Python)
  00_build_dr_lookup.py: dashboard/data.json → data/dr_lookup.json (domain→DR, IT)

FASE 1 — piano per-topic (OPUS, 1 volta)
  input: topic="Nucleare", writing angle (da Alessandro)
  output: <TOPIC>/PLAN/<topic>_plan.json con:
    - topic_core: ["nucleare", "energia nucleare", "reattori", "SMR", "atomo"]
    - topic_expansion: ["transizione energetica","mix energetico","rinnovabili",...]
    - seed_publishers: subset di seed_publishers_it.json pertinenti
    - scoring_weights: {on_topic:35, headline:25, recency:20, author_page:10, focus:10}
    - thresholds: {dr_floor:50, target_floor:40, cap_total:30, per_publisher:1}
    - email_pattern_hints: pattern noti per dominio (da osservazione)

FASE 2 — discovery + estrazione (SONNET agent, checklist rigida)
  per ogni seed publisher (poi discovery aperta):
    a. WebSearch: "{topic_core/expansion}" entro il dominio testata → articoli
    b. WebFetch articolo → autore + author-page URL + data + titolo
    c. WebFetch author-page → conta articoli on-topic, recency, beat
    d. email: scrape pubblicata (tier A) → else pattern (tier B) → else redazione (tier C)
    e. accumula evidenze per (persona) in .tmp/candidates.json

FASE 3 — scoring + dedup (PYTHON, deterministico)
  01_scoring.py: evidenze → target_score 0–100
  dedup per persona (1 riga/persona; freelancer → publisher = articolo on-topic + Note)
  filtra: target_score >= 40, 1 per publisher (best score)

FASE 4 — gate LLM (SONNET, minimale)
  per ogni candidato sopra-soglia: "è davvero on-topic o falso positivo?" → può azzerare
  genera prosa colonna J "perché in target" citando evidenze reali (URL articoli)

FASE 5 — write + QA (PYTHON, deterministico)
  03_write_csv.py: scrive righe nel CSV locked (A–K immutate, R=confirmed flag)
  04_qa_gate.py: exit≠0 se → email tier B/C senza confirmed=false, riga senza Example
    Article, score sotto floor, colonne A–K spostate, email pattern non nel record evidenze
```

## Key decisions

- **Email tier A/B/C** con flag `confirmed` (col R), NO verifica sui big (catch-all/SMTP
  bloccato). Tier A scraped = unica "100% reale". Tier B/C `confirmed=false`.
- **target_score deterministico** (pesi fissi); LLM solo gate + prosa, non tocca il numero.
- **DR** da snapshot `dr_lookup.json` (Ahrefs già raccolto); domini fuori snapshot → col G
  vuota (fill manuale Ahrefs). DR = solo tie-breaker.
- **CSV locked**: colonne A–K invariate (AppScript-connected, "DO NOT MOVE UP TO K"),
  confidence in nuova colonna R in coda. Mai inline nell'email.
- **1 riga per persona** (freelancer): publisher = testata dell'articolo on-topic più
  rilevante; Note segnala "freelance, scrive anche per X, Y".

## CSV column mapping (formato locked)

| Col | Campo | Engine | Valore |
|---|---|---|---|
| A | Batch Date | sì | data run |
| B | Status | sì | `To Contact` |
| C | Tracker follow-up | no | vuoto |
| D | Example Article | sì | URL prova on-topic |
| E | Newspaper Name | sì | nome testata |
| F | Domain Newspaper | sì | dominio |
| G | DR | sì se in lookup | da `dr_lookup.json`, else vuoto |
| H | Name | sì | nome |
| I | Surname | sì | cognome |
| J | Note | sì | prosa "perché in target" |
| K | Email | sì | indirizzo (tier A/B/C) |
| L | General topic they write about | sì | topic coperti |
| M | LinkedIn | sì se trovato | URL |
| N | Already used past report? | no | vuoto |
| O | Do we have it on our DB? | no | `New Contact` |
| P | Can we send it now? | no | vuoto |
| Q | Mobile | sì se pubblico | numero |
| **R** | **Email confidence** | **sì** | `A-confirmed` / `B-pattern` / `C-redazione` + `confirmed=true/false` |

## Risks / Open

- Discovery dipende dai tool web Claude → non eseguibile come cron Python headless puro
  (accettato: l'esecuzione è una sessione Sonnet, non un job notturno).
- Recall limitato dalla qualità di `WebSearch` sui domini testata.
- DR copre solo domini nello snapshot; testate nuove scoperte in fase 2 → G vuota.
