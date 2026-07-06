---
name: analyzer
description: "Authoring per-topic del modello computazionale per la pipeline report off-page. Due passi: scan (autora il modello parametrico + insights.md = 10 insight shallow dai dati per il pick umano) e deepen (dopo pick + grill-me focus.md, approfondisce SOLO gli insight scelti alla profondità benchmark). Autora compute.py + build_xlsx.py (modello parametrico vivo, OGNI calcolo con colonna 'Spiegazione' in linguaggio semplice senza formule) + numbers.json + build_xlsx_verify.py (mirror al centesimo) + analysis_summary.md (digest gate 1). Trigger: 'analyzer scan topic:<TOPIC>', 'analyzer deepen topic:<TOPIC>', 'analyzer fix:<fix_analysis_brief.md>' per patch. NON è un runner generico: ogni topic richiede un modello di dominio a mano. Benchmark profondità obbligatorio: condizionatori-spagna (9 fogli, 6 param, formule live)."
model_tier: opus-xhigh
model_rationale: "Authoring di un modello computazionale per-topic. Richiede giudizio su quale motore fisico/economico regge l'analisi, quali parametri editabili esporre, come strutturare le formule del foglio. Non delegabile a modelli più piccoli — errore qui produce numeri sbagliati in tutto il report."
---

# analyzer

Autora il modello computazionale deterministico per un topic specifico: da Brief consultant + pick (angolo + 3-4 analisi) a `numbers.json` + `topic_analysis.xlsx` parametrico + verifica mirror. È il task più pesante della pipeline — non un run automatico, ma coding bespoke per quel dominio.

## Intent

- **Obiettivo**: Brief consultant + pick → modello parametrico vivo (`xlsx`) + sidecar machine-readable (`numbers.json`) verificato al centesimo + digest per gate umano (`analysis_summary.md`).
- **Ottimizza per**: tracciabilità (ogni cella = input dichiarato o formula), profondità (benchmark condizionatori-spagna), correttezza verificabile (mirror exit 0).
- **Sacrifica**: generalità — ogni topic ha un motore diverso. Non esiste un "template generico" che regge la profondità target.
- **Successo**: `build_xlsx_verify.py` exit 0 (ogni cella Dashboard == `numbers.json` al centesimo); `analysis_summary.md` generato deterministicamente; `report_keys` popolato con schema `{entity}_{qualifier}_{metric}`.
- **Fallimento**: un numero hardcoded nel foglio (non formula); verify che non passa; `report_keys` assente o con naming non conforme.

## Gotchas

- **3 artefatti obbligatori — tutti e tre, sempre.** `build_xlsx.py` + `numbers.json` + `build_xlsx_verify.py`. Se uno manca, il task non è done. Non presentare il digest al gate umano finché `build_xlsx_verify.py` non fa exit 0.
- **Il verify usa `formulas` (non openpyxl).** openpyxl non valuta le formule Excel. Il verify richiede `pip install formulas` nel venv dedicato (`.venv_verify/`). Lanciare con `.venv_verify/bin/python build_xlsx_verify.py`. Vedi condizionatori-spagna come riferimento.
- **Ogni cella = input dichiarato O formula.** Zero numeri hardcoded nel foglio. Se scrivi `=0.129` in una cella che dovrebbe essere parametro → violazione iron rule. Quel numero va nel foglio `Parametri` come input editabile, poi referenziato via formula.
- **Modello parametrico ≠ modello statico.** Il foglio `Parametri` ha un blocco di input editabili (es. prezzo luce, temperatura, scenario). Cambiare un input → si ricalcola tutto. Questo è il valore del modello per il giudice.
- **Niente stub travestiti da analyzer.** Se il benchmark `condizionatori-spagna` ha 9 fogli, sensitivity e formule vive, un nuovo topic non può consegnare un foglio minimale con 3 calcoli aggregati. Per ogni report serio servono: scomposizione bottom-up del fenomeno, almeno 2-3 scenari/sensitivity quando il claim dipende da assunzioni, fonti primarie esplicite, Dashboard verificato e fogli di analisi separati. Esempio reale: `bnb-mare-vs-casa-citta` è passato da stub a modello multi-foglio dopo review.
- **report_keys = dizionario piatto, naming `{entity}_{qualifier}_{metric}`.** Vedi `references/numbers_contract.md`. `headline_number` obbligatorio. Naming bug → validate_briefs.py rifiuterà i brief.
- **Modalità fix = patch, non rebuild.** `fix_analysis_brief.md` specifica delta (parametri, metodi, analisi). Patcha `build_xlsx.py` + rigenera `numbers.json` + ri-run verify. Non ricostruire da zero salvo che il fix lo richieda esplicitamente.
- **Feed assente ≠ numero stimato.** Se un feed non è implementato → `[DA CALCOLARE: motivo]` in `analysis_summary.md`, mai un valore plausibile a mente.
- **Scan produce ESATTAMENTE 10 insight.** `insights.md` = 10 insight shallow estratti dai dati, numerati, ognuno 1-2 righe (cosa dice il dato + perché interessa). È input del GATE 0: Alessandro sceglie quali entrano nel report. Non meno, non più di 10.
- **Deepen = solo gli insight scelti.** Dopo pick + `focus.md` (grill-me), approfondisci SOLO gli insight scelti — un foglio dedicato per insight, profondità condizionatori-spagna (scenari/combinazioni multipli, sensitivity, formule vive). Non approfondire i 10. Lo scan resta shallow.
- **Colonna "Spiegazione" obbligatoria su ogni calcolo.** Accanto a ogni colonna/cella calcolata, una spiegazione in linguaggio semplice, ZERO formule, leggibile da chi non sa nulla del modello. Vale per scan e deepen. Una cella calcolata senza spiegazione accanto = task non done.

