# Content Dedup Cluster Kit — Auto-Rewrite (agent-in-the-loop)

**Date**: 2026-05-20
**Status**: Draft (in review)
**Owner**: Alessandro
**Scope**: estensione `work/team-kit/skills/content-dedup-cluster-kit`

## Context

Il kit `content-dedup-cluster-kit` oggi **rileva e suggerisce** ma non riscrive (Runtime Rule 6: "mai modificare il sorgente"; ADR 2026-05-19: "zero LLM call"). Conseguenza: quando un batch di pagine è troppo simile, l'editor deve diversificare a mano usando le alternative del lexicon-suggester. Lento su batch grossi.

Caso reale che motiva l'estensione — fornitore **Iren**, 4 assi (`luce`, `gas`, `prezzo-fisso`, `prezzo-variabile`) in `work/pag-verticali-offerte/fornitori-vert/iren/builds/`. Misura `check_pvo_similarity.py --mode page`:

| Coppie (6 su 6) | Jaccard 4-gram | QA gate (≤0.15) |
|---|---|---|
| tutte | 0.557 – 0.647 | ❌ FAIL |

~56–65% duplicato cross-asse (intro + testo combinati), non solo gli intro paragrafo. Gli intro differiscono solo per swap "variabile↔fisso" (~99% identici).

**Obiettivo**: dare al kit una modalità **auto-rewrite** che porti ogni coppia sotto soglia (0.15 Jaccard) riscrivendo la prosa, preservando dati e struttura, e funzionando su qualsiasi agente host (Claude Code, Codex, Antigravity/Gemini) — il kit è cross-platform.

## Decisioni (raccolte in brainstorming 2026-05-20)

| # | Decisione | Valore |
|---|---|---|
| 1 | Soglia target | **0.15** Jaccard 4-gram (allineata alla QA gate kit, non 0.20) |
| 2 | Dove vive | Dentro il kit (no skill separata) |
| 3 | Motore rewrite | **Agente host che gira la skill** (Claude/GPT/Gemini), via handoff JSON. NON API hardcoded |
| 4 | Strategia multi-pagina | **Anchor + riscrivi le altre**: 1 pagina intatta, le altre scese sotto soglia vs anchor E vs già-riscritte |
| 5 | Selezione anchor | Per **priorità SEO** da config (ordine fisso) |
| 6 | Loop control | **Max N iter** per pagina (default 4), poi best-effort + WARN. Mai loop infinito |
| 7 | Integrazione | Nuovo script + flag opt-in `--auto-rewrite` sul router. Audit-by-default invariato |

## Architettura

Componente nuovo: `scripts/auto_rewrite.py`. Il router `run_content_dedup_cluster.py` riceve `--auto-rewrite` (default OFF). Senza flag il kit resta **audit-only, zero-LLM** come oggi.

**Principio motore agent-agnostic**: lo script è deterministico e LLM-free (riprende "zero LLM call" dell'ADR — nessun SDK, nessuna API key, nessun modello hardcoded). La generazione della prosa è delegata all'**agente host** via file JSON di handoff. Stesso meccanismo su Claude/GPT/Gemini perché si scambia solo JSON, nessuna dipendenza vendor.

**Riuso codice esistente (no duplicazione):**
- `check_pvo_similarity.py` → `visible_text`, `make_words`, `make_shingles`, `score_pair` per il Jaccard
- `lexicon_suggester.py` → `suggest` per gli N-gram condivisi anchor↔target = esattamente cosa spezzare
- gate esistenti (`proofread_output`, `languagetool_check`) → ri-validano l'output riscritto

## Handoff turn-based (script = arbitro, agente = scrittore)

SKILL.md istruisce l'agente host a iterare:

```
python3 auto_rewrite.py prepare --fornitore iren
   → scrive .tmp/rewrite_task.json:
     {
       "target_page": "prezzo-variabile",
       "iteration": 1,
       "nodes": { "<node_id>": "testo attuale", ... },
       "anchor_reference_text": "... (NON assomigliare a questo) ...",
       "forbidden_ngrams": ["su questa pagina trovi tutte", ...]
     }

[AGENTE HOST riscrive i nodi seguendo le regole → .tmp/rewrite_response.json]
     { "<node_id>": "nuovo testo", ... }

python3 auto_rewrite.py apply --fornitore iren
   → reinserisce per node_id, valida token protetti pre==post,
     ri-scora Jaccard, gira proofreader + LanguageTool
   → stdout JSON: { "target_reached": bool, "sim_after": float,
                    "iteration": n, "next": bool, "warnings": [...] }

ripeti prepare→apply finché target_reached || iteration == max_iter
```

L'agente legge `rewrite_task.json`, applica le regole italiane (registro "tu", preserva i token, diverge dall'anchor, spezza i `forbidden_ngrams`) e scrive `rewrite_response.json`. Nessun vincolo di vendor.

## Flusso loop completo (per pagina non-anchor, in ordine priorità)

```
1. anchor scelta da config (anchor_priority[0])
2. estrai SOLO i nodi-testo prosa riscrivibili (id stabile per nodo)
   — niente round-trip dell'HTML grezzo (rischio mangle struttura)
3. calcola sim vs anchor + vs pagine già riscritte
4. se tutte < 0.15 → STOP pagina (già differenziata)
5. raccogli N-gram condivisi → rewrite_task.json
6. agente host riscrive → rewrite_response.json
7. reinserisci per node_id (nodi protetti mai estratti → intatti)
8. valida preservazione token; ri-scora; proofreader/LT
9. se < target → salva; se iter == max_iter → tieni la versione con sim
   più bassa ottenuta + WARN nel report
```

