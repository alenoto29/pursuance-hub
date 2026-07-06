# PUN v2 — Spike dati (fase design 2/4)

**Data**: 2026-06-10
**Scopo**: verificare i fetch (rischio #1) con campioni reali prima della OpenSpec proposal. Nessuna pipeline. Tutti i numeri sotto sono misurati in questo spike su questo laptop (data/ partiva vuota — test di riproducibilità superato).

---

## 1. GME MGP orario (PUN) — VERIFICATO

### Download programmatico funziona (no browser)

Il sito nuovo è DNN + modulo Angular `GmeDownload`. Endpoint REST:

```
GET https://www.mercatoelettrico.org/DesktopModules/GmeDownload/API/ExcelDownload/downloadzipfile
    ?DataInizio=YYYYMMDD&DataFine=YYYYMMDD&Date=YYYYMMDD
    &Mercato=MGP&Settore=Prezzi&FiltroDate=InizioFine
```

**Header obbligatori** (DNN services framework, senza → `401 {"Message":"Authorization has been denied for this request."}`):

```
ModuleId: 12067
TabId: 1706
```

(valori della pagina `/Home/Esiti/Elettricita/MGP/Download/Download`, embedded nell'HTML come `ModuleId":12067` / `TabId":1706` — se GME rifà la pagina vanno ri-estratti, fetch della pagina + regex)

- La UI limita il range a 30 giorni, **il server no**: range 2024-01-01→2024-12-31 in una chiamata = zip 956 KB, 366 XML (uno per giorno, `YYYYMMDDMGPPrezzi.xml`).
- Storia: 2022-01-01 verificato OK (PUN 2022-01-01 h1 = 170.28 €/MWh, plausibile per il periodo). Backfill 2022→oggi = ~5 chiamate annuali.
- Nessuna accettazione termini lato API (la nota "manual in-browser acceptance" della v1 era la UI, non l'endpoint). I termini d'uso GME valgono comunque: uso interno analisi ok, ripubblicazione dati grezzi no.

### Freschezza — verificata fino a OGGI

Range 2026-06-01→11 richiesto alle 01:06 del 2026-06-10: arriva fino a `20260610MGPPrezzi.xml` incluso (il giorno corrente, pubblicato ieri ~12:42 dall'asta; l'11 esce oggi). PUN 2026-06-10 h1 = 149.49 €/MWh. Nessun ritardo: il day-ahead è disponibile appena pubblicato.

**Gotcha nuovo (2026)**: gli zip recenti contengono ANCHE `YYYYMMDDMGPPrezzi15.xml` (prezzi a 15 minuti, MTU europeo). Elemento XML = `Prezzi15` ≠ `Prezzi` → `parse_mgp_xml` v1 li ignora (0 righe, verificato). Il file orario `MGPPrezzi.xml` continua a esistere con 24 righe. Per la v2: filtrare i membri zip per nome (`MGPPrezzi.xml`, non `MGPPrezzi15.xml`) per non parsare 4× byte inutili; i 15-min restano fuori scope.

### Formato XML — identico alla v1, `lib/gme_parse.py` funziona as-is

`NewDataSet/Prezzi` con campi `Data` (YYYYMMDD), `Ora` (1-25), `PUN`, zone (`NORD`, `CSUD`, ...). Decimali **virgola italiana** (gestita da `_to_float` v1).

### DST — verificato su 2024 interi (366 giorni, 8784 righe)

- `2024-03-31` (inizio ora legale): **23 righe**, `Ora` = 1..23
- `2024-10-27` (fine): **25 righe**, `Ora` = 1..25
- **Gotcha chiave**: `Ora` è **posizionale** (k-esima ora del giorno locale), NON etichetta wall-clock. A marzo non "salta la 3": rinumera 1..23.

### Conversione UTC — verificata, zero buchi/doppioni

Mappatura robusta: `UTC = (mezzanotte locale Europe/Rome del giorno → UTC) + (k-1) ore`, con k = posizione della riga ordinata per `Ora`. Su 2024: 8784 timestamp UTC consecutivi, `gaps=0, dups=0`, da `2023-12-31 23:00 UTC` a `2024-12-31 22:00 UTC`. Questa è la ricetta per la serie canonica UTC dello schema dati.

Script spike: `.tmp/spike/spike_parse_mgp.py` (throwaway).

---

## 2. GME MGP-GAS — VERIFICATO

Stesso endpoint, stessi header ma **della pagina gas**:

```
ModuleId: 12091
TabId: 1869
Mercato=MGPGAS & Settore=SintesiScambio
```

(pagina: `/Home/Esiti/Gas/MGP-GAS/Download/NegoziazioneContinua?valore=SintesiScambio` — `Settore` = query param `valore`. Con `Settore` sbagliato → `417 {"Message":"InvalidFilter"}`)

- Storia: 2022-01-01 verificato OK. File per giorno: `YYYYMMDDMGPGASSintesiScambio.xml`.
- Formato: `NewDataSet/negoziazione_continua` con `DataSessione`, `NomeProdotto`, `PrimoPrezzo`, `UltimoPrezzo`, `PrezzoMassimo`, `PrezzoMinimo`, `PrezzoMedio`, `PrezzoControllo`, `Volumi`, `PosizioniAperte`, `Abbinamenti`.
- **Decimali col punto** (xs:decimal), ≠ virgola italiana dell'elettrico. Serve parser separato, non riusare `_to_float`.
- Prodotti: `MGP-YYYY-MM-DD` (day-ahead gas, delivery alla data), `WE-YYYY-MM` (weekend), altri. Per la feature gas: filtrare `NomeProdotto.startswith("MGP-")`, prezzo = `PrezzoMedio` (€/MWh).
- **Gotcha 1**: prodotti senza scambi hanno tag prezzo **vuoti o assenti** → `.get()` + skip (gen 2025: 55 righe MGP-* con prezzo, 38 senza).
- **Gotcha 2**: una sessione può quotare più delivery (venerdì quota sab/dom/lun: D+1..D+3). Information set: per origine t usare l'ultimo `PrezzoMedio` con `DataSessione ≤ t` — il prodotto day-ahead è naturalmente noto a t.
- Volume gennaio 2025: 31 sessioni continue (quota anche festivi/weekend).
- **Freschezza/lag (misurato 2026-06-10 ore 01:06)**: ultima sessione disponibile = `20260608` (D-2). La sessione di ieri (06-09) non era ancora pubblicata a quell'ora. Lag effettivo 1-2 giorni → la feature gas dichiara **lag minimo 2 giorni** rispetto all'origine (information set conservativo), o si verifica a runtime quale sessione è disponibile.

---

## 3. Open-Meteo — VERIFICATO (con un gap e un limite importante)

Nessuna chiave. Tre endpoint distinti:

| Endpoint | Ruolo v2 | Verificato |
|---|---|---|
| `previous-runs-api.open-meteo.com/v1/forecast` | **Feature di training**: previsione a lead-time h (`<var>_previous_dayN`, N=1..7) | sì |
| `api.open-meteo.com/v1/forecast?forecast_days=16` | **Produzione**: previsione corrente per le origini future | sì (384h, 16 giorni pieni, no null) |
| `historical-forecast-api.open-meteo.com/v1/forecast` | Solo sanity check fetch (≈ lead 0-1) — MAI feature | sì (dal 2021) |

### Previous Runs API — il pezzo che serve all'information set onesto

`hourly=temperature_2m_previous_day5` = "la temperatura di quell'ora come prevista 5 giorni prima". Esattamente il lead-time coerente col `horizon` della riga di training richiesto dall'ADR.

```
GET https://previous-runs-api.open-meteo.com/v1/forecast
    ?latitude=45.4642&longitude=9.19
    &start_date=2024-06-01&end_date=2024-06-01
    &hourly=temperature_2m_previous_day1,...,temperature_2m_previous_day7
    &timezone=UTC
```

**Disponibilità misurata (Milano; Roma/Napoli identiche):**

| Variabile | previous_day1..7 da | Note |
|---|---|---|
| `temperature_2m` | **2022-01-01** ✓ | unico gap: vedi sotto |
| `wind_speed_10m` | **2024-01-19** (day1) / **2024-01-25** (day7) | prima: tutto null |
| `shortwave_radiation` | **2024-01-19** (day1) / **2024-01-25** (day7) | prima: tutto null |

**Gap unico (scan completo 2022→2026-06-09, target day7)**: `2023-12-30 → 2024-01-24` tutto null (run di emissione ~23 dic 2023 → 18 gen 2024 assenti dall'archivio; day1 riprende il 19/01, day7 il 25/01). 2022, 2025, 2026 puliti. Impatto: ~3-4 origini su ~52 del walk-forward con meteo monco → warn-skip della feature (LightGBM gestisce NaN nativamente), NON delle origini.

**Implicazione per la proposal (decidere lì, non qui)**: training dal 2022 ha lead-time onesti solo per la temperatura; vento+radiazione partono dal 2024-01-25 (~2.4 anni a oggi). Opzioni: NaN pre-2024 (LightGBM li gestisce) vs finestra rolling-3-anni che di fatto li copre quasi tutta.

- Coordinate usate: Milano 45.4642,9.19 · Roma 41.8919,12.5113 · Napoli 40.8518,14.2681.
- `timezone=UTC` nelle chiamate → allineamento diretto con la serie canonica UTC; conversione a ora locale solo nel layer feature.
- **Rate limit free (non-commercial), da terms ufficiali**: 10'000 call/giorno, 5'000/ora, 600/min. Backfill completo = 3 città × 5 anni × (range annuale, 21 variabili `*_previous_day1..7` × 3 var) = decine di chiamate, irrisorio.
- ⚠️ **Open question (proposal/landing)**: il free tier è *non-commercial*. Report interno = zona grigia, landing papernest pubblica = probabilmente commercial use → valutare API Pro o disclosure. Da decidere quando la landing entra in scope (non v2).

---

## 4. ENTSO-E — NON TESTATO (segnaposto)

Token richiesto 2026-06-10, attivazione pendente. Tier 2 dell'ADR. Quando arriva: RESTful API `web-api.tp.entsoe.eu`, serve `securityToken`, dati load/generation forecast IT (che ENTSO-E riceve da Terna — per questo Terna è esclusa). Da spike separato prima di entrare in `01_fetch_exog`.

---

## 5. Fatti che alimentano la OpenSpec proposal

1. **Fetch GME unificato**: stesso endpoint per MGP e MGP-GAS, cambiano solo `Mercato`/`Settore`/header. `00_fetch_pun.py` esteso può scaricare range arbitrari senza download manuale (la doc v1 è superata). ModuleId/TabId hardcoded + fallback re-scrape della pagina.
2. **Serie canonica UTC**: ricetta verificata (posizionale, non wall-clock). Test DST espliciti: 2024-03-31 = 23 righe, 2024-10-27 = 25 (e gli equivalenti dell'anno scaricato).
3. **Parser gas nuovo** (decimali punto, prezzi mancanti, prodotti multipli per sessione) — non riusare `_to_float` elettrico.
4. **Meteo**: Previous Runs API per training (lead onesto), Forecast API 16d per produzione, Historical Forecast solo sanity. Gap 2023-12-30→2024-01-24 e partenza vento/radiazione 2024-01-25 da gestire come NaN.
5. **Cache**: zip GME annuali in `data/raw/zips/` (gitignored, pattern v1), risposte Open-Meteo JSON per anno/città in `data/raw/meteo/` — fetch incrementale + warn-skip.

## Riproducibilità spike

Campioni e script in `work/seo/pun-forecast/.tmp/spike/` (throwaway, non committati): `mgp_2024.zip`, `gas_jan25.zip`, `spike_parse_mgp.py`. Rifare da zero = le curl/snippet di questa nota.
