# Add report-writer pipeline (stage 3-5: brief → report .docx)

## Why

La pipeline report off-page papernest oggi si ferma allo **stage 2**: `report-consultant`
(`papers-references/`) produce un **Brief consultant** (2 angoli + 10 analisi feasible) ma
per principio NON calcola numeri — suggerisce le analisi, non i risultati. Manca tutto lo
stage che trasforma il brief + la scelta di Alessandro (1 angolo + 3-4 analisi) nel
**Report** vero e proprio (`.docx` data-driven da pitchare ai giornalisti top-tier IT).
Il CLAUDE.md di papers-references lo dichiara esplicito: *"Stage-3 report writer: NON ancora
built."* Questo change lo costruisce, come pipeline a 3 draft con gate umano tra ognuno.

## What Changes

- **Nuovo progetto standalone** `work/new-off-page/OFFPAGE-SKILLS/PR/report-writer/` (consuma il brief di
  papers-references read-only; NON tocca l'advisor). Tre skill peer + `tools/` condivisi.
- **Tre skill, una per stage** (decisione grilling 2026-06-01: "una skill per punto, ognuna
  sa perfettamente cosa fare"):
  - `report-deep-draft` (stage 3): brief + pick → **calcola i numeri** delle analisi scelte →
    draft 1 `.docx` con proposta dell'intero report + appendice domande/commenti.
  - `report-visual-draft` (stage 4): draft 1 + feedback → **grafici matplotlib branded**
    embeddati + **gate `italian-proofreader`** → draft 2 `.docx` + appendice domande/commenti.
  - `report-final-draft` (stage 5): draft 2 + feedback → draft 3 finale, pulito (NO appendice),
    gate proofreader finale → deliverable.
- **Numeri calcolati da Python deterministico, MAI da ragionamento LLM** (vincolo derivato
  dall'iron rule del repo "mai inventare numeri"): tool di fetch dei feed open + compute.
  Analisi non calcolabili (es. metodo `hard` non implementato) → **flag esplicito "da
  calcolare"**, mai un numero finto. Opus scrive la narrativa ATTORNO ai numeri veri.
- **Gate human-in-the-loop file-based**: draft 1-2 finiscono con appendice "Domande per
  continuare" + "Commenti finali"; Alessandro risponde in chat come prompt → Claude
  trascrive in `<TOPIC>/feedback/draftN.md` (contratto ri-eseguibile + traccia). La skill
  successiva legge quel file come input. Il draft finale è pulito (appendice rimossa).
- **Grafici**: tool `tools/` matplotlib con palette/font papernest → PNG embeddati nel docx;
  sidecar CSV/JSON opzionale per riuso Flourish quando il report andrà a web.

## Capabilities

### New Capabilities
- `report-deep-draft`: stage 3 — consuma brief + pick (1 angolo + 3-4 analisi), calcola in
  modo deterministico i numeri delle analisi feasible, produce il draft 1 `.docx` (proposta
  intero report + numeri veri + appendice domande/commenti) e il contratto feedback.
- `report-visual-draft`: stage 4 — consuma draft 1 + feedback, aggiunge grafici matplotlib
  branded embeddati, passa il gate `italian-proofreader`, produce il draft 2 `.docx` +
  appendice domande/commenti aggiornata.
- `report-final-draft`: stage 5 — consuma draft 2 + feedback, produce il draft 3 finale
  pulito (no appendice), gate proofreader finale, deliverable pronto.

### Modified Capabilities
<!-- Nessuna: report-consultant (stage 2) resta invariato; report-writer lo legge read-only. -->

## Impact

- Affected specs: `report-deep-draft`, `report-visual-draft`, `report-final-draft` (3 nuove).
- Affected code: nuovo `work/new-off-page/OFFPAGE-SKILLS/PR/report-writer/` (3 skill + `tools/` condivisi:
  feed fetch, compute deterministico, docx writer, chart gen; + `references/` brand style +
  `<TOPIC>/` working dir + `<TOPIC>/feedback/`).
- Read-only dependency: `work/new-off-page/OFFPAGE-SKILLS/PR/papers-references/<TOPIC>/brief.md` (Output
  Contract dello stage 2) + `references/energy_data_sources.md` e `methods_toolkit.md` di
  papers-references (feed + metodi). Nessun accoppiamento runtime con l'advisor.
- Reuse: `italian-proofreader` (`work/team-kit/skills/italian-proofreader/`) come gate
  linguistico negli stage 4-5.
- Nuove dipendenze Python: `python-docx` (docx), `matplotlib` (chart). Feed fetch via stdlib
  (urllib) come `fetch_papers.py` dell'advisor, dove possibile.
- NON affected: `report-consultant`/papers-references, `PR/`, `outreach-publishers/`, whale.
- Glossario: CONTEXT.md già aggiornato (grilling 2026-06-01) con `Report (off-page)`,
  `Brief consultant`, `report-writer (progetto)` + pipeline relation.
