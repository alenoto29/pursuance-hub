---
name: pr-db-expander
description: Trova nuovi giornali locali NON ancora nel DB Comuni per una regione intera. Si ferma dopo aver costruito la lista candidati e aspetta validazione umana prima di cercare le email — per evitare sprechi di token su giornali non approvati. Dopo ok umano, esegue pr-email-finder sui soli giornali validati. Lanciare una volta per regione. Attivare quando Diego dice "espandi il DB per [regione]" e fornisce il CSV.
---

# PR DB Expander

## Gotchas
*(da popolare dopo i primi 3-5 usi reali)*

## Runtime Rules
1. `/caveman ultra` subito.
2. Grep regione nel CSV: `grep -i "[regione]" file.csv | cut -d',' -f4` → lista domini già presenti.
3. Fonti candidati: (a) fetch `https://www.quotidiani.net/giornali_[regione].htm`, (b) max 1 web search `giornali locali [regione]`.
4. Per ogni candidato: grep dominio nel CSV → se trovato, skip.
5. **⛔ STOP — gate umano:** tabella (regione, nome, dominio, URL contatti, fonte). Aspetta ok.
6. Per i soli approvati: esegui `pr-email-finder` → mail redazionale.
7. `big_small` lasciare vuoto — compila il team a mano.
8. Max 10 candidati valutati, max 5 approvati per esecuzione.

## Input
- CSV DB Comuni → [DB Comuni Google Sheet](https://docs.google.com/spreadsheets/d/1ZXjZUhx9kT3BFNmG_ajo4WX3QK0458egtH1qInBQlHs) (File → Scarica → CSV)
- Nome regione (es. "Veneto") — una regione alla volta

## Output
File: `nuovi_giornali_[REGIONE]_[DATA].csv`
```
regione,giornale,dominio,big_small,prompt,mail_redazionale,fonte,note
Veneto,Verona Sera,veronasera.it,,contatti https://veronasera.it,redazione@veronasera.it,quotidiani.net,
```

## QA Gates
- [ ] `mail_redazionale` o `not_found` per ogni approvato
- [ ] `fonte` indicata per ogni candidato (quotidiani.net / web search)
