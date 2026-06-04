# Model-eval routing system + contract-check enforcement

- **Data**: 2026-06-04
- **Tipo**: ADR (architettura, hard-to-reverse)
- **Stato**: Accettata (grilling `/grill-with-docs`, 5 fork risolti)
- **Contesto progetto**: `personal/evals/model-routing/` + `work/skills/contract-checks/`

## Contesto

Audit del sistema ha rilevato che la **verifica era decorativa, non portante**:
- `contract-checks/run_all.py` stampava `FAILED` ma usciva `exit 0` → nessun gate reale; ROUTING.md aveva 13 ref rotti non rilevati.
- Eval harness `model-routing/` costruito ~2026-03-28, `results/` vuoto a 70+ giorni → 0 run. Protocollo era **fully manual** (incolla case in sessione fresca, scora a mano): non ha scalato.
- Tier modello in `ROUTING.md` (opus/sonnet/haiku) assegnati senza dati.

Obiettivo: rendere verifica + eval **eseguibili e bloccanti**, con dashboard leggibile da chi entra nel team ("per questo task usa questo modello").

## Decisione

Cinque fork, decisi nel grilling:

1. **Eval engine = Hybrid.** Auto backbone (harness Python → ogni modello del roster, backend `openrouter` o `ollama` per-modello, prompt single-shot → **judge panel** scora → JSON per-run) + manual lane (2-3 case agentici girati a mano in Claude Code, tool use reale). Stesso `results/`. **Judge = media Opus 4.8 + GPT 5.5** (critical-failure = unione; divergenza >15pt → review manuale).
2. **Model roster = 9**: Opus 4.8, Sonnet 4.6, Haiku 4.5, DeepSeek, Gemini Flash, Gemini 3.5, Kimi, Qwen, GPT 5.5. Backend per modello: OpenRouter (default) o Ollama (locale, gratis).
3. **Ranking = assi separati + regola soglia.** Mai un composite score unico. Tre assi grezzi (Quality 0-100, Cost $/run + $/Mtok, Speed tok/s) + Value (quality/$). Routing rule per Task family = "modello più cheap con Quality ≥ Q_family".
4. **Dashboard = standalone embed-ready.** `model-evals.html` single-file self-contained che legge `results/index.json`; progettato come pannello includibile nel futuro SEO-team dashboard. NON dentro entity (dominio Grafo-sito diverso).
5. **Enforcement contract-check = `.githooks/` committato + pre-commit bloccante.** `run_all.py` esce `1` su FAIL / `0` su WARN. `git config core.hooksPath .githooks` (1×/laptop). Rollout: fix-to-green PRIMA (13 ref ROUTING + outreach_data), poi accendi il blocco.

## Alternative scartate

- **Fully automated API+judge**: massima ripetibilità ma cieco sul comportamento agentico (tocca file sbagliati? over-ask?), proprio dove Claude Code vale. Scartato → tenuto come backbone ma con manual lane a copertura.
- **Fully manual**: massima fedeltà agentica ma è esattamente ciò che ha prodotto 0 run in 70 giorni. Scartato.
- **Composite score pesato**: un numero solo, ranking facile, ma opaco e bikeshedding sui pesi; nasconde il tradeoff a chi entra. Scartato → assi separati.
- **Solo frontiera di Pareto**: onesto ma non dà una reco secca al newcomer. Scartato → soglia per reco + tradeoff comunque visibile nel chart.
- **Tab dentro entity dashboard** / **nuovo hub tabbed subito**: coupling di domini diversi / scope creep. Scartato → standalone embed-ready.
- **pre-commit locale `.git/hooks/`** / **PreToolUse settings.json**: non versionato e drifta tra laptop / machine-specific e fragile mid-task. Scartato → `.githooks/` committato.

## Perché funziona

- Sposta la verifica dalla **prosa** (istruzioni CLAUDE.md ignorabili, QA Gate testuali) al **codice eseguibile bloccante** (exit code + pre-commit + judge automatico).
- Backbone auto tiene la dashboard fresca (cron-abile) senza dipendere dalla disciplina manuale che è già fallita.
- Assi separati + soglia dà a chi entra UNA risposta per task senza nascondere il costo.
- `.githooks/` committato = portabile su entrambi i laptop + condivisibile col team, coerente col workflow multi-PC.

## Revisitare quando

- Nuovo rilascio modello (re-run sweep, aggiorna `roster.json` + `prices.json`).
- 2 fallimenti in 5 run di produzione per una Task family (segnale che la soglia o la reco è sbagliata).
- Costo OpenRouter dello sweep cresce oltre soglia accettabile (ridurre roster o frequenza).

## Riferimenti

- Glossario: `CONTEXT.md` § "Lingua — Model evals / routing" + § Contract check FAIL/WARN.
- Famiglie + pesi: `personal/evals/model-routing/TASK_FAMILIES.md`.