## Runtime Rules

1. Leggi `papers-references/<TOPIC>/brief.md` + `<TOPIC>/intent.md` (se esiste) prima di iniziare.
2. Autora `compute_run.py` (motore numerico, stdlib): ogni analisi del pick → result dict con `computed: True` o `[DA CALCOLARE]`.
3. Autora `build_xlsx.py`: foglio `Parametri` con input editabili → tutti gli altri fogli = formule che lo referenziano. Google Sheets portable (solo ROUND/RANK/IF/TEXT/SUMIF).
4. Popola `numbers.json["report_keys"]` seguendo `references/numbers_contract.md` (schema `{entity}_{qualifier}_{metric}`, `headline_number` obbligatorio).
5. Autora `build_xlsx_verify.py` con `formulas` package: confronta cella-per-cella Dashboard vs `numbers.json` al centesimo.
6. Genera `analysis_summary.md` con `tools/build_analysis_summary.py` (deterministico, no LLM).
7. Non presentare digest al gate umano finché `build_xlsx_verify.py` exit 0.
8. Modalità fix: leggi `fix_analysis_brief.md` → identifica delta → patcha solo le parti indicate → re-run verify.

## Test Prompt

1. `analyzer topic:consumo-condizionatori` con brief esistente → 3 artefatti prodotti, verify exit 0, `report_keys` con `headline_number`.
2. `analyzer fix:fix_analysis_brief.md` (iterazione 2) → patcha solo parametri indicati, non rebuild, verify exit 0 su xlsx aggiornato.
3. Analisi con feed assente → `[DA CALCOLARE: feed X non implementato]` in `analysis_summary.md`, mai numero inventato.

## Input

- `papers-references/<TOPIC>/brief.md` (Brief consultant, read-only)
- `<TOPIC>/intent.md` (se prodotto da grill-off intent)
- Pick: angolo + ids analisi (da prompt o Recommended combo del brief)
- `<TOPIC>/focus.md` (solo modalità deepen — focus per insight scelto, output di grill-me)
- `fix_analysis_brief.md` (solo modalità fix)
- References:
  - `papers-references/references/energy_data_sources.md` (quale feed per ogni analisi)
  - `papers-references/references/methods_toolkit.md` (quale metodo, difficulty ladder)
  - `references/numbers_contract.md` (naming convention report_keys)
  - `condizionatori-spagna/` (benchmark profondità — riferimento obbligatorio)

## Workflow

