# CLAUDE.md — work/costanti

Pipeline per aggiornare il CSV WordPress delle **costanti prezzo energia** di papernest.it confrontandolo con gli snapshot ARERA in `work/arera/[YYYY-MM-DD]/`.

## Obiettivo

Ogni ~2 settimane (quando ARERA aggiorna il Portale Offerte) il file costanti WP va allineato ai nuovi prezzi. Il workflow produce:

1. `updates_only.csv` — solo le righe con prezzi cambiati (review rapida del delta)
2. `added_only.csv` — solo le offerte nuove trovate in ARERA ma mancanti nelle costanti
3. `costanti_full_updated.csv` — il CSV completo aggiornato, pronto per copia-incolla su Google Sheets → import WordPress

## Input

| File | Path | Note |
|---|---|---|
| CSV costanti WP | `~/Desktop/2.0 COSTANTI - Costanti Offerte (NRJ) (1).csv` | **Fuori repo** (vedi `config.yaml`), 16k+ righe, 20 colonne |
| Snapshot ARERA | `work/arera/[YYYY-MM-DD]/` | 4 file: `PO_Offerte_{E,G}_{PLACET,MLIBERO}.{csv,xml}` |

## Struttura

```
work/costanti/
├── CLAUDE.md              # questo file
├── config.yaml            # path CSV, soglie, snapshot default
│
├── lib/                   # moduli deterministici (nessun LLM)
│   ├── arera_parsers.py   # parse_csv_placet, parse_xml_mlibero
│   ├── text_match.py      # norm, tokens, score_match (fuzzy Jaccard)
│   ├── price_format.py    # virgola↔punto, italian decimal, PUN/PSV
│   ├── naming.py          # IT_provider_NRJ_NN_F1_Prezzo + collision check
│   └── costanti_io.py     # load/save CSV WP (20 colonne A-T)
│
├── tools/
│   ├── 01_build_report.py # legge ARERA + CSV → report.json + .md
│   └── 02_apply_updates.py # legge report → produce 3 CSV output
│
├── skills/
│   └── costanti-updater/SKILL.md  # orchestra i 2 step con gate umano
│
├── tests/
│   ├── fixtures/          # mini-CSV/XML per smoke test
│   └── test_pipeline.py
│
└── output/
    └── YYYY-MM-DD/        # snapshot per data
        ├── report.json
        ├── report.md
        ├── anomalie_decisions.json
        ├── updates_only.csv
        ├── added_only.csv
        └── costanti_full_updated.csv
```

## Uso

### Via skill orchestrante (consigliato)

Scrivi ad Alessandro:
- "aggiorna costanti"
- "costanti updater"
- "aggiorna costanti 2026-04-13"

La skill orchestra entrambi gli step e gestisce il gate umano per le anomalie.

### Manuale (script per script)

```bash
# Step 1: genera report
python3 work/costanti/tools/01_build_report.py --date 2026-04-13

# (opzionale) Review anomalie → scrivere anomalie_decisions.json

# Step 2: applica updates e genera i 3 CSV
python3 work/costanti/tools/02_apply_updates.py --date 2026-04-13
```

Se `--date` è omesso, usa l'ultimo snapshot in `work/arera/`.

## Schema CSV costanti WP (20 colonne A-T)

```
LATO TESTO (A-F):
  A: Fornitore                   (es. "A2A Energia")
  B: ID                          (numerico, può essere vuoto)
  C: Title                       (es. "IT_a2a_GAS_01_Text")
  D: Constant                    (es. "$IT_a2a_GAS_01_Text$")
  E: Content                     (nome offerta, es. "A2A Easy Gas")
  F: Status                      (Yes | Updated | New to Import)

G: separatore vuoto

LATO PREZZO (H-O):
  H: ID                          (numerico)
  I: Title                       (es. "IT_a2a_GAS_01_Prezzo") ← chiave di lookup
  J: Constant                    (es. "$IT_a2a_GAS_01_Prezzo$")
  K: Content                     (prezzo principale, es. "0,5900 €/Smc") ← target update
  L: Content (auto) luce+gas+placet luce
  M: Content (auto) luce+gas
  N: Content (auto) luce
  O: Status

P: separatore vuoto

METADATA (Q-T):
  Q: CCV Annuale                 (es. "144 €")
  R: CCV Mensile                 (es. "12 €")
  S: Stima mensile               (vuoto o "0")
  T: Stima + CCV                 (vuoto o "0")
```

