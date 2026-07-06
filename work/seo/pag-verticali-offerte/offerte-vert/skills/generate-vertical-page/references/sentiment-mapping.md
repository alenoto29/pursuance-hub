# Sentiment mapping — blocchi 06 e 07

Regola di riuso dei dati sentiment cross-commodity. Decisione 2026-04-21: **non ri-scraping** per le commodity nuove, riuso dati già validati sulla pagina luce-fisso (+ variante complementare per tariffa variabile).

## Mapping 5 pagine → 2 dataset sentiment

| Pagina | Dataset blocchi 06/07 |
|---|---|
| luce-fisso | **dataset A — "fisso"** (pro-fisso, hedging, certezza) |
| gas-fisso | **dataset A — "fisso"** (stessi commenti, fonte luce ma estendibile al gas per uguale psicologia) |
| luce-gas (dual) fisso | **dataset A — "fisso"** |
| luce-variabile | **dataset B — "variabile"** (pro-variabile, cogliere ribassi, monitoraggio mercato) |
| gas-variabile | **dataset B — "variabile"** |

## Dataset A — "fisso"

**Fonte**: `work/seo/sentiment-energia/insights/` filtrato `preferenza_espressa == "fisso"`. 150+ commenti (su ~300 totali).

**4 temi** (percentuali base fisso-only):

| Tema | % | Colore | Summary |
|---|---|---|---|
| Certezza | 33,3% | `#5a52ff` | Eliminazione incertezza, pianificazione budget familiare |
| Risparmio | 27,8% | `#02c5ae` | Non pagare di più domani, cambio fornitore come strategia difensiva |
| Volatilità | 22,2% | `#00bc7d` | Hedging post caro-energia 2021-22, rischio geopolitico |
| Prezzo | 16,7% | `#fd9a00` | Confronto €/kWh, soglia 0,10€ fisso, fornitori citati |

**Verbatim** (uno per tema, già selezionati nella build luce-fisso):
- Certezza: cita commento reale da `insights/commenti_fisso.json` con `theme=certezza` e priority top
- Risparmio: idem `theme=risparmio`
- Volatilità: idem `theme=volatilita`
- Prezzo: idem `theme=prezzo`

**Adaptation per gas / dual**: H2 del blocco 06 cambia da "Cosa pensano davvero gli utenti del prezzo fisso" a:
- gas-fisso → "Cosa pensano gli utenti del gas a prezzo fisso"
- dual → "Cosa pensano gli utenti delle offerte dual a prezzo fisso"

Resto (donut + accordion + verbatim + callout metodologia) resta identico. Nel callout viene esplicitato: "L'analisi è stata condotta su 150+ commenti relativi alla preferenza per il prezzo fisso nell'energia, applicabili anche al gas per sovrapposizione della psicologia del consumatore".

## Dataset B — "variabile"

**Fonte**: `work/seo/sentiment-energia/insights/` filtrato `preferenza_espressa == "variabile"`. Il saldo ~150 commenti (su ~300 totali) — complementare a A.

**4 temi complementari a A** (percentuali base variabile-only, da calcolare su `work/seo/sentiment-energia/insights/commenti_variabile.json`):

| Tema | % stimata | Colore | Summary |
|---|---|---|---|
| Ribassi | ~30% | `#02c5ae` (teal) | Cogliere cali PUN/PSV, monitoraggio attivo, timing mercato |
| Libertà | ~25% | `#5a52ff` (primary) | Nessun lock-in, flessibilità di cambio fornitore, exit senza penali |
| Trasparenza | ~25% | `#00bc7d` (success) | Prezzo che riflette il mercato reale, nessuno spread opaco |
| Rischio | ~20% | `#fd9a00` (warning) | Ammissione del rischio al rialzo, disciplina budget |

**Verbatim**: quattro citazioni reali da `insights/commenti_variabile.json`, selezionate per priority + rappresentatività.

**Adaptation H2 blocco 06**:
- luce-variabile → "Cosa pensano davvero gli utenti del prezzo variabile"
- gas-variabile → "Cosa pensano gli utenti del gas a prezzo variabile"

## Blocco 07 — Commenti social scrolling

**Riuso diretto**: il carosello commenti YouTube/Reddit è populated dallo stesso dataset (A o B). Nessuna variazione per commodity. Evitare Trustpilot (vedi memory `feedback_no_trustpilot_reviews`).

Filtro obbligatorio sulle card visualizzate:
- Solo commenti con `preferenza_espressa` matching dataset
- Solo con `fonte ∈ {YouTube, Reddit, X, Facebook}`
- Esclusi se flag `moderazione = true`
- Ordine: priority descrescente poi data descrescente
- Max 8 card visibili nel carosello

## QA specifico blocchi 06/07

- [ ] Dataset corretto per (commodity, tariffa)?
- [ ] H2 adattato al commodity/tariffa?
- [ ] Callout metodologia aggiornato (gas/dual: nota sovrapposizione psicologica)?
- [ ] Verbatim con fonte e piattaforma dichiarata?
- [ ] Zero citazioni Trustpilot?
- [ ] Percentuali consistenti (somma 100% ±0.1%)?
- [ ] Donut SVG riutilizzato byte-identico (cambia solo header testuale)?

## Quando ri-scraping è necessario

Solo in questi casi:
1. Aggiornamento trimestrale dati sentiment (refresh 2026-Q3)
2. Un fornitore esce dal mercato / nuovo fornitore dominante → verbatim potrebbero non rappresentare più il mercato
3. Evento macro (nuovo caro-energia, riforma tutela, policy ARERA rilevante) → ri-scraping commenti post-evento

Altrimenti: riuso.

---

*v0.1 — 2026-04-21. Fonte autorevole dati: `work/seo/sentiment-energia/insights/`.*
