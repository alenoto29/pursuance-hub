# Proposal: add-report-outreach-skill

## Why

Ogni report off-page (output di report-writer) richiede oggi una selezione manuale e ad-hoc dei giornalisti a cui inviarlo: il PR engine scopre giornalisti nuovi per topic, il dashboard outreach-publishers tiene i contatti noti, ma nessuno dei due produce la lista finale unificata per un report specifico. Serve la skill "principale" di outreach per report: input `report.docx + topic + angle` → lista finale ~25 giornalisti (≈50% dal DB dashboard, ≈50% da discovery nuova), selezionati da uno scoring deterministico unico, con email trovate/verificate (Hunter.io) e DR (Ahrefs), in CSV con motivazione per pick.

## What Changes

- Nuova skill `report-outreach` in `work/seo/new-off-page/OFFPAGE-SKILLS/PR/skills/report-outreach/` (stesso repo skill del journalist-finder, che riusa per la discovery).
- Nuovo script deterministico di parametrizzazione + scoring unificato che valuta sia contatti dashboard sia candidati nuovi sulla stessa scala 0-100, con pesi versionati in config (non hardcoded): topic correlation, authority, recency articoli, e per i contatti dashboard anche storia outreach (`contact_count`, `last_contacted`, `response_status`).
- Quota mix 50/50 dashboard/nuovi come default soft: se un candidato outreached (dashboard) ha score più alto di un nuovo, vince lo score — la quota è un target, non un vincolo rigido.
- Nuova integrazione Hunter.io API (email finder + verifier + domain pattern fallback) — prima integrazione Hunter nel repo, chiave in `hunter.env` root (gitignored).
- Nuova integrazione Ahrefs API per DR live dei domini nuovi (oggi esiste solo snapshot statico `dr_lookup.json`).
- Output finale: CSV con `name, domain, dr, email, email_tier, confirmed, score, why_picked` (motivazione esaustiva e tracciabile al breakdown dello scoring).
- Eval harness: set di casi con esito atteso (golden list per topic pilota) per validare scoring e tuning pesi prima dell'adozione.

## Capabilities

### New Capabilities
- `report-outreach-scoring`: parametri e scoring deterministico unificato (dashboard + discovery) per la selezione dei ~25 giornalisti per report, mix 50/50 soft, creativity=0, stesso input → stesso output.
- `report-outreach-contacts`: risoluzione contatti per i candidati non in dashboard — Hunter.io email finder → verifier → fallback domain pattern; DR via Ahrefs API; tier A/B/C coerente con `email_tiers.md` esistente.
- `report-outreach-output`: contratto CSV finale (colonne, motivazione `why_picked` derivata dal breakdown, QA gate) + writeback verso dashboard via `POST /api/journalists/enrich`.

### Modified Capabilities

(nessuna — journalist-finder e dashboard restano invariati; la skill li consuma)

## Impact

- Nuova dir skill in `work/seo/new-off-page/OFFPAGE-SKILLS/PR/skills/report-outreach/` (SKILL.md + `tools/*.py` + `config/weights.json` + tests).
- Dipendenze esterne: Hunter.io API (piano Free verificato: 50 searches/mese — budget gate), endpoint pubblico Ahrefs DR gratuito (no key, verificato live), dashboard API live `https://papernest-outreach.fly.dev`.
- Riuso: `skills/journalist-finder/` (discovery Sonnet), `dr_lookup.json` (fallback DR), `email_tiers.md` (semantica tier), DB dashboard (campi `contact_count`, `last_contacted`, `response_status`, `expertise_tags`, `articles_count_6m`).
- Secret: `hunter.env` root + eventuale `ahrefs.env` (gitignored via `*.env`).
- Rischio principale: deliverability email patterned non verificate (tier B/C) → reputazione dominio mittente; gestito nel design.
