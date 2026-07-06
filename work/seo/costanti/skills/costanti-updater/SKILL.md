---
name: costanti-updater
description: >
  Aggiorna il CSV WordPress delle costanti prezzo energia papernest con i
  prezzi dell'ultimo snapshot ARERA (Portale Offerte). Legge i 4 file ARERA
  (E/G_PLACET CSV + E/G_MLIBERO XML) da `work/seo/arera/[YYYY-MM-DD]/`, esegue
  pre-flight integrity check, confronta con il CSV costanti WP (fuori repo),
  classifica offerte in changed/added/removed/unchanged/skipped/anomalie,
  esegue QA agent post-pipeline, e produce 3 CSV output: updates_only,
  added_only, costanti_full_updated (pronto per import WP). Usa questa skill
  quando Alessandro scrive: aggiorna costanti, costanti updater, aggiorna prezzi
  costanti, aggiorna costanti ARERA, update costanti WP, sincronizza costanti
  con portale.
---

# Costanti Updater

Pipeline a 6 step con subagent layer per aggiornare il CSV costanti WP di papernest dai prezzi dello snapshot ARERA più recente.

## Intent

Ogni ~2 settimane ARERA aggiorna il Portale Offerte. Questa skill prende il CSV costanti WordPress (~16k righe, 20 colonne, fuori repo), lo confronta con lo snapshot ARERA in `work/seo/arera/[YYYY-MM-DD]/`, e produce:

1. `updates_only.csv` — solo righe con prezzi cambiati (review rapida del delta)
2. `added_only.csv` — solo nuove offerte con naming pattern generato
3. `costanti_full_updated.csv` — CSV completo aggiornato, pronto per import WP

Layer subagent (pre-flight + QA + post-run) garantisce: no allucinazioni su prezzi (deterministic core), integrity check snapshot, QA cross-check su sample 20 match, persistenza context cross-sessione via RUNLOG + MEMORY.

## Gotchas

- **Non parsare il CSV 16k righe col LLM**. Tutto il parsing è fatto dagli script Python in `work/seo/costanti/tools/`. Il LLM legge solo `report.json` (~100 KB).
- **Non toccare manualmente il CSV tra step 1 e step 2**. Se cambia, il report non è più allineato.
- **Path CSV**: fuori repo, in `~/Desktop/2.0 COSTANTI - Costanti Offerte (NRJ) (1).csv`. Configurato in `work/seo/costanti/config.yaml`.
- **Backup**: lo script NON fa backup. Alessandro deve copiare manualmente il CSV prima di importare su WP.
- **Subagent NON inventano prezzi**. QA agent legge solo `report.json` + `output/*.csv`. Pre-flight legge solo file ARERA. Post-run legge solo summary. Nessuno produce numeri nuovi.

### Bug-fix history — MAI re-introdurre (vedi `work/seo/costanti/CLAUDE.md § Gotchas` per dettagli)

