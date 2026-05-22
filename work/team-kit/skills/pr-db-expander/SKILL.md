---
name: pr-db-expander
description: Trova nuovi giornali locali NON ancora nel DB Comuni per una regione intera. Si ferma dopo aver costruito la lista candidati e aspetta validazione umana prima di cercare le email — per evitare sprechi di token su giornali non approvati. Dopo ok umano, esegue pr-email-finder sui soli giornali validati. Lanciare una volta per regione. Attivare quando Diego dice "espandi il DB per [regione]" e fornisce il CSV.
---

# PR DB Expander

## Intent
Scoprire giornali locali NON presenti nel DB Comuni per una regione. **Non cerca email finché l'umano non valida la lista.** Dopo validazione, chiama pr-email-finder sui soli approvati.

## Gotchas
*(da popolare dopo i primi 3-5 usi reali)*

## Runtime Rules
1. Attiva caveman mode subito (`/caveman ultra`).
2. Grep la regione nel CSV per ricavare i domini già presenti: `grep -i "[regione]" file.csv | cut -d',' -f4` → lista domini esistenti.
3. Fonti candidati: (a) fetch `https://www.quotidiani.net/giornali_[regione].htm`, (b) max 1 web search `giornali locali [regione]`.
4. Per ogni candidato: `grep -i "[dominio]" file.csv` — se trovato: skip immediato.
5. **STOP — gate umano**: presenta lista candidati (regione, nome, dominio, URL contatti, fonte). Chiedi: "Quali vuoi aggiungere al DB? Conferma o elimina dalla lista."
6. Dopo conferma: per ogni giornale approvato esegui pr-email-finder (visita contatti, estrai mail redazionale).
7. big_small lasciare vuoto — il team compila a mano.
8. Stop esplorazione a max 10 candidati valutati o 5 nuovi approvati.

## Input
- CSV DB Comuni → scarica da [DB Comuni Google Sheet](https://docs.google.com/spreadsheets/d/1ZXjZUhx9kT3BFNmG_ajo4WX3QK0458egtH1qInBQlHs) (File → Scarica → CSV)
- Nome regione (es. "Veneto") — una regione alla volta

## Workflow
1. Caveman on
2. Grep CSV → lista domini già nel DB per la regione
3. Fetch quotidiani.net + 1 web search → lista candidati
4. Dedup via grep → lista netti (non nel DB)
5. **⛔ STOP — mostra lista a Diego, aspetta validazione**
6. Per i soli approvati: esegui pr-email-finder → email redazionale
7. Compila file output

## Output

File unico dopo validazione: `nuovi_giornali_[REGIONE]_[DATA].csv`

```
regione,giornale,dominio,big_small,prompt,mail_redazionale,fonte,note
Veneto,Verona Sera,veronasera.it,,contatti https://veronasera.it,redazione@veronasera.it,quotidiani.net,
```

Colonne: `regione` | `giornale` | `dominio` | `big_small` (vuoto) | `prompt` | `mail_redazionale` | `fonte` | `note`

## QA Gates
- [ ] Nessun dominio già presente nel DB
- [ ] Gate umano eseguito prima di qualsiasi ricerca email
- [ ] big_small vuoto (non stimare)
- [ ] Mail redazionale o not_found per ogni approvato
- [ ] Fonte indicata (quotidiani.net / web search)
- [ ] Max 5 nuovi giornali per esecuzione
