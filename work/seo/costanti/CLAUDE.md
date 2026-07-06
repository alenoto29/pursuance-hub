# CLAUDE.md — work/seo/costanti

Pipeline per aggiornare il CSV WordPress delle **costanti prezzo energia** di papernest.it confrontandolo con gli snapshot ARERA in `work/seo/arera/[YYYY-MM-DD]/`.

## Obiettivo

Ogni ~2 settimane (quando ARERA aggiorna il Portale Offerte) il file costanti WP va allineato ai nuovi prezzi. Il workflow produce:

1. `updates_only.csv` — solo le righe con prezzi cambiati (review rapida del delta)
2. `added_only.csv` — solo le offerte nuove trovate in ARERA ma mancanti nelle costanti
3. `costanti_full_updated.csv` — il CSV completo aggiornato, pronto per copia-incolla su Google Sheets → import WordPress

## Input

| File | Path | Note |
|---|---|---|
| CSV costanti WP | `~/Desktop/2.0 COSTANTI - Costanti Offerte (NRJ) (1).csv` | **Fuori repo** (vedi `config.yaml`), 16k+ righe, 20 colonne |
| Snapshot ARERA | `work/seo/arera/[YYYY-MM-DD]/` (formato canonical, pre-flight auto-normalizza legacy `DD-M-YYYY`) | 4 file: `PO_Offerte_{E,G}_{PLACET,MLIBERO}.{csv,xml}`. File `PO_Offerte_D_MLIBERO_*.xml` presente ma **non parsato** (Gotcha #7) |

## Struttura

```
work/seo/costanti/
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
python3 work/seo/costanti/tools/01_build_report.py --date 2026-04-13

# (opzionale) Review anomalie → scrivere anomalie_decisions.json

# Step 2: applica updates e genera i 3 CSV
python3 work/seo/costanti/tools/02_apply_updates.py --date 2026-04-13
```

Se `--date` è omesso, usa l'ultimo snapshot in `work/seo/arera/`.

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
7. **Skip rules R1/R2/R3** (ADR `2026-05-19_costanti-skip-rules-ccv-fascia.md`):
   - **R1**: `CCV_annuale (col Q) < 10€` → skip, tutte offerte
   - **R2**: prezzo componente fascia minimo `< 0.001` → skip, SOLO TIPO_OFFERTA `01` (fissa)
   - **R3**: prezzo componente fascia massimo `> max_gas_price_smc` (2.0 €/Smc gas) o `> max_luce_price_kwh` (0.7 €/kWh luce) → skip, SOLO fissa. Offerte civetta PLACET con prezzo gonfiato (mediana gas reale ~0.6, civetta fino a 5.0). Soglia in `config.yaml`, `None` = R3 off. Aggiunta 2026-05-20.
   - **R2/R3-exc**: TIPO_OFFERTA `02` (variabile) NON soggette (alpha = spread su PUN/PSV, non prezzo assoluto)
   - Output: entry skippate in `output/<date>/skipped.json` con `reason` (`price_above_ceiling` per R3). NON in `updates_only.csv` / `added_only.csv`.
8. **TIPO_OFFERTA scope** (ADR `2026-05-19_costanti-flat-skip-dual-ignore.md`): solo `01` (fissa) + `02` (variabile). `03` (FLAT) skippato. Dual (`D_MLIBERO`) file ignorato.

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

**Recidiva 2026-05-20** (snapshot 2026-05-18): due bug concatenati riportavano 167 added su 6 PIVA al fallback PIVA:
1. `supplier_name_from_url` strippava il TLD **prima** del path → URL con slash finale (`www.e3energy.it/`) non matchavano `.it`, cadevano nel ramo leftover-dot e tornavano `it` → `""`. Inoltre il ramo usava `parts[-1]` (TLD-ish, es. `argos.company` → `company`). Fix: `split("/")` early + ramo leftover-dot itera **da destra** prendendo il primo chunk len≥3 non in `_URL_BAD_RESULTS` (gestisce sia brand-a-destra `it.met.com`→`met`, `lp.energit.it`→`energit`, sia gTLD-a-destra `argos.company`→`argos`). `parts[0]` da solo rompeva `it.met.com`→`it`.
2. `01_build_report.py` riga ~461 aveva di nuovo `offer["supplier_name"] or offer["piva"]`. Fix: rimosso il fallback, lascia `""` → step 02 skippa (la guardia numerica in `02_apply_updates.py` riga ~182 era l'unica barriera, ora ridondante by-design).

La guardia di step 02 (`not fornitore_display or fornitore_display.replace(" ","").isdigit()`) deve restare: è la rete di sicurezza finale anche se `01` regredisce di nuovo.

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

### #7 — File `PO_Offerte_D_MLIBERO_*.xml` (Dual luce+gas) NON parsato
Snapshot ARERA include un quarto file `PO_Offerte_D_MLIBERO_<date>.xml` con offerte dual (`Accendi Casa AGILE ECOLOGICA Luce e Gas 12 mesi` ecc.). Volume ~5% snapshot. **Ignorato di proposito** (ADR `2026-05-19_costanti-flat-skip-dual-ignore.md`): schema CSV WP non rappresenta offerta single con 2 commodity, splitting in 2 entry virtuali crea collisioni naming. Se Dual diventa >5% del catalog energetico, ri-aprire decisione.

**Non aggiungere** parsing D_MLIBERO senza rivedere schema costanti + Gotcha #3 (ambiguous simplified).

### #8 — Re-issue offerta: COD_OFFERTA cambia, nome stesso → silent update
Caso normale: stesso Fornitore pubblica ogni trimestre `COD_OFFERTA` nuovo con `NOME_OFFERTA` identico (es. Sorgenia rinnova quote). Match avviene su nome (col E), non su COD. Entry flaggata `re_issue: true` in `report.json` per traccia, update procede silenzioso. QA agent verifica re_issue rate (atteso ~30%, WARN se >70%).

**Non re-introdurre** logica COD_OFFERTA come chiave: romperebbe match release-to-release.

### #9 — Fornitore rebrand: `lib/rebrand_map.yaml` come fonte alias
ARERA può cambiare denominazione fornitore (`Eni gas e luce` → `Eni Plenitude`, 2022). Senza alias map, fuzzy fornitore (Gotcha #4) fallisce → tutte offerte vanno in `added` + vecchie in `removed`. Doppione naming garantito.

File curato `work/seo/costanti/lib/rebrand_map.yaml`:
```yaml
# simplified_storico: simplified_nuovo
enigaseluce: plenitude
```

Parser MLIBERO/PLACET applica alias prima di `simplify_supplier()`. QA agent rileva candidati confrontando PIVA invariata + denominazione nuova cross-snapshot:
- ≥5 offerte stessa PIVA con denominazione cambiata non in map → BLOCK gate
- <5 → WARN + proposta entry rebrand_map (umano approva/rifiuta, commit map)

ADR `2026-05-19_costanti-rebrand-map-alias.md`.

### #10 — Date format snapshot canonical `YYYY-MM-DD`
Cartelle in `work/seo/arera/` storiche mescolano `YYYY-MM-DD` (canonical) + `DD-M-YYYY` (legacy, es. `18-5-2026`) + italiano (`gennaio`, `febbraio`). Ordinamento lessicografico rompe se mischiati (`18-5-2026` < `2026-05-04` come stringhe).

Pre-flight agent **auto-normalizza** `DD-M-YYYY` → `YYYY-MM-DD` rinominando cartella + non tocca file dentro (date interne ai nomi file ARERA originali). Legacy italiano → BLOCK con suggerimento rinomina manuale.

Idempotente. ADR `2026-05-19_costanti-snapshot-date-yyyymmdd.md`.

### #11 — Multi-fascia profile change: gate umano
Offerta esistente CSV come monoraria (`_F0_`), ARERA stessa offerta ora bioraria (`_F1_` + `_F23_`) — o viceversa. Match per Title fallisce, codice produce `removed` + 2 `added` → doppione semantico, landing WP rotta.

QA agent rileva: stesso Fornitore + match nome (col E) + fasce diverse → flag in `anomalie_decisions.json` severity WARN. Gate umano decide: (a) rinomina vecchio Title preservando ID (update inline), (b) keep entrambi (vecchio diventa orfano gestito).

**Non auto-risolvere**: rischio rottura naming inherited (Gotcha #3).

## Orchestrazione skill (subagent layer)

Flow end-to-end skill `costanti-updater`:

```
[trigger: "aggiorna costanti [YYYY-MM-DD]"]
   ↓
1. PRE-FLIGHT agent
   - Normalizza cartelle DD-M-YYYY → YYYY-MM-DD (Gotcha #10)
   - Verifica 4 file ARERA presenti+parsabili (E_PLACET, G_PLACET, E_MLIBERO, G_MLIBERO)
   - Integrity check: row count ±30% vs snapshot precedente
   - Canary suppliers (config.yaml `canary_suppliers`): ≥1 offerta a testa
   - Total offerte parsate ≥5000
   - Verifica rebrand_map.yaml leggibile + MEMORY.md letta
   - BLOCK se ≥1 check fail
   ↓
2. 01_build_report.py (deterministico)
   - Output: report.json + report.md
   ↓
3. QA agent (singolo, legge SOLO report.json ~100KB)
   - Sample 20 match → fuzzy hit corretto vs ARERA raw
   - Verifica R1/R2/R2-exc, Gotcha #1/#2/#3, FLAT skip, re-issue rate, rebrand candidates
   - Sanity tipo_offerta vs range prezzo (variabile con F1>0.20 = red flag)
   - Multi-fascia profile change → anomalie_decisions.json (Gotcha #11)
   - Output: qa_report.md + severity PASS/WARN/BLOCK
   ↓
4. GATE umano
   - Vedi tabella severity sotto
   ↓
5. 02_apply_updates.py (deterministico) → 3 CSV output
   ↓
6. POST-RUN agent
   - Append entry RUNLOG.md (silenzioso)
   - Propone diff MEMORY.md se gotcha nuovo / pattern ricorrente 2+ snapshot
```

### Severity table (trigger gate)

| Trigger | Sev | Azione |
|---|---|---|
| Pre-flight: ≥1 file ARERA mancante/corrotto | BLOCK | Stop, re-download |
| Pre-flight: row count Δ >30% vs snapshot precedente | BLOCK | Stop, verifica integrity |
| Pre-flight: canary supplier missing | BLOCK | Stop, snapshot sospetto |
| `max_changed_pct` >50% | BLOCK | Stop, `--force` o fix |
| Skip rate complessivo >20% | BLOCK | Stop, snapshot sporco |
| Naming-auditor trova PIVA in Title generato | BLOCK | Stop, regression Gotcha #1 |
| Rebrand non in map: ≥5 offerte stessa PIVA con denominazione cambiata | BLOCK | Aggiorna rebrand_map.yaml |
| Skip rate >5% snapshot | WARN | Flag in qa_report |
| Re-issue rate >70% | WARN | Flag |
| Rebrand candidate <5 offerte | WARN | Proposta entry rebrand_map |
| Match fuzzy <0.85 (sotto-soglia exact-ish) | WARN | Entry in anomalie_decisions |
| Variabile con F1>0.20 (sanity tipo vs prezzo) | WARN | Flag entry |
| Multi-fascia profile change (Gotcha #11) | WARN | Entry in anomalie_decisions |
| Skip rate FLAT >5% snapshot | WARN | Ri-valutare ADR FLAT |

## Memory & RunLog

- `RUNLOG.md` (append-only, committato): cronologia operativa run → data, snapshot, counter update/added/skipped, severity, anomalie risolte. Post-run agent scrive.
- `MEMORY.md` (curato, committato): context cross-sessione → gotcha emersi pending, pattern fornitori problematici, soglie override, anomalie ricorrenti. Post-run agent **propone diff**, Alessandro approva/rifiuta inline.

Vedi `RUNLOG.md` + `MEMORY.md` nella root di questa cartella.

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
