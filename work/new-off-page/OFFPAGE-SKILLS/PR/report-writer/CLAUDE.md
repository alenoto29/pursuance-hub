# CLAUDE.md — report-writer (hub pipeline report off-page)

Hub di orchestrazione della pipeline report intera: da topic+angle a `report-final.docx`.
Sibling `papers-references/` (advisor) resta separato — letto read-only. Vedi `CONTEXT.md`
→ `Report (off-page)`, `Brief consultant`, `report-writer (progetto)`.

## Iron rule (non negoziabile)

**I numeri vengono da tool Python deterministici, MAI da ragionamento LLM.** Un LLM che
"calcola" = un LLM che inventa = viola "mai inventare numeri" del repo. Opus scrive solo
narrativa ATTORNO ai numeri da tool. Analisi non calcolabile → `[DA CALCOLARE: motivo]`.

## Pipeline completa (6 skill + 2 gate umani)

```
1  grill-off stage:intent
     INPUT: topic + angle grezzo
     OUTPUT: <TOPIC>/intent.md

2  papers-references (sibling)
     INPUT: intent.md
     OUTPUT: papers-references/<TOPIC>/brief.md  (Brief consultant: 2 angoli + 10 analisi)
     ⤷ Alessandro picka: 1 angolo + 3-4 analisi

3  analyzer
     INPUT: brief.md + pick
     OUTPUT: build_xlsx.py + topic_analysis.xlsx + numbers.json (con report_keys) +
             build_xlsx_verify.py (exit 0) + analysis_summary.md
     ⤷ GATE 1: giudice off-page rivede analysis_summary.md + foglio Dashboard xlsx
       → verdetto via prompt → trascritto VERBATIM in testa al brief di uscita
       → OK → step 4 | NOT-OK → grill-off stage:issue → fix → analyzer patch (loop max 3)

     ⚠️ LOOP GUARD: ciclo analyzer ↔ grill-off issue MAX 3 iterazioni.
     Alla 3ª iterazione senza OK → STOP. Segnalare motivo specifico del blocco
     (cosa non ha convinto in ogni iterazione). Non generare un 4° fix brief.

4  grill-off stage:structure
     INPUT: analysis_summary.md + numbers.json[report_keys] + verdetto gate 1
     OUTPUT: brief_write.md + brief_graph.md + brief_layout.md
     ⤷ Tutti i valori computati = {placeholder} da report_keys. MAI numeri letterali calcolati.
     ⤷ validate_briefs.py exit 0 obbligatorio prima di procedere

5  validate_briefs.py  [tool deterministico]
     INPUT: brief_write.md + brief_graph.md + brief_layout.md + numbers.json
     OUTPUT: exit 0 (PASS) | exit 1 (STOP — chiavi orfane da correggere)
     python3 tools/validate_briefs.py \
       --briefs <TOPIC>/brief_write.md <TOPIC>/brief_graph.md <TOPIC>/brief_layout.md \
       --numbers <TOPIC>/numbers.json

6a  writer  [parallelo con 6b]
     INPUT: brief_write.md + numbers.json (risolve {placeholder})
     OUTPUT: <TOPIC>/report_text.md + writer_log.json

6b  grapher  [parallelo con 6a]
     INPUT: brief_graph.md + numbers.json
     OUTPUT: <TOPIC>/charts/*.png + charts/*.json (sidecar)

7  compose-and-review  [passo 1: assemble]
     INPUT: report_text.md + charts/ + brief_layout.md + numbers.json
     OUTPUT: <TOPIC>/report_draft.docx
     ⤷ Gate riconciliazione: ogni numero nel testo + ogni valore nei chart sidecar
       deve risalire a una chiave di report_keys. Orfano = STOP con lista.

     ⤷ GATE 2: umano rivede report_draft.docx
       → verdetto trascritto VERBATIM in <TOPIC>/feedback/draft_final.md

7  compose-and-review  [passo 2: finalize — dopo gate 2]
     INPUT: report_draft.docx + feedback/draft_final.md
     OUTPUT: <TOPIC>/report-final.docx
     ⤷ Applica feedback → rimuove scaffolding → italian-proofreader → has_appendix == False
```

