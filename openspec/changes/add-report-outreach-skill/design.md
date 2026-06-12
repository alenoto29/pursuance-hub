# Design: add-report-outreach-skill

> Rivisto post grill-me 2026-06-12 — 11 decisioni lockate con Alessandro (Q1-Q11 sotto).

## Context

Stato attuale:
- **PR engine** (`OFFPAGE-SKILLS/PR/`): discovery giornalisti nuovi per topic. Plan per topic, Sonnet scopre (`candidates.json`), Python deterministico scora (`01_scoring.py`, pesi: on_topic_articles 35, headline_match 25, recency 20, author_page 10, topic_focus 10) e scrive CSV locked.
- **Dashboard** (`outreach-publishers`, LIVE su Fly.io): SQLite con campi journalist utili: `contact_count`, `last_contacted`, `weeks_since_contact`, `response_status`, `articles_count_6m`, `last_article_date`, `expertise_tags`, `main_topic`, `authority`, `email_status`; publisher con `dr`. Topics m2m.
- **report-writer**: produce `report.docx` (topic + angle noti dal trigger).
- **Hunter.io**: account Free verificato 2026-06-12 (50 searches/mese, 100 verifications/mese, key in `hunter.env` root). Nessuna integrazione esistente.
- **Ahrefs**: endpoint pubblico **gratuito senza API key** verificato live 2026-06-12: `GET https://api.ahrefs.com/v3/public/domain-rating-free?target=<dominio>&output=json` → `domain_rating`. Snapshot `data/dr_lookup.json` (105 domini IT).

Vincoli ereditati (regole ferree PR): email MAI inventate (tier A/B/C + flag confirmed), determinismo totale negli script di scoring (no LLM, no rete, no system date — run_date dal plan), target over DR (DR = tie-breaker), 1 riga per persona.

## Goals / Non-Goals

**Goals:**
- Da `report.docx + topic + angle` → CSV finale ~25 giornalisti con score, email, DR, motivazione.
- Scoring unificato deterministico su scala comune ed **evidenze simmetriche** per dashboard e discovery.
- Mix 50/50 dashboard/nuovi come target soft (score vince sempre).
- Pesi versionati e tunabili via eval, non hardcoded.
- Loop chiuso: invii registrati nel DB → il run successivo vede la storia aggiornata.

