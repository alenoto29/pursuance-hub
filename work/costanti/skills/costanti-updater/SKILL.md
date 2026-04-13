---
name: costanti-updater
description: >
  Aggiorna il CSV WordPress delle costanti prezzo energia papernest con i
  prezzi dell'ultimo snapshot ARERA (Portale Offerte). Legge i 4 file ARERA
  (E/G_PLACET CSV + E/G_MLIBERO XML) da `work/arera/[date]/`, confronta con
  il CSV costanti WP (fuori repo), classifica offerte in changed/added/removed/
  unchanged/anomalie, e produce 3 CSV output: updates_only, added_only,
  costanti_full_updated (pronto per import WP). Usa questa skill quando Alessandro
  scrive: aggiorna costanti, costanti updater, aggiorna prezzi costanti,
  aggiorna costanti ARERA, update costanti WP, sincronizza costanti con portale.
---

# Costanti Updater

Pipeline in 2 step per aggiornare il CSV costanti WP di papernest con i prezzi dell'ultimo snapshot ARERA.

## Intent

Ogni ~2 settimane ARERA aggiorna il Portale Offerte. Questa skill prende il CSV costanti WordPress (~16k righe, 20 colonne, vive sul Desktop di Alessandro), lo confronta con lo snapshot ARERA più recente in `work/arera/[date]/`, e produce:
1. `updates_only.csv` — solo righe con prezzi cambiati (review rapida del delta)
2. `added_only.csv` — solo nuove offerte con naming pattern generato
3. `costanti_full_updated.csv` — CSV completo aggiornato, pronto per import WP

## Gotchas

- **Non parsare il CSV 16k righe col LLM**. Tutto il parsing è fatto dagli script Python in `work/costanti/tools/`. Il LLM legge solo `report.json` (~100 KB).
- **Non toccare manualmente il CSV tra step 1 e step 2**. Se cambia, il report non è più allineato.
- **Se > 50% delle righe sarebbero modificate**: lo script si ferma da solo. Puoi ri-eseguire con `--force` dopo aver verificato il report. Soglia configurabile in `config.yaml` (`quality.max_changed_pct`).
- **Path CSV**: fuori repo, in `~/Desktop/2.0 COSTANTI - Costanti Offerte (NRJ) (1).csv`. Configurato in `work/costanti/config.yaml`.
- **Backup**: lo script NON fa backup. Alessandro deve copiare manualmente il CSV prima di importare su WP.
- **Anomalie**: solo match fuzzy 0.75-0.85. Sotto 0.75 = `removed`. Sopra 0.85 = match automatico.

### Bug-fix history — MAI re-introdurre questi errori

1. **Mai generare Title con PIVA come provider** (es. `IT_01016870329_GAS_01_Text`). Il parser XML MLIBERO non ha il nome fornitore: lo deriva via cascata `piva_map (PLACET)` → `URL_SITO_VENDITORE` → skip. Se manca, l'entry viene **scartata**, non scritta con la PIVA. Vedi `work/costanti/CLAUDE.md § Gotcha #1`.

2. **Mai usare `.replace()` in `simplify_supplier`**. Rimuoverebbe "energia" ovunque nella stringa (`Lenergia` → `l`). La logica corretta tokenizza e filtra per match esatto contro `_STOP_TOKENS`. `gas`, `luce`, `power`, `italia` **NON** sono stop token (fanno parte di brand reali).

