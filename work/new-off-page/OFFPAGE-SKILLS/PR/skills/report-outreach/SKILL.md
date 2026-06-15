---
name: report-outreach
description: "Dato un report off-page (report.docx + topic + angle), produce la lista finale di ~25 giornalisti IT a cui inviarlo: ~50% dal DB dashboard outreach-publishers, ~50% da discovery nuova (journalist-finder), selezionati da scoring deterministico unificato 0-100 (evidenze simmetriche), email risolte via Hunter.io (domain-search-first, budget gate), DR via endpoint Ahrefs free, CSV finale con why_picked tracciabile + writeback DB + mark-sent per chiudere il loop. Skill principale outreach per report."
model_tier: sonnet
model_rationale: "Il giudizio editoriale sta nel plan (Sonnet con gate umano, D7/D10): hooks dal docx + topic_core. La discovery è esecuzione bounded su spec rigida (journalist-finder). Scoring, selezione, email, DR, CSV, QA = Python deterministico, creativity=0. Nessun passaggio richiede Opus."
---

# report-outreach

Lista outreach finale per un report. Suite outreach, skill che UNISCE le sorgenti:
DB dashboard (contatti noti, storia) + discovery journalist-finder (nuovi), stessa
scala di score. OpenSpec: `openspec/changes/add-report-outreach-skill/` (design
con le 12 decisioni D1-D12 lockate in grill-me 2026-06-12).

## Intent
- Obiettivo: da `report.docx + topic + angle` → CSV ~25 giornalisti con score,
  email a tier, DR, motivazione esaustiva e verificabile. Pronto per l'invio.
- Ottimizza per: pertinenza al report (target over DR), scala comparabile tra
  sorgenti, riproducibilità (stesso input → stesso CSV), sostenibilità lungo
  periodo (loop invii → storia → run successivi migliori).
- Sacrifica: recall (meglio 22 giusti che 30 dubbi) e velocità (2 gate umani).
- Successo: Alessandro apre il CSV, capisce OGNI pick dal why_picked, invia, marca
  sent, e al report dopo la skill sa già chi non ricontattare.
- Fallimento: email inventate, score non riproducibile, stesso giornalista
  bombardato 2 report di fila, quota Hunter bruciata sul pool intero.

