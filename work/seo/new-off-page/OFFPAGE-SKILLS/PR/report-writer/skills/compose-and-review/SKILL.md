---
name: compose-and-review
description: "Assembla testo + grafici in report_draft.docx (passo 1), poi dopo gate 2 umano finalizza in report-final.docx (passo 2). Gate di riconciliazione: ogni numero nel testo e nei chart deve risalire a una chiave di writer_log.json o grapher_log.json (→ report_keys) — orfano = STOP esplicito. Passo 2: applica feedback verbatim, rimuove scaffolding/appendice, italian-proofreader, deliverable pulito. Trigger: 'compose topic:<TOPIC>' per passo 1, 'compose topic:<TOPIC> --finalize' per passo 2 dopo gate 2."
model_tier: opus-xhigh
model_rationale: "Passo 1: giudizio su posizionamento chart nel layout + gate riconciliazione (ragionamento su tracciabilità numeri testo/chart/SSOT). Passo 2: integrazione feedback editoriale + rifinitura prosa finale per un deliverable pitchato a editor top-tier. Entrambi richiedono Opus."
---

# compose-and-review

Due passi nella stessa skill, con un gate umano in mezzo. Passo 1: assembla il docx e riconcilia ogni numero contro la SSOT. Passo 2: dopo il feedback umano, finalizza in un deliverable pulito.

## Intent

- **Obiettivo passo 1**: `report_text.md` + `charts/*.png` + `brief_layout.md` + `writer_log.json` + `grapher_log.json` → `report_draft.docx` riconciliato (ogni numero tracciabile a una chiave) + `reconciliation_log.json`.
- **Obiettivo passo 2**: `report_draft.docx` + `feedback/compose_feedback.md` (verbatim) → `report-final.docx` pulito, italian-proofreader passato, zero scaffolding/appendice.
- **Ottimizza per**: integrità end-to-end (testo == chart == report_keys) + deliverable pitchabile (italiano impeccabile, zero residui tecnici).
- **Sacrifica**: velocità. La gate di riconciliazione è lenta per design — ogni numero viene tracciato a una chiave.
- **Successo passo 1**: `report_draft.docx` prodotto, gate riconciliazione PASS (zero orfani), `reconciliation_log.json` scritto.
- **Successo passo 2**: `report-final.docx` senza appendice/scaffolding, italian-proofreader passato, ogni numero tracciabile.
- **Fallimento**: orfano silenzioso (numero nel docx non risale a writer_log/grapher_log); appendice/commento tecnico rimasto nel finale; proofreader saltato.

## Gotchas

- **Orfano = STOP esplicito, non assunzione.** Un numero nel testo o in un chart che non risale a una chiave in `writer_log.json` o `grapher_log.json` → fermati con il numero e il contesto (sezione/chart), non generare il docx fino a risoluzione. Se le skill a monte hanno rispettato le regole non dovrebbe esistere; la gate di riconciliazione è l'ultimo controllo.
- **Due log per la riconciliazione: `writer_log.json` (testo) + `grapher_log.json` (chart).** Entrambi mappano `{chiave}` → `{value, formatted}`. Ogni chiave dei due log deve esistere in `numbers.json["report_keys"]`. Sono la prova di tracciabilità — non i sidecar per-chart.
- **STOP se `feedback/compose_feedback.md` manca nel passo 2.** Il passo 2 dipende dal gate umano; senza, non partire.
- **§8 chiusura obbligatoria.** Il docx deve contenere il blocco chiusura (Teresa Monaco + licenza di riuso + "Chi è Papernest") — vedi `references/report_guidelines.md §8`. Il writer lo produce già in `report_text.md`; compose verifica che sia presente e assemblato, non lo omette.
- **Gate 2 verbatim.** Trascrivi le parole esatte del giudice nell'header di `feedback/compose_feedback.md`. Non parafrasare, non sintetizzare.
- **italian-proofreader = gate obbligatorio passo 2.** Non saltare "perché il testo è già buono". Il gate è per registro, accenti, frasi > 25 parole. Skill in `work/seo/team-kit/skills/italian-proofreader/`.
- **Deliverable pulito nel passo 2.** Rimuovi qualsiasi scaffolding, appendice, commento tecnico, marker `[DA CALCOLARE]` non accettato. Il finale è ciò che vede l'editor.
- **Il layout da `brief_layout.md`.** L'ordine delle sezioni + posizione dei chart è definito lì, non improvvisato. Conflitto layout ↔ struttura testo → segnalalo prima di assemblare.

## Runtime Rules

### Passo 1 — Assemble + riconcilia

1. Leggi `brief_layout.md` → struttura docx (ordine sezioni, posizione chart).
2. Leggi `report_text.md` (corpo) + `writer_log.json` (chiavi del testo) + `grapher_log.json` (chiavi dei chart) + `numbers.json["report_keys"]` (SSOT).
3. **Gate riconciliazione**:
   - Ogni chiave in `writer_log.json` → esiste in `report_keys`? Orfano = STOP + lista.
   - Ogni chiave in `grapher_log.json` → esiste in `report_keys`? Orfano = STOP + lista.
   - Orfano = STOP esplicito con numero + contesto (sezione testo o chart). Non assemblare fino a risoluzione.
