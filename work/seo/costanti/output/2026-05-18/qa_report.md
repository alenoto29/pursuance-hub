# QA Report — costanti-updater (RE-AUDIT post-fix)

**Snapshot**: 2026-05-18
**Generated**: 2026-05-20 (QA agent, re-audit dopo fix Gotcha #1)
**Inputs read**: report.json (5.7MB, struct-parsed only — NON il CSV 16k), skipped.json, preflight_report.json, rebrand_map.yaml, config.yaml, spot-check ARERA raw (E/G PLACET CSV + E/G MLIBERO XML).

---

## Severity finale: **WARN**

Il **BLOCK precedente è risolto**: la regressione Gotcha #1 (167 added con PIVA come fornitore) è chiusa. Verificato:
- `added` con fornitore = PIVA pura: **0**.
- `added` con fornitore vuoto: **7** — tutti senza `URL_SITO_VENDITORE` (Contatti presente ma nessun vendor URL → naming impossibile → skip legittimo in step 02). PIVA 02573970031 (cod 028626) e 09609101218 (cod 040164, E+G).
- I 6 fornitori recuperati dal fix URL sono presenti e correttamente nominati in `added`: `e3energy`, `estiaenergie`, `snieenergy`, `argos`, `minervaenergia`, `energit`.

Restano **WARN** (non bloccanti, ma richiedono gate umano): 1 leak cross-fornitore residuo (Gotcha #4, contenuto in `anomalie` → non applicato), prezzi malformati al sorgente, 7 multi-fascia profile change, 1 collisione simplified.

---

## Tabella severity per check

| # | Check | Esito | Note |
|---|---|---|---|
| 1 | Naming auditor (Gotcha #1/#2/#3) | **PASS** | 0 Title-PIVA generabili; 0 simplified <3char; 0 simplified pure-digit. 1 collisione ambigua `piu` (gestita da step 02, vedi #8). 8 fornitori → simplified vuoto = skip silenzioso (vedi nota A). |
| 2 | Skip auditor | **PASS** | 96/7783 = **1.23%** (<5%). by_reason: 74 ccv_below_threshold + 22 fascia_below_threshold. Nessun FLAT (tipo 03) in output. |
| 3 | Tipo vs prezzo sanity | **WARN** | 0 variabile NRJ con F1>0.20 in `added`. Spostato il problema: **4 FISSE NRJ >1 €/kWh** + **7 GAS >2 €/Smc** malformate al sorgente (vedi sezione dedicata). |
| 4 | max_changed_pct | **PASS** | 1826/5037 = **36.3%** (<50%). |
| 5 | Re-issue rate | **N/A** | Campo `re_issue` assente in report.json — il builder non lo emette in questo snapshot. |
| 6 | Rebrand candidates | **PASS** | 0 candidati: confronto PIVA→denominazione tra PLACET 2026-05-04 e 2026-05-18 (288→298 PIVA) = 0 rename completi. rebrand_map.yaml vuoto, coerente. Nessun gap. (Limite: MLIBERO non ha denominazione, copertura solo PLACET.) |
| 7 | Multi-fascia profile change (Gotcha #11) | **WARN** | 7 candidati (stesso fornitore+nome in removed E added con profilo fasce diverso). Gate umano. |
| 8 | Anomalie (94, score 0.77–0.825) | **WARN** | 93 same-supplier rename minori (ACCEPT) + **1 leak Gotcha #4 UTILITA' SPA↔A2A** (REJECT). Vedi anomalie_decisions.json. |

### Nota A — 8 fornitori con simplified vuoto (silent drop, NON Gotcha #1)
`2G energia srl`, `5 G SRL`, `A.F. ENERGIA SRL`, `E.ON Energia S.p.A.`, `ENERGIA.0 SRL`, `OK ENERGIA SRL`, `S.E.M.P. SRL`, `srl`. Tutti i token sono stop-word (energia/srl/spa) o len≤2 (sigle puntate, `2g`, `ok`, `on`, `eon`→e/on). `simplify_supplier` restituisce `""` → entry skippata in step 02 (sicuro: nessun Title-PIVA). **Non è un bug Gotcha #1**, ma è perdita silenziosa di fornitori reali (in particolare `E.ON` meriterebbe alias `eon`). Suggerimento: gestire sigle puntate (collassare `e.on`→`eon`, `a.f.`→`af`) o aggiungere a una whitelist brand. Non bloccante per questo run.

---

## Casi gravi — tipo vs prezzo (prezzi malformati al sorgente)

Tutti verificati contro ARERA raw: i valori provengono dai file ARERA (non artefatti del parser). Sono malformazioni del fornitore (unità sbagliata / errore di battitura, ~8-10x il realistico). **Verranno scritti nel CSV se non gestiti.** Sono FISSE (tipo 01), quindi NON intercettate da R2 (fascia<0.001) né da R1 (CCV ok).

### NRJ — FISSE > 1 €/kWh (GRAVE, normale ~0.10-0.15)
| €/kWh | Fornitore | Offerta | COD |
|---|---|---|---|
| 1.2500 | PIù ENERGIE SRL / CLICK TO GREEN SRL | Piu Energie PLACET Fissa EE Domestico/Altri usi | 041316ESFFP01XX2025PLACETD/A000000 |
| 1.1737 | 2G energia srl (white-label Sfera/Gazel/GAN/Egogreen/Barton) | PLACET fissa Luce domestico | 020237ESFFP04XXPLACETFISSALUCEDO |
| 1.1495 | 2G energia srl (white-label SUNITALY) | PLACET fissa Luce business | 020237ESFFP04XXPLACETFISSALUCEBU |
| 5.0000 | GREENIUS SRL | CASA PLACET PREZZO FISSO (f3) | 027184ESFFP01XX2601DOEFIXPLACET1 — NON in output (non ha matchato costante) |

Nota: il vecchio caso **SUNITALY F1=10.0** del run precedente **NON è più presente** in questo snapshot. Il COD `020237...` è condiviso da più rivenditori (white-label 2G energia) → la stessa malformazione si propaga su 5+ righe.

### GAS — FISSE > 2 €/Smc (GRAVE, normale ~0.4-0.6)
| €/Smc | Fornitore | Offerta | COD |
|---|---|---|---|
| 4.0000 | Metamer | OFFERTA PLACET GM FISSO DOMESTICO | 000670GSFMP50XXGASPLACETFISSADOM |
| 4.0000 | METANO NORD S.P.A. | GAS_PLACET_FISSA_CONDOMINI | 001260GSFMP07XX00000000000PGCF26 |
| 3.5000 | Octopus | PLACET Variabile/Fissa Gas Domestico | 000129GSVMP01XX... / 000129GSFMP01XX... |
| 3.5000 | Estra Prometeo | Fissa Gas | 001231GSFMP03XXP1XXX13052603GNPC |
| 3.0000 | Olimpia S.r.l. | BUSINESS GAS | 025867GSFMP05XX00000GBPLACET2026 |
| 2.4000 | LIFEGATE Energy | Lifegate PLACET fissa Gas condominio | 040230GSFMP01XX0000000GFPA00526L |

### Borderline (NON gravi — alpha/spread PUN, non prezzo assoluto)
Variabili PUN con "prezzo" 0.25–0.95: è il valore `alpha` (spread su PUN), non un prezzo assoluto. ENTRACO (0.95), Metamer (0.60), ENERGY TECNO (0.50), AMGAS (0.35), GREEN ENERGY SAVING (0.25). Plausibili come spread aggressivi. **Non bloccare** — al massimo verifica spot.

**Raccomandazione**: aggiungere skip-rule **R3** (proposta) — `prezzo fascia assoluto fisso > soglia` (es. NRJ >0.50 €/kWh, GAS >1.50 €/Smc) → skip + entry in skipped.json, applicata SOLO a tipo 01 (fissa) e SOLO a kind non-PUN (per non colpire gli alpha). Coprirebbe automaticamente questi 11 casi. Da decidere con Alessandro (nuovo ADR).

---

## Anomalie — decisioni (94 totali, score 0.771–0.825)

Categorizzate in `anomalie_decisions.json`. Sintesi:

- **93 ACCEPT** (same-supplier, rename minore): stesso fornitore (denominazione variante, es. `Alperia`↔`ALPERIA SMART SERVICES SRL`) e/o nome_offerta minore (es. `REV3`→`REV4`, `Carbon_Free`→`DO`, singolare/plurale `domestico/domestici`). Sono update legittimi sotto la soglia exact. Pattern: 49 forn_denom+nome_variant, 43 nome_variant, 1 forn_denom+sing/plur.
- **1 REJECT** (leak Gotcha #4): `UTILITA' SPA` (PIVA 13083740152, cod 000768) ↔ `A2A ENERGIA SPA` (PIVA 12883420155, cod 000294). Match fuzzy 0.8 sul nome generico "PLACET FISSA ... BUSINESS". **Fornitori diversi** → NON applicare. È contenuto in `anomalie` (non in `changed`), quindi non corrompe l'output, ma conferma che il pre-filtro per token fornitore (Gotcha #4) lascia ancora passare nomi PLACET ultra-generici quando i token brand coincidono (`luce`/`business`). Fix consigliato: nel pre-filtro escludere i token generici (`placet/fissa/variabile/luce/gas/business/domestico/altri/usi`) dal bucket di matching fornitore, così il candidato A2A non entrerebbe nemmeno per UTILITA'.

---

## Proposta rebrand_map.yaml
**Nessuna modifica.** 0 candidati rebrand (PLACET cross-snapshot). Lasciare `aliases: {}`.

---

## Altre note operative
- **Collisione simplified `piu`** (`ENERGIA PIU S.R.L.` ↔ `PIù ENERGIE SRL`): gestita automaticamente da step 02 (riga ~222, collision check) → una delle due entry viene skippata e registrata in apply_summary.json. Nessuna azione manuale richiesta, ma verificare apply_summary post-run.
- **MEMORY.md stale**: 2 entry "gotcha pending" su rebrand_map/config.yaml ormai obsolete (file già esistono) — il post-run agent dovrebbe ripulirle.
