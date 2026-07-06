# Sorgenia Page-Checker Report — 2026-05-18

## Sommario esecutivo

| Asse | Verdetto | Critici | Medi | Bassi | Score IT |
|---|---|---|---|---|---|
| luce | Fix necessari ⚠ | 2 | 4 | 3 | 4/5 |
| gas | Fix necessari ⚠ | 2* | 4 | 3 | 3/5 |
| prezzo-fisso | Fix necessari ⚠ | 3 | 5 | 4 | 2/5 |
| prezzo-variabile | Fix necessari ⚠ | 3 | 5 | 4 | 3/5 |

*gas ha finding critici aggiuntivi (artefatti template, incoerenza stima FAQ)

---

## Bug risolti durante questa sessione

1. **Dashboard offerte vuota** (luce + gas) — `assemble.py` con N≤2 offerte metteva tutte in top-picks → remaining=[] → 0 cards nel DOM. Fix: fallback a `offerte_filtered` quando `remaining` è vuoto. Rebuild + re-run gates: 16/16 PASS, "Tutte (2)" confermato.
2. **{INDEX} non sostituito** (prezzo-variabile H2 #3) — fix manuale → "PUN/PSV".

---

## Fix critici pre-pubblicazione (tutti e 4 gli assi)

### 1. Numeri verdi errati [CRITICO]
- **800 290 290** → numero non più attivo su sorgenia.it
- Numero corretto (verificato): **800 294 333** (fisso) / **02 44 388 001** (mobile)
- Orari corretti: **Lun-Ven 8-20 · Sab 8-15** (non 8-22 / 8-18 come in pagina)
- Numero nuovi clienti (02 4445 5050) e business (800 698 020): DA VERIFICARE manualmente su sorgenia.it/contattaci
- Impatta: tutti e 4 gli assi, tabella `pvf-nv-table` + schema JSON-LD contactPoint

### 2. PEC errata [CRITICO — prezzo-fisso]
- Pagina riporta `sorgenia@pec.sorgenia.it` → indirizzo non attestato
- PEC ufficiale confermata: **sorgenia@legalmail.it**

### 3. Next Energy Hybrid classificata come "prezzo fisso puro" [CRITICO — prezzo-fisso]
- L'offerta è ibrida: 50% fisso + 50% indicizzato PUN (nome "Hybrid" = indizio)
- Badge "Fisso" fuorviante → aggiungere nota "prezzo parzialmente fisso + PUN"
- JSON-LD gas prezzo-fisso ha `unitCode: "KWH"` per gas → dovrebbe essere "MTQ" o "M3"

### 4. Artefatti template visibili (prezzo-fisso + prezzo-variabile) [CRITICO]
- Card disclaimer con testo malformato (parole attaccate, frasi senza senso)
- `pvf-chart-method` / `pvf-chart-intro` con pseudo-frasi da template non finalizzate
- Timeline `.meta` step 1/3/5: testo "il resto serve solo per il marketing" + frasi auto-referenziali
- **Fix**: rimuovere o sostituire con testo utente-facing reale

### 5. $IT_today_date$ non sostituito (prezzo-fisso + prezzo-variabile) [CRITICO]
- Placeholder visibile in pill ARERA e accordion stime
- WP probabilmente risolve questo token, ma verificare prima del go-live

---

## Fix medi pre-pubblicazione

### Luce
- Duplicato autore carousel: "BringTheThunder_" appare 2 volte → sostituire card 3 da reviews.json
- Concordanza: "1 offerte fisse" → "1 offerta fissa"

### Gas
- Incoerenza stima: FAQ dice 90-130 €/mese, intro calcola 153-173 €/mese per stesso consumo (1.400 Smc/anno) → allineare
- `.meta` timeline (step 1/3/5): testo generico non specifico per Sorgenia gas (cfr. A2A gold template che ha meta utili: "Tempo richiesto", "Costo", "Casi speciali") → riscrivere

### Prezzo-fisso + prezzo-variabile
- "Le 1 tariffe" / "1 offerte attive" → "La tariffa" / "1 offerta attiva" (singolare)
- H2 #1 e #2 in prezzo-variabile deboli ("L'elenco delle offerte gas a prezzo variabile") → variante più editoriale
- H2 "Come" ripetuto due volte in prezzo-variabile (H2 #4 e #6)

---

## Note: assi dormant

`prezzo-fisso` e `prezzo-variabile` sono assi **dormant** per design (`build_fornitore.sh` non li genera di default). Hanno build complete e 16/16 PASS ma richiedono fix aggiuntivi rispetto a luce/gas. Caricare su WP solo dopo aver risolto i critici sopra.

---

## Stato finale builds

| Asse | Gate | Dashboard | Numeri | Pronto WP? |
|---|---|---|---|---|
| luce | 16/16 ✅ | 2 card ✅ | DA VERIFICARE ⚠ | Quasi (verifica numeri) |
| gas | 16/16 ✅ | 2 card ✅ | DA VERIFICARE ⚠ | Quasi (verifica numeri + stima FAQ) |
| prezzo-fisso | 16/16 ✅ | 2+2 card ✅ | DA VERIFICARE ⚠ | No (template artifacts) |
| prezzo-variabile | 16/16 ✅ | 2+2 card ✅ | DA VERIFICARE ⚠ | No (template artifacts) |
