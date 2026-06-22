=== FINDINGS ===
**[MEDIO]** "ed il Sabato" — Italian (ortografia) — Introduzione e sezione "Con quale tariffa...": "dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00" — "ed" davanti a "il" non corretto; sostituire con "e il Sabato".
**[MEDIO]** "si debba intestare le bollette" — Italian (concordanza) — Sezione "Quando è opportuno...": "si debba intestare le bollette a un erede" — il "si" passivante richiede il plurale "si debbano intestare le bollette" o riformulare in "si debba procedere all'intestazione delle bollette".
**[MEDIO]** Deviazione tematica — Italian (coerenza topica) — H2 "Con quale tariffa di Engie puoi effettuare la voltura?" include H3 "Altre informazioni su Engie" con link a disdetta, recensioni, offerte, non attinenti alla voltura; spostare in sezione separata o rimuovere.
**[MEDIO]** H3 duplica H2 — AI/Spam (near-duplicate) — FAQ: H3 "Come fare la voltura con Engie?" ripete le prime 5 parole dell'H2 "Come fare la voltura con Engie? Procedura e contatti"; modificare l'H3 in "Passaggi per la voltura" o accorpare.
**[MEDIO]** Link auto-referenziali — Internal Linking — Introduzione: anchor "Procedura e contatti", "Documenti", "Costi", "Tempistiche" puntano alla stessa URL /voltura/; sostituire con link a pagine pertinenti (es. /voltura-contatore/, /costo-voltura/) o rimuovere.
**[MEDIO]** Anchor generici — Internal Linking — Sezioni "Come fare la voltura..." e "Con quale tariffa...": "Scopri ora la classifica" e 3 occorrenze di "Leggi l'articolo" sono anchor generici; usare anchor descrittive come "Classifica offerte luce mercato libero", "Guida disdetta Engie", "Recensioni Engie", "Confronto offerte Engie".
**[MEDIO]** Link pertinenti insufficienti — Internal Linking — Intera pagina: solo 8 link interni con anchor pertinente (soglia minima 10); aggiungere almeno 2 link, ad esempio: sotto H2 "Quanto costa la voltura con Engie?", linkare "ARERA" a /glossario/arera/; sotto H2 "Con quale tariffa...", linkare "PUN" a /glossario/pun/.
**[BASSO]** Spazio prima di punteggiatura — Italian (ortografia) — Molteplici punti: "documenti .", "Engie ,", "decesso :", "voltura .", "fornitore .", "richiesti ,", "lavorativi ,", "contratto :", "Engie :", "dati richiesti :", "indirizzo ," — rimuovere lo spazio prima del segno di punteggiatura.
**[BASSO]** Spazio dopo apostrofo — Italian (ortografia) — Sezioni "Quanto costa..." e "Qual è il tempo...": "dall' Autorità", "dall' ARERA" — unire: "dall'Autorità", "dall'ARERA".
**[BASSO]** "info" residuo — Italian (typo) — Fine sezione "Come fare la voltura...": "info" isolato — rimuovere.
**[BASSO]** Maiuscole giorni — Italian (maiuscole) — Introduzione e sezione tariffa: "Lunedì", "Venerdì", "Sabato" — usare minuscole: "lunedì", "venerdì", "sabato".
**[BASSO]** Tono iperbolico — Italian (tono) — Introduzione e sezione tariffa: "alla velocità della luce" — sostituire con "rapidamente" o "in modo semplice".
**[BASSO]** Tono colloquiale — Italian (tono) — Sezione "Come fare la voltura...": "Guarda che prezzi" — riformulare in "Scopri le tariffe" o "Confronta i prezzi".
---
0 critici | 7 medi | 5 bassi — Verdetto: necessarie correzioni medie (punteggiatura, coerenza, linking)

=== CLAIMS ===
```json
[
  {"tipo":"telefono","valore":"800.900.700","sezione":"Introduzione","contesto":"puoi contattare il numero verde Engie 800.900.700 o fare la richiesta online"},
  {"tipo":"telefono","valore":"800.422.422","sezione":"Come fare la voltura con Engie? Procedura e contatti","contesto":"chiama il numero 800.422.422 da un telefono fisso"},
  {"tipo":"telefono","valore":"+39 02.395688","sezione":"Come fare la voltura con Engie? Procedura e contatti","contesto":"o +39 02.395688 da un telefono cellulare per avviare la richiesta di voltura"},
  {"tipo":"orario","valore":"dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00","sezione":"Introduzione","contesto":"Servizio senza costo aggiuntivo: dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00"},
  {"tipo":"orario","valore":"dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00","sezione":"Con quale tariffa di Engie puoi effettuare la voltura?","contesto":"Servizio senza costo aggiuntivo: dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00"},
  {"tipo":"prezzo","valore":"48,88€ (IVA esclusa)","sezione":"Introduzione","contesto":"I costi per la voltura di energia elettrica e gas sono generalmente circa 48,88€ (IVA esclusa)"},
  {"tipo":"prezzo","valore":"€ 23,00 (IVA esclusa)","sezione":"Quanto costa la voltura con Engie?","contesto":"Quota fissa per prestazioni commerciali (IVA esclusa) € 23,00"},
  {"tipo":"prezzo","valore":"€ 25,88 (IVA esclusa)","sezione":"Quanto costa la voltura con Engie?","contesto":"Contributo per oneri amministrativi - Elettricità (IVA esclusa) € 25,88"},
  {"tipo":"prezzo","valore":"Circa € 25,00 - € 30,00 (IVA esclusa)","sezione":"Quanto costa la voltura con Engie?","contesto":"Contributo per oneri amministrativi - Gas (IVA esclusa) Circa € 25,00 - € 30,00"},
  {"tipo":"prezzo","valore":"€ 73,88 - € 78,88","sezione":"Quanto costa la voltura con Engie?","contesto":"Costo complessivo € 73,88 - € 78,88"},
  {"tipo":"prezzo","valore":"PUN + 0,0075 €/kWh | 8 €/mese","sezione":"Con quale tariffa di Engie puoi effettuare la voltura?","contesto":"Energia VedoChiaro ... PUN + 0,0075 €/kWh | 8 €/mese"},
  {"tipo":"norma","valore":"ARERA (Autorità di Regolazione per Energia, Reti e Ambiente)","sezione":"Quanto costa la voltura con Engie?","contesto":"costi stabiliti dall' Autorità di Regolazione per Energia, Reti e Ambiente (ARERA)"},
  {"tipo":"norma","valore":"ARERA","sezione":"Qual è il tempo necessario per eseguire la voltura con Engie?","contesto":"Le tempistiche sono stabilite dall' ARERA"},
  {"tipo":"comparativo","valore":"la soluzione più conveniente per questo mese è Energia VedoChiaro","sezione":"Con quale tariffa di Engie puoi effettuare la voltura?","contesto":"Se stai traslocando ... la soluzione più conveniente per questo mese è Energia VedoChiaro"},
  {"tipo":"dato_aziendale","valore":"Papernest è partner diretto di Engie","sezione":"Introduzione","contesto":"Annuncio: Papernest è partner diretto di Engie. 4,8/5 su Trustpilot"},
  {"tipo":"dato_aziendale","valore":"4,8/5 su Trustpilot","sezione":"Introduzione","contesto":"Annuncio: Papernest è partner diretto di Engie. 4,8/5 su Trustpilot"}
]
```