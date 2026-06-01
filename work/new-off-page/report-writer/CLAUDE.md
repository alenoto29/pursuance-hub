# CLAUDE.md — report-writer (stage 3-5: brief → report .docx)

Engine che trasforma un **Brief consultant** (output stage 2, `papers-references/<TOPIC>/brief.md`)
+ la scelta di Alessandro (1 angolo + 3-4 analisi) nel **Report** off-page papernest: un
`.docx` data-driven da pitchare ai giornalisti top-tier IT. Tre stage, tre draft, gate umano
tra ognuno.

> Distinto da `papers-references`/`report-consultant` (advisor: SUGGERISCE le analisi, non
> calcola numeri). Qui si CALCOLA e si SCRIVE il report. Vedi `CONTEXT.md` → `Report (off-page)`,
> `Brief consultant`, `report-writer (progetto)`.

## Iron rule (non negoziabile)

**I numeri vengono da tool Python deterministici, MAI da ragionamento LLM.** Un LLM che
"calcola" = un LLM che inventa = viola "mai inventare numeri" (iron rule del repo). Opus
scrive solo la narrativa ATTORNO ai numeri prodotti dai tool. Analisi non calcolabile →
flag `[DA CALCOLARE: motivo]`, mai un numero finto.

## Pipeline (3 stage, gate umano tra ognuno)

```
2  (upstream) report-consultant → papers-references/<TOPIC>/brief.md   # 2 angoli + 10 analisi

3  report-deep-draft   → <TOPIC>/draft1.docx   + <TOPIC>/feedback/draft1.md
     valida brief + risolvi pick → fetch feed → COMPUTE numeri (tool) → Opus scrive narrativa
     → draft1.docx (NO grafici) + appendice "Domande per continuare" / "Commenti finali"
     ⤷ GATE: Alessandro risponde in chat → trascrivi VERBATIM in feedback/draft1.md

4  report-visual-draft → <TOPIC>/draft2.docx   + <TOPIC>/feedback/draft2.md
     leggi draft1 + feedback/draft1.md → applica feedback → grafici matplotlib branded
     (SOLO da numeri calcolati) → embed → gate italian-proofreader → draft2.docx + appendice
     ⤷ GATE: Alessandro risponde → trascrivi VERBATIM in feedback/draft2.md

5  report-final-draft  → <TOPIC>/report-final.docx
     leggi draft2 + feedback/draft2.md → commenti finali → RIMUOVI appendice →
     gate italian-proofreader finale → report-final.docx (deliverable pulito)
```

## Struttura

```
report-writer/
  CLAUDE.md                      # questo file
  skills/
    report-deep-draft/SKILL.md   # stage 3 (opus-xhigh)
    report-visual-draft/SKILL.md # stage 4
    report-final-draft/SKILL.md  # stage 5
  tools/                         # deterministici, NO LLM
    00_validate_brief.py         # parse+valida brief.md, risolvi pick (angolo + ids)
    compute.py                   # metodi feasible MVP (stdlib statistics); hard → [DA CALCOLARE]
    docx_writer.py               # build .docx (python-docx): report + numeri + embed PNG + appendice
    charts.py                    # PNG matplotlib branded da numeri calcolati (+ sidecar CSV/JSON)
    feeds/                       # adapter per-feed open (pilot-driven, non speculativi)
  references/
    brand.py                     # palette/font papernest per i grafici
  <TOPIC>/                       # working dir per-topic
    draft1.docx draft2.docx report-final.docx
    .tmp/                        # raw feed scaricati (checkpoint, non committato)
    feedback/draft1.md draft2.md # gate trascritto (input allo stage successivo)
    charts/                      # PNG + sidecar dati (opzionale)
```

## Input / deps

- Input stage 3 = trigger `report-draft <topic> | angle: A | analyses: 1,3,5,7` (default = Recommended
  combo del brief). Legge `papers-references/<TOPIC>/brief.md` read-only.
- Feed + metodi: riusa `papers-references/references/energy_data_sources.md` (quali feed) +
  `methods_toolkit.md` (quali metodi, difficulty ladder Easy/Med/Hard).
- ARERA già su disco in `work/arera/<date>/` + derivati in `work/costanti/` — riusa prima di ri-scaricare.
- Deps nuove: `python-docx`, `matplotlib`. Compute = stdlib `statistics` (no scipy/pandas per MVP).
- Gate linguistico: `work/team-kit/skills/italian-proofreader/`.

## Stato

- Scaffold + spec OpenSpec (`openspec/changes/add-report-writer-pipeline/`).
- Feed adapter + metodi compute: implementati pilot-driven (vedi tasks.md gruppo 6).
