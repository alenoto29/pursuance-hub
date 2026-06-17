# CLAUDE.md — REPORT (pipeline report off-page, A→Z)

Hub di orchestrazione della pipeline report intera: da topic+angle a `report-final.docx`.
`advisor/` (papers-references) è l'advisor read-only che fornisce il Brief consultant.

> Toolkit-self-contained: questa cartella `PR/REPORT/` contiene TUTTO il necessario per
> produrre un report dalla A alla Z. Vedi `README.md` per il quickstart. Skill globali del
> repo riusate: `../../skills/grill-me` (step 3b) e `../../skills/italian-proofreader` (gate finale).

> ⚠️ **OBBLIGATORIO — modalità `/caveman:ultra`**: l'intera pipeline (ogni stage 1→7, ogni skill,
> ogni gate) deve girare con `/caveman:ultra` attivo. Attivala prima dello stage 1 e mantienila
> per tutto il flusso. Codice/commit/spec restano in forma normale (regola caveman).

## Iron rule (non negoziabile)

**I numeri vengono da tool Python deterministici, MAI da ragionamento LLM.** Un LLM che
"calcola" = un LLM che inventa = viola "mai inventare numeri" del repo. Opus scrive solo
narrativa ATTORNO ai numeri da tool. Analisi non calcolabile → `[DA CALCOLARE: motivo]`.

## Pipeline completa (7 skill + grill-me + 3 gate umani)

```
1  grill-off stage:intent
     INPUT: topic + angle grezzo
     OUTPUT: <TOPIC>/intent.md

2  advisor (papers-references)
     INPUT: intent.md
     OUTPUT: advisor/<TOPIC>/brief.md  (Brief consultant: 2 angoli + 10 analisi)
     ⤷ L'umano picka: 1 angolo + 3-4 analisi

3a  analyzer [scan]
     INPUT: brief.md + pick (angolo)
     OUTPUT: build_xlsx.py + topic_analysis.xlsx + numbers.json (con report_keys) +
             <TOPIC>/insights.md (ESATTAMENTE 10 insight dai dati, shallow)
     ⤷ Ogni calcolo nello xlsx ha una colonna "Spiegazione": linguaggio semplice, ZERO
       formule, così chi legge capisce tutto da solo. Obbligatorio su ogni foglio.
     ⤷ GATE 0 (pick insight): Alessandro sceglie quali dei 10 insight entrano nel report.

3b  grill-me  [skill repo ../../skills/grill-me/SKILL.md — NON grill-off]
     INPUT: insights.md + insight scelti dall'umano
     OUTPUT: <TOPIC>/focus.md (focus dichiarato per ogni insight scelto)
     ⤷ Per OGNI insight scelto: 5 domande obbligatorie minime, una alla volta, con risposta
       consigliata. Se < 96% comprensione dell'intento → continuare finché raggiunto.
     ⤷ Unico step grill-me del sistema. Tutti gli altri grill = grill-off (grill-with-docs).

3c  analyzer [deepen — SOLO insight scelti]
     INPUT: focus.md + insight scelti + numbers.json (scan)
     OUTPUT: topic_analysis.xlsx approfondito + numbers.json (report_keys) +
             build_xlsx_verify.py (exit 0) + analysis_summary.md
     ⤷ Approfondisce SOLO gli insight scelti: un foglio dedicato per insight, alla profondità
       di examples/condizionatori-spagna (scenari/combinazioni multipli, formule vive). Colonna
       "Spiegazione" per ogni calcolo, come in scan. Non approfondire i 10 → solo i scelti.
     ⤷ GATE 1: giudice off-page rivede analysis_summary.md + foglio Dashboard xlsx
       → verdetto via prompt → trascritto VERBATIM in testa al brief di uscita
       → OK → step 4 | NOT-OK → grill-off stage:issue → fix → analyzer patch (loop max 3)

     ⚠️ LOOP GUARD: ciclo analyzer ↔ grill-off issue MAX 3 iterazioni.
     Alla 3ª iterazione senza OK → STOP. Segnalare motivo specifico del blocco
     (cosa non ha convinto in ogni iterazione). Non generare un 4° fix brief.

4  grill-off stage:structure
     INPUT: analysis_summary.md + numbers.json[report_keys] + focus.md + verdetto gate 1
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
     INPUT: brief_graph.md + numbers.json (risolve {placeholder})
     OUTPUT: <TOPIC>/build_charts.py + charts/*.png + grapher_log.json
     ⤷ Script per-topic deterministico (come build_xlsx.py): legge report_keys, renderizza
       PNG branded via matplotlib + references/brand.py. grapher_log.json = gemello di writer_log.json.

7  compose-and-review  [passo 1: assemble]
     INPUT: report_text.md + charts/*.png + brief_layout.md + writer_log.json + grapher_log.json + numbers.json
     OUTPUT: <TOPIC>/report_draft.docx + reconciliation_log.json
     ⤷ Gate riconciliazione: ogni chiave in writer_log.json (testo) + grapher_log.json (chart)
       deve risalire a una chiave di report_keys. Orfano = STOP esplicito con chiave + contesto.

     ⤷ GATE 2: umano rivede report_draft.docx
       → verdetto trascritto VERBATIM in <TOPIC>/feedback/compose_feedback.md

7  compose-and-review  [passo 2: finalize — dopo gate 2]
     INPUT: report_draft.docx + feedback/compose_feedback.md
     OUTPUT: <TOPIC>/report-final.docx
     ⤷ Applica feedback → rimuove scaffolding/appendice → italian-proofreader → deliverable pulito
```

