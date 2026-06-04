---
date: 2026-05-29
type: decision
status: accepted
---

# PR outreach engine: standalone, email gratis a tier, discovery agentica

## Contesto

Serviva un engine topic-driven per il progetto PR (`work/new-off-page/OFFPAGE-SKILLS/PR/`): dato il Topic di un report (es. Nucleare), trovare giornalisti IT in target e popolare la CSV locked per topic. Esisteva già `outreach-publishers` (DB 2817 giornalisti, dashboard Fly.io, enrich tools, topic_graph). Vincolo forte di Alessandro: costo **zero** (no API a pagamento Hunter/Lusha/RocketReach), email **reale**, processo il più **deterministico** possibile (Opus pianifica, Sonnet esegue per risparmiare token).

## Decisione

Engine **fully standalone** in `work/new-off-page/OFFPAGE-SKILLS/PR/`, NON accoppiato a outreach-publishers (eccetto snapshot read-only `dr_lookup.json` domain→DR estratto una volta da `dashboard/data.json`). Tre scelte architetturali:

1. **Email gratis a 3 tier di confidence** (no verifica 100%): tier A = email pubblicata/scraped (`confirmed=true`), tier B = pattern dedotto, tier C = redazione (`confirmed=false`). Flag `confirmed` in colonna CSV R.
2. **Discovery agentica** via `WebSearch`/`WebFetch` nativi Claude Code (gratis), dentro agent Sonnet con SKILL.md rigida + QA gate Python. NON Python-puro (richiederebbe search API a pagamento).
3. **Scoring deterministico** `target_score` 0–100 (Python, pesi fissi 35/25/20/10/10); l'LLM è solo gate anti-falso-positivo + genera la prosa "perché in target", NON tocca il numero. Ranking "target over DR": DR solo tie-breaker.

## Alternative considerate

- **Estendere outreach-publishers** (riusare DB + dashboard): scartata — Alessandro vuole isolamento, il DB è contatti già noti mentre PR deve scoprire giornalisti nuovi per topic, e toccare il sistema LIVE è rischioso.
- **Verifica SMTP / API a pagamento per email "verificate"**: scartata — costo ≠ zero; SMTP gratis inaffidabile sui domini big (catch-all `gmail.com`/`rcs.it`, probing bloccato). Da qui il modello a tier con flag `confirmed` invece di un booleano verificato/no.
- **Discovery Python-puro con search API**: scartata — nessuna search API gratis e robusta; scraping diretto Google viola ToS e fa bannare l'IP.
- **LLM che pesa sul target_score**: scartata — perde riproducibilità; tenuto come gate + prosa.

## Conseguenze

Più facile: ripetibilità (stesso topic → stesso ranking), costo zero, nessun rischio sul sistema LIVE, output combacia col modello umano "100% personale / 50% journal". Più difficile: niente email "verificate" sui big (resta predizione marcata `confirmed=false`); la discovery dipende dai tool web di Claude (non eseguibile come cron Python headless puro); il DR copre solo i domini nello snapshot (altri → colonna G vuota, fill manuale Ahrefs).