**Non-Goals:**
- Invio email (resta manuale/AppScript; la skill registra solo l'avvenuto invio).
- Modifiche a journalist-finder o al backend dashboard.
- Scrittura del report (input, prodotto da report-writer).
- Mercati non-IT.

## Decisions (lockate in grill-me)

### D1 [Q1] — Sorgente "dashboard" = chiunque sia nel DB
Contattati e mai-contattati, indifferente: il valore è "contatto già risolto, zero costo Hunter". Il blocco history dello scoring distingue da solo (risposto ↑, bombardato senza risposta ↓, mai contattato = neutro). Due sorgenti, non tre.

### D2 [Q2] — Evidenze unificate: campi DB solo come pre-filtro
I campi DB (`expertise_tags`/`main_topic`/`journalist_topics`) servono SOLO a fare la shortlist dashboard (~30-40 nomi). Poi **Sonnet raccoglie evidenze articoli anche per loro**, stesso formato `candidates.json` dei discovery. Entrambe le sorgenti scorate sugli stessi dati (articoli on-topic, headline, recency). Motivo: topic_correlation vale 45/100 — evidenze asimmetriche = scala non comparabile = ogni tuning a valle è rumore. Scartata l'opzione solo-campi-DB (sparsi, stale, granularità grossa).

### D3 [Q3] — Authority = segnali a livello giornalista; DR fuori dal ranking
Authority (20 punti) = author page, job title (staff vs freelance, seniority), `years_exp`/`articles_count_6m` se presenti. **DR resta solo tie-breaker** (regola ferrea "target over DR" confermata anche qui): premia il dominio, non la pertinenza della persona. DR comunque nel CSV per valutazione umana. Se l'eval futura mostra che DR predice pickup → promozione in v2 con dati, non a sensazione.

### D4 [Q4] — Scoring 0-100, pesi versionati
`config/weights.json` con `weights_version` riportato in scored.json e CSV. Default v1:
| Blocco | Peso | Dashboard | Discovery |
|---|---|---|---|
| topic_correlation | 45 | evidenze articoli (D2) | evidenze articoli |
| authority | 20 | segnali giornalista (D3) | segnali giornalista |
| recency | 15 | data articolo on-topic più recente | idem |
| history (relationship+fatigue) | 20 | `response_status`, `contact_count`, `last_contacted` | **neutro fisso 10** |

Cooldown **flat 30gg hard** per tutti (escluso, non penalizzato). Config con due chiavi fin da subito (`cooldown_default`, `cooldown_responder`), entrambe 30 in v1 — differenziazione futura = cambio config, non codice. Penalità relationship: `contact_count >= 3` senza risposta → 0 punti blocco. Determinismo: no LLM, no rete, no system date nello scoring script; run_date dal plan; stesso input → output byte-identical.

### D5 [Q5] — Hunter su piano Free, ordine domain-search-first
Quota verificata: 50 searches + 100 verifications/mese → regge ~2-3 report/mese. Ordine chiamate ottimizzato: raggruppa selezionati per dominio → 1 `domain-search` per dominio (ritorna spesso email dirette dei giornalisti, non solo pattern) → `email-finder` solo per chi non esce → `email-verifier` su tutto. ~25 selezionati su ~15 domini ≈ 15 searches/run invece di ~28. Budget gate default **20 searches/run**; run log dichiara quota consumata/residua (da `GET /v2/account`). Cache `.tmp/hunter_cache.json` keyed (nome normalizzato, dominio): re-run gratis e idempotenti. Hunter chiamato SOLO sui selezionati, mai sul pool. Upgrade piano: si chiede coi numeri del pilota in mano, non prima.

### D6 [Q6] — DR via endpoint pubblico Ahrefs gratuito, lookup auto-crescente
Chain: `dr_lookup.json` (cache) → miss → `GET /v3/public/domain-rating-free` (no key, verificato live) → risultato scritto nel lookup (committato, cresce a ogni report). Rate limit non documentato → throttle 1 req/sec. DR mai inventato; miss totale = cella vuota, riga valida. Nota licenza: attribution Ahrefs richiesta se il DR finisce in materiale pubblicato (CSV interno: irrilevante). Il vincolo no-network vale solo per lo scoring script; il resolver DR è tool separato.

### D7 [Q7] — Il docx lo legge Sonnet in fase di piano
Pattern PR engine ("tutto il giudizio editoriale sta nel plan"), ma con **Sonnet al posto di Opus** (scelta esplicita Alessandro, costo ~zero): legge `report.docx` + topic + angle → `plan.json` con `topic_core` espanso + `headline_hooks` (numeri/claim notiziabili del report) + pesi override + run_date. Il gate umano post-plan (D10) fa da rete al giudizio più debole di Sonnet. Niente parsing Python del docx (keyword extraction meccanica = rumore).

### D8 [Q8] — Buffer 2× a monte + rimpiazzo a cascata in fase email
Discovery target 25-30 candidati; shortlist dashboard 30-40. Pool scorato ≈ 60. Selezione 25 → risoluzione email → ogni `no_email` rimpiazzato dal prossimo in classifica della stessa sorgente, finché lista piena o budget esaurito. Deterministico (ordine rimpiazzo = classifica), ogni rimpiazzo nel run log con motivo. Il buffer costa solo Sonnet (gratis); Hunter spende solo sui selezionati effettivi.

### D9 [Q9] — Loop chiuso: `08_mark_sent.py`
Dopo conferma umana "lista inviata": aggiorna via API `last_contacted` + `contact_count` per le righe del CSV (campagna = nome report). `response_status` resta manuale sul dashboard. Check al run successivo: righe del CSV precedente senza `last_contacted` aggiornato → warning "invii non registrati". Senza questo, cooldown e fatigue marciscono in 2 report.

### D10 [Q11] — Due gate umani: post-plan + post-CSV
Gate 1 dopo il plan Sonnet (2 min: topic_core/hooks giusti?) — protegge tutto il run a costo zero. Gate 2 = review finale pre-invio (esiste comunque: è Alessandro che invia). Nessun gate intermedio post-selezione: la selezione è deterministica e il costo a valle (≈15 searches Hunter free) non vale un'interruzione. Stesso pattern 2-fasi di `papernest-italian-final-check`.

### D11 [Q10] — Eval: golden review-based + smoke retrospettivo
(1) Run su NUCLEARE; (2) smoke check vs CSV NUCLEARE esistente (overlap < 40% = qualcosa di rotto); (3) review riga-per-riga di Alessandro (keep / drop+perché / manca-X, ~15 min) → golden v1; i "perché" dei drop → Gotchas/parametri. (4) Metrica: overlap@25 + posizione media dei keep. (5) Pesi si toccano SOLO se la metrica sale; ogni weights.json nuovo committato con motivazione. Lungo periodo: `response_status` accumulato via D9 → eval outcome-based gratis.

### D12 — why_picked da template deterministico
Motivazione composta da template + breakdown reale (es. "5 articoli on-topic ultimi 90gg (43/45); caporedattore energia, author page (16/20); ha risposto a outreach CHAMPIONS (12/12)"). MAI prosa LLM libera: stesso input → stessa motivazione, verificabile contro il breakdown.

## Risks / Trade-offs

- [Email patterned (tier B/C) bounce → reputazione dominio mittente → tutto l'outreach in spam] → verifier obbligatorio su ogni patterned; `invalid` mai in CSV come contatto; cap tier C 3/run; `confirmed` esplicito per chi invia.
- [Hunter free = 50 searches/mese] → domain-search-first + cache + budget gate 20 (D5); regge 2-3 report/mese, upgrade data-driven.
- [Sonnet pianifica peggio di Opus] → gate umano post-plan (D10); hooks sbagliati si correggono in 2 minuti prima di spendere il run.
- [Evidenze Sonnet variano tra run (web search non deterministica)] → il determinismo garantito è a valle: stesso `candidates.json` + stesso plan → stesso output. Il run log + plan committato rendono ogni run auditabile.
- [Endpoint Ahrefs free senza SLA/rate limit documentato] → throttle 1 req/s, cache permanente nel lookup; fallback = cella vuota, mai blocco pipeline.
- [Stesso giornalista in entrambe le sorgenti] → dedup pre-scoring su email + (nome normalizzato, dominio); vince la versione dashboard (ha la storia).
- [Invii non registrati (disciplina umana)] → `08_mark_sent.py` one-command + warning automatico al run successivo (D9).

## Migration Plan

Nessuna migrazione: skill nuova, additiva. Rollback = non usarla. Writeback dashboard su endpoint esistente idempotente.

## Open Questions

Tutte risolte in grill-me 2026-06-12:
1. ~~Ahrefs API~~ → endpoint pubblico free, verificato live (D6)
2. ~~Piano Hunter~~ → Free 50/100, verificato via `GET /v2/account` (D5)
3. ~~Cooldown default~~ → flat 30gg, due chiavi config (D4)
4. ~~Parsing docx~~ → lo legge Sonnet nel plan (D7)
