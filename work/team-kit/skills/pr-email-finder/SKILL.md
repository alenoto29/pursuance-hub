---
name: pr-email-finder
description: Trova la mail redazionale dei giornali Small nel DB Comuni che non hanno ancora un'email (col H vuota). Accetta in input una regione o una città. Per la regione filtra per col A; per la città cerca con grep quali giornali coprono quella città (col B o nome nel dominio). Output: CSV pronto da incollare nel DB. Usa caveman mode. Attivare quando Diego dice "cercami le mail di [regione/città]" e fornisce il CSV del DB Comuni.
---

# PR Email Finder

## Intent
Trovare la mail **redazionale** per ogni giornale Small con col H vuota. Input = regione o città. Output = CSV da incollare.

## Gotchas
- **Test su subset prima di mandare in produzione**: al primo uso su una regione, processa max 5-7 siti per validare, poi lancia il batch completo.
- **Molti siti hanno /contatti che restituisce 404**: la homepage spesso contiene l'email nel footer — se /contatti 404, prova homepage prima di scalare a web search.
- **Email direttore ≠ redazione**: alcuni siti espongono solo `direttore@` o `info@`. Accettabili come fallback, segnalare in nota.

## Runtime Rules
1. Attiva caveman mode subito (`/caveman ultra`).
2. **Se input = regione**: `grep -i "[regione]" file.csv` → righe con col A match + Small + col H vuota.
3. **Se input = città**: `grep -i "[città]" file.csv` → righe dove il nome città appare (col B, col D o nome dominio) + Small + col H vuota.
4. Per ogni sito filtrato: visita SOLO la pagina contatti (URL da col G). Se 404: prova homepage.
5. Prendi SOLO mail sezione "Redazione". Ignora: pubblicità, commerciale, tecnico, amministrazione, ufficio stampa.
6. Se nessuna mail trovata: 1 web search `redazione@[dominio] OR info@[dominio]` (max 1 query per sito). Se ancora nulla: `not_found` + motivo breve.
7. Non cercare mail personali — è compito di un'altra skill.
8. Output solo CSV, nessun commento aggiuntivo.

## Input
- CSV DB Comuni → scarica da [DB Comuni Google Sheet](https://docs.google.com/spreadsheets/d/1ZXjZUhx9kT3BFNmG_ajo4WX3QK0458egtH1qInBQlHs) (File → Scarica → CSV)
- Nome regione (es. "Piemonte") **oppure** nome città (es. "Torino")

## Workflow
1. Caveman on
2. Grep CSV per regione o città → lista siti da processare
3. Per ogni sito: contatti → estrai mail redazionale → se 404 homepage → se nulla web search
4. Compila CSV output

## Output

File: `email_finder_[INPUT]_[DATA].csv`

```
dominio,mail_trovata,tipo,note
cuneocronaca.it,redazione@cuneocronaca.it,redazionale,
gazzettadasti.it,,not_found,404 su contatti e homepage
```

Colonne: `dominio` | `mail_trovata` | `tipo` (redazionale / not_found) | `note`

## QA Gates
- [ ] Nessuna mail di pubblicità/tecnico/amministrazione nell'output
- [ ] Ogni riga ha dominio + status (mail o not_found)
- [ ] Motivo presente per ogni not_found
- [ ] Solo siti Small con col H originariamente vuota
