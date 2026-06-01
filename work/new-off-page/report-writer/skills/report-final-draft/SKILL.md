---
name: report-final-draft
description: "Stage 5 (finale) della pipeline report off-page. Consuma draft2.docx + feedback/draft2.md, applica i commenti finali, RIMUOVE l'appendice domande/commenti, ri-passa il gate italian-proofreader, e produce report-final.docx: il deliverable pulito pronto per l'outreach. Usare quando Alessandro scrive 'draft finale report', 'report definitivo', 'stage 5 report'. Nessun [DA CALCOLARE] residuo non accettato; ogni numero tracciabile a un tool."
model_tier: opus-xhigh
model_rationale: "Opus incorpora i commenti finali e rifinisce la prosa (giudizio editoriale). Nessun calcolo nuovo: lo scope numeri è chiuso dagli stage 3-4; qui si finalizza e si garantisce l'integrità."
---

# report-final-draft (stage 5)

Consuma `draft2.docx` + `feedback/draft2.md`, applica i commenti finali, **rimuove l'appendice**
(il deliverable è pulito), ri-passa il gate **italian-proofreader** e produce
`report-final.docx` — pronto da pitchare ai giornalisti top-tier IT.

> Pipeline: stage 4 `report-visual-draft` → **stage 5 (questa, finale)**.

## Intent
- **Obiettivo:** draft2 + commenti finali → `report-final.docx` pulito e corretto.
- **Ottimizza per:** deliverable consegnabile (zero appendice, italiano impeccabile, numeri integri).
- **Sacrifica:** nuove analisi / nuovi grafici (scope chiuso; solo rifinitura).
- **Successo:** nessuna appendice; nessun `[DA CALCOLARE]` residuo non accettato; proofreader passato.
- **Fallimento:** appendice lasciata nel finale; un flag riempito silenziosamente con un numero finto.

## Gotchas
- **L'appendice va RIMOSSA.** Il finale è il deliverable: niente "Domande per continuare"/"Commenti finali". Verifica con `docx_writer.has_appendix(path) == False`.
- **STOP se manca `feedback/draft2.md`.** Il finale dipende dai commenti dello stage 4.
- **`[DA CALCOLARE]` residuo = decisione esplicita.** Se uno resta, va segnalato e accettato nel feedback; mai rimpiazzato con un numero inventato per "chiudere".
- **Proofreader finale obbligatorio** — ultimo gate linguistico prima di dichiararlo deliverable.
- **Niente nuovi numeri.** Lo scope è chiuso agli stage 3-4.
- Chiusura del report (contatto + licenza di riuso) = `../../references/report_guidelines.md` §8.

## Runtime Rules
- Leggi `draft2.docx` + `feedback/draft2.md`; STOP se il feedback manca.
- Applica i commenti finali; nessun calcolo/grafico nuovo.
- Costruisci il modello **senza** `appendix`; salva `report-final.docx`.
- Verifica `has_appendix(report-final.docx) == False`.
- Nessun `[DA CALCOLARE]` non accettato nel feedback resta nel testo: segnalalo, non riempirlo.
- Gate `italian-proofreader` finale; applica i fix prima di dichiararlo finale.
- Ogni numero resta tracciabile a un result `compute.py` (integrità end-to-end).

## Test Prompt
1. Con `draft2.docx` + `feedback/draft2.md` ("ok, solo rifinisci la chiusura") → `report-final.docx` senza appendice, proofreader passato.
2. `feedback/draft2.md` assente → STOP.
3. Un `[DA CALCOLARE]` non risolto nel draft2 → la skill lo segnala prima di finalizzare; non lo rimuove né lo riempie con un numero.

## Input
- `<TOPIC>/draft2.docx` + `<TOPIC>/feedback/draft2.md` (gate stage 4) + `pick.json`.

## Workflow
```
1  Leggi <TOPIC>/feedback/draft2.md (STOP se manca) + draft2.docx + pick.json.
2  Applica i commenti finali al modello report (solo rifinitura: wording, tagli, ordine).
3  Scansiona i [DA CALCOLARE] residui: per ognuno, verifica che il feedback lo accetti
       esplicitamente; altrimenti segnala e fermati per conferma.
4  tools/docx_writer.build_report(model SENZA 'appendix', "<TOPIC>/report-final.docx").
5  Asserisci docx_writer.has_appendix("<TOPIC>/report-final.docx") == False.
6  GATE italian-proofreader finale; applica i fix; ri-salva. Deliverable pronto.
```

## Output
- `<TOPIC>/report-final.docx` — deliverable pulito (no appendice), pronto per l'outreach.

## Output Contract (deliverable finale)
- `report-final.docx` esiste, `has_appendix == False`.
- Nessun `[DA CALCOLARE]` non accettato; ogni numero tracciabile a `compute.py`.
- Testo passato dal gate `italian-proofreader`.

## QA Gates (pre-consegna finale)
1. `has_appendix(report-final.docx) == False` (deliverable pulito).
2. Nessun `[DA CALCOLARE]` residuo non accettato nel feedback.
3. Ogni numero tracciabile a un result `compute.py` (no LLM-math, integrità end-to-end).
4. Gate `italian-proofreader` finale passato.
5. Nessuna nuova analisi/grafico introdotti (scope chiuso agli stage 3-4).