## Gotchas
- **MAI inventare email** (ereditata journalist-finder): solo scraped (A-confirmed),
  Hunter verificata valid+score≥80 (A-hunter), pattern/Hunter debole (B, confirmed=false),
  redazione (C). Verifier `invalid` → fuori, MAI nel CSV. Cap tier C = 3/run
  (deliverability: i bounce bruciano il dominio mittente per TUTTO l'outreach).
- **Evidenze simmetriche o lo scoring mente** (D2): i campi DB (tag) sono SOLO
  pre-filtro shortlist. Le evidenze articoli le raccoglie Sonnet per TUTTI, stesso
  formato. Un dashboard senza articoli on-topic → score topic 0: corretto, non bug.
- **DR mai nello score** (D3, regola ferrea "target over DR"): solo tie-breaker
  e colonna informativa. Authority = segnali persona (author page, ruolo, volume).
- **DR gate per tipo report, NON nello score** (2026-06-15): `report_type` (TOP|MID dal
  plan) filtra il pool in `01b` PRIMA della selezione. TOP tiene `DR>=50`, MID `DR<=80`,
  DR 50–80 passa in entrambi. DR resta fuori dallo score: il gate è un cancello binario
  a monte, non un peso. `01b` risolve il DR dell'INTERO pool (Ahrefs free, gratis), così
  il gate ha dati reali; `04` diventa quasi solo cache. report_type mancante = errore hard.
- **DR sconosciuto è esente dal gate, NON escluso** (2026-06-15): Ahrefs miss + non in
  cache → DR vuoto → tenuto e loggato `dr_unknown`. Escludere ogni DR ignoto svuoterebbe
  la discovery (siti nuovi/piccoli spesso senza DR). Il gate umano 2 vede il flag.
- **Blacklist giornali = esclusione hard al pool** (2026-06-15): `config.blacklist_domains`
  (money.it, quotidiano.net, trend-online.com, ilfogliettone.it) fuori in `01`, match su
  dominio canonico (no `www.`), mai scorati. Lista in config, MAI hardcodata. Backstop QA.
- **Max 2 giornalisti per giornale per run** (2026-06-15): cap su dominio sito in `02`
  (fill + swap quota cap-aware) e nella cascata email di `03` (un alternate non entra se
  il dominio è già a 2). Backstop QA. `config.selection.max_per_journal`.
- **Cooldown = esclusione hard, non penalità** (D4): `last_contacted` < 30gg → fuori
  dal pool, loggato. Non "scende in classifica": NON deve apparire.
- **Hunter solo sui selezionati, MAI sul pool** (D5): piano Free 50 searches/mese.
  Domain-search-first (1 chiamata serve tutti i candidati dello stesso dominio).
  Budget gate 20/run. Cache `.tmp/hunter_cache.json`: re-run gratis.
- **HTTP 429/5xx Hunter MAI in cache** (pilota CONCERTI 2026-06-12): sono errori
  transitori o di quota, non esiti di verifica. Se cacheati, un retry successivo
  resta bloccato anche dopo il reset. Il QA deve continuare a respingere pattern
  senza verifier status; rimuovere l'errore dalla cache e ritentare solo con quota.
- **No system date negli script** (ereditata 01_scoring): `run_date` dal plan,
  `--sent-date` esplicita in 08. Determinismo = stesso input, stesso output.
- **Il loop muore se non marchi sent** (D9): dopo l'invio reale, `08_mark_sent.py`
  obbligatorio. Il run successivo controlla e warna (`unrecorded_sends`).
- **Sonnet produce solo plan e candidates.json**: scoring/selezione/email/CSV/QA
  sono SEMPRE i tool Python. Mai stimare score o comporre email a mano.
- **topic_expansion deve includere i termini COARSE del vocabolario tag DB**
  (pilota NUCLEARE 2026-06-12): i tag dashboard sono grossolani (Energia, Ambiente,
  Clima, Sostenibilità), i termini specifici del plan ("energia nucleare",
  "transizione energetica") non li matchano come substring → shortlist 4 invece
  di 40. Nel plan aggiungere sempre i coarse pertinenti al topic.
- **Dedup persona su nome+dominio OLTRE che su email** (pilota NUCLEARE): il DB può
  avere la stessa persona 2 volte con email diverse (es. redazione + gmail). Match
  email-first da solo non basta — `dedup_candidates` ora usa entrambe le chiavi.
- **Hint pattern del plan > pattern Hunter, e vocabolario journalist-finder
  supportato** (pilota NUCLEARE): Hunter dava `first.last` per rcs.it ma la verità
  editoriale è `finitial+surname` (ffubini@rcs.it). `03` dà precedenza agli hint
  del plan e traduce il vocabolario jf (`finitial+surname`, `surname`, ...);
  `publisher_email_domain` mappa sito → dominio email reale (corriere.it → rcs.it).
  QA gate blocca email con token pattern non sostituiti.
- **Smoke overlap vs CSV storici: confrontare PER SORGENTE** (pilota NUCLEARE):
  se i contatti del CSV vecchio non sono mai stati pushati nel DB, gli slot
  dashboard non possono sovrapporsi per costruzione — overlap totale 27% ma
  discovery-only 45%. Prima di gridare "rotto", verificare che i vecchi nomi
  siano davvero nel DB.

## Runtime Rules
1. Leggere il plan PRIMA di tutto; se manca → produrlo (FASE 1) e fermarsi al gate 1.
2. `headline_hooks` solo dal report.docx: hook senza fonte nel report = plan respinto.
3. Discovery: seguire `references/discovery_brief.md` (evidenze per ENTRAMBE le
   sorgenti, formato unificato, target 25-30 nuovi + shortlist dashboard completa).
4. Ordine tool obbligatorio: 00 → (Sonnet evidenze) → 01 → 01b → 02 → 03 → 04 → 05 → 06.
   QA exit != 0 = consegna bloccata, correggere e rilanciare.
4a. `report_type` (TOP|MID) obbligatorio nel plan: `01b` lo legge per il gate DR.
5. Pesi SOLO da `config/weights.json` (+ override plan). Mai hardcodare; ogni
   modifica pesi = nuova `weights_version` + eval che migliora (tests/eval/).
6. Tra gate 1 (plan ok) e gate 2 (CSV finale) nessuna interruzione umana.
7. Dopo conferma invio: 07 (push nuovi) + 08 (mark sent). Mai saltare.
8. Budget Hunter esaurito (exit 3) → consegnare lista parziale + elenco irrisolti,
   MAI improvvisare email per riempire.

## Test Prompt

### Happy path
1. "Lista outreach per il report Simulazione Bollette" → plan da docx, gate 1,
   discovery, CSV ~25 con mix ~50/50, QA PASS.
2. "Giornalista nel DB che ha risposto a CHAMPIONS" → history 20/20, in lista alta,
   why_picked cita la risposta.
3. "Giornalista nuovo, email sull'author page" → tier A-confirmed, zero costo Hunter.

### Stress test
4. "Giornalista contattato 10 giorni fa" → ESCLUSO (cooldown), nel run log, non in CSV.
5. "Contattato 4 volte, mai risposto" → relationship 0, quasi mai selezionato.
6. "Hunter non trova email e il dominio non ha pattern" → no_email → rimpiazzato
   dal 26° della stessa sorgente, swap loggato.
7. "Budget Hunter esaurito a metà" → exit 3, lista parziale + irrisolti elencati.
8. "Dashboard fortissimo, discovery debole (gap > 10)" → quota sbilanciata, score
   vince, deviazione loggata — NON forzare il 50/50.

### Regressione (da Gotchas)
9. "Stesso run due volte" → scored.json e CSV byte-identical (cache Hunter inclusa).
10. "Stesso giornalista in DB e in discovery" → 1 riga, versione dashboard, articoli ereditati.
11. "DR alto, pertinenza bassa" → score basso comunque (DR non pesa).
12. "Tier C in CSV" → max 3, tutti confirmed=false.
13. "Run senza mark_sent del precedente" → warning unrecorded_sends presente.
14. "Hunter risponde 429/5xx" → errore non cacheato; 429 produce exit 3 e lista
    parziale, email pattern senza verifier non supera il QA.
15. "Report TOP, giornalista DR 40" → ESCLUSO dal gate `01b` (TOP vuole DR>=50), loggato.
16. "Report MID, giornalista DR 90" → ESCLUSO dal gate `01b` (MID vuole DR<=80), loggato.
17. "Giornalista DR 65, qualsiasi tipo" → passa (overlap 50-80). DR ignoto → passa, flag dr_unknown.
18. "3 giornalisti dallo stesso giornale" → max 2 nel CSV, il 3° saltato (journal_cap_skips).
19. "Giornalista di money.it" → mai nel pool (blacklist), backstop QA.

## Input
- `report.docx` (output report-writer) + topic + angle + **report_type (TOP|MID)** (dal trigger)
- DB dashboard live (`ACCESS_TOKEN` env) + `hunter.env` root (chiave `Hunter_API`)
- `config/weights.json` (pesi v1) + `../../data/dr_lookup.json` (cache DR condivisa PR)
- `references/plan_schema.md`, `references/discovery_brief.md`

## Workflow
```
FASE 1 (Sonnet): legge report.docx + topic + angle + report_type → PLAN/<slug>_plan.json
                 (topic_core, headline_hooks DAL report, run_date, report_type, override pesi)
GATE 1 (umano): Alessandro approva il plan. Respinto → correggere, ripetere.
FASE 2: ACCESS_TOKEN=<tok> python3 tools/00_fetch_dashboard.py --run-dir <dir>
        → .tmp/dashboard_shortlist.json (pre-filtro tag, 30-40) + check unrecorded_sends
FASE 3 (Sonnet): discovery per ENTRAMBE le sorgenti (references/discovery_brief.md)
        → .tmp/candidates.json (shortlist arricchita + 25-30 nuovi, evidenze simmetriche)
FASE 4 (Python, no interruzioni):
        python3 tools/01_unified_scoring.py --run-dir <dir>   # dedup + score 0-100 (blacklist out)
        python3 tools/01b_dr_gate.py        --run-dir <dir>   # DR pool intero + gate TOP/MID
        python3 tools/02_select_mix.py      --run-dir <dir>   # ~25, quota 50/50 soft, max 2/giornale
        python3 tools/03_resolve_emails.py  --run-dir <dir>   # Hunter + cascata (exit 3 = budget)
        python3 tools/04_resolve_dr.py      --run-dir <dir>   # lookup → Ahrefs free → vuoto
        python3 tools/05_write_csv.py       --run-dir <dir>   # CSV + why_picked + run_log
        python3 tools/06_qa_gate.py         --run-dir <dir>   # exit 0 obbligatorio
GATE 2 (umano): review CSV finale. OK → invio (manuale/AppScript).
POST-INVIO (obbligatorio):
        ACCESS_TOKEN=<tok> python3 tools/07_push_dashboard.py --run-dir <dir>
        ACCESS_TOKEN=<tok> python3 tools/08_mark_sent.py --run-dir <dir> --sent-date YYYY-MM-DD
```
Run dir consigliata: `runs/<report-slug>/` (PLAN/ committata, .tmp/ no, OUTPUT/ sì).

## Output
- `OUTPUT/outreach_<slug>.csv` — colonne: `name, domain, dr, email, email_tier,
  confirmed, source, score, weights_version, why_picked`. Una riga per persona,
  why_picked SEMPRE da template deterministico (componenti score + evidenze).
- `OUTPUT/run_log.json` — audit trail: esclusioni con motivo, swap quota, rimpiazzi,
  quota Hunter usata/residua, DR api hits, esito QA, sent_marked.
- Contatti discovery pushati nel DB (`enrichment_source=report-outreach`).
- Output Contract a valle: il CSV è l'input dell'invio (AppScript/manuale); il
  run_log è l'input dell'eval (`tests/eval/run_eval.py`).

## QA Gates
- `06_qa_gate.py` exit 0: row count 20-30, no duplicati (email, persona), tier C ≤ 3,
  confirmed coerente coi tier, verifier presente su ogni email Hunter/pattern,
  cooldown rispettato, why_picked mai vuoto, **nessun giornale blacklistato**, **max 2
  per giornale**, **DR gate TOP/MID rispettato** (DR vuoto esente). WARN: quota deviation,
  unrecorded_sends.
- Gate umano 1 (plan) e 2 (CSV) — vedi Workflow.
- Test: `python3 tests/run_tests.py` (82, deterministici, no rete).
- Eval: `python3 tests/eval/run_eval.py --golden tests/eval/golden_<slug>.json`
  (overlap@N + rank dei keep; pesi nuovi SOLO se migliora).
