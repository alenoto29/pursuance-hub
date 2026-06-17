---
name: pr-email-finder
description: Trova la mail redazionale dei giornali Small nel DB Comuni che non hanno ancora un'email (col H vuota). Accetta in input una regione o una città. Per la regione filtra per col A; per la città cerca con grep quali giornali coprono quella città (col B o nome nel dominio). Output: CSV pronto da incollare nel DB. Usa caveman mode. Attivare quando Diego dice "cercami le mail di [regione/città]" e fornisce il CSV del DB Comuni.
---

# PR Email Finder

## Gotchas
- **Molti siti hanno /contatti che restituisce 404**: prova homepage (footer) prima di fare web search.
- **Email direttore ≠ redazione**: `direttore@` o `info@` accettabili come fallback — segnalare in nota.
- **Test su subset prima del batch completo**: al primo uso su una regione, processa max 5-7 siti per validare.

## Runtime Rules
1. `/caveman ultra` subito.
2. **Se input = regione**: `grep -i "[regione]" file.csv` → righe con col A match + Small + col H vuota.
3. **Se input = città**: `grep -i "[città]" file.csv` → righe con città in col B, col D o dominio + Small + col H vuota.
4. Per ogni sito: visita pagina contatti (URL da col G). Se 404: prova homepage.
5. Prendi SOLO mail sezione "Redazione". Ignora: pubblicità, commerciale, tecnico, amministrazione, ufficio stampa.
6. Se nessuna mail: 1 web search `redazione@[dominio] OR info@[dominio]`. Se ancora nulla: `not_found` + motivo breve.
7. Non cercare mail personali — è compito di un'altra skill.
8. Output solo CSV, nessun commento.

## Input
- CSV DB Comuni → [DB Comuni Google Sheet](https://docs.google.com/spreadsheets/d/1ZXjZUhx9kT3BFNmG_ajo4WX3QK0458egtH1qInBQlHs) (File → Scarica → CSV)
- Nome regione (es. "Piemonte") **oppure** città (es. "Torino")

## Output
File: `email_finder_[INPUT]_[DATA].csv`
```
dominio,mail_trovata,tipo,note
cuneocronaca.it,redazione@cuneocronaca.it,redazionale,
gazzettadasti.it,,not_found,404 su contatti e homepage
```

## QA Gate
- [ ] Ogni riga ha `dominio` + `mail_trovata` o `not_found` + motivo
