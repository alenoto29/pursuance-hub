=== FINDINGS ===
**[CRITICO]** Anchor deceptivo "Infopoint di Lenergia" — internal-linking — H2 "Infopoint: sportello virtuale Lenergia" — "Infopoint di Lenergia" punta a /luce-gas/bolletta/gas/contestazione/ (overlap 0/2, target parla di contestazione bolletta, non di Infopoint) — Sostituire con link effettivo alla pagina Infopoint Lenergia o rimuovere.
**[CRITICO]** Anchor deceptivo "riattivazione del contatore" — internal-linking — H2 "Che servizi ti offre Lenergia?" — anchor tokens [riattivazione, contatore] vs fingerprint target [subentro, cos, richiede, documenti, costi, tempistiche] = overlap 0.00 — Cambiare anchor in "subentro" o "riattivare il contatore con subentro" per coerenza con la pagina target.
**[CRITICO]** Link broken "contatti Lenergia" — internal-linking — H2 "Chi devi contattare e attraverso quali canali?" — href /luce-gas/business/lenergia/numero-verde-contatti-assistenza/ non presente nel link_pool — Creare la pagina di destinazione o puntare a una pagina contatti esistente nel pool.
**[CRITICO]** Link broken "contattaci" — internal-linking — H2 "Il portale agenti: cosa è e a cosa serve" — href https://www.papernest.it/reclami/ non presente nel link_pool — Sostituire con una URL interna valida (es. modulo reclami reale) o rimuovere.
**[MEDIO]** Anchor mismatch "inviare segnalazioni scritte" — internal-linking — H2 "Area clienti e app mobile" — anchor [inviare, segnalazioni, scritte] vs fingerprint target [rivolgersi, contestare, bolletta, reclamo, efficace] = 0/3 — Riformulare anchor in "contestare una bolletta" oppure cambiare target a una pagina su segnalazioni/reclami coerente.
**[MEDIO]** Anchor generico "Leggi l'articolo" (1/3) — internal-linking — H3 "Articoli correlati" → /luce-gas/fornitori-energia-elettrica/etra-energia/ — anchor decontestualizzato — Sostituire con anchor descrittivo es. "Etra Energia: offerte e contatti".
**[MEDIO]** Anchor generico "Leggi l'articolo" (2/3) — internal-linking — H3 "Articoli correlati" → /luce-gas/fornitori-energia-elettrica/astea-energia/ — anchor decontestualizzato — Sostituire con anchor descrittivo es. "Astea Energia: offerte e opinioni".
**[MEDIO]** Anchor generico "Leggi l'articolo" (3/3) — internal-linking — H3 "Articoli correlati" → /luce-gas/fornitori-energia-elettrica/amgas-bari/ — anchor decontestualizzato — Sostituire con anchor descrittivo es. "Amgas Bari: offerte e contatti".
**[MEDIO]** Anchor generico "contattaci" — internal-linking — H2 "Il portale agenti" — anchor vago associato a link broken — Sostituire con anchor specifico del target reale.
**[MEDIO]** Salto gerarchico H2→H4 — italiano — sotto H2 "Il portale agenti: cosa è e a cosa serve" compaiono direttamente H4 "Gestione della clientela", "Invio di proposte", "Monitoraggio" senza H3 intermedio — Promuovere i tre H4 a H3 oppure inserire un H3 introduttivo alla sotto-sezione.
**[BASSO]** "cosa è" invece di "cos'è" — italiano — H2 "Il portale agenti: cosa è e a cosa serve" — errore grammaticale: l'elisione è obbligatoria — Correggere in "cos'è" o "che cos'è".
**[BASSO]** "ed istituzioni" — italiano — Introduzione — "ed" si usa solo davanti alla stessa vocale "e"+"e", qui la vocale cambia ("e"+"i") — Correggere in "e istituzioni".
**[BASSO]** Spazio prima di virgola "utenze ," — italiano — H2 "Che servizi ti offre Lenergia?" — refuso tipografico — Rimuovere lo spazio.
**[BASSO]** Spazio prima di virgola "contatore ," — italiano — H2 "Che servizi ti offre Lenergia?" — refuso tipografico — Rimuovere lo spazio.
**[BASSO]** Spazio prima di punto e virgola "autonomia ;" — italiano — H2 "Area clienti e app mobile" — refuso tipografico — Rimuovere lo spazio.
**[BASSO]** Anchor debole "voltura delle utenze" — internal-linking — H2 "Che servizi ti offre Lenergia?" — overlap anchor [voltura, utenze] vs fingerprint target = 1/2 = 0.50 (Weak) — Sostituire utenze con "voltura contatore" per match ≥0.60.
---
4 critici | 6 medi | 6 bassi — Verdetto: riscrittura necessaria (link broken + anchor deceptivi multipli + gerarchia heading); fixare prima della pubblicazione.

=== CLAIMS ===
```json
[
  {"tipo":"telefono","valore":"800.736.330","sezione":"Chi devi contattare e attraverso quali canali?","contesto":"Numero verde 800.736.330"},
  {"tipo":"email","valore":"servizioclienti@lenergia.eu","sezione":"Chi devi contattare e attraverso quali canali?","contesto":"E-mail assistenza servizioclienti@lenergia.eu"},
  {"tipo":"email","valore":"info@lenergia.eu","sezione":"Chi devi contattare e attraverso quali canali?","contesto":"E-mail informazioni generali info@lenergia.eu"},
  {"tipo":"pec","valore":"lenergiaspa@pec.it","sezione":"Chi devi contattare e attraverso quali canali?","contesto":"PEC lenergiaspa@pec.it"},
  {"tipo":"telefono","valore":"0744.817.232","sezione":"Chi devi contattare e attraverso quali canali?","contesto":"FAX 0744.817.232"},
  {"tipo":"indirizzo","valore":"sede principale a Terni","sezione":"Introduzione","contesto":"Lenergia S.p.A. è un fornitore di energia elettrica e gas con sede principale a Terni"},
  {"tipo":"dato_aziendale","valore":"Lenergia S.p.A.","sezione":"Introduzione","contesto":"Lenergia S.p.A. è un fornitore di energia elettrica e gas"},
  {"tipo":"dato_aziendale","valore":"mercato libero","sezione":"Introduzione","contesto":"L'azienda opera nel mercato libero"},
  {"tipo":"orario","valore":"Lunedì-Venerdì 9:00-20:00; Sabato 9:00-17:00","sezione":"Introduzione","contesto":"Servizio senza costo aggiuntivo: dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00"},
  {"tipo":"comparativo","valore":"4,8/5 su Trustpilot","sezione":"Introduzione","contesto":"Papernest non è partner di Lenergia. 4,8/5 su Trustpilot"}
]
```