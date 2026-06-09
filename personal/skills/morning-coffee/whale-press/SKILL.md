---
name: whale-press
description: "Sub-skill morning-coffee: articoli stampa energia IT ultimi 2 giorni filtrati per opportunità outreach whale (link building off-page papernest.it). Output: lista articoli con fonte, data, angolo, fit whale."
---

# Whale Press — Articoli energia IT per outreach

Rassegna articoli recenti su energia in Italia (max 48h) valutati come opportunità per whale: editori IT che pubblicano su energia e potrebbero linkare papernest.it o accettare outreach.

## Intent
- Obiettivo: Alessandro identifica ogni mattina 2-4 articoli freschi su energia IT che aprono una finestra di outreach (pitch link, menzione, guest post)
- Ottimizza per: tempestività + fit whale — articolo fresco + editore già in DB whale o profilabile
- Sacrifica: depth analitica — qui serve segnale rapido, non analisi approfondita
- Successo: almeno 1 articolo con editore noto in whale dashboard e angolo papernest evidente
- Fallimento: articoli vecchi, editori irrilevanti, oppure PR aziendali senza valore editoriale

## Gotchas
- **Finestra stretta**: solo ultimi 2 giorni (48h). Articolo del 6 giugno NON passa se oggi è l'8
- **Non confondere con energy-press**: quella è competitive intelligence. Questa è: "questo editore ha scritto di energia → posso farglielo sapere / proporre link / fare outreach?"
- **Editori generici non valgono**: blog senza DR o senza storia di link esterni → scartare
- **Angolo papernest**: ogni articolo deve avere un hook plausibile per papernest.it (comparazione offerte, risparmio bollette, mercato libero, bonus ARERA, fornitore specifico)
- **Non inventare DR**: non citare numeri DR senza fonte. Dire "editore noto" o "editore da verificare in whale"

## Runtime Rules
1. **Finestra temporale hard**: max 48h dalla data odierna. Ogni voce con data esplicita. Se data non verificabile → scartare
2. **Fonti target**: QualEnergia, Sole 24 Ore (sez. energia), Corriere.it (economia/energia), Repubblica (economia), Legambiente blog, Greenews, Rinnovabili.it, Consumatori.it, Altroconsumo, SosTariffe blog, blog fornitori (evitare PR puri)
3. **Criteri fit whale**: (a) editore italiano con sezione energia o consumer, (b) articolo parla di bollette/offerte/risparmio/fornitore specifico/ARERA, (c) non è solo PR aziendale, (d) ha link esterni o sezione commenti/collaborazioni
4. **Max 4 voci**: qualità > quantità. Se non ci sono 4 articoli validi → 2-3 onesti meglio di 4 con filler
5. **No numeri inventati**: non citare DR, traffico, o dati whale senza fonte verificata
6. **Output compatto**: per ogni voce max 4 righe

## Workflow

### 1. Ricerca (WebSearch parallele, finestra 48h)
- `energia luce gas Italia articolo OR notizia` last 2 days
- `bollette energia risparmio offerte` site:qualenergia.it OR site:sole24ore.com OR site:corriere.it last 2 days
- `ARERA OR mercato libero energia news` last 2 days
- `fornitore energia offerta` (A2A OR Eni OR Enel OR Edison OR Sorgenia OR Octopus OR Hera OR Engie) last 2 days

### 2. Filtro whale-fit
Per ogni articolo trovato:
- Data ≤ 48h? → se no, scartare
- Editore ha profilo editoriale (non solo PR)? → se no, scartare
- Angolo connettibile a papernest.it (offerte, bollette, risparmio, fornitore)? → se no, scartare
- Già in DB whale (verifica con grep o a memoria se editore noto)? → segnalarlo

### 3. Composizione output
Per ogni voce selezionata: titolo + fonte + data + angolo papernest + flag whale.

## Output
```
🐋 Whale Press — energia IT (ultimi 2 giorni)

• **[Titolo articolo]** — [Fonte] ([data])
  [Di cosa parla in 1 riga]
  → Angolo papernest: [come si collega a offerte/bollette/risparmio]
  → Whale: [in DB / da prospettare / da verificare]

[2-4 voci, max 200 parole totali]
```

## QA Gates
- [ ] Ogni voce ha data ≤ 48h verificata
- [ ] Ogni editore ha un profilo editoriale plausibile (non solo PR)
- [ ] Ogni voce ha angolo papernest esplicito
- [ ] Nessun DR/dato whale inventato
- [ ] Se 0 articoli validi: 1 riga onesta "Niente di fresco oggi" senza filler
