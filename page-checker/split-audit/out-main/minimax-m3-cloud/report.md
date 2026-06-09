# Page Checker (split-audit) — report unito
**URL:** https://www.papernest.it/luce-gas/business/lenergia/  
**Data:** 2026-06-09  
**Pipeline:** Stage A (Ollama, 4 pillar text-only) + Stage B (Opus/Sonnet, fact-check web)

---

## Findings — Fact-check (Stage B · Opus/Sonnet)

**[NOTA]** Nessun errore fattuale negativo sulla pagina (overview fornitore, pochi claim hard). Confermati da fonte primaria: sede principale a Terni e segmento clienti (domestici, PMI, enti pubblici) — Lenergia S.p.A. fondata a Terni nel 2010 (lenergia.eu, LinkedIn); l'Infopoint esiste realmente (infopoint.lenergia.eu). Nessun numero/prezzo da verificare in pagina.

Fonti: [lenergia.eu](https://www.lenergia.eu/) · [lenergia.eu/infopoint](https://www.lenergia.eu/infopoint-informazioni-lenergia/) · [linkedin.com/company/lenergiaspa](https://it.linkedin.com/company/lenergiaspa)

## Findings — Italiano / AI-Spam / Internal-link / Mobile (Stage A · Ollama)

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

`4 critici | 6 medi | 6 bassi — Verdetto: Da revisionare ✗`
