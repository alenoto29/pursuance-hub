# REPORT — pipeline report off-page (A → Z)

Tutto il necessario per produrre un **report off-page** dalla A alla Z: da `topic + angle`
a `report-final.docx` pronto per l'outreach. Numeri SEMPRE da tool deterministici, mai inventati da un LLM.

> ⚠️ **OBBLIGATORIO**: tutta la pipeline gira in modalità **`/caveman:ultra`**. Attivala PRIMA di
> iniziare qualsiasi stage e tienila attiva per tutto il flusso (analisi → grill → write → compose).

`CLAUDE.md` = spec completa della pipeline (stage, naming artefatti, gate). Questo README = quickstart.

## Cosa c'è qui

```
PR/REPORT/
  CLAUDE.md        # spec pipeline completa (leggere per i dettagli)
  requirements.txt # deps python
  skills/          # le 5 skill della pipeline (grill-off, analyzer, writer, grapher, compose-and-review)
  tools/           # tool deterministici (validate_briefs, build_analysis_summary, compute, docx_writer, charts, feeds)
  references/      # brand.py (palette), report_guidelines.md (contratto editoriale), numbers_contract.md (naming)
  advisor/         # = papers-references: l'advisor che produce il Brief consultant (stage 2)
  examples/
    condizionatori-spagna/   # report completo di riferimento + benchmark di profondità
```

Skill globali del repo riusate (NON duplicate qui, vivono in `../../skills/`):
- `grill-me` — step 3b (focus degli insight scelti)
- `italian-proofreader` — gate linguistico finale di compose-and-review

## Setup

```bash
cd PR/REPORT
python3 -m pip install -r requirements.txt
# 'formulas' serve solo per build_xlsx_verify.py — consigliato venv dedicato:
#   python3 -m venv .venv_verify && .venv_verify/bin/pip install formulas
```

## La pipeline in breve (7 skill + grill-me + 3 gate umani)

```
1  grill-off intent        topic+angle → intent.md
2  advisor                 intent.md → advisor/<TOPIC>/brief.md  (Brief consultant: 2 angoli + 10 analisi)
                           → l'umano picka 1 angolo + 3-4 analisi
3a analyzer scan           brief+pick → modello xlsx + insights.md (10 insight)   [ogni calcolo ha colonna "Spiegazione"]
   ── GATE 0: l'umano sceglie quali insight entrano nel report ──
3b grill-me                per ogni insight scelto: ≥5 domande, fino a ≥96% intento → focus.md
3c analyzer deepen         approfondisce SOLO gli insight scelti → numbers.json + verify(exit 0) + analysis_summary.md
   ── GATE 1: giudice rivede l'analisi (verdetto verbatim) ──
4  grill-off structure     → brief_write.md + brief_graph.md + brief_layout.md  (valori = {placeholder})
5  validate_briefs.py      pre-flight: ogni {placeholder} ⊆ report_keys (exit 0 obbligatorio)
6a writer  ‖  6b grapher   testo + chart branded, risolvono {placeholder} da numbers.json
7  compose-and-review      assemble → report_draft.docx
   ── GATE 2: umano rivede il draft (feedback verbatim) ──
   compose finalize        applica feedback → italian-proofreader → report-final.docx
```

Dettaglio stage, input/output e naming canonico → `CLAUDE.md`.

## Iron rule

**I numeri vengono da tool Python deterministici, MAI da ragionamento LLM.** Le skill scrivono
narrativa ATTORNO ai numeri prodotti dai tool. Analisi non calcolabile → `[DA CALCOLARE: motivo]`,
mai un valore plausibile a mente. `numbers.json` è l'unica fonte (SSOT); i brief usano `{chiave}`.

## Esempio di riferimento

`examples/condizionatori-spagna/` è un report completo (xlsx a 9 fogli con formule vive, verifica al
centesimo, brief, chart, testo). È anche il **benchmark di profondità**: ogni nuovo topic deve
raggiungere almeno quel livello (scomposizione bottom-up, 2-3 scenari/sensitivity, fonti esplicite).

## Dipendenze dati esterne (per analisi energia live)

Non incluse nel toolkit, da fornire lato team:
- Snapshot **ARERA** + costanti tariffe → input dei feed in `tools/feeds/`.
- Database internal-linking papernest.it → link interni nel testo.

L'esempio benchmark gira standalone senza questi dati.
