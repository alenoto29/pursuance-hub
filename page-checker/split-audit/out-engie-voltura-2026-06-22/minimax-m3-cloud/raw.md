=== FINDINGS ===
- **[BASSO]** Spazio extra dopo elisione in "dall' Autorità" — ITALIANO — sezione "Quanto costa la voltura con Engie?" — "dall' Autorità di Regolazione..." → "dall'Autorità"
- **[BASSO]** Spazio prima del punto fermo in 4 occorrenze ("documenti .", "lavorativi .", "(ARERA) .", "voltura .") — ITALIANO — introduzione + sezioni costi/tempi — rimuovere lo spazio prima del punto
- **[BASSO]** Terminologia incoerente per documenti successione: "Certificato di eredità" e "Attestato di successione" presentati come documenti distinti — ITALIANO — sezione "I dati e i documenti richiesti" — uniformare (es. "dichiarazione di successione" + "certificato di morte/eredità")
- **[BASSO]** H2 "FAQ" — 3 caratteri, sotto soglia minima 15ch — AI/SPAM HEADING — fine pagina — riscrivere es. "Domande frequenti sulla voltura Engie"
- **[MEDIO]** Anchor generico "Leggi l'articolo" ripetuto 3 volte (link a /disdetta-contratto/, /recensioni/, /offerte/) — INTERNAL LINKING — sezione "Con quale tariffa di Engie" (blocco H3/H4 correlate) — sostituire con anchor descrittivi: "come disdire il contratto Engie", "recensioni Engie dei clienti", "offerte Engie luce e gas"
- **[MEDIO]** Anchor "Scopri ora la classifica" — contiene filler "Scopri" e overlap fingerprint ~0 col target /offerte-luce-piu-convenienti-mercato-libero/ — INTERNAL LINKING — sezione "Come fare la voltura con Engie? Procedura e contatti" (blocco "info") — anchor descrittivo es. "offerte luce più convenienti del mercato libero"
- **[BASSO]** Anchor "Engie" troppo sottile (solo brand, 1 token) verso /engie/ — INTERNAL LINKING — sezione "Come fare la voltura con Engie?" (blocco "info") — anchor più descrittivo es. "scheda fornitore Engie"

---
0 critici | 2 medi | 5 bassi — Verdetto: pagina editorialmente accettabile, no blocker. Interventi prioritari: riscrivere i 3 anchor generici (impatto SEO interno + UX) e sanare i 3 refusi tipografici/ortografici prima della prossima review editoriale.

=== CLAIMS ===
```json
[
  {"tipo":"telefono","valore":"800.900.700","sezione":"Introduzione","contesto":"puoi contattare il numero verde Engie 800.900.700 o fare la richiesta online in modo rapido e conveniente"},
  {"tipo":"telefono","valore":"800.422.422","sezione":"Come fare la voltura con Engie? Procedura e contatti","contesto":"chiama il numero 800.422.422 da un telefono fisso o +39 02.395688 da un telefono cellulare per avviare la richiesta di voltura"},
  {"tipo":"telefono","valore":"+39 02.395688","sezione":"Come fare la voltura con Engie? Procedura e contatti","contesto":"800.422.422 da un telefono fisso o +39 02.395688 da un telefono cellulare per avviare la richiesta di voltura"},
  {"tipo":"prezzo","valore":"48,88€ (IVA esclusa)","sezione":"Introduzione","contesto":"I costi per la voltura di energia elettrica e gas sono generalmente circa 48,88€ (IVA esclusa)"},
  {"tipo":"prezzo","valore":"€ 23,00","sezione":"Quanto costa la voltura con Engie?","contesto":"Quota fissa per prestazioni commerciali (IVA esclusa) € 23,00"},
  {"tipo":"prezzo","valore":"€ 25,88","sezione":"Quanto costa la voltura con Engie?","contesto":"Contributo per oneri amministrativi - Elettricità (IVA esclusa) € 25,88"},
  {"tipo":"prezzo","valore":"Circa € 25,00 - € 30,00","sezione":"Quanto costa la voltura con Engie?","contesto":"Contributo per oneri amministrativi - Gas (IVA esclusa) Circa € 25,00 - € 30,00"},
  {"tipo":"prezzo","valore":"€ 73,88 - € 78,88","sezione":"Quanto costa la voltura con Engie?","contesto":"Costo complessivo € 73,88 - € 78,88"},
  {"tipo":"prezzo","valore":"PUN + 0,0075 €/kWh","sezione":"Con quale tariffa di Engie puoi effettuare la voltura?","contesto":"Energia VedoChiaro... PUN + 0,0075 €/kWh | 8 €/mese"},
  {"tipo":"prezzo","valore":"8 €/mese","sezione":"Con quale tariffa di Engie puoi effettuare la voltura?","contesto":"Energia VedoChiaro... PUN + 0,0075 €/kWh | 8 €/mese"},
  {"tipo":"data","valore":"tra i 5 e i 10 giorni lavorativi","sezione":"Introduzione","contesto":"I tempi di attivazione sono generalmente tra i 5 e i 10 giorni lavorativi"},
  {"tipo":"data","valore":"2 giorni lavorativi","sezione":"Qual è il tempo necessario per eseguire la voltura con Engie?","contesto":"Verifica della documentazione 2 giorni lavorativi"},
  {"tipo":"data","valore":"2 giorni lavorativi","sezione":"Qual è il tempo necessario per eseguire la voltura con Engie?","contesto":"Registrazione della voltura 2 giorni lavorativi"},
  {"tipo":"data","valore":"4 giorni lavorativi","sezione":"Qual è il tempo necessario per eseguire la voltura con Engie?","contesto":"Completamento dell'operazione 4 giorni lavorativi"},
  {"tipo":"data","valore":"7 giorni lavorativi","sezione":"Qual è il tempo necessario per eseguire la voltura con Engie?","contesto":"Tempo complessivo stimato 7 giorni lavorativi"},
  {"tipo":"data","valore":"tra i 5 e i 10 giorni lavorativi","sezione":"FAQ","contesto":"Le tempistiche per la voltura con Engie variano generalmente tra i 5 e i 10 giorni lavorativi, a seconda della completezza della documentazione"},
  {"tipo":"norma","valore":"ARERA (Autorità di Regolazione per Energia, Reti e Ambiente)","sezione":"Quanto costa la voltura con Engie?","contesto":"La voltura con Engie comporta dei costi stabiliti dall'Autorità di Regolazione per Energia, Reti e Ambiente (ARERA)"},
  {"tipo":"norma","valore":"ARERA","sezione":"Qual è il tempo necessario per eseguire la voltura con Engie?","contesto":"Le tempistiche sono stabilite dall'ARERA (Autorità di Regolazione per Energia, Reti e Ambiente) e non variano a seconda del fornitore"},
  {"tipo":"comparativo","valore":"Energia VedoChiaro è la soluzione più conveniente per questo mese","sezione":"Con quale tariffa di Engie puoi effettuare la voltura?","contesto":"Se stai traslocando e desideri fare una voltura con cambio fornitore, attivando un'offerta con Engie, la soluzione più conveniente per questo mese è Energia VedoChiaro"}
]
```