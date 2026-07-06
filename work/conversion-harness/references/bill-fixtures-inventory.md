# Bill Fixtures Inventory

Generato 2026-07-06 (change `add-bill-text-extraction`, task 3.1).
Base: testo prodotto da `landing/extract_pdf_text.js` sulle fixture `.tmp/raw-bills/` (NON pdftotext:
i pattern devono girare sul testo del NOSTRO estrattore). Output salvati in `.tmp/swf-extracted/`.

Vincolo pattern: regex SENZA carattere dollar (né anchor di fine riga né altro) — vincolo bundle Gutenberg.
Fine riga si ancora con `\n` esplicito.

## Copertura estrazione (harness 2026-07-06)

| Fixture | Supplier | Tipo | Text-layer | Coverage vs pdftotext | Note |
|---|---|---|---|---|---|
| `iren-bolletta-fac-simile.pdf` | Iren | luce | sì | 99,6% | xref stream; bfrange array multi-linea |
| `11089752.pdf` | E.ON | luce | sì | 91,8% | xref classico |
| `30841311.pdf` | E.ON | gas | sì | 92,3% | xref classico |
| `20939925_calle-comelli.pdf` | Plenitude | gas | sì | 100% | xref stream + ObjStm |
| `edison_bolletta.PDF` | Edison | gas | parziale | 53,5% | fac-simile guida; Type0 senza ToUnicode → **ESCLUSO dal mapping** |
| `bolletta-luce-fac-simile.pdf` | — | luce | NO (immagine) | — | caso negativo: 19 char estratti → gate → manuale |

## Campi estraibili e pattern

### Tipo fornitura (luce/gas) — AFFIDABILE su tutte le fixture testuali

Conteggio occorrenze di unità e codici punto:

- luce: presenza `kWh` + `POD` (Iren r.87 "Codice POD", E.ON luce r.152 "Codice POD")
- gas: presenza `Smc` + `PDR` (E.ON gas r.161 "Codice PDR", Plenitude r.84 "PDR")

Regola proposta: `count(kWh|POD) > count(Smc|PDR)` → luce, viceversa gas. Entrambi alti → dual (nessuna fixture dual disponibile: da verificare quando ne arriva una).

### Fornitore attuale — AFFIDABILE con lista ordinata di token distintivi

Match case-insensitive, primo che scatta vince (ordine = specificità; niente substring nudo tipo `eni` che matcha "conveniente"):

1. `E.ON Energia` oppure `E\.ON` → E.ON (fixture: r.27 "E.ON Flex Luce", r.61 ragione sociale)
2. `Plenitude` → Plenitude (r. varie)
3. `Iren Mercato` oppure `\bIREN\b` → Iren
4. `Edison Energia` oppure `\bEdison\b` → Edison
5. `\bEni\b` (word boundary obbligatoria) → Eni (nessuna fixture: pattern non confermato, NON attivare)

### Consumo annuo — AFFIDABILE, pattern per-supplier

| Supplier | Evidenza nel testo estratto | Pattern (senza dollar) |
|---|---|---|
| E.ON (luce+gas) | `Il tuo consumo annuo aggiornato 2.267,67 kWh` / `246,20 Smc` | `Il tuo consumo annuo aggiornato ([0-9.,]+) (kWh\|Smc)` |
| Plenitude | `In un anno hai consumato 585 Smc` | `In un anno hai consumato ([0-9.]+) (kWh\|Smc)` |
| Iren | 3 righe `... in fascia F1 1.082(25%)` (F1/F2/F3) | somma dei match di `in fascia F[123] ([0-9.]+)\(` → 1.082+1.550+1.682 = 4.314 ✓ (coincide col totale "non distinto per fasce" nel PDF) |

Numeri in formato italiano: punto = migliaia, virgola = decimali. Normalizzare prima del parse.

### Spesa — DISPONIBILE ma con semantiche diverse (decisione in task 3.2)

| Supplier | Evidenza | Semantica |
|---|---|---|
| Iren | `Spesa dal 01/06/2022 al 31/05/2023 1.049,53` (sotto "Spesa annua sostenuta (Iva compresa)") | **annua** |
| E.ON | `Totale bolletta 71,00 €` + `Periodo di riferimento 01 marzo 2025 - 28 febbraio 2026` | **totale bolletta** del periodo fatturato |
| Plenitude | `Totale bolletta\n300,60 €` (valore su riga successiva) + `Periodo di fatturazione:` | **totale bolletta** del periodo fatturato |

Il wizard chiede la spesa MENSILE: l'annua Iren va /12; il totale bolletta va diviso per i mesi del
periodo di fatturazione (parsing date del periodo = fragilità in più). Alternativa conservativa:
prefillare solo dove la semantica è certa.

**Decisione 3.2 (Alessandro, 2026-07-06)**: prefill attivo per tipo fornitura + consumo annuo +
fornitore attuale. Spesa: SOLO semantica certa → solo Iren (spesa annua Iva compresa / 12);
E.ON/Plenitude campo vuoto, lo user digita. Niente parsing date del periodo.

**Estensione 3.2 (Alessandro, 2026-07-06, stessa giornata)**: spesa prefillata anche E.ON e
Plenitude, con rotte per-supplier deterministiche (campo sempre editabile e facoltativo):