**Chiave di lookup per updates**: colonna I (Title lato prezzo). Il Title codifica fornitore, commodity, progressivo e fascia.

**Pattern Title**: `IT_[provider_semplificato]_[NRJ|GAS]_[NN]_[fascia]_[Text|Prezzo]`
- `_F0_` monoraria, `_F1_`/`_F23_` bioraria, `_F1_`/`_F2_`/`_F3_` multioraria
- Gas: senza suffisso fascia (es. `IT_a2a_GAS_01_Prezzo`)

## Regole protettive

1. **Mai eliminare righe**. Le offerte `removed` (non più in ARERA) restano nel CSV invariate — le landing page le referenziano ancora.
2. **Mai toccare le colonne A-F** (lato testo) di righe esistenti. Solo lato prezzo.
3. **Format colonna K = italiano con virgola**: `"0,19200 €/kWh"`, non `"0.19200"`.
4. **Le nuove righe** (added) vanno in coda, raggruppate per fornitore+commodity.
5. **Max 50% di modifiche**: `max_changed_pct` in `config.yaml`. Override con `--force` sul tool 02.
6. **Mai generare Title con PIVA**: se un'offerta ARERA non ha `supplier_name` recuperabile (né da PLACET piva_map né da URL), va **SKIPPATA**, non scritta come `IT_01016870329_GAS_01_Text`. Vedi Gotcha #1.

## Gotchas (bug-fix history — non re-introdurli)

### #1 — Supplier name fallback chain (MLIBERO XML)
Il XML MLIBERO **non contiene** `DENOMINAZIONE` del fornitore, solo `PIVA_UTENTE` e `Contatti/URL_SITO_VENDITORE`. Molti fornitori fanno solo mercato libero (non PLACET), quindi la mappa `piva → denominazione` costruita da PLACET non li copre. La cascata corretta (in `lib/arera_parsers.load_snapshot`):

```
1. supplier_name già popolato (PLACET) → OK
2. piva_map[piva] da altre PLACET → OK
3. supplier_name_from_url(url_sito) se ≥3 char e non in blacklist → OK
4. resta "" → in step 2 l'entry è SCARTATA come "no naming possibile"
```

**Non ri-aggiungere** il fallback a `piva` come nome (era il bug originale: 3.416 righe con `IT_01016870329_GAS_01_Text`).

### #2 — `simplify_supplier` usa tokenize, MAI `.replace()`
Il bug originale usava `s.replace("energia", "")` che rimuoveva la stringa ovunque, producendo:
- `Lenergia` → `l` (invece di `lenergia`)
- `Acienergia` → `aci`
- `Riverenergia` → `riverenerg`

La logica corretta in `lib/naming.simplify_supplier` tokenizza per `[a-z0-9]+`, poi filtra token che sono **esattamente** in `_STOP_TOKENS` (spa, srl, energia, energie, connettori italiani) o `len ≤ 1` o numerici puri. Mantiene `gas`, `luce`, `power`, `italia` perché sono brand component (Butangas, Open Gas, Power Zeta).

Output minimo 3 caratteri. Se vuoto/numerico/< 3 char, restituisce `""` e l'entry viene skippata.

### #3 — Naming ereditato: preserva i single-supplier, rigenera gli AMBIGUI
Il CSV WP ha naming imperfetto inherited da due categorie distinte:

**A) Single-supplier inherited** (1 solo fornitore usa quel simplified):
- `Luce e Gas Italia S.p.A.` → `luce` (solo questo fornitore)
- `Noi Energetic S.r.l.` → `noi` (solo questo fornitore)
- `Levigas` → `levigas` (solo questo fornitore)

→ **Preservare**: per le nuove offerte dello stesso fornitore, riusare il simplified inherited. Cambiarli romperebbe le landing page WP.

**B) Ambigui / collettivi** (più fornitori distinti usano lo stesso simplified):
- `energia` → 17 fornitori diversi (ENERGIA PULITA, ENERGIA SOCIALE, ENERGIA VERDE ITALIA, ENERGIA AZZURRA, ...)
- `be` → 4 fornitori (Be One Spa, Be Family, Be Top, Be)
- `gas` → GAS SALES + GAS Più' Energie
- `condominio`, `impresa`, `prezzo`, `giga`, `gea`, `acea`, ... (59 totali)