3. **Mai riusare simplified AMBIGUI per nuovi added**. Alcuni simplified nel CSV WP (es. `energia`, `be`, `gas`, `condominio`, `prezzo`, ~59 totali) sono usati da **più fornitori distinti** — sono bucket collettivi. Per le nuove offerte aggiunte, `build_added_rows` usa `costanti_io.build_ambiguous_providers()` per rilevarli e **rigenera** un nome distinto via `simplify_supplier()`:
   - `ENERGIA PULITA S.R.L.` → `pulita` (non `energia`)
   - `ENERGIA VERDE ITALIA S.P.A.` → `verdeitalia` (non `energia`)
   - `Be One Spa` → `beone` (non `be`)
   - `GAS SALES S.R.L.` → `gassales` (non `gas`)
   Il progressivo NN del nuovo simplified riparte da `01`. Per i simplified non-ambigui (es. `luce` usato solo da "Luce e Gas Italia"), il naming inherited viene preservato. **Mai toccare** le righe esistenti del CSV — solo added.

4. **Mai matchare fuzzy cross-fornitore**. Il pre-filtro per token fornitore in `build_portale_index` è essenziale: senza, "A2A PLACET FISSA Gas Domestico" matcherebbe l'offerta omonima di **2G energia srl** con score 1.3. Mantenere sempre l'hard filter.

5. **Mai confrontare prezzi gas fisso con tolleranza < 1e-4**. Il format gas fisso usa 4 decimali (`0,5900 €/Smc`), ARERA può darne 6. Il self-check confronta **stringhe riformattate**, non float, per evitare falsi negativi.

6. **Mai scrivere righe con fornitore numerico o vuoto**. `build_added_rows` le skipa e le logga come "skip: fornitore mancante o numerico (PIVA)". Lo step 2 non fallisce, ma non genera quelle righe — lasciate per review manuale.

## Runtime Rules

1. **Input discovery**: snapshot ARERA default = ultimo sottodirectory di `work/arera/` con pattern `YYYY-MM-DD`. Override con argomento esplicito dall'utente.
2. **Step 1 automatico**: esegui `python3 work/costanti/tools/01_build_report.py --date [date]` senza interazione.
3. **Topline obbligatoria**: dopo step 1, leggi `report.json` e mostra il riepilogo tabellare.
4. **Gate anomalie**: solo se `summary.anomalie > 0`, mostra tabella compatta e chiedi decisioni batch. Scrivi `anomalie_decisions.json` nello stesso folder.
5. **Step 2 automatico** dopo gate: esegui `python3 work/costanti/tools/02_apply_updates.py --date [date]`.
6. **Summary finale**: mostra path dei 3 CSV output + link relativo. Segnala se `apply_summary.json` contiene `n_added_skipped > 0` (offerte nuove senza fornitore recuperabile, lasciate per review manuale).
7. **WARNING coverage < 50%**: soglia configurabile in `config.yaml` (`quality.min_coverage`). Lo script esce con code 2: segnala ma chiedi se procedere.
8. **STOP step 2 se > 50% changed**: configurabile in `config.yaml` (`quality.max_changed_pct`). Se Alessandro conferma, re-esegui con `--force`.

## Test Prompt

```
aggiorna costanti
```

Risultato atteso: skill esegue step 1, mostra topline, (eventuale gate anomalie), esegue step 2, mostra summary con 3 CSV path.

## Input

| Fonte | Path | Note |
|---|---|---|
| CSV costanti WP | `~/Desktop/2.0 COSTANTI - Costanti Offerte (NRJ) (1).csv` | Da `config.yaml`, fuori repo |
| Snapshot ARERA | `work/arera/[YYYY-MM-DD]/` | 4 file (2 CSV PLACET + 2 XML MLIBERO) |

## Workflow

### 1. Risolvi snapshot date

```bash
ls work/arera/ | grep -E '^[0-9]{4}-[0-9]{2}-[0-9]{2}$' | sort | tail -1
```

Usa questo come default se l'utente non specifica `--date`.

### 2. Esegui step 1 (build report)

```bash
python3 work/costanti/tools/01_build_report.py --date [DATE]
```

Controlla exit code:
- `0` → OK, procedi
- `2` → WARNING coverage < 70% → segnala ad Alessandro e chiedi se procedere
- `1` → ERRORE → mostra stderr e STOP

### 3. Leggi e mostra topline

```bash
cat work/costanti/output/[DATE]/report.json
```

