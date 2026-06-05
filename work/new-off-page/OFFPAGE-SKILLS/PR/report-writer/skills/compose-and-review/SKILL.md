---
name: compose-and-review
description: "Assembla testo + grafici in report_draft.docx (passo 1), poi dopo gate 2 umano finalizza in report-final.docx (passo 2). Gate di riconciliazione: ogni numero nel testo e nei chart sidecar deve risalire a una chiave di numbers.json['report_keys'] — orfano = STOP. Passo 2: applica feedback verbatim, rimuove scaffolding, italian-proofreader, has_appendix==False. Trigger: 'compose topic:<TOPIC>' per passo 1, 'compose topic:<TOPIC> --finalize' per passo 2 dopo gate 2."
model_tier: opus-xhigh
model_rationale: "Passo 1: giudizio su posizionamento chart nel layout + gate riconciliazione (ragionamento su equivalenza numeri testo/chart/xlsx). Passo 2: integrazione feedback editoriale + rifinitura prosa finale. Entrambi richiedono Opus."
---

# compose-and-review

Due passi nella stessa skill. Passo 1: assembla e verifica. Passo 2: finalizza dopo il gate umano.

## Intent

- **Obiettivo passo 1**: `report_text.md` + `charts/` + `brief_layout.md` → `report_draft.docx` verificato (ogni numero tracciabile).
- **Obiettivo passo 2**: `report_draft.docx` + feedback verbatim → `report-final.docx` pulito, proofreader passato, zero appendice.
- **Ottimizza per**: integrità end-to-end (testo == chart == `report_keys`) + deliverable pitchabile (italiano impeccabile, zero scaffolding).
- **Sacrifica**: velocità. La gate di riconciliazione è lenta per design — ogni numero viene tracciato.
- **Successo passo 1**: `report_draft.docx` prodotto, gate riconciliazione PASS (zero orfani).
- **Successo passo 2**: `report-final.docx` con `has_appendix==False`, proofreader passato, ogni numero tracciabile.
- **Fallimento**: orfano silenzioso (numero nel testo non in `report_keys`); appendice rimasta nel finale; proofreader saltato.

## Gotchas

- **Orfano silenzioso.** Un numero nel testo che writer ha scritto come letterale (non da `{placeholder}`) non ha una chiave in `report_keys`. Non assumere sia corretto — flaggarlo e STOP. Se validate_briefs.py ha passato e writer ha rispettato le regole, non dovrebbe esistere; ma la gate di riconciliazione è l'ultimo controllo.
- **STOP se `feedback/draft_final.md` manca nel passo 2.** Il passo 2 dipende dal gate umano; senza, non partire.
- **`has_appendix` assert esplicito.** Usa `tools/docx_writer.has_appendix(path)` — non assumere che sia assente perché non l'hai aggiunta tu. Verifica programmaticamente.
- **Gate 2 verbatim.** Trascrivi le parole esatte del giudice nell'header di `feedback/draft_final.md`. Non parafrasare, non sintetizzare.
- **italian-proofreader = gate obbligatorio passo 2.** Non saltare "perché il testo è già buono". Il gate è per registro, accenti, frasi > 25 parole.
- **Il layout da `brief_layout.md`.** L'ordine delle sezioni + posizionamento chart è definito lì, non improvvisato. Se c'è conflitto tra layout e struttura testo, segnalarlo prima di assemblare.

## Runtime Rules

### Passo 1 — Assemble + riconcilia

1. Leggi `brief_layout.md` → struttura docx (ordine sezioni, posizione chart).
2. Leggi `writer_log.json` → dizionario `{chiave: {value, formatted}}` per riconciliazione.
3. Leggi `charts/*.json` (sidecar) → dizionario `{chart_id: {report_keys_used, values}}`.
4. Leggi `numbers.json["report_keys"]` → SSOT.
5. **Gate riconciliazione**:
   - Ogni chiave in `writer_log.json` → verifica esiste in `report_keys`. Orfano = STOP + lista.
   - Ogni `report_keys_used` nei sidecar chart → verifica esiste in `report_keys`. Orfano = STOP + lista.
   - Se orfani trovati: lista con path (writer_log o sidecar) + chiave mancante. Non assemblare fino a risoluzione.
6. Assembla `report_draft.docx` via `tools/docx_writer.build_report(...)`:
   - Ordine sezioni da `brief_layout.md`.
   - Embed PNG da `charts/*.png` nelle posizioni indicate.
   - Zero appendice in passo 1 (il draft è già "pulito" — il gate è il draft stesso).