## Naming artefatti (canonical — non modificare)

| Artefatto | Prodotto da | Consumer |
|---|---|---|
| `intent.md` | grill-off `intent` | papers-references |
| `brief.md` | papers-references | analyzer (via pick) |
| `topic_analysis.xlsx` + `numbers.json` | analyzer | writer / grapher / compose |
| `analysis_summary.md` | build_analysis_summary.py | gate 1 giudice |
| `brief_write.md` | grill-off `structure` | writer |
| `brief_graph.md` | grill-off `structure` | grapher |
| `brief_layout.md` | grill-off `structure` | compose-and-review |
| `fix_analysis_brief.md` | grill-off `issue` | analyzer (patch) |
| `report_text.md` | writer | compose-and-review |
| `charts/*.png` + `*.json` | grapher | compose-and-review |
| `report_draft.docx` | compose-and-review passo 1 | gate 2 giudice |
| `feedback/draft_final.md` | gate 2 (verbatim) | compose-and-review passo 2 |
| `report-final.docx` | compose-and-review passo 2 | outreach |

**Una sola `brief.md` nel sistema** = il Brief consultant di papers-references.

## Struttura directory

```
report-writer/
  CLAUDE.md                         # questo file — hub
  skills/
    grill-off/SKILL.md              # param stage: intent|structure|issue
    analyzer/SKILL.md               # authoring per-topic (xlsx parametrico)
    writer/SKILL.md                 # testo h1+h2 da brief_write + {placeholder}
    grapher/SKILL.md                # chart branded da brief_graph + {placeholder}
    compose-and-review/SKILL.md     # assemble → gate 2 → finalize
    [superseded: report-deep-draft, report-visual-draft, report-final-draft]
  tools/
    validate_briefs.py              # pre-flight: {placeholder} ⊆ report_keys (exit 1 = STOP)
    build_analysis_summary.py       # digest gate 1 (deterministico, no LLM)
    00_validate_brief.py            # valida Brief consultant format (pipeline vecchia)
    compute.py                      # metodi feasible MVP (stdlib statistics)
    docx_writer.py                  # build .docx + has_appendix()
    charts.py                       # PNG matplotlib branded
    feeds/                          # adapter per-feed open
  references/
    brand.py                        # palette/font papernest
    report_guidelines.md            # contratto editoriale writer (arricchito 2026-06-05)
    numbers_contract.md             # naming convention report_keys + schema {placeholder}
  <TOPIC>/
    intent.md                       # framing pre-analisi
    brief_write.md brief_graph.md brief_layout.md   # brief con {placeholder}
    fix_analysis_brief.md           # patch delta per analyzer (se loop issue)
    numbers.json                    # SSOT numeri (include report_keys)
    topic_analysis.xlsx             # modello parametrico vivo
    analysis_summary.md             # digest gate 1
    report_text.md                  # testo da writer
    charts/                         # PNG + sidecar JSON da grapher
    report_draft.docx               # passo 1 compose
    report-final.docx               # deliverable finale
    feedback/draft_final.md         # gate 2 verbatim
    .tmp/                           # feed raw + checkpoint (non committato)
```

## Dipendenze

- `papers-references/` (sibling): advisor read-only. Input ora = `intent.md`.
- `work/arera/<date>/` + `work/costanti/`: snapshot ARERA su disco — riusa prima di ri-scaricare.
- `work/team-kit/skills/italian-proofreader/`: gate linguistico finale.
- Python deps: `python-docx`, `matplotlib`, `openpyxl`, `formulas` (solo build_xlsx_verify, in `.venv_verify/`).

## Stato

- Pipeline 3-skill (deep/visual/final-draft): built, usata per condizionatori-spagna + altri topic.
- **Redesign 6-skill** (2026-06-05): in build. ADR: `vault/decisions/2026-06-05_report-writer-pipeline-redesign.md`.
  OpenSpec: `openspec/changes/add-report-writer-pipeline/`.
  Completati: grill-off + analyzer + validate_briefs.py + build_analysis_summary.py + references.
  In build: writer, grapher, compose-and-review.
  Pending: pilot end-to-end.
- condizionatori-spagna: reference implementation di analyzer (report_keys backfillati 2026-06-05).
