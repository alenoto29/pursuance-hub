## Why

`serp-ranking` answers "dove sta papernest.it questa settimana": un dominio noto, geo IT, trend nel tempo. Serve l'analisi opposta e nuova: dato un **keyword-set** di un verticale in cui non siamo (76 kw ES "alarmas para casa"), scoprire **chi sono i main actor** — chi domina la SERP nel complesso, con quali URL, su quali cluster di query — e produrre una lista di URL/kw pulita e copiabile da incollare in Ahrefs, dove poi si leggono traffico, volumi e traffic value per pagina.

Farlo dentro `serp-ranking` non funziona: quel progetto ha geo IT hardcoded, un solo `keywords.txt`, e la sua storia in `data/runs/` presuppone continuità del keyword-set (nel working tree corrente le kw ES hanno già sovrascritto quelle IT — va ripristinato).

## What Changes

- Nuovo progetto **`work/seo/serp-landscape/`**, indipendente da `serp-ranking`: analisi one-shot keyword-first di un mercato, non tracking longitudinale di un dominio.
- **Ripristino** di `work/seo/serp-ranking/keywords.txt` alle 107 kw IT da `HEAD` (le 76 kw ES migrano nel nuovo progetto come primo keyword-set).
- Fetch SERP via Serper.dev con **geo/lingua configurabili** (`gl`/`hl` da config, non hardcoded), top-N organici per kw, snapshot immutabile datato.
- **Nessun dominio privilegiato**: analisi di mercato pura, papernest.es è un competitor come gli altri (se compare).
- **Import volumi Ahrefs**: export Keywords Explorer (UTF-16 TSV) già disponibile per le 76 kw — `volume`, `cpc`, `difficulty`, `parent_keyword`, `traffic_potential`, `intents` entrano nello snapshot al momento della raccolta.
- **Aggregato**: leaderboard domini per visibility score CTR-weighted **e pesato per volume di ricerca**, più value share (volume × CPC), copertura, posizione mediana, kw dove sono #1.
- **Dettaglio URL**: tabella URL → kw su cui ranka, posizione, e **URL copiabili** (singolo + bulk "copia tutti") pronti per Ahrefs Site Explorer / Batch Analysis.
- **Export file** accanto al report: `exports/urls.txt` (URL deduplicati, ordinati per visibility) e `exports/keywords.txt` (keyword-set per Ahrefs Keywords Explorer, da cui prendi volumi).
- **Tipizzazione attori** (vendor / comparatore / marketplace / media / altro) da lista curata + euristiche, così "chi domina" si legge separando chi è attaccabile da chi no.
- **Clustering doppio**: per URL (quali query ogni pagina si prende) e per `Parent Keyword` Ahrefs (quali topic presidiano i main actor).
- Report HTML self-contained (stessa forma di `ranking-report-standalone.html`: un file, zero server).
- **Fuori scope v1** (deferred esplicito): traffico e traffic value per URL — restano lettura manuale in Ahrefs Site Explorer, alimentata dagli export del tool.

## Capabilities

### New Capabilities
- `serp-landscape-collection`: raccolta SERP keyword-first per un keyword-set con geo/lingua configurabili, snapshot immutabile datato, gestione costi ed errori per keyword.
- `serp-landscape-analysis`: aggregazione dello snapshot in leaderboard domini (visibility CTR-weighted, copertura, posizione mediana), tipizzazione attori e clustering keyword→URL.
- `serp-landscape-report`: report HTML self-contained + export `urls.txt` / `keywords.txt` con copia URL singola e bulk per il workflow Ahrefs manuale.

### Modified Capabilities
<!-- Nessuna: serp-ranking non cambia comportamento; il ripristino di keywords.txt è un fix di working tree, non un cambio di requisito. -->

## Impact

- **Nuovo**: `work/seo/serp-landscape/` (`run.py`, `analyze.py`, `config.json`, `keywords/`, `data/volumes/`, `data/runs/`, `exports/`, `references/actor-types.json`, `CLAUDE.md`).
- **Input esterno**: export Ahrefs `~/Downloads/google_es_alarma-casa-alarma-casa-si_overview_2026-08-11_13-00-04.csv` (76 righe, match 76/76 col keyword-set) copiato in `data/volumes/es-alarmas__ahrefs-2026-08-11.csv`.
- **Toccato**: `work/seo/serp-ranking/keywords.txt` (solo ripristino da `HEAD`). Codice di `serp-ranking` invariato: la logica Serper viene copiata e adattata, non importata — i due progetti divergono su geo, paginazione e obiettivo.
- **Registro**: nuova riga in `work/seo/PROJECTS.md`.
- **Dipendenze**: `requests` (già in uso). Chiave Serper in `serp-landscape/serper.env` (gitignored via `*.env`), copia della stessa key.
- **Costo Serper**: ~2 pagine × 76 kw ≈ 152 crediti per run ≈ $0.05. Nessuna paginazione profonda: senza un dominio da inseguire, non serve andare oltre la top-20.
- **Workflow a valle**: `exports/urls.txt` alimenta il passaggio manuale in Ahrefs Site Explorer / Batch Analysis per traffico e traffic value per pagina. I volumi non servono più a valle: sono già in input.
