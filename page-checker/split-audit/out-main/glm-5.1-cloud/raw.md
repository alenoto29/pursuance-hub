=== FINDINGS ===
**[CRITICO]** Infopoint link errato — Internal Linking — H2 "Infopoint: sportello virtuale Lenergia" — anchor "Infopoint di Lenergia" punta a `/bolletta/gas/contestazione/` invece della pagina Infopoint — fix: correggere href verso la reale pagina Infopoint di Lenergia o rimuovere link se inesistente
**[CRITICO]** Anchor deceptive: riattivazione→subentro — Internal Linking — H2 "Che servizi ti offre Lenergia?" — anchor "riattivazione del contatore" punta a pagina subentro (overlap fingerprint 0.00) — fix: cambiare anchor in "subentro del contatore" o puntare alla pagina riattivazione corretta
**[CRITICO]** Anchor deceptive: segnalazioni→contestazione — Internal Linking — H2 "Area clienti e app mobile" — anchor "inviare segnalazioni scritte" punta a pagina contestazione bolletta (overlap 0.00) — fix: rivedere il link per puntare alla reale pagina segnalazioni/reclami di Lenergia
**[CRITICO]** Anchor deceptive ×3: "Leggi l'articolo" — Internal Linking — H2 "Il portale agenti" — 3 anchor generiche "Leggi l'articolo" con overlap 0.00 verso pagine Etra/Astea/Amgas — fix: sostituire con anchor descrittive es. "Offerte e contatti Etra Energia", "Contatti Astea Energia", "Offerte Amgas Bari"
**[MEDIO]** Salto gerarchico H2→H4 — Italiano — H2 "Il portale agenti: cos'è e a cosa serve" seguito direttamente da H4 senza H3 — fix: inserire H3 intermedio o convertire gli H4 in H3
**[MEDIO]** "cosa è" invece di "cos'è" — Italiano — H2 "Il portale agenti: cosa è e a cosa serve" — elisione obbligatoria davanti a vocale mancante — fix: riscrivere come "cos'è"
**[MEDIO]** Anchor generica: "contattaci" — Internal Linking — H2 "Il portale agenti" — anchor "contattaci" generica e non descrittiva, href `/reclami/` non verificabile nel pool — fix: usare anchor descrittiva es. "contattaci per un reclamo"
**[MEDIO]** Anchor debole: voltura→pagina voltura generica — Internal Linking — H2 "Che servizi ti offre Lenergia?" — anchor "voltura delle utenze" punta a pagina voltura generica (overlap 0.50, weak) — fix: se esiste pagina voltura specifica per Lenergia, puntare a quella; altrimenti migliorare anchor
**[MEDIO]** Target duplicato: contestazione collegato 2 volte — Internal Linking — H2 "Area clienti" e H2 "Infopoint" — stessa pagina `/bolletta/gas/contestazione/` linkata con anchor diverse (inviare segnalazioni scritte, Infopoint di Lenergia) — fix: rimuovere il link errato Infopoint e verificare il primo
**[MEDIO]** Anchor deceptive: autolettura→lettura contatore — Internal Linking — H2 "Area clienti e app mobile" — anchor "comunicare l'autolettura" punta a pagina "Come leggere il contatore" (overlap fingerprint 0.00, pur con connessione semantica) — fix: puntare alla pagina autolettura specifica se esiste, o modificare anchor in "leggere il contatore"
**[BASSO]** H4 troppo corto: "Monitoraggio" — AI/Spam Heading — H4 sotto "Il portale agenti" — 13 caratteri (< 15ch soglia) — fix: espandere es. "Monitoraggio delle pratiche"
**[BASSO]** Registro misto tu/impersonale — Italiano — sezione "Il portale agenti" — uso impersonale "Si tratta di una piattaforma" mescolato con "tu" nel resto della pagina — fix: uniformare al registro tu: "Si tratta" → "È una piattaforma che ti permette di…"
---
1 critici | 6 medi | 2 bassi — Verdetto: Pagine con link ingannevoli verso sezioni sbagliate (Infopoint→contestazione) e anchor generiche/deceptive richiedono correzione urgente; problemi grammaticali e gerarchici da risolvere.

=== CLAIMS ===
```json
[
  {"tipo":"telefono","valore":"800.736.330","sezione":"Chi devi contattare e attraverso quali canali?","contesto":"Numero verde 800.736.330"},
  {"tipo":"email","valore":"servizioclienti@lenergia.eu","sezione":"Chi devi contattare e attraverso quali canali?","contesto":"E-mail assistenza servizioclienti@lenergia.eu"},
  {"tipo":"email","valore":"info@lenergia.eu","sezione":"Chi devi contattare e attraverso quali canali?","contesto":"E-mail informazioni generali info@lenergia.eu"},
  {"tipo":"pec","valore":"lenergiaspa@pec.it","sezione":"Chi devi contattare e attraverso quali canali?","contesto":"PEC lenergiaspa@pec.it"},
  {"tipo":"telefono","valore":"0744.817.232","sezione":"Chi devi contattare e attraverso quali canali?","contesto":"FAX 0744.817.232"},
  {"tipo":"dato_aziendale","valore":"Lenergia S.p.A.","sezione":"Introduzione","contesto":"Lenergia S.p.A. è un fornitore di energia elettrica e gas con sede principale a Terni"},
  {"tipo":"dato_aziendale","valore":"sede principale a Terni","sezione":"Introduzione","contesto":"Lenergia S.p.A. è un fornitore di energia elettrica e gas con sede principale a Terni"},
  {"tipo":"comparativo","valore":"Papernest non è partner di Lenergia","sezione":"Introduzione","contesto":"Annuncio: Papernest non è partner di Lenergia"},
  {"tipo":"orario","valore":"Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00","sezione":"Introduzione","contesto":"Servizio senza costo aggiuntivo: dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00"}
]
```