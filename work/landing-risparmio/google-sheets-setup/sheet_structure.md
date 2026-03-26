# Google Sheet — Landing Risparmio: struttura e setup

## Creazione (setup automatico)

1. Crea un nuovo Google Sheet
2. Crea il progetto Apps Script: **Extensions → Apps Script**
3. Incolla il contenuto di `apps_script.gs` nel file `Code.gs`
4. **Esegui `setupSheet()`** una volta sola (seleziona la funzione → ▶ Run) → crea tutti e 3 i tab con dati precompilati
5. Deploy: **Deploy → New Deployment → Web App**
   - Execute as: **Me**
   - Who has access: **Anyone**
6. Copia l'URL del Web App e incollalo come `
` in `codice_testo.html`
7. Inserisci `accordion_html` nel tab "Offerte" quando hai le card pronte

---

## Tab "Config"

Riga 1 = header (`chiave` | `valore`), poi le righe dati:

| chiave | valore |
|--------|--------|
| PUN_corrente | _(valore PUN del mese corrente, es. 0.0982)_ |
| PSV_corrente | _(valore PSV del mese corrente, es. 0.4100)_ |
| consumo_medio_luce_kwh | 2600 |
| consumo_medio_gas_smc | 1400 |
| last_updated | _(data aggiornamento, es. 2026-03-26)_ |

**Aggiornamento mensile**: modifica `PUN_corrente` e `PSV_corrente` con i valori Arera del mese.
Fonte PUN: [GME — Prezzi di mercato](https://www.mercatoelettrico.org/it/Esiti/Esiti/PUN.aspx)
Fonte PSV: [Snam — PSV](https://www.snam.it/it/trasporto/GAS-NATURALE-PSV/)

---

## Tab "Fornitori"

Riga 1 = header, poi una riga per fornitore. Ordine = ordine di rendering nel grafico.

| Colonna | Campo | Esempio |
|---------|-------|---------|
| A | nome | `Enel Energia` |
| B | piva | `01369030935` |
| C | tipo | `luce` / `gas` / `entrambi` |
| D | avg_f0_luce | `0.1420` (€/kWh; per variabili = spread, PUN sommato in runtime) |
| E | avg_CCV_luce | `84` (€/anno) |
| F | avg_f0_gas | `0.2300` (€/Smc; per variabili = spread, PSV sommato in runtime) |
| G | avg_CCV_gas | `132` (€/anno) |
| H | logo_url | `https://...` (URL immagine logo, opzionale) |
| I | gradient_css | `linear-gradient(90deg,#004b93,#0073cf)` |
| J | rec | `TRUE` o `FALSE` (TRUE = fornitore "consigliato") |
| K | visible | `TRUE` o `FALSE` (FALSE = escludi dalla pagina) |
| L | var_luce | `TRUE` se avg_f0_luce è uno **spread** (offerta variabile PUN+spread) — JS somma PUN corrente |
| M | var_gas | `TRUE` se avg_f0_gas è uno **spread** (offerta variabile PSV+spread) — JS somma PSV corrente |

**Come popolare avg_f0 e avg_CCV**:
1. Esegui `tools/xml_extractor.py` → genera `tools/output_luce.csv` e `tools/output_gas.csv`
2. Cerca i tuoi fornitori per nome offerta nella colonna `nomi_offerte`
3. Copia `avg_f0_fisso` in colonna D/F; `avg_spread_variabile` in D/F se i fornitori hanno solo offerte variabili
4. Copia `avg_CCV` in colonna E/G

**Nota offerte variabili**: se un fornitore ha solo spread (es. PUN+0.02), inserisci solo lo spread in avg_f0.
Il JS somma PUN/PSV corrente automaticamente. Se ha sia fisso che variabile, usa avg_f0_fisso (più conservativo).

---

## Tab "Offerte"

Riga 1 = header, poi una riga per fornitore.

| Colonna | Campo | Note |
|---------|-------|------|
| A | fornitore_nome | Deve corrispondere esattamente al nome in tab "Fornitori" |
| B | accordion_html | HTML completo del `<div class="acc-body">` (review + offerte) |

**accordion_html** = tutto il contenuto dentro `<div class="acc-body">`, es.:
```html
<div class="rv">
  <div class="rv-h">
    <img src="https://logo-url..." style="height:40px">
    <div><h4>Enel Energia</h4><span class="su">Mercato libero</span></div>
  </div>
  ...
</div>
<div class="acc-offers">
  <div class="ofc">
    <h4>E-Light Luce</h4>
    ...
  </div>
</div>
```

Questo HTML lo fornisce Alessandro direttamente nel Sheet. Il JS lo inietta via `innerHTML`.

---

## Aggiornamenti ricorrenti

| Cosa | Quando | Dove |
|------|--------|------|
| PUN e PSV | Ogni mese (dopo pubblicazione Arera) | Tab Config |
| Prezzi offerte | Ogni aggiornamento XML (es. trimestrale) | Ri-esegui xml_extractor.py → aggiorna Fornitori |
| Card accordion | Quando cambiano offerte o recensioni | Tab Offerte |
| Nuovi fornitori | On demand | Nuova riga in Fornitori + Offerte |

---

## Test endpoint

Dopo il deploy, testa l'URL in browser o terminale:

```bash
curl "https://script.google.com/macros/s/SCRIPT_ID/exec" | python3 -m json.tool
```

Dovresti vedere un JSON con le chiavi `config`, `fornitori`, `offerte`.