## Naming artefatti (canonical — non modificare)

| Artefatto | Prodotto da | Consumer |
|---|---|---|
| `intent.md` | grill-off `intent` | advisor (papers-references) |
| `brief.md` | advisor (papers-references) | analyzer (via pick) |
| `insights.md` | analyzer `scan` | gate 0 (pick insight) |
| `focus.md` | grill-me (`../../skills/grill-me`) | analyzer `deepen` + grill-off `structure` |
| `topic_analysis.xlsx` + `numbers.json` | analyzer | writer / grapher / compose |
| `analysis_summary.md` | build_analysis_summary.py | gate 1 giudice |
| `brief_write.md` | grill-off `structure` | writer |
| `brief_graph.md` | grill-off `structure` | grapher |
| `brief_layout.md` | grill-off `structure` | compose-and-review |
| `fix_analysis_brief.md` | grill-off `issue` | analyzer (patch) |
| `report_text.md` + `writer_log.json` | writer | compose-and-review |
| `build_charts.py` + `charts/*.png` + `grapher_log.json` | grapher | compose-and-review |
| `report_draft.docx` + `reconciliation_log.json` | compose-and-review passo 1 | gate 2 giudice |
| `feedback/compose_feedback.md` | gate 2 (verbatim) | compose-and-review passo 2 |
| `report-final.docx` | compose-and-review passo 2 | outreach |

**Una sola `brief.md` nel sistema** = il Brief consultant di advisor (papers-references).

## Struttura directory

```
PR/REPORT/
  README.md                         # quickstart team
  CLAUDE.md                         # questo file — hub pipeline
  requirements.txt                  # python-docx, matplotlib, openpyxl, formulas
  skills/
    grill-off/SKILL.md              # param stage: intent|structure|issue
    analyzer/SKILL.md               # authoring per-topic (xlsx parametrico)
    writer/SKILL.md                 # testo h1+h2 da brief_write + {placeholder}
    grapher/SKILL.md                # chart branded da brief_graph + {placeholder}
    compose-and-review/SKILL.md     # assemble → gate 2 → finalize
  tools/
    validate_briefs.py              # pre-flight: {placeholder} ⊆ report_keys (exit 1 = STOP)
    build_analysis_summary.py       # digest gate 1 (deterministico, no LLM)
    compute.py                      # metodi feasible MVP (stdlib statistics)
    docx_writer.py                  # build .docx + has_appendix()
    charts.py                       # helper matplotlib (grapher autora un build_charts.py per-topic)
    feeds/                          # adapter per-feed open
  references/
    brand.py                        # palette/font papernest
    report_guidelines.md            # contratto editoriale writer
    numbers_contract.md             # naming convention report_keys + schema {placeholder}
  advisor/                          # = papers-references (stage 2, advisor read-only)
    CLAUDE.md SKILL.md scripts/fetch_papers.py references/
  examples/
    condizionatori-spagna/          # reference implementation completa (benchmark profondità)
  <TOPIC>/
    intent.md                       # framing pre-analisi
    insights.md                     # 10 insight shallow da analyzer scan (gate 0 pick)
    focus.md                        # focus per insight scelto (output grill-me)
    brief_write.md brief_graph.md brief_layout.md   # brief con {placeholder}
    fix_analysis_brief.md           # patch delta per analyzer (se loop issue)
    numbers.json                    # SSOT numeri (include report_keys)
    topic_analysis.xlsx             # modello parametrico vivo
    analysis_summary.md             # digest gate 1
    report_text.md + writer_log.json    # testo + tracciabilità da writer
    build_charts.py                 # script chart per-topic (autorato da grapher)
    charts/                         # PNG branded da grapher
    grapher_log.json                # tracciabilità chart (gemello di writer_log.json)
    report_draft.docx + reconciliation_log.json   # passo 1 compose
    report-final.docx               # deliverable finale
    feedback/compose_feedback.md    # gate 2 verbatim
    .tmp/                           # feed raw + checkpoint (non committato)
```

## Dipendenze

Interne al toolkit (incluse qui):
- `advisor/` (papers-references): advisor read-only. Input = `intent.md`, output = `brief.md`.
- `../../skills/grill-me/SKILL.md`: step 3b focus insight scelti. Verbatim Matt Pocock + regola
  report (5 domande/insight, fino a ≥96% intento). NON è grill-off.
- `../../skills/italian-proofreader/SKILL.md`: gate linguistico finale di compose-and-review.
- `references/brand.py`: palette/font papernest per i chart.
- Python deps: `python-docx`, `matplotlib`, `openpyxl`, `formulas` (solo build_xlsx_verify, venv dedicato). Vedi `requirements.txt`.

Esterne (dati papernest, NON incluse — vanno forniti dal team per analisi energia live):
- Snapshot **ARERA** + costanti tariffe: input dei feed in `tools/feeds/` (es. `local_arera.py`).
  L'esempio `examples/condizionatori-spagna/` gira standalone senza questi.
- Database internal-linking papernest.it: per i link interni nel testo (writer).

## Stato

- Pipeline 7-skill + grill-me + 3 gate umani (scan→pick→grill-me→deepen→structure→write‖graph→compose).
- `examples/condizionatori-spagna/` = reference implementation / benchmark profondità per ogni nuovo topic
  (9 fogli xlsx, formule live, verify al centesimo, briefs, charts, report).
- Iron rule sempre valida: numeri SOLO da tool deterministici, mai da LLM.