1. Mai generare Title con PIVA come provider (Gotcha #1)
2. Mai usare `.replace()` in `simplify_supplier` (Gotcha #2)
3. Mai riusare simplified AMBIGUI per nuovi added (Gotcha #3)
4. Mai matchare fuzzy cross-fornitore (Gotcha #4)
5. Mai confrontare prezzi gas fisso con tolleranza < 1e-4 (Gotcha #6)
6. Mai scrivere righe con fornitore numerico/vuoto (Gotcha #1)
7. Mai parsare `PO_Offerte_D_MLIBERO_*.xml` (Gotcha #7, ADR `2026-05-19_costanti-flat-skip-dual-ignore.md`)
8. Mai usare COD_OFFERTA come chiave match (Gotcha #8, re-issue normale)
9. Mai bypassare `rebrand_map.yaml` per match cross-rebrand (Gotcha #9)
10. Mai assumere date snapshot in `DD-M-YYYY` o italiano (Gotcha #10, canonical `YYYY-MM-DD`)
11. Mai auto-risolvere multi-fascia profile change (Gotcha #11)

## Runtime Rules

1. **Input discovery**: snapshot ARERA default = ultimo sottodirectory di `work/seo/arera/` con pattern `YYYY-MM-DD`. Override con argomento esplicito dall'utente. Cartelle legacy `DD-M-YYYY` / italiano → pre-flight gestisce.
2. **Pre-flight obbligatorio** prima di tool 01. BLOCK ferma esecuzione.
3. **QA agent obbligatorio** prima di tool 02. Severity WARN richiede conferma esplicita Alessandro, BLOCK ferma.
4. **Gate anomalie**: solo se `summary.anomalie > 0` OR QA agent flagga entry, mostra tabella e raccogli decisioni in `anomalie_decisions.json`.
5. **Post-run agent** sempre: append RUNLOG.md silenzioso, propone diff MEMORY.md se pattern ricorrente.
6. **R1/R2 skip rules** applicate da tool 01 (NON dal LLM). Skip rate >5% = WARN, >20% = BLOCK.
7. **Re-issue** silenzioso (COD diverso, nome stesso). Rate >70% = WARN.
8. **Rebrand non in map**: ≥5 offerte stessa PIVA con denominazione cambiata = BLOCK, <5 = WARN + proposta entry.

## Test Prompt

```
aggiorna costanti
```

Risultato atteso: skill esegue pre-flight, step 1, QA agent, (eventuale gate anomalie), step 2, post-run, mostra summary con 3 CSV path + severity finale.

## Input

| Fonte | Path | Note |
|---|---|---|
| CSV costanti WP | `~/Desktop/2.0 COSTANTI - Costanti Offerte (NRJ) (1).csv` | Da `config.yaml`, fuori repo |
| Snapshot ARERA | `work/seo/arera/[YYYY-MM-DD]/` | 4 file: `PO_Offerte_{E,G}_{PLACET,MLIBERO}.{csv,xml}` |
| Rebrand alias | `work/seo/costanti/lib/rebrand_map.yaml` | Curato manualmente, committato |
| Config soglie | `work/seo/costanti/config.yaml` | `min_ccv_annuale`, `min_fascia_price`, `canary_suppliers`, `max_row_count_delta_pct`, `max_changed_pct` |
| Memory | `work/seo/costanti/MEMORY.md` | Letta in pre-flight per gotcha pending |

## Workflow

### Step 0 — PRE-FLIGHT agent

Dispatch subagent (Agent tool, `subagent_type: general-purpose`) con prompt:

```
Pre-flight check per costanti-updater snapshot [DATE].

Esegui in sequenza, BLOCK alla prima failure:

1. Normalizza date format cartelle in work/seo/arera/:
   - DD-M-YYYY (es. 18-5-2026) → YYYY-MM-DD (es. 2026-05-18). Rinomina cartella.
   - Italiano (gennaio, febbraio, ...) → BLOCK con suggerimento rinomina manuale.
   - Idempotente (cartelle già canonical: skip).

2. Verifica presenza 4 file in work/seo/arera/[DATE]/:
   - PO_Offerte_E_PLACET_*.csv
   - PO_Offerte_G_PLACET_*.csv
   - PO_Offerte_E_MLIBERO_*.xml
   - PO_Offerte_G_MLIBERO_*.xml
   (File PO_Offerte_D_MLIBERO_*.xml può esistere ma NON viene parsato — ignora.)

3. Parsabilità: esegui parse smoke (head -100 ogni file) — no XML/CSV malformed.

4. Row count vs snapshot precedente (folder con date YYYY-MM-DD immediatamente prima):
   - Per ogni file, calcola Δ righe vs precedente.
   - BLOCK se |Δ| > 30%.

5. Canary suppliers (da config.yaml `canary_suppliers`, default: Enel Energia, Eni Plenitude, A2A Energia, Iren Mercato, Edison Energia):
   - Almeno 1 offerta per canary in snapshot complessivo (E+G, PLACET+MLIBERO).
   - BLOCK se canary missing.

6. Total offerte parsate ≥ 5000 (luce+gas combined).

7. work/seo/costanti/lib/rebrand_map.yaml leggibile (può essere vuoto/inesistente, in tal caso crealo come `{}`).

8. work/seo/costanti/MEMORY.md letta — riporta sezione "Gotcha pending" inline.

Output: scrivi work/seo/costanti/output/[DATE]/preflight_report.json con:
{
  "status": "PASS" | "BLOCK",
  "checks": [{"name": ..., "result": ..., "detail": ...}, ...],
  "normalized_dates": [...],
  "memory_gotchas_pending": [...]
}

Riporta status + summary in <200 parole.
```

Se BLOCK → stop skill, mostra reason ad Alessandro.

### Step 1 — `01_build_report.py` (deterministico)

```bash
python3 work/seo/costanti/tools/01_build_report.py --date [DATE]
```

Tool legge i 4 file ARERA, applica:
- Rebrand alias da `lib/rebrand_map.yaml`
- Match per Title (col I) con pre-filter fornitore (Gotcha #4)
- Re-issue detection: nome match + COD diverso → flag `re_issue: true`
- Skip rules R1 (CCV_ann<10€), R2 (fascia<0.001 fissa only), R2-exc (variabili pass)
- FLAT (TIPO_OFFERTA=03) skip → `skipped.json` reason `flat_not_supported`

Output: `report.json` + `report.md` + `skipped.json`.

Exit codes:
- `0` → OK, procedi
- `2` → WARNING coverage < threshold → segnala, chiedi se procedere
- `1` → ERRORE → mostra stderr e STOP

### Step 2 — QA agent

Dispatch subagent (Agent tool, `subagent_type: general-purpose`) con prompt:

```
QA audit per costanti-updater snapshot [DATE].

Leggi SOLO questi file (NON il CSV 16k righe):
- work/seo/costanti/output/[DATE]/report.json
- work/seo/costanti/output/[DATE]/skipped.json
- work/seo/costanti/output/[DATE]/preflight_report.json
- Snapshot raw: work/seo/arera/[DATE]/*.{csv,xml} (per spot-check)

Esegui audit:

1. Match auditor — sample 20 match random da report.json `changed[]`:
   - Verifica fuzzy hit vs ARERA raw (nome offerta + fornitore coerenti).
   - Score >=0.85 = silent OK. Score 0.75-0.85 = entry in anomalie_decisions.

2. Skip auditor:
   - Skipped count R1, R2, FLAT
   - Skip rate complessivo = skipped / total_parsed
   - WARN >5%, BLOCK >20%
   - Skip rate FLAT >5% snapshot → WARN (ri-valutare ADR)

3. Naming auditor — Gotcha #1/#2/#3 regression:
   - Nessun Title in added[] contiene PIVA (regex IT_\d{11}_)
   - simplify_supplier non produce <3 char per added
   - Nessun simplified ambiguo riusato (cross-check con ambiguous list)

4. Tipo vs prezzo sanity (Q6):
   - TIPO_OFFERTA=02 (variabile) con prezzo F1 > 0.20 €/kWh → WARN entry

5. Re-issue rate:
   - count re_issue / count changed
   - WARN se > 70%

6. Rebrand candidates:
   - Per ogni PIVA con denominazione cambiata cross-snapshot, verifica entry in lib/rebrand_map.yaml
   - ≥5 senza entry → BLOCK + proposta entry
   - <5 → WARN + proposta

7. Multi-fascia profile change (Gotcha #11):
   - Per ogni offerta con nome match ma fasce diverse (F0→F1+F23, ecc.) → WARN entry in anomalie_decisions

8. max_changed_pct guard:
   - changed / total_existing > 50% → BLOCK

Output: scrivi work/seo/costanti/output/[DATE]/qa_report.md con:
- Severity finale: PASS | WARN | BLOCK
- Tabella severity per ogni check
- Entry proposte per anomalie_decisions.json
- Entry proposte per rebrand_map.yaml (se any)

Riporta severity + summary in <300 parole.
```

Severity handling:
- **PASS** → procedi auto a step 3
- **WARN** → mostra qa_report.md ad Alessandro, chiedi conferma "procedo?"
- **BLOCK** → stop skill, mostra reason

### Step 3 — Gate anomalie (solo se necessario)

Se `summary.anomalie > 0` OR QA agent flagga entry → raccogli decisioni Alessandro in `anomalie_decisions.json`. Pattern come prima:

```
| # | Score | Costanti | Portale | Reason | Azione |
|---|---|---|---|---|---|
| 1 | 0.78 | Edison Web Luce | EDISON WEB LUCE CASA | fuzzy_low | ? |
| 2 | — | Eni Gas e Luce Standard | Plenitude Standard | rebrand_candidate | ? |
| 3 | — | A2A Easy Gas F0 | A2A Easy Gas F1+F23 | multifascia_profile | ? |
```

Decisioni: `accept` / `reject` / `skip`. Default su no-answer: `{}` (tutto trattato come `removed` di fatto).

### Step 4 — `02_apply_updates.py` (deterministico)

```bash
python3 work/seo/costanti/tools/02_apply_updates.py --date [DATE]
```

Genera 3 CSV output + `apply_summary.json`.

Exit codes:
- `0` → OK
- `1` → STOP (es. self-check fallito) → mostra stderr
- `2` → Self-check fallito → mostra stderr

### Step 5 — POST-RUN agent

Dispatch subagent con prompt:

```
Post-run per costanti-updater snapshot [DATE].

Input:
- work/seo/costanti/output/[DATE]/report.json
- work/seo/costanti/output/[DATE]/qa_report.md
- work/seo/costanti/output/[DATE]/apply_summary.json
- work/seo/costanti/output/[DATE]/skipped.json
- work/seo/costanti/RUNLOG.md (per cross-snapshot pattern detection)
- work/seo/costanti/MEMORY.md (corrente)

Esegui:

1. Append entry RUNLOG.md (silenzioso) seguendo format esistente nel file:
   ## YYYY-MM-DD HH:MM — snapshot [DATE]
   - Severity: ...
   - Counters: updates=N | added=N | removed=N | skipped=N (R1=N, R2=N, FLAT=N)
   - Re-issue rate: N%
   - Rebrand candidates: N (in map=N, new proposed=N)
   - Anomalie gate: N entry
   - Output: ...
   - Note: ...

2. Pattern detection cross-RUNLOG (last 3 snapshot):
   - Anomalia ricorrente 2+ snapshot (stesso fornitore, stessa reason)
   - Pattern fornitore problematico (high skip / anomalie rate)
   - Soglia config sforata (--force usato)

3. Proponi diff MEMORY.md (NON edit direttamente):
   - Mostra come blocco markdown ad Alessandro
   - Alessandro risponde "OK applica" / "no" / "modifica X"
   - Solo dopo conferma esplicita, applica edit.

Output finale: paths 3 CSV + summary in <100 parole.
```

### Step 6 — Summary finale

Mostra ad Alessandro:

```
✅ Costanti aggiornate — snapshot [DATE]

  Severity: PASS|WARN
  Changed:  N fasce
  Added:    N righe
  Removed:  N (invariate, mai eliminate)
  Skipped:  N (R1=N, R2=N, FLAT=N)
  Re-issue: N%

Output:
  - work/seo/costanti/output/[DATE]/updates_only.csv
  - work/seo/costanti/output/[DATE]/added_only.csv
  - work/seo/costanti/output/[DATE]/costanti_full_updated.csv  ← copia-incolla in Google Sheet WP
  - work/seo/costanti/output/[DATE]/qa_report.md
  - work/seo/costanti/output/[DATE]/skipped.json

Ricorda: fai una copia .bak del CSV originale prima di importare.
```

## Output Contract

**Pre-flight** produce:
- `output/[DATE]/preflight_report.json` — status + checks + dates normalizzate

**Step 1** produce:
- `output/[DATE]/report.json` — schema in `tools/01_build_report.py`
- `output/[DATE]/report.md` — leggibile
- `output/[DATE]/skipped.json` — entry skippate con reason

**QA agent** produce:
- `output/[DATE]/qa_report.md` — severity + tabella + proposte
- `output/[DATE]/anomalie_decisions.json` (parziale, popolato da gate umano)

**Step 2** consuma `report.json` + `anomalie_decisions.json` e produce:
- `output/[DATE]/updates_only.csv`
- `output/[DATE]/added_only.csv`
- `output/[DATE]/costanti_full_updated.csv`
- `output/[DATE]/apply_summary.json`

**Post-run** modifica:
- `work/seo/costanti/RUNLOG.md` (append)
- `work/seo/costanti/MEMORY.md` (con gate Alessandro)

## QA Gates

Prima di dichiarare completato:
- [ ] `preflight_report.json` status = PASS
- [ ] `report.json` esiste ed è valido JSON
- [ ] `qa_report.md` severity = PASS or WARN-confermato
- [ ] `costanti_full_updated.csv` esiste con `len(input) + n_added` righe
- [ ] Tutti i self-check di `apply_summary.json` PASS
- [ ] Coverage >= threshold (`config.yaml`)
- [ ] Nessun exit code != 0 dai 2 tool
- [ ] RUNLOG.md aggiornato con entry corrente
- [ ] MEMORY.md aggiornato se gate Alessandro ha approvato diff

## Cosa questa skill NON fa

1. Non fa backup automatico del CSV originale — Alessandro lo fa a mano
2. Non elimina righe (neanche removed) — protezione landing page WP
3. Non importa niente su WordPress — l'import è copia-incolla manuale
4. Non modifica il Google Sheet — solo produce i CSV locali
5. Non parsa il CSV col LLM — delega sempre agli script Python
6. Non gestisce offerte Dual (`PO_Offerte_D_MLIBERO_*.xml`) — file ignorato di proposito (ADR `2026-05-19_costanti-flat-skip-dual-ignore.md`)
7. Non processa offerte FLAT (TIPO_OFFERTA=03) — skippa con reason `flat_not_supported`
8. Non inventa prezzi — i subagent leggono solo report/CSV/snapshot, mai LLM genera valori
9. Non auto-edit MEMORY.md — gate Alessandro obbligatorio
10. Non auto-rinomina cartelle italiane (`gennaio`, `febbraio`) — BLOCK con suggerimento manuale

## Riferimenti

- CLAUDE.md progetto: `work/seo/costanti/CLAUDE.md`
- ADR dominio:
  - `vault/decisions/2026-05-19_costanti-snapshot-date-yyyymmdd.md`
  - `vault/decisions/2026-05-19_costanti-flat-skip-dual-ignore.md`
  - `vault/decisions/2026-05-19_costanti-rebrand-map-alias.md`
  - `vault/decisions/2026-05-19_costanti-skip-rules-ccv-fascia.md`
- Glossario: `CONTEXT.md` voce "Costanti"
