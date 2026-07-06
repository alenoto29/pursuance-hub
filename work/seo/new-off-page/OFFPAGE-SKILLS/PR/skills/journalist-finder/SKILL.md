---
name: journalist-finder
description: "Dato un piano per-topic (output Opus), scopre giornalisti IT in target via WebSearch/WebFetch, ne risolve l'email a tier di confidence (A scraped / B pattern / C redazione), li scora in modo deterministico e popola la CSV locked del topic. Esecuzione cheap (Sonnet) su spec rigida; tutto il giudizio editoriale e i pesi sono gia fissati nel piano."
model_tier: sonnet
model_rationale: "Il giudizio editoriale (angle, espansione topic, pesi, seed) e gia stato fatto da Opus e congelato nel plan.json. Qui resta esecuzione bounded: WebSearch/WebFetch + estrazione + chiamate a tool Python deterministici. Sonnet basta e risparmia token. L'unico spazio di giudizio e il gate on-topic/falso-positivo + la prosa colonna J, low-stakes e verificato dal QA gate."
---

# journalist-finder

Scopre giornalisti IT in target per il Topic di un report e popola la CSV locked.
Engine standalone del progetto PR (`work/seo/new-off-page/OFFPAGE-SKILLS/PR/`). Costo zero: discovery via
`WebSearch`/`WebFetch` nativi, nessuna API a pagamento.

## Intent
- Obiettivo: data una run, la CSV `<TOPIC>/INPUT/*.csv` si riempie di giornalisti in target
  con email (tier A/B/C), DR, prova on-topic (Example Article) e "perche in target" (Note).
- Ottimizza per: precision + email reale. Meglio 15 giornalisti veri che 40 dubbi.
- Sacrifica: recall. OK escludere chi e marginale o senza email risolvibile.
- Successo: Alessandro apre la CSV, vede righe ordinate per target, email con confidence
  esplicita, e parte con l'outreach con minime verifiche.
- Fallimento: email inventate, righe senza prova on-topic, colonne A-K spostate, duplicati.

## Gotchas
- **MAI inventare email** (critico, da lezione outreach-planner): l'email o e scraped/pubblicata
  (tier A, `confirmed=true`) o e un pattern dedotto da `02_email_patterns.py` (tier B,
  SEMPRE `confirmed=false`) o e una redazione generica (tier C, `confirmed=false`). Se non
  c'e nessuna delle tre -> il giornalista e ESCLUSO. Il QA gate blocca email non presenti
  nelle evidenze.
- **"Verificata" = solo tier A.** Gratis non si verifica un'email sui domini big (gmail/rcs
  catch-all, SMTP probing bloccato). Non spacciare tier B/C per verificate.
- **Colonne A-K immutabili** (AppScript: "DO NOT MOVE THE COLUMNS UP TO K"). La confidence
  va in colonna R, mai inline nella cella email.
- **Target over DR**: il ranking e `target_score`, NON il DR. Un verticale energia DR 52
  super-in-target batte un generalista DR 90 che ne ha parlato una volta. DR = solo tie-breaker.
- **Core vs espansione**: chi scrive SOLO di rinnovabili (espansione) senza mai toccare il
  core (nucleare) prende score basso. Lo score premia il termine core in titolo/articoli.
- **1 riga per persona** (freelancer): se scrive su 3 testate -> 1 sola riga, publisher =
  testata dell'articolo on-topic top, Note segnala "freelance, scrive anche per X, Y".
- **DR=0/assente != DR basso**: dominio fuori da `dr_lookup.json` -> colonna G vuota (fill
  manuale Ahrefs), non DR=0.
- **Idempotenza**: re-run non duplica righe ne sovrascrive il lavoro del collega gia in CSV.
  `03_write_csv.py` dedupa per email E per nome+cognome.
- **L'agent discovery (Sonnet) produce SOLO `.tmp/candidates.json`** — NON lancia
  `01_scoring.py`/`03_write_csv.py`/`04_qa_gate.py`. Scoring, filtro (1/publisher, cap),
  why_in_target, write e QA li lancia il parent (Opus/user) DOPO la discovery.
  (Gotcha nata 2026-05-29: agent che lanciava write_csv internamente produceva righe duplicate.)

## Runtime Rules
1. Leggere SEMPRE `PLAN/<topic>_plan.json` (topic_core, espansione, seed, pesi, thresholds,
   email_pattern_hints) PRIMA di cercare. Niente decisioni editoriali qui: sono nel piano.
2. Discovery 2-fasi: prima i `seed_publishers` del piano, poi discovery aperta sul web;
   aggiungere testate nuove SOLO se DR (da `dr_lookup.json`) >= `thresholds.dr_floor`.
3. Per ogni giornalista raccogliere EVIDENZE in `.tmp/candidates.json`: articoli on-topic
   (url, data, titolo, in_headline), author_page, beat, topics, linkedin, mobile-se-pubblico.
4. Email: prima scraping pubblicata (tier A). Se assente -> `02_email_patterns.py` con gli
   hint del piano (tier B). Se nessun segnale -> redazione (tier C). Nessuna email -> escludi.
5. Scoring SOLO via `01_scoring.py` (deterministico). NON stimare lo score a mano.
6. Gate on-topic (giudizio): scartare falsi positivi (omonimi, menzione di sfuggita). Questo
   PUO azzerare un candidato, NON alzarne lo score.
7. Generare la Note "perche in target" citando EVIDENZE reali (n. articoli, titolo, recency,
   beat), salvarla come `why_in_target` sul candidato. Niente frasi generiche.
8. Pipeline finale OBBLIGATORIA: `01_scoring.py` -> dedup/filtro -> `03_write_csv.py` ->
   `04_qa_gate.py`. Se QA exit != 0 -> batch bloccato, correggere e rifare.

## Test Prompt

### Happy path
1. "Run NUCLEARE col plan esistente" -> scopre giornalisti su seed + aperta, popola CSV,
   QA PASS, righe ordinate per target_score.
2. "Giornalista con email sulla sua author page" -> tier A, `confirmed=true`, R = A-confirmed.
3. "Giornalista senza email pubblicata ma dominio con formato noto" -> tier B pattern,
   `confirmed=false`.

### Stress test
4. "Giornalista freelance che ha scritto su 3 testate" -> 1 riga sola, Note segnala freelance.
5. "Solo redazione disponibile" -> tier C, `confirmed=false`, tono note generico.
6. "Nessuna email risolvibile" -> giornalista escluso, non inventare.
7. "Testata nuova trovata in discovery aperta con DR 35" -> esclusa (sotto floor 50).

### Regressione (da Gotchas)
8. "Email pattern -> e SEMPRE confirmed=false e presente nelle evidenze? QA blocca se no?"
9. "Colonne A-K mai spostate, confidence solo in R?"
10. "Re-run: nessun duplicato, righe collega intatte?"
11. "Score viene da 01_scoring.py, mai stimato a mano?"
12. "DR dominio assente -> G vuota (non 0)?"

## Input
- `PLAN/<topic>_plan.json` (prodotto da Opus, vedi `references/topic_plan_schema.md`)
- `data/seed_publishers_it.json` + `data/dr_lookup.json` (snapshot)
- CSV locked esistente in `<TOPIC>/INPUT/*.csv`

## Workflow
```
FASE 2 (questa skill, Sonnet):
  per ogni seed publisher del piano (poi discovery aperta, floor DR):
    WebSearch topic_core/espansione entro dominio -> articoli
    WebFetch articolo -> autore + author_page + data + titolo + in_headline
    WebFetch author_page -> conta articoli on-topic, recency, beat
    risolvi email: scrape(A) -> 02_email_patterns(B) -> redazione(C) -> escludi
    accumula evidenze -> .tmp/candidates.json   (1 entry per persona)
FASE 3: python3 tools/01_scoring.py --topic-dir <TOPIC>     -> .tmp/scored.json
        filtro: target_score >= target_floor, 1 per publisher (best), cap_total
FASE 4: gate on-topic + scrivi why_in_target su ogni candidato sopra-soglia
FASE 5: python3 tools/03_write_csv.py --topic-dir <TOPIC>
        python3 tools/04_qa_gate.py  --topic-dir <TOPIC>    (exit 0 obbligatorio)
FASE 6: python3 tools/05_push_dashboard.py --topic-dir <TOPIC> [--dry-run]
        (output unificato: confluisce nel DB dashboard via /api/journalists/enrich,
         dedup+skip, enrichment_source=journalist-finder. CSV resta artefatto intermedio.)
```

## Output
- CSV locked aggiornata: righe nuove (A-K + R confidence), ordinate per target_score.
- `.tmp/candidates.json` + `.tmp/scored.json` (checkpoint, non committati).
- Contatti pushati nel DB dashboard outreach-publishers (`enrichment_source=journalist-finder`,
  dedup+skip idempotente) via `05_push_dashboard.py`. Vedi ADR 2026-06-01.
- Output Contract riga: vedi `references/email_tiers.md` per il formato colonna R.

## QA Gates
- `04_qa_gate.py` exit 0 (header A-J intatti, Example Article presente, score>=floor,
  tier B/C con confirmed=false, email nelle evidenze).
- Gate umano finale: Alessandro conferma tier A, riempie DR mancanti da Ahrefs.