Estrai `summary` e mostra in formato tabellare:

```
📊 REPORT COSTANTI ↔ ARERA [DATE]

| Categoria | Conteggio |
|---|---|
| Changed   | N (fasce aggiornate) |
| Added     | N (nuove in ARERA)  |
| Removed   | N (invariate)       |
| Unchanged | N                    |
| Anomalie  | N (review richiesta)|
| Coverage  | XX%                  |

Report dettagliato: work/costanti/output/[DATE]/report.md
```

### 4. Gate anomalie (solo se `summary.anomalie > 0`)

Leggi `report.anomalie[]` e mostra in tabella compatta:

```
⚠️  ANOMALIE — 8 match low-confidence

| # | Score | Costanti | Portale | Azione |
|---|---|---|---|---|
| 1 | 0.78 | Edison Web Luce | EDISON WEB LUCE CASA | ? |
| 2 | 0.82 | ... | ... | ? |
...

Per ogni anomalia, rispondi con accept/reject/skip.
```

Raccogli le decisioni in un unico dict e scrivi:

```python
# work/costanti/output/[DATE]/anomalie_decisions.json
{
  "anomalia::1::Edison Web Luce": "accept",
  "anomalia::2::...": "reject",
  ...
}
```

**Se l'utente non risponde al gate o dice "salta anomalie"**: scrivi un file vuoto `{}` e prosegui — tutte le anomalie saranno trattate come `removed` di fatto.

### 5. Esegui step 2 (apply updates)

```bash
python3 work/costanti/tools/02_apply_updates.py --date [DATE]
```

Controlla exit code:
- `0` → OK
- `1` → STOP (es. > 30% modifiche) → mostra stderr
- `2` → Self-check fallito → mostra stderr

### 6. Summary finale

Mostra ad Alessandro:

```
✅ Costanti aggiornate — snapshot [DATE]

  Changed applicati: N fasce
  Added generate:    N righe
  Rows totali:       in → out

Output:
  - work/costanti/output/[DATE]/updates_only.csv
  - work/costanti/output/[DATE]/added_only.csv
  - work/costanti/output/[DATE]/costanti_full_updated.csv

Prossimo step: copia-incolla costanti_full_updated.csv nel Google Sheet WP.
Ricorda: fai una copia .bak del CSV originale prima di importare.
```

## Output Contract

**Step 1** produce:
- `output/[DATE]/report.json` — schema definito in `work/costanti/tools/01_build_report.py`
- `output/[DATE]/report.md` — leggibile per review

**Step 2** consuma `report.json` e produce:
- `output/[DATE]/updates_only.csv` — solo righe changed con col extra `prezzo_precedente`
- `output/[DATE]/added_only.csv` — solo righe nuove
- `output/[DATE]/costanti_full_updated.csv` — CSV completo (20 col) aggiornato
- `output/[DATE]/apply_summary.json` — summary strutturato dei 5 self-check

## QA Gates

Prima di dichiarare completato:
- [ ] `report.json` esiste ed è valido JSON
- [ ] `report.md` esiste ed ha topline coerente con JSON
- [ ] `costanti_full_updated.csv` esiste e ha `len(input) + n_added` righe
- [ ] Tutti e 5 i self-check dello step 2 sono PASS (vedi `apply_summary.json`)
- [ ] Il coverage è >= 70%
- [ ] Nessun exit code != 0 dai 2 script

## Cosa questa skill NON fa

1. Non fa backup automatico del CSV originale — Alessandro lo fa a mano
2. Non elimina righe (neanche removed) — protezione landing page
3. Non importa niente su WordPress — l'import è copia-incolla manuale
4. Non modifica il Google Sheet — solo produce i CSV locali
5. Non parsa il CSV col LLM — delega sempre agli script Python
6. Non gestisce offerte Dual (luce+gas combinata) — solo 4 segmenti EP/GP/LML/GML