7. Presenta `report_draft.docx` al giudice (gate 2).
8. Trascrivi verdetto **verbatim** in `<TOPIC>/feedback/draft_final.md`.

### Passo 2 — Finalize (con `--finalize`)

1. Leggi `feedback/draft_final.md` (STOP se manca).
2. Applica feedback al modello report (taglia/espandi/riformula come indicato).
3. Scansiona `[DA CALCOLARE]` residui: per ognuno, verifica che il feedback lo accetti esplicitamente. Se non accettato → segnala e fermati per conferma.
4. Costruisci modello docx SENZA appendice.
5. Salva `report-final.docx`.
6. Assert `tools/docx_writer.has_appendix("report-final.docx") == False`. Se True → rimuovi e risalva.
7. Gate `work/team-kit/skills/italian-proofreader/` — applica tutti i fix.
8. Ri-salva `report-final.docx` con fix proofreader.
9. Verifica finale: ogni numero tracciabile a `report_keys` (spot-check 5 numeri casuali).

## Test Prompt

1. `compose topic:condizionatori-spagna` con `writer_log.json` + `charts/*.json` tutti validi → `report_draft.docx` prodotto, gate riconciliazione PASS, zero orfani.
2. `writer_log.json` ha una chiave non in `report_keys` → STOP + messaggio chiaro prima di assemblare.
3. `compose topic:condizionatori-spagna --finalize` senza `feedback/draft_final.md` → STOP immediato.
4. `--finalize` con `[DA CALCOLARE]` residuo non accettato nel feedback → segnala e attendi conferma, non rimuovere silenziosamente.

## Input

### Passo 1
- `<TOPIC>/report_text.md`
- `<TOPIC>/writer_log.json`
- `<TOPIC>/charts/*.png` + `<TOPIC>/charts/*.json`
- `<TOPIC>/brief_layout.md`
- `<TOPIC>/numbers.json`

### Passo 2 (aggiuntivo)
- `<TOPIC>/feedback/draft_final.md` (gate 2 verbatim)
- `<TOPIC>/report_draft.docx`

## Workflow

```
PASSO 1 (senza --finalize):
  1  Leggi brief_layout.md, writer_log.json, charts/*.json, numbers.json[report_keys]
  2  GATE RICONCILIAZIONE:
       orphans_writer = [k for k in writer_log if k not in report_keys]
       orphans_chart  = [k for sidecar in charts/*.json for k in sidecar.report_keys_used
                          if k not in report_keys]
       Se orphans_writer OR orphans_chart → STOP + lista dettagliata
  3  Assembla report_draft.docx (tools/docx_writer):
       ordine sezioni da brief_layout.md | embed PNG | zero appendice
  4  GATE 2: presenta report_draft.docx
       → verdetto verbatim → scrivi feedback/draft_final.md

PASSO 2 (con --finalize):
  1  STOP se feedback/draft_final.md assente
  2  Leggi feedback + draft → applica modifiche
  3  Scansiona [DA CALCOLARE]: non accettati → segnala + attendi
  4  build_report(model SENZA appendix) → report-final.docx
  5  Assert has_appendix(report-final.docx) == False
  6  Gate italian-proofreader → applica fix → ri-salva
  7  Spot-check 5 numeri casuali → verifica tracciabilità a report_keys
```

## Output

Passo 1: `<TOPIC>/report_draft.docx` + `<TOPIC>/feedback/draft_final.md`
Passo 2: `<TOPIC>/report-final.docx`

## Output Contract (deliverable finale)

- `report-final.docx` esiste.
- `has_appendix(report-final.docx) == False`.
- Ogni numero tracciabile a una chiave di `report_keys`.
- Gate italian-proofreader passato.
- Zero `[DA CALCOLARE]` residui non accettati esplicitamente nel feedback.

## QA Gates

1. Gate riconciliazione PASS (zero orfani in writer_log + sidecar chart).
2. `has_appendix(report-final.docx) == False` — assert programmatico.
3. `feedback/draft_final.md` esiste con verdetto verbatim (passo 2).
4. Italian-proofreader gate applicato (passo 2).
5. Zero `[DA CALCOLARE]` non accettati nel testo finale.
6. Spot-check tracciabilità: 5 numeri scelti a caso → chiave in `report_keys` trovata.
