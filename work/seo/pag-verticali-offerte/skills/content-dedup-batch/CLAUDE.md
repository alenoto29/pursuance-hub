# CLAUDE.md — content-dedup-batch

Skill orchestrator per audit + auto-fix duplicate content sui build HTML pag-verticali-offerte.

## Cosa fa

Pipeline end-to-end single-command:

1. **Baseline** — misura similarity 4-gram Jaccard sui `<p>` editoriali di tutte le coppie del batch
2. **Nonsense fix** — riscrive paragrafi templated gibberish ("Edison gas analizza metano famiglia; ...") in italiano corretto
3. **Diversification** — riscrive boilerplate ripetuto con composite grammar deterministica per allontanare lessicalmente ogni coppia
4. **Re-measure** — itera (max 3) finche `similarity <= 0.15` (diff >= 85%)
5. **Report** — markdown finale in `reports/content-dedup-batch-YYYY-MM-DD.md`

## Quando usare

Trigger:
- "Esegui content-dedup-batch"
- "Fixa contenuto duplicato"
- "Check dedup su batch di pagine"
- Dopo ogni rigenerazione di build da skill `generate-supplier-page` o `generate-vertical-page` — il generatore reintroduce boilerplate identico che va ri-diversificato

## Come si invoca

```bash
# tutti i file
python3 work/seo/pag-verticali-offerte/skills/content-dedup-batch/scripts/run_pipeline.py

# 6 file random (seed deterministico)
python3 .../run_pipeline.py --random 6 --seed 42

# batch esplicito (substring match)
python3 .../run_pipeline.py --files "a2a/builds/luce,edison/builds/luce"

# dry-run (solo misura)
python3 .../run_pipeline.py --dry-run
```

## Vincoli non negoziabili

- Working tree GIT pulito a inizio (la skill fa pre-check, STOP se ci sono modifiche pendenti)
- Mai parafrasare `<p class="pvo-carousel-text">` / `pvf-quote` / `quote` (commenti utenti verbatim)
- Mai modificare prezzi / codici ARERA / CTA / schema JSON-LD
- Idempotenza: stessi input → stesso output (seed deterministico)

## File nella cartella

```
content-dedup-batch/
├── SKILL.md              ← spec completa
├── CLAUDE.md             ← questo file
├── scripts/
│   └── run_pipeline.py   ← orchestratore
└── references/           ← (futuro: pattern lists, lessico axis-specific)
```

Gli script di rewriting effettivi vivono in
`../content-differentiation-checker/scripts/` (riusati):
- `check_similarity.py` (metrica)
- `rewrite_nonsense_italian.py` (italiano)
- `rewrite_p_diversify.py` (lessicale)

## Output

- HTML modificati in-place (commit a parte)
- `reports/content-dedup-batch-YYYY-MM-DD.md` con baseline + final + verdict + file list
- Exit code 0 PASS, 1 FAIL

## Skill correlate

- `../content-differentiation-checker/` — metrica + rewrite scripts (componenti pipeline)
- `../../team-kit/skills/italian-proofreader/` — regole italiano standard Treccani (questa skill segue gli stessi vincoli)
- `../../team-kit/skills/page-checker/` — diverso scope: audit pagine LIVE via URL fetch (H1/H2, fact-check, italiano vs benchmark Paisà)

## Stato

v0.1 — bozza. Da stabilizzare con 3-5 run reali su batch diversi.
