---
name: report-deep-draft
description: "Stage 3 della pipeline report off-page. Consuma il Brief consultant (papers-references/<TOPIC>/brief.md) + il pick di Alessandro (1 angolo + 3-4 analisi), CALCOLA i numeri delle analisi con tool Python deterministici (MAI LLM), e produce draft1.docx: proposta dell'intero report con numeri veri + appendice domande/commenti. Usare quando Alessandro scrive 'report-draft <topic>', 'deep dive sul brief', 'primo draft report', o chiede di trasformare un brief in bozza di report. NON inventare numeri."
model_tier: opus-xhigh
model_rationale: "Opus scrive la narrativa e decide la struttura del report (giudizio editoriale non delegabile). I NUMERI non sono compito del modello: li produce compute.py deterministico. Opus orchestra i tool e scrive attorno ai numeri veri."
---

# report-deep-draft (stage 3)

Dato il **Brief consultant** + il **pick** (1 angolo + 3-4 analisi), calcola i numeri delle
analisi scelte con tool deterministici e scrive `draft1.docx`: la proposta dell'intero
**Report**, con i numeri veri integrati, chiusa da un'appendice di domande/commenti (gate umano).

> Pipeline: stage 2 `report-consultant` (brief) → **stage 3 (questa)** → stage 4
> `report-visual-draft` → stage 5 `report-final-draft`. Vedi `../../CLAUDE.md`.

## Intent
- **Obiettivo:** brief + pick → `draft1.docx` con la proposta del report e i numeri **reali** delle analisi scelte.
- **Ottimizza per:** numeri tracciabili + narrativa top-tier leggibile attorno ad essi.
- **Sacrifica:** grafici (sono stage 4), completezza (è un primo draft da raffinare col gate).
- **Successo:** ogni numero risale a un tool compute; analisi non calcolabili flaggate `[DA CALCOLARE]`; appendice presente.
- **Fallimento:** un numero asserito dall'LLM; un `[DA CALCOLARE]` riempito a mano; brief non validato.

## Gotchas
- **I numeri NON li scrive Opus.** Vengono da `tools/compute.py` su dati `tools/feeds/`. Se un numero non ha un tool dietro → è inventato → STOP e flagga.
- **Feed mancante ≠ numero stimato.** Adapter non implementato o feed irraggiungibile → `[DA CALCOLARE: ...]`, mai un valore plausibile a mente.
- **Valida il brief PRIMA.** `00_validate_brief.py` STOP su sezione/tabella mancante: non scrivere nulla finché il pick non è risolto.
- **ARERA è già su disco** (`work/seo/arera/<date>/`) — riusa l'adapter `ARERA-local` prima di pensare a scaricare.
- **Numero di fonte ≠ numero inventato.** Puoi citare un dato pubblicato (es. ISTAT "9,1%"); ciò che non puoi è asserire il *risultato* di un'analisi che andava calcolata.

## Runtime Rules
- MAI un numero da ragionamento LLM. Solo da `compute.py` / `feeds/`.
- Analisi infeasible (metodo `hard`, feed assente) → `[DA CALCOLARE: motivo]`, propagato nelle domande dell'appendice.
- Valida il brief + risolvi il pick con `00_validate_brief.py` prima di tutto; STOP su malformato.
- Cache il raw dei feed in `<TOPIC>/.tmp/feeds/` (tracciabilità + ricalcolo).
- `draft1.docx` NON contiene grafici (stage 4).
- Struttura + tono + lunghezza del report = `../../references/report_guidelines.md` (contratto editoriale).
- Chiudi sempre con appendice "Domande per continuare" + "Commenti finali".
- Trascrivi le risposte di Alessandro **verbatim** in `feedback/draft1.md` — non parafrasare.

## Test Prompt
1. `report-draft guerra-energia` (brief war-energy esistente) → pick = Recommended combo (angolo B, analisi 1,4,5,6) → `draft1.docx` con i numeri calcolati per le analisi calcolabili e `[DA CALCOLARE]` su quelle hard. 0 numeri asseriti.
2. `report-draft <topic> | angle: A | analyses: 7,8` → override pick; STOP se un id non è in tabella.
3. Brief senza tabella analisi → STOP con messaggio sul campo mancante, nessun docx prodotto.

## Input
- Trigger: `report-draft <topic> [| angle: A|B | analyses: 1,4,5,6]`. Default pick = Recommended combo del brief.
- Legge `../../../papers-references/<TOPIC>/brief.md` (read-only) + feed open (riusa `papers-references/references/energy_data_sources.md` per sapere quale feed).

## Workflow
```
1  python3 ../../tools/00_validate_brief.py --brief <brief.md> [--angle A --analyses 1,4,5,6]
       → <TOPIC>/pick.json   (STOP se brief malformato)

2  Per ogni analisi nel pick: scegli il feed (energy_data_sources.md) → tools/feeds/<adapter>.fetch(...)
       → serie (raw cache in <TOPIC>/.tmp/feeds/). Feed senza adapter → flag_result.

3  tools/compute.run(analysis_id, method_text, data, ...) per ogni analisi
       → numero reale, oppure [DA CALCOLARE] se hard/feed-mancante/dati-insufficienti.

4  Opus scrive la narrativa del report attorno ai numeri seguendo la struttura di
       `../../references/report_guidelines.md` (title=headline number → standfirst →
       "I numeri chiave" → sezioni per analisi → "Perché" → box metodologia → chiusura).
       I numeri vengono SOLO dallo step 3.

5  tools/docx_writer.build_report(model, "<TOPIC>/draft1.docx") con appendix =
       {questions:[...], comments_prompt:"..."}. Domande includono ogni [DA CALCOLARE].

6  GATE: Alessandro legge e risponde in chat. Trascrivi VERBATIM → <TOPIC>/feedback/draft1.md.
       STOP. Passa a report-visual-draft (stage 4).
```

## Output
- `<TOPIC>/draft1.docx` — proposta report + numeri veri + appendice (no grafici).
- `<TOPIC>/pick.json` — pick risolto (contratto leggibile dagli stage successivi).
- `<TOPIC>/.tmp/feeds/` — raw feed (checkpoint, non committato).
- `<TOPIC>/feedback/draft1.md` — risposte/commenti verbatim → input stage 4.

## Output Contract (→ report-visual-draft)
- `draft1.docx` esiste + contiene l'appendice.
- `feedback/draft1.md` esiste e contiene le risposte di Alessandro verbatim.
- Ogni numero nel docx è tracciabile a un result `computed:True` di `compute.py`; ogni gap è un `[DA CALCOLARE]` esplicito.

## QA Gates (pre-consegna draft 1)
1. Nessun numero senza un result `compute.py` dietro (no LLM-math).
2. Ogni analisi infeasible è `[DA CALCOLARE]`, mai un numero finto.
3. Brief validato pre-start (pick.json prodotto).
4. Appendice "Domande per continuare" + "Commenti finali" presente.
5. Raw feed cacheato in `.tmp/feeds/` per tracciabilità.
6. `draft1.docx` senza grafici (sono stage 4).
7. Tono giornalistico (non accademico), paragrafi brevi + affermazioni forti, ogni numero/tabella spiegato in chiaro, no gergo, no data dumping (`report_guidelines.md` §0). Corpo 800-1200 parole.