Le pagine sono processate in ordine di priorità; ogni nuova pagina deve scendere sotto soglia **vs anchor E vs tutte le già-riscritte** (evita che il fix della coppia A riapra la coppia B).

## Estrazione nodi e preservazione (contract)

Non si manda l'HTML grezzo all'agente. Si parsa l'HTML, si estrae una lista di **nodi-testo prosa riscrivibili** (visible text dentro `<p>`, `<h2>`, `<h3>`, `<li>`) che NON stanno dentro container protetti. Ogni nodo ha un id stabile. L'agente riscrive per id. I nodi protetti non vengono mai estratti → restano intatti.

**Mai alterato (protected):**
- Prezzi, `€/kWh`, `€/Smc`, `%`, date
- Codici ARERA (`PUN`, `PSV`, `F0`/`F1`, codice offerta)
- CTA constants `$IT_NRJ_*$` — **preservati come token verbatim** dal validatore (un nodo prosa che contiene una CTA inline viene comunque riscritto, ma se la CTA sparisce la rewrite di quel nodo è rifiutata)
- `href` dei link + nomi propri fornitori (whitelist: Iren, ...) — il testo anchor del link può cambiare ma href + nome entità restano
- JSON-LD schema, dashboard offerte, recensioni/citazioni → **interi blocchi skippati** (mai estratti, via container protetti)
- Struttura HTML / wrapper Gutenberg / classi CSS → preservata (swap solo dei text-node)

**Gate preservazione**: dopo il reinserimento, il validatore confronta i token protetti presenti prima e dopo nella prosa. Se un prezzo/codice sparisce o cambia → la rewrite di quel nodo è **rifiutata** (retry nell'iterazione successiva o keep originale). L'auto-rewrite è inoltre avvolto dagli stessi gate qualità già nel kit: se proofreader/LanguageTool restituiscono finding blocking, l'iterazione conta come fallita.

## Config

`sub-skills/pvo/autorewrite-config.yaml` (delta per cluster, override da CLI). `sub-skills/xy/` avrà il suo. Site = nessun auto-rewrite (fallback, non differenzia batch).

```yaml
threshold: 0.15           # Jaccard 4-gram, allineato QA gate kit
ngram: 4
max_iter: 4               # cap per pagina, poi best-effort + WARN
anchor_priority:          # prima = anchor (resta intatta)
  - luce
  - gas
  - prezzo-fisso
  - prezzo-variabile
backup_dir: .stash-backup/auto-rewrite/   # gitignored (commit 61350f9)
```

Nota: nessun campo `model` — il motore è l'agente host.

## Output / backup / report

- Backup originali in `.stash-backup/auto-rewrite/<date>/<fornitore>/<asse>/` PRIMA di mutare (rollback manuale possibile)
- Muta `codice_intro.html` + `codice_testo.html` in place
- Report append a `reports/content-dedup-cluster-kit-YYYY-MM-DD.md`: per pagina → iter usate, sim before→after, `target_reached`, WARN
- Output Contract JSON esteso: array `auto_rewrite[]` con `{page, anchor, iterations, sim_before, sim_after, target_reached, warnings[]}`

## Testing

- **Unit**: validatore preservazione token (pre==post); round-trip estrazione/reinserimento nodi su fixture HTML (testo dentro/fuori container protetti)
- **`--dry-run` / stub**: `apply` con `rewrite_response.json` identico all'input → testa plumbing + scoring + validazione senza agente
- **Golden Iren**: dopo il loop, asserisci tutte e 6 le coppie < 0.15 + proofreader PASS + token protetti invariati

## ADR

Addendum a `vault/decisions/2026-05-19_content-dedup-cluster-kit-expansion.md`:
- Auto-rewrite è **opt-in** (`--auto-rewrite`, default off); il path audit resta zero-LLM
- Motore = agente host via handoff JSON (`rewrite_task.json` / `rewrite_response.json`), non API vendor
- Nessuna nuova dipendenza (no SDK, no JVM extra oltre LanguageTool già presente)

## Alternatives considered

- **Script chiama API Anthropic direttamente** — scartato: lega il kit a un vendor, rompe il design cross-platform (colleghi su Codex/Gemini), richiede API key + costo per run, viola "zero LLM call".
- **Skill separata "differentiator"** — scartato: duplica path-detect/scoring/lexicon, drift, contraddice "dentro il kit".
- **Auto-rewrite come 5° gate inline sempre attivo** — scartato: ogni run rischia di mutare file, confonde la semantica audit. Mantenuto dietro flag opt-in.
- **Deterministico puro (solo swap lexicon/openers)** — scartato: italiano robotico, fail probabile dei gate proofreader, e improbabile scendere da 0.60 a 0.15 con soli swap.

## Out of scope

- **Generalizzazione a tutti i fornitori `fornitori-vert/`**: questa implementazione targetizza SOLO **Iren** (pilota). Il codice può prendere `--fornitore` ma viene esercitato/testato solo su Iren. Estensione agli altri fornitori = follow-up separato.
- Riscrittura di dashboard/tabelle offerte, schema, recensioni (dati, non prosa)
- Generazione di pagine nuove (questo è solo differenziazione di pagine esistenti)
- Auto-rewrite per cluster `site` (fallback)

## Related

- Skill: `work/team-kit/skills/content-dedup-cluster-kit/`
- ADR base: `vault/decisions/2026-05-19_content-dedup-cluster-kit-expansion.md`
- Caso pilota: `work/pag-verticali-offerte/fornitori-vert/iren/builds/`
