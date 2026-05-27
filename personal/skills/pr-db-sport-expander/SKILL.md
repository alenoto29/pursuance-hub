---
name: pr-db-sport-expander
description: Espande il DB giornalisti calcio per un evento specifico (es. finale Champions). Trova testate sport/sport-economia italiane non nel DB, DR > 25, esclusi grandi generalisti. Gate umano obbligatorio prima delle email. Attivare quando si dice "espandi il DB calcio per [evento]".
---

# PR DB Sport Expander

## Runtime Rules
1. `/caveman ultra` subito.
2. Leggi CSV → estrai `Domain Newspaper` → lista domini presenti.
3. **Blacklist** (skip immediato): corriere.it, repubblica.it, ilsole24ore.com, lastampa.it, ilmessaggero.it, ansa.it, sky.it, mediaset.it.
4. Ricerca (max 2 query web): `giornali italiani calcio finanza [evento]` + `testate sportive italiane economia sport`.
5. Per ogni candidato: DR < 25 → scarta; dominio nel CSV → scarta.
6. **⛔ STOP — gate umano:** tabella (nome, dominio, DR stimato, tipo). Aspetta ok prima di procedere.
7. Per i soli approvati (max 8): cerca email in ordine decrescente di valore — Gmail/email personale > @testata > redazione generica. Fonti: pagina contatti → firma autori articoli su [evento] → pattern da altri della stessa testata nel DB. Se nulla: `not_found` + motivo.

## Input
- CSV DB calcio (allegato)
- Evento (es. "finale Champions League 2026")

## Output
File: `nuovi_contatti_[EVENTO-SLUG]_[DATA].csv`
Colonne: `Newspaper Name` | `Domain Newspaper` | `DR` | `Name` | `Surname` | `Email` | `Tipo` | `Note`

## QA Gate
- [ ] Ogni riga approvata ha email o `not_found` + motivo