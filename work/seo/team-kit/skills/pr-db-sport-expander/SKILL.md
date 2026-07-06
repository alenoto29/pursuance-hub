---
name: pr-db-sport-expander
description: Espande il DB giornalisti calcio per un evento specifico (es. finale Champions). Trova testate il cui focus primario è calcio o sport, esclusi grandi generalisti. Gate umano obbligatorio: prima consegna CSV candidati per verifica DR su Ahrefs, poi cerca giornalista giusto + email. Attivare quando si dice "espandi il DB calcio per [evento]".
---

# PR DB Sport Expander

## Gotchas
- **Sezione calcio ≠ testata sportiva.** MilanoFinanza (finanza), Fortune Italia (business), Zazoom (news aggregator), Il Primato Nazionale (politica) → scartati (mag 2026). Regola: sport/calcio deve essere tra le prime 3 voci del menu principale.
- **"Calcio finanza" nella query porta fuori target.** Usare query sport-first (vedi Regola 4).
- **Domini diversi, stessa testata.** calciomercato.it = calciomercato.com. Verificare gemelli prima di proporre.
- **Solo siti in lingua italiana.** football-italia.net (inglese), 90min.com/it (brand internazionale) → skip.

## Runtime Rules
1. `/caveman ultra` subito.
2. Leggi CSV → estrai `Domain Newspaper` → lista domini presenti.
3. **Blacklist** (skip immediato): corriere.it, repubblica.it, ilsole24ore.com, lastampa.it, ilmessaggero.it, ansa.it, sky.it, mediaset.it.
4. Ricerca (max 2 query web): `siti italiani specializzati calcio [evento]` + `testate sportive italiane [evento]`.
5. Per ogni candidato: dominio nel CSV → scarta.
6. **Filtro focus primario**: visita homepage → guarda menu. Se sport/calcio non è tra le prime 3 voci → scarta. Se 404/timeout → scarta senza mostrare.
7. **⛔ STOP — gate umano (fase 1):** consegna CSV candidati (vedi Output fase 1). Il team verifica DR su Ahrefs e torna con la lista approvata.
8. Per i soli approvati: **priorità = trovare il giornalista giusto per [evento]**, poi cercarne l'email.
   - Cerca articoli sulla testata che trattano [evento] → identifica byline/autore
   - Prova a trovare email personale dell'autore (sito personale, LinkedIn, pattern da altre testate nel DB)
   - Fallback: email redazionale (pagina contatti o pattern `redazione@[dominio]`)
   - Riporta nome giornalista anche se l'email non si trova

## Input
- CSV DB calcio (allegato)
- Evento (es. "finale Champions League 2026")

## Output fase 1 — pre-gate (CSV da dare al team per Ahrefs)
```
Nome,Dominio,Tipo,Note
Guerin Sportivo,https://www.guerinsportivo.it,Calcio + sport,La più antica rivista sportiva italiana
```
Colonne: `Nome` | `Dominio` (https://www. completo) | `Tipo` | `Note`

## Output fase 2 — post-approvazione
File: `nuovi_contatti_[EVENTO-SLUG]_[DATA].csv`
```
Newspaper Name,Newspaper Domain,Name,Surname,Email redazione,Email personale,Tipo,Note
Guerin Sportivo,https://www.guerinsportivo.it,Stefano,Olivari,posta@guerinsportivo.it,stefano@indiscreto.net,Personale (sito esterno),Editorialista principale Champions
```
Colonne: `Newspaper Name` | `Newspaper Domain` | `Name` | `Surname` | `Email redazione` | `Email personale` | `Tipo` | `Note`
- `Name`/`Surname`: obbligatori anche senza email — il nome del giornalista giusto è già un risultato
- `Email redazione`: redazione@, info@ o pattern equivalente. Vuoto se non trovata.
- `Email personale`: Gmail, sito personale, @testata personale. Vuoto se non trovata.

## QA Gate
- [ ] Ogni riga ha almeno `Name` + `Surname` oppure `Email redazione`
