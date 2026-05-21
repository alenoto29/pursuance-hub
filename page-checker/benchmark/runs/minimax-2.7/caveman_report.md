# Page Checker Report — minimax-2.7 — caveman mode

**Target:** https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/numero-verde-contatti-assistenza/
**Mode:** caveman ultra
**Date:** 2026-05-20

---

## 1. Fact Check

**[CRITICO]** Autolettura — H2 "I numeri verde" — claim "Per l'autolettura, chiama il numero verde 800.999.800" assente nella pagina ma servizio automatico h24 indicato solo nei numeri generali. Fonte search conferma 800.999.800 per autolettura, non in pagina. Fix: aggiungere numero autolettura dedicato alla sezione appropriata.

**[CRITICO]** Da cellulare — H2 "I numeri verde" — claim "Da cellulare chiama il 02.444.141, il costo dipende dal tuo piano tariffario". Numero confermato da search. MA la pagina non specifica se il numero funziona anche da rete mobile (e non solo da cellulare). Eni Plenitude B2B conferma 02.444.141 per clienti privati da mobile. Corretto.

**[MEDIO]** Orari autolettura — "tutti i giorni dalle 6 alle 24" non verificato da fonti primarie. Selectra/b2b.eniplenitude non confermano fascia oraria specifica. Fix: verificare con sito ufficiale e aggiungere data source.

**[BASSO]** PEC per prescrizione consumi — pagina claim "clienti@pec.eniplenitude.com" per prescrizione consumi. Web search riporta solo "servizio.clienti@pec.eniplenitude.com" (reclami). Dato potenzialmente obsoleto o errato. Fix: verificare su sito Eni Plenitude.

---

## 2. Italian Quality

**[BASSO]** Punto decimale inglese — sezione orari "dalle 8:00 alle 20:00" OK. Nessun "." in numeri decimali trovato. Testo pulito.

**[BASSO]** Gulpease — score campione 87.7 (target 55-70). Troppo facile = testo eccessivamente semplice per contenuto informativo. Non errore ma segnala registro basso.

---

## 3. AI/Spam Headings

**[MEDIO]** H2 "Esiste un numero verde per inviare una segnalazione o riportare un guasto a Eni Plenitude?" — 80 caratteri, 12 parole. Troppo lunga (>80ch). Query-like opener "Esiste un numero verde". Fix: "Numero verde per segnalazioni e guasti Eni Plenitude" (55ch).

**[MEDIO]** H2 "Come parlare con un operatore del servizio clienti?" — query-like starter. H2 con punto interrogativo + struttura domanda-retorica. AI filler pattern. Fix: "Come contattare un operatore Eni Plenitude" (no ?).

**[BASSO]** H2 "FAQ" — 4 caratteri. Troppo corta (<15ch). Strutturale povera.

**[BASSO]** Due H1 presenti — "Tutti i numeri di Eni Plenitude per voltura, autolettura e rateizzazione" e "Tutti i numeri di telefono di Eni Plenitude da cellulare e da fisso". Title duplication = potenziale keyword cannibalizzazione interna. Fix: consolidare in un solo H1.

---

## 4. Internal Linking

**[MEDIO]** Anchor debole — "servizio per l'autolettura" → /autolettura/ (match 0.00). Anchor non correlato al target. Fix: "autolettura del contatore" o "invio autolettura".

**[MEDIO]** Anchor debole — "richiedere la rateizzazione" → /bolletta/rateizzazione/ (match 0.00). Anchor non descrive il target. Fix: "rateizzazione della bolletta".

**[MEDIO]** Anchor debole — "stato delle tue fatture" → /bolletta/ (match 0.00). Anchor generico. Fix: "leggere la bolletta Eni Plenitude".

**[MEDIO]** Link count — 5 internal links in-body (低于 10). Nessun link sotto H2 "Come difendersi dalle truffe" verso risorse internal su truffe. Link esterni eniplenitude.com non contano per pool.

---

## 5. Mobile UX

**[BASSO]** Tabella numeri — tabella "Quando conviene chiamare" senza overflow-x wrapper. Rischio scroll orizzontale su mobile.

---

## Findings — Caveman

| # | Severity | Pillar | Location | Issue | Fix |
|---|----------|--------|----------|-------|-----|
| 1 | CRITICO | fact_check | H2 numeir verde | Autolettura: numero 800.999.800 non presente in pagina | Aggiungere numero dedicato |
| 2 | CRITICO | fact_check | H2 numeir verde | Da cellulare: indicazione costo "dipende dal piano tariffario" senza fonte | Rimuovere vaghezza o citare fonte |
| 3 | MEDIO | fact_check | Orari autolettura | Fascia 6-24h non confermata da fonti primarie | Aggiungere data source |
| 4 | MEDIO | italian_quality | Gulpease 87.7 | Testo troppo semplice (target 55-70) | Maggior complessità sintattica |
| 5 | MEDIO | ai_spam_headings | H2 "Esiste un numero verde..." | Troppo lunga (80ch > 80) | Accorciare a ≤80ch |
| 6 | MEDIO | ai_spam_headings | H2 "Come parlare..." | Query-like + ? retorico | Rimuovere ?, tono dichiarativo |
| 7 | MEDIO | internal_linking | Anchor "servizio autolettura" | Match 0.00 | Anchor più specifico |
| 8 | MEDIO | internal_linking | Anchor "richiedere rateizzazione" | Match 0.00 | Anchor descriva il target |
| 9 | MEDIO | internal_linking | Anchor "stato fatture" | Match 0.00 | "Leggere bolletta" più preciso |
| 10 | BASSO | fact_check | PEC prescrizione | Address non verificato su fonti ufficiali | Riferire a sito Eni Plenitude |
| 11 | BASSO | ai_spam_headings | H2 "FAQ" | Solo 4 caratteri | Espandere o rimuovere |
| 12 | BASSO | ai_spam_headings | Due H1 duplicati | Title cannibalizzazione interna | Consolidare in un H1 |
| 13 | BASSO | mobile_ux | Tabella orari | No overflow-x wrapper | Aggiungere CSS overflow |

---

## Summary

- 2 critici | 7 medi | 4 bassi
- Verdetto: **Fix necessari ⚠**

## Sources

- [Eni Plenitude B2B Contatti](https://b2b.eniplenitude.com/contatti)
- [Selectra — Numero verde Eni Plenitude](https://selectra.net/energia/fornitori/eni/numero)
- [Papernest — Autolettura Eni Plenitude](https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/autolettura/)