4. Assembla `report_draft.docx` (python-docx): ordine sezioni da `brief_layout.md`, embed PNG da `charts/*.png` nelle posizioni indicate, §8 chiusura presente.
5. Scrivi `reconciliation_log.json`: lista chiavi usate (testo + chart) e risolte contro report_keys.
6. Presenta `report_draft.docx` al giudice (gate 2 umano).
7. Trascrivi verdetto **verbatim** in `<TOPIC>/feedback/compose_feedback.md`.

### Passo 2 — Finalize (con `--finalize`)

1. Leggi `feedback/compose_feedback.md` (STOP se manca).
2. Applica il feedback al modello report (taglia/espandi/riformula come indicato).
3. Scansiona `[DA CALCOLARE]` residui: per ognuno, verifica che il feedback lo accetti esplicitamente. Se non accettato → segnala e fermati per conferma.
4. Rimuovi qualsiasi scaffolding/appendice/commento tecnico.
5. Gate `work/seo/team-kit/skills/italian-proofreader/` → applica tutti i fix.
6. Salva `report-final.docx` (deliverable pulito).
7. Verifica finale: ogni numero tracciabile a `report_keys` (spot-check 5 numeri casuali); zero appendice/scaffolding.

## Test Prompt

1. `compose topic:condizionatori-spagna` con `writer_log.json` + `grapher_log.json` validi → `report_draft.docx` prodotto, gate riconciliazione PASS, `reconciliation_log.json` scritto.
2. `writer_log.json` o `grapher_log.json` ha una chiave non in `report_keys` → STOP esplicito con chiave + contesto prima di assemblare.
3. `compose topic:condizionatori-spagna --finalize` senza `feedback/compose_feedback.md` → STOP immediato.
4. `--finalize` con `[DA CALCOLARE]` residuo non accettato nel feedback → segnala e attendi conferma, non rimuovere silenziosamente.

## Input

### Passo 1
- `<TOPIC>/report_text.md`
- `<TOPIC>/writer_log.json`
- `<TOPIC>/grapher_log.json`
- `<TOPIC>/charts/*.png`
- `<TOPIC>/brief_layout.md`
- `<TOPIC>/numbers.json` (chiave `report_keys`)
- `references/report_guidelines.md` (§8 chiusura)

### Passo 2 (aggiuntivo)
- `<TOPIC>/feedback/compose_feedback.md` (gate 2 verbatim)
- `<TOPIC>/report_draft.docx`
- `work/seo/team-kit/skills/italian-proofreader/`

## Workflow

```
PASSO 1 (senza --finalize):
  1  Leggi brief_layout.md, report_text.md, writer_log.json, grapher_log.json, numbers.json[report_keys]
  2  GATE RICONCILIAZIONE:
       orphans_text  = [k for k in writer_log  if k not in report_keys]
       orphans_chart = [k for k in grapher_log if k not in report_keys]
       Se orphans_text OR orphans_chart → STOP + lista (chiave + contesto), non assemblare
  3  Assembla report_draft.docx (python-docx):
       ordine sezioni da brief_layout.md | embed charts/*.png | §8 chiusura presente
  4  Scrivi reconciliation_log.json (chiavi usate testo+chart, tutte risolte)
  5  GATE 2: presenta report_draft.docx
       → verdetto verbatim → scrivi feedback/compose_feedback.md

PASSO 2 (con --finalize):
  1  STOP se feedback/compose_feedback.md assente
  2  Leggi feedback + draft → applica modifiche
  3  Scansiona [DA CALCOLARE]: non accettati → segnala + attendi
  4  Rimuovi scaffolding/appendice/commenti tecnici
  5  Gate italian-proofreader → applica fix
  6  Salva report-final.docx
  7  Spot-check 5 numeri casuali → tracciabilità a report_keys; verifica zero appendice
```

## Output

Passo 1: `<TOPIC>/report_draft.docx` + `<TOPIC>/reconciliation_log.json` + `<TOPIC>/feedback/compose_feedback.md`
Passo 2: `<TOPIC>/report-final.docx`

## Output Contract (deliverable finale)

- `report-final.docx` esiste.
- Zero appendice / scaffolding / commenti tecnici nel finale.
- Ogni numero tracciabile a una chiave di `report_keys` (via writer_log o grapher_log).
- §8 chiusura presente (Teresa Monaco + licenza riuso + "Chi è Papernest").
- Gate italian-proofreader passato.
- Zero `[DA CALCOLARE]` residui non accettati esplicitamente nel feedback.

## QA Gates

1. Gate riconciliazione PASS (zero orfani in writer_log + grapher_log contro report_keys).
2. `reconciliation_log.json` esiste con la lista chiavi usate e risolte (passo 1).
3. `feedback/compose_feedback.md` esiste con verdetto verbatim (prima del passo 2).
4. Italian-proofreader gate applicato (passo 2).
5. Zero appendice/scaffolding nel `report-final.docx`.
6. Zero `[DA CALCOLARE]` non accettati nel testo finale.
7. Spot-check tracciabilità: 5 numeri scelti a caso → chiave in `report_keys` trovata.
