=== FINDINGS ===
- **[MEDIO]** Registro misto tu/impersonale — ITALIANO — Sez. FAQ — "quando si cambia fornitore o si attiva" vs registro tu — Unificare in seconda persona: "quando cambi fornitore o attivi".
- **[BASSO]** Spaziatura punteggiatura — ITALIANO — Varie — "documenti .", "Engie ,", "ARERA ." — Rimuovere lo spazio prima di virgola e punto.
- **[MEDIO]** Ripetizione lessicale — ITALIANO — Sez. Documenti — "Dati anagrafici del nuovo intestatario... e email del nuovo intestatario" — Sostituire il secondo con "e la sua email".
- **[MEDIO]** Incoerenza numerica — ITALIANO — Intro vs Sez. Costi — Intro cita "48,88€", la tabella sotto cita totale "€ 73,88 - € 78,88" — Chiarire la composizione del costo o uniformare i dati.
- **[MEDIO]** H1 troppo lungo — AI/SPAM — H1 — 82 caratteri (limite 80ch) — Accorciare, es: "Engie voltura: guida a costi, tempi e documenti".
- **[BASSO]** H2 troppo corto — AI/SPAM — H2 "FAQ" — 3 caratteri (<15ch) — Espandere, es: "Domande frequenti sulla voltura Engie".
- **[MEDIO]** Near-duplicate heading — AI/SPAM — H2 vs H3 — "Come fare la voltura con Engie?" (H3) condivide le prime 5 parole con l'H2 omonimo — Riscrivere H3, es: "Procedura per la voltura Engie".
- **[MEDIO]** AI filler phrase — AI/SPAM — Sez. Voltura mortis causa — "è importante considerare che" — Eliminare la frase riempitiva, andare diretti al concetto.
- **[CRITICO]** Anchor self-referencing — INTERNAL LINKING — Introduzione — 4 link ("Procedura", "Documenti", "Costi", "Tempistiche") puntano all'URL della pagina stessa senza fragment — Aggiungere #anchor di sezione o rimuovere i link in-body.
- **[MEDIO]** Anchor generico — INTERNAL LINKING — Sez. Procedura e Tariffe — "Scopri ora la classifica", "Leggi l'articolo" (x3) — Sostituire con anchor descrittivi: "offerte luce mercato libero", "disdire il contratto Engie", "recensioni Engie".
---
2 critici | 6 medi | 2 bassi — Verdetto: Sufficiente, necessita correzioni di coerenza, ridondanza AI e fix strutturali ai link.

=== CLAIMS ===
```json
[
  {"tipo":"telefono", "valore":"800.900.700", "sezione":"Introduzione", "contesto":"Puoi contattare il numero verde Engie 800.900.700"},
  {"tipo":"telefono", "valore":"800.422.422", "sezione":"Come fare la voltura con Engie? Procedura e contatti", "contesto":"chiama il numero 800.422.422 da un telefono fisso"},
  {"tipo":"telefono", "valore":"+39 02.395688", "sezione":"Come fare la voltura con Engie? Procedura e contatti", "contesto":"o +39 02.395688 da un telefono cellulare"},
  {"tipo":"orario", "valore":"Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00", "sezione":"Introduzione", "contesto":"Servizio senza costo aggiuntivo: dal Lunedì al Venerdì dalle 9:00 alle 20:00"},
  {"tipo":"prezzo", "valore":"48,88€ (IVA esclusa)", "sezione":"Introduzione", "contesto":"I costi per la voltura di energia elettrica e gas sono generalmente circa 48,88€ (IVA esclusa)"},
  {"tipo":"prezzo", "valore":"€ 23,00", "sezione":"Quanto costa la voltura con Engie?", "contesto":"Quota fissa per prestazioni commerciali (IVA esclusa) € 23,00"},
  {"tipo":"prezzo", "valore":"€ 25,88", "sezione":"Quanto costa la voltura con Engie?", "contesto":"Contributo per oneri amministrativi - Elettricità (IVA esclusa) € 25,88"},
  {"tipo":"prezzo", "valore":"Circa € 25,00 - € 30,00", "sezione":"Quanto costa la voltura con Engie?", "contesto":"Contributo per oneri amministrativi - Gas (IVA esclusa) Circa € 25,00 - € 30,00"},
  {"tipo":"prezzo", "valore":"€ 73,88 - € 78,88", "sezione":"Quanto costa la voltura con Engie?", "contesto":"Costo complessivo € 73,88 - € 78,88"},
  {"tipo":"prezzo", "valore":"PUN + 0,0075 €/kWh | 8 €/mese", "sezione":"Con quale tariffa di Engie puoi effettuare la voltura?", "contesto":"Energia VedoChiaro PUN + 0,0075 €/kWh | 8 €/mese"},
  {"tipo":"data", "valore":"5 e i 10 giorni lavorativi", "sezione":"Introduzione", "contesto":"I tempi di attivazione sono generalmente tra i 5 e i 10 giorni lavorativi"},
  {"tipo":"data", "valore":"2 giorni lavorativi", "sezione":"Qual è il tempo necessario per eseguire la voltura con Engie?", "contesto":"Verifica della documentazione 2 giorni lavorativi"},
  {"tipo":"data", "valore":"7 giorni lavorativi", "sezione":"Qual è il tempo necessario per eseguire la voltura con Engie?", "contesto":"Tempo complessivo stimato 7 giorni lavorativi"},
  {"tipo":"dato_aziendale", "valore":"Papernest è partner diretto di Engie", "sezione":"Introduzione", "contesto":"Annuncio: Papernest è partner diretto di Engie."},
  {"tipo":"dato_aziendale", "valore":"4,8/5 su Trustpilot", "sezione":"Introduzione", "contesto":"Annuncio: Papernest è partner diretto di Engie. 4,8/5 su Trustpilot"},
  {"tipo":"norma", "valore":"Autorità di Regolazione per Energia, Reti e Ambiente (ARERA)", "sezione":"Quanto costa la voltura con Engie?", "contesto":"comportano dei costi stabiliti dall'Autorità di Regolazione per Energia, Reti e Ambiente (ARERA)"},
  {"tipo":"comparativo", "valore":"soluzione più conveniente per questo mese", "sezione":"Con quale tariffa di Engie puoi effettuare la voltura?", "contesto":"la soluzione più conveniente per questo mese è Energia VedoChiaro"},
  {"tipo":"comparativo", "valore":"scelta vantaggiosa", "sezione":"Con quale tariffa di Engie puoi effettuare la voltura?", "contesto":"rendendola una scelta vantaggiosa per chi sta cambiando residenza"}
]
```