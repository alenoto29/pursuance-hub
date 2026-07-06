---
name: report-journalist-finder
description: "Dato un report off-page + topic + angolo + market (IT/ES/FR), scopre giornalisti in-target via WebSearch e ne scrapa l'email SOLO se 100% reale (presente nel DOM di author page/contatti, mai pattern). Output CSV per outreach diretto. Strumento standalone del team off-page, distinto dalla Suite outreach. Attivare quando il team dice 'trova giornalisti per questo report' e fornisce report + topic + angolo + market."
---

# report-journalist-finder

Standalone, cross-market (IT/ES/FR). Input = un Report + topic + angolo → scopre giornalisti
in-target → scrapa email reali → CSV. Solo email tier A (scraped). Costo zero, nessuna API key.

## Intent
- Obiettivo: un CSV di giornalisti in-target per il report, con email 100% reali (o not_found).
- Ottimizza: precision + email reale. Sacrifica recall.
- Successo: il team apre il CSV, ha una lista curata + le email vere trovate, parte con l'outreach.
- Fallimento: email inventate/pattern, righe senza articolo-prova, market non valido.

## Gotchas
- **MAI pattern email** (`nome.cognome@dominio`): solo email scraped dal DOM. Altrimenti not_found.
  Vedi `references/email_rules.md` + ADR 2026-06-08.
- **WebSearch è tool agent, non Python**: la discovery URL la fai TU (agent), non uno script.
  Gli script Python partono da `article_urls.json` che TU scrivi.
- **author_page_url best-effort**: newspaper4k non sempre lo trova. Se manca, `01_crawl_emails.py`
  prova la pagina /contatti come fallback.
- **Yield basso atteso**: molte righe not_found è normale (testate big nascondono le email).
- **Gate umano obbligatorio** prima del crawling email: non sprecare richieste su non-approvati.
- **Freelance multi-testata**: 1 riga sola, publisher = testata articolo più on-topic.
- **runs/ è gitignored**: i dati di run non vanno committati.

## Runtime Rules
1. Leggi il report (`<run-dir>/INPUT/report.md`) PRIMA di generare query.
2. Carica `references/seed_publishers.json` per il market richiesto → seed query.
3. Genera `<run-dir>/.tmp/query_plan.json` (topic, angolo, market, language, topic_core,
   topic_expansion, queries [10-15, ~60% site: sui seed + ~40% open], seed_publishers).
4. Esegui `WebSearch` per ogni query → raccogli URL articoli on-topic. Scrivi
   `<run-dir>/.tmp/article_urls.json` [{article_url, publisher, title}].
5. Lancia `python3 tools/00_extract_authors.py --run-dir <run-dir>` → articles.json.
6. **STOP — gate umano**: mostra giornalisti unici (nome, publisher, articolo-prova).
   Chiedi quali approvare. Scrivi gli approvati in `<run-dir>/.tmp/approved.json`.
7. Lancia `python3 tools/01_crawl_emails.py --run-dir <run-dir>` → enriched.json.
8. Lancia `python3 tools/02_write_csv.py --run-dir <run-dir> --topic <T> --angle <A>
   --market <M> --date <YYYY-MM-DD>`. QA gate exit 0 obbligatorio.

## Test Prompt
1. "Trova giornalisti IT per questo report sul caro bollette" → query_plan + discovery +
   gate + email reali + CSV, QA PASS.
2. "Giornalista con email sulla author page" → email reale + email_source_url popolato.
3. "Giornalista senza email pubblicata" → not_found, riga comunque nel CSV.
4. "Market spagnolo" → query in spagnolo, seed ES, CSV market=ES.
5. "Email non trovata da nessuna parte" → not_found, MAI dedurre pattern.

## Input
- `<run-dir>/INPUT/report.md` (il report)
- `--topic`, `--angle`, `--market` (IT|ES|FR)
- `references/seed_publishers.json`, `references/email_rules.md`

## Workflow
```
1. Read report + seed_publishers[market]
2. Genera .tmp/query_plan.json (agent)
3. WebSearch ogni query → .tmp/article_urls.json (agent)
4. 00_extract_authors.py → .tmp/articles.json
5. ⛔ GATE UMANO → .tmp/approved.json
6. 01_crawl_emails.py → .tmp/enriched.json
7. 02_write_csv.py → OUTPUT/journalists_<MARKET>_<TOPIC>_<DATE>.csv (QA exit 0)
```

## Output
- `OUTPUT/journalists_<MARKET>_<TOPIC>_<DATE>.csv`
- Colonne: giornalista | publisher | email | email_source_url | articolo_prova | topic |
  angolo | market | note
- Checkpoint `.tmp/` (non committati).

## QA Gates
- `02_write_csv.py` exit 0: email reale ⇒ email_source_url non vuoto; articolo_prova presente;
  no duplicati nome+publisher; market valido.
- Gate umano: approvazione esplicita prima del crawling email.
