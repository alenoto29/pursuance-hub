# Perché i transcript da numero-verde papernest.it non convertono

**Dati**: step 02c (MiniMax M3, schema enum-locked) su transcript con landing papernest.it `/numero-verde/`.
Coverage: 863/881 no_convert analizzati (98,0%, gate ≥95% PASS) + 199/200 convert come gruppo di controllo.
Fonte: `data/06_nv_pivot.json` — tutti i numeri sotto vengono da lì.

---

## Risposta in una riga

**La pagina porta chiamanti che volevano il fornitore, non un comparatore**: il 56,2% dei no_convert chiamava per parlare direttamente col fornitore della pagina (assistenza, pratiche, reclami) e l'84,9% credeva di star parlando col fornitore, non con papernest. Il blocker dominante è `wrong_intent` (58,6% dei no_convert vs 8,5% dei convert): non volevano comprare niente.

## 1. Aspettativa sbagliata in ingresso (causa primaria)

| caller_expectation | no_convert | convert |
|---|---|---|
| contact_supplier_direct | **56,2%** (485) | 34,7% |
| support_existing_contract | 20,5% (177) | 18,6% |
| new_contract | 17,4% (150) | **41,2%** |
| info_only | 3,4% (29) | 1,0% |

Chi converte arriva volendo un contratto (41,2% vs 17,4%). Chi non converte arriva volendo il fornitore. Evidence tipica (`wrong_intent`):

> «io non ho mai avuto fatto un contratto con A2A adesso mi ritrovo 30 euro adebitati» — `00865012dc30`
> «Senti, vuole sapere quali fornitori sto io adesso?» — `0028edd45b92`

**Confusione identità**: `thought_calling_supplier` = 84,9% nei no_convert (733/863). Nota: è alto anche nei convert (69,8%) — la confusione di per sé non uccide la vendita, è l'intent sbagliato che la uccide. Evidence (`trust`):

> «Ma voi siete Italgas o un'altra società? Cosa siete?» — `4d30d8009a2c`

## 2. Dove muoiono le chiamate

| breakdown_stage | no_convert | convert |
|---|---|---|
| closing | 30,8% | 86,9% |
| **abrupt_end** | **28,2%** | 3,5% |
| data_collection | 18,0% | 9,5% |
| need_discovery + objection | 16,7% | 0% |

Quasi 1 no_convert su 3 finisce troncato (`abrupt_end`), e il flusso Sankey più grosso è `abrupt_end → wrong_intent` (167 chiamate): il chiamante capisce che non è il fornitore / non è ciò che cercava e riattacca.

## 3. Blocker secondari (dopo wrong_intent)

| conversion_blocker (no_convert) | n | % |
|---|---|---|
| wrong_intent | 506 | 58,6% |
| **operator_handling** | 115 | **13,3%** |
| other | 103 | 11,9% |
| technical_call_quality | 58 | 6,7% |
| already_has_contract | 54 | 6,3% |
| price | 12 | 1,4% |
| trust | 7 | 0,8% |

`operator_handling` è il primo blocker *azionabile internamente*: gestione debole, promesse vaghe, chiusure mancate.

> «Scusi ma quanto impiega un preventivo ad arrivare tramite mail» — `0469ea234068-2`
> «Operatore: Allora provi di fare la procedura da sola. Io chiudo la telefonata» — `09f649866d00-1`

Prezzo e fiducia sono marginali (insieme 2,2%): il problema NON è l'offerta.

## 4. Quanto è recuperabile

| salvageable (no_convert) | n | % |
|---|---|---|
| no | 556 | 64,4% |
| maybe | 251 | 29,1% |
| yes | 56 | 6,5% |

Circa 2/3 erano irrecuperabili (volevano altro). Ma **~307 chiamate (maybe+yes, 35,6%)** potevano andare diversamente con script/redirect/gestione migliori — coerente col peso di `operator_handling` e col fatto che 150 no_convert volevano davvero un contratto nuovo.

## 5. Per fornitore (pagina di provenienza)

- `semplice-gas-e-luce` = volume più alto di blocker e quota anomala di `operator_handling` (60) + `technical_call_quality` (37): qui il problema è anche esecuzione, non solo intent.
- `e-distribuzione` (52 wrong_intent su 69) e `italgas` (31 su 38): pagine di **distributori** — chi chiama ha pratiche tecniche (allacci, guasti, contatori), vendergli un contratto è strutturalmente fuori target.
- `nen`: 14 `operator_handling` su 47 — quota alta, da guardare.

## Implicazioni (evidence-based)

1. **Pagina/IVR**: disambiguare subito chi cerca assistenza fornitore vs chi vuole un'offerta (l'84,9% crede di chiamare il fornitore). Un filtro a monte taglierebbe la maggior parte dei 506 wrong_intent prima dell'operatore.
2. **Pagine distributori** (e-distribuzione, italgas): traffico quasi solo assistenza tecnica — valutare numero/percorso dedicato, non pitch commerciale.
3. **Formazione/script operatori**: 115 chiamate perse per gestione + 251 "maybe" salvabili. Focus su closing (53 perse in closing per operator_handling) e tempi di follow-up promessi.
4. **Non toccare prezzo**: blocker in solo 1,4% dei casi.

---
*Affidabilità: confidence high 46,9% / medium 46,4% / low 6,7% sui no_convert. 18 no_convert non analizzati (empty_output deterministico M3 dopo 3 tentativi). Le citazioni sono estratti testuali dei transcript (audio a volte sporco).*