```
MODALITÀ STANDARD si esegue in 2 passi (gate 0 + grill-me in mezzo):
  SCAN   → costruisce modello parametrico + insights.md (10 insight) → STOP per pick umano
  DEEPEN → dopo pick + focus.md (grill-me), approfondisce SOLO insight scelti → verify → gate 1
La colonna "Spiegazione" (linguaggio semplice, no formule) va su ogni calcolo in entrambi i passi.

MODALITÀ STANDARD:
1  Leggi brief.md + intent.md → estrai pick (angolo + analisi ids)
2  Per ogni analisi del pick:
     a. Scegli feed (energy_data_sources.md) + metodo (methods_toolkit.md)
     b. Implementa in compute_run.py (stdlib: statistics, math, itertools)
     c. Fetch/load feed → cache in <TOPIC>/.tmp/feeds/ (checkpoint, non committato)
     d. Calcola → result dict {computed: True, value: X} oppure {computed: False, reason: "..."}
3  Autora build_xlsx.py:
     - Foglio "Parametri": 1 blocco input editabili (colore YELLOW, INPUT_FONT)
     - Foglio per ogni analisi: formule che referenziano Parametri
     - Foglio "Dashboard": headline numbers (specchio di report_keys)
     - Foglio "Fuentes": feed + date retrieval
     - Portable Google Sheets: solo ROUND/RANK/IF/TEXT/SUMIF
4  Popola numbers.json:
     - struttura computazionale (constants, params, risultati per analisi)
     - "report_keys": {headline_number: X, ...} seguendo numbers_contract.md
5  Autora build_xlsx_verify.py (.venv_verify/bin/python):
     - Carica xlsx con `formulas` → valuta formule
     - Confronta Dashboard cella-per-cella vs numbers.json["report_keys"]
     - exit 0 se tutto == al centesimo; exit 1 + diff se mismatch
6  Lancia: .venv_verify/bin/python build_xlsx_verify.py
     → Se exit 1: diagnostica + fixa (torna a 3/4), non presentare digest
     → Se exit 0: procedi
7  Lancia: python3 ../../tools/build_analysis_summary.py --numbers <TOPIC>/numbers.json
     → Genera <TOPIC>/analysis_summary.md (deterministico, no LLM)
8  GATE 1: presenta analysis_summary.md al giudice

MODALITÀ FIX (fix_analysis_brief.md presente):
1  Leggi fix_analysis_brief.md → estrai delta (parametri, metodi, analisi)
2  Patcha build_xlsx.py / compute_run.py secondo delta
3  Rigenera numbers.json + report_keys
4  Re-run build_xlsx_verify.py → exit 0 obbligatorio
5  Rigenera analysis_summary.md
6  GATE 1: presenta al giudice (con header "Iterazione N/3")
```

## Output

- `<TOPIC>/insights.md` — 10 insight shallow (solo modalità scan, input gate 0)
- `<TOPIC>/compute_run.py` — motore numerico stdlib
- `<TOPIC>/build_xlsx.py` — builder xlsx parametrico
- `<TOPIC>/topic_analysis.xlsx` — modello vivo (output di build_xlsx.py)
- `<TOPIC>/numbers.json` — sidecar con struttura computazionale + `report_keys`
- `<TOPIC>/build_xlsx_verify.py` — mirror verify (richiede `.venv_verify/`)
- `<TOPIC>/analysis_summary.md` — digest gate 1 (auto-generato)
- `<TOPIC>/.tmp/feeds/` — raw feed (checkpoint, non committato)

## Output Contract (→ grill-off structure / validate_briefs.py)

- `numbers.json["report_keys"]` esiste, è piatto, ha `headline_number`, naming conforme a `numbers_contract.md`.
- `build_xlsx_verify.py` exit 0 (ogni numero tracciabile al centesimo).
- `analysis_summary.md` esiste, generato da tool deterministico (no numeri scritti a mano).
- Ogni `[DA CALCOLARE]` in summary ha un motivo esplicito.

## QA Gates

1. `build_xlsx_verify.py` exit 0 — non negoziabile prima di gate umano.
2. `report_keys` ha `headline_number` — validate_briefs.py lo controlla.
3. Ogni cella del foglio Dashboard = formula o riferimento a Parametri (zero hardcoded).
4. `analysis_summary.md` generato da `build_analysis_summary.py`, non scritto a mano.
5. Modalità fix: solo le parti indicate nel delta sono state cambiate (patch chirurgico).
6. Google Sheets portable: nessuna funzione non-standard nel foglio.

## Reference implementation obbligatoria

`condizionatori-spagna/` — lavorarci sopra prima di ogni nuovo topic:
- 9 fogli, 6 param editabili, formule live, verify con `formulas` package
- `build_xlsx.py` (38KB, 500+ righe) = livello di profondità target
- `build_xlsx_verify.py` con `.venv_verify/` — pattern da replicare
- `numbers.json` con struttura computazionale (backfillare `report_keys` = task 3.4)