| Supplier | Rotta | Evidenza fixture | Valore atteso |
|---|---|---|---|
| Iren | spesa annua dichiarata / 12 | `Spesa dal ... 1.049,53` | 87,46 €/mese |
| E.ON (luce+gas) | blocco `PERIODO DI RIFERIMENTO SPESA ANNUA <date range> <importo> €` → importo / mesi effettivi del periodo (round(giorni/30,44)). Finestra lunga = stagionalità mediata da sola. Gate: 10-26 mesi | luce: 1.052,39 € su 393gg (13 mesi); gas: 721,09 € su 516gg (17 mesi) | 80,95 / 42,42 €/mese |
| Plenitude | `Totale bolletta <importo> €` + `Periodo di fatturazione: dal DD/MM/YYYY al DD/MM/YYYY` → annuo via pesi stagionali gas (sotto) o pro-rata giorni (luce), poi /12. Gate: 20-100 giorni | gas: 300,60 € su dic+gen (peso 34%) → 884 €/anno | 73,68 €/mese |

Sanity gate comune: mensile risultante in [5, 1000] €, altrimenti null (campo vuoto, mai inventato).

**Pesi stagionali gas** (quota % del mese sulla spesa gas annua, cliente residenziale tipo con
riscaldamento autonomo, profilo nazionale — approssimazione dei profili di prelievo standard
ARERA/SNAM; ignora la zona climatica, accettato perché il campo resta editabile):

```
gen 17 · feb 14 · mar 11 · apr 7 · mag 4 · giu 3 · lug 2 · ago 2 · set 3 · ott 7 · nov 13 · dic 17   (somma 100)
```

Motivo (bolletta Plenitude fixture): annualizzare naive 300,60 € / 2 mesi × 12 = 1.804 €/anno per
un cliente da 585 Smc (~700-800 € reali) → badge risparmio assurdo. Coi pesi: 884 €/anno.

### Prezzi attuali in bolletta (estensione 2026-07-06) — informativi, MAI nel badge risparmio

Quota consumi (€/kWh|Smc) e quota fissa (€/mese) "tutto incluso" (vendita + rete + oneri) così
come dichiarate dalla bolletta. Mostrate nel box dati della schermata conferma. NON entrano nel
calcolo risparmio: perimetro diverso dalle offerte (che espongono solo materia energia + CCV) —
confrontarle gonfierebbe il risparmio. Gate sanità: unit [0,03-3], fissa [1-80] €/mese.

| Supplier | Evidenza | Valori fixture |
|---|---|---|
| E.ON luce | `Spesa totale quota consumi 148,57 kWh x 0,239409 €/kWh` + `Spesa totale quota fissa 1 mese x 20,420000 €/mese` | 0,239409 / 20,42 |
| E.ON gas | idem, unità Smc | 0,887226 / 14,20 |
| Plenitude | scontrino energia, valore su righe successive: `QUOTA PER CONSUMI 296 Smc\n215,44 €\n0,727838\n€/Smc`; `QUOTA FISSA 2 mesi\n31,75 €\n15,875000\n€/mese` | 0,727838 / 15,875 |
| Iren | fac-simile senza scontrino prezzi | null / null |

### Fasce F1/F2/F3 (estensione 2026-07-06) — solo luce, informativo

Estratte e mostrate (conferma bolletta + chip profilo offerte); il ranking resta monorario
(catalogo senza offerte multi-fascia). Ritornate solo se tutte e tre presenti.

| Supplier | Evidenza | Pattern (senza dollar) |
|---|---|---|
| E.ON luce | `F1: 741,203 kWh - F2: 702,660 kWh - F3: 823,804 kWh` | `F1: ?([0-9.,]+) kWh - F2: ?([0-9.,]+) kWh - F3: ?([0-9.,]+) kWh` |
| Iren luce | righe `in fascia F1 1.082(25%)` (F1/F2/F3) | `in fascia F([123]) ([0-9.,]+)\(` |

### POD/PDR — presente ma FUORI SCOPE prefill

Il wizard non chiede POD/PDR. Label presenti su tutte le fixture testuali; utile in futuro per
`bill_input.json` completo (fase harness core), non per la landing.

### Altri campi visti (non richiesti dal wizard, non mappare)

- Potenza impegnata (Iren: `Potenza impegnata\n3,0 kW`)
- Nome offerta attuale (E.ON: `E.ON Flex Luce`)
- Distributore (Iren: `E-DISTRIBUZIONE S.P.A.`)

## Gotcha estrazione osservate

- Apostrofi tipografici a volte mappati male dalla ToUnicode del PDF (E.ON: `l©APP`, `dell©Unione`).
  Irrilevante per i numeri; nei match testuali non ancorarsi ad apostrofi.
- Iren spezza label e valore su righe diverse (`Consumo Annuo` / `kWh` / valori più sotto):
  i pattern devono lavorare multi-riga sul testo intero, non riga-per-riga.
- Plenitude mette il valore di `Totale bolletta` sulla riga successiva alla label.
- Edison: runs Type0 senza ToUnicode → buchi nel testo; MAI attivare pattern su Edison finché
  non c'è una bolletta reale (questa è una guida fac-simile).