→ **Rigenerare**: per le nuove added, NON riusare il simplified collettivo. Generare un nome distinto tramite `naming.simplify_supplier()`. Esempi:
- `ENERGIA PULITA` → `pulita` (non `energia`)
- `ENERGIA VERDE ITALIA` → `verdeitalia` (non `energia`)
- `Be One Spa` → `beone` (non `be`)
- `GAS SALES` → `gassales` (non `gas`)

**Implementazione**:
1. `costanti_io.build_ambiguous_providers()` restituisce il set dei simplified usati da >1 fornitore distinti (distinctness: se `simplify_supplier()` produce stringhe diverse).
2. `build_added_rows` fa lookup display_to_simple; se il simplified inherited è in `ambiguous_simplified`, **salta il lookup** e rigenera via `simplify_supplier()`.
3. Il progressivo NN del nuovo simplified riparte da 01 (nuovo bucket).
4. Se il nuovo simplified collide con un non-ambiguo già usato (diverso fornitore), **skip** l'entry in `apply_summary.json`.

**Motivazione**: senza questo fix, il progressivo NN si inflava (energia NRJ = 219+) e nuovi fornitori "ENERGIA X" venivano impilati sullo stesso bucket causando collisioni di naming e perdita di identificazione.

**Non tentare mai di**:
- Riscrivere il naming per le righe ESISTENTI nel CSV (changed/removed/unchanged). Solo le nuove added usano la logica ambigui.
- Rimuovere dalla lista ambigui i simplified "storici" solo perché sono brevi. La logica è automatica (based on distinct display count).

### #4 — Fuzzy match DEVE pre-filtrare per fornitore
Il bug originale matchava "A2A PLACET FISSA Gas Domestico" con "PLACET FISSA GAS DOMESTICO" di **2G energia srl** perché il nome generico vinceva con Jaccard 1.0 + bonus subset. Il fornitore veniva confrontato solo come bonus score (+0.2), non come filtro hard.

La logica corretta (`01_build_report.build_portale_index` + `candidates_for_entry`) pre-indicizza le offerte ARERA per **token di fornitore** (≥2 char), e durante il matching considera SOLO candidati nei bucket dei token del fornitore costante. Niente match cross-fornitore, mai.

### #5 — Fasce gas "Alpha/Vol" nel CSV WP esistente
Il CSV WP ha alcuni Title gas con suffisso `_Alpha_` (variabile) o `_Vol_` (volumetrico) — es. `IT_acea_GAS_13_Vol_Prezzo`. Il pattern regex corrente in `costanti_io.TITLE_RE` **non riconosce** questi suffissi non-standard, quindi quelle righe vengono **escluse** dalla mappa costanti (non analizzate). Se in futuro servisse gestirle, aggiornare il regex e la logica `build_costanti_map` di conseguenza.

### #6 — Format gas fisso con 4 decimali (non 5)
Col K per gas fisso va formattata come `"0,5900 €/Smc"` (4 decimali). Il self-check confronta **stringhe riformattate**, non float, per evitare falsi negativi quando ARERA dà 6 decimali ma il format ne mantiene 4 (es. `0.8879460` → `"0,8879 €/Smc"`).

## Backup

Lo script **NON** fa backup del CSV originale. Fai una copia `.bak` prima dell'import su WP.

## Frequenza

Ogni ~2 settimane, allineata agli update del Portale Offerte ARERA.

## Dipendenze

Solo stdlib Python 3.10+ (`csv`, `xml.etree.ElementTree`, `json`, `re`, `unicodedata`, `argparse`, `pathlib`). Nessun requirements.txt.

## Regole CLAUDE Code specifiche

- **Non riparsare il CSV 16k righe col LLM**. Usa sempre gli script in `tools/`. Il LLM legge solo `report.json` (~100 KB).
- **Non inventare prezzi**. Ogni valore deve provenire dai file ARERA via parser.
- **Non modificare `config.yaml`** senza conferma di Alessandro.
- **Path CSV WP è fuori repo**: `~/Desktop/2.0 COSTANTI - Costanti Offerte (NRJ) (1).csv`. Se sposti il file aggiorna `config.yaml`.
