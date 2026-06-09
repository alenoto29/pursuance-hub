# Page Checker (split-audit) — report unito
**URL:** https://www.papernest.it/luce-gas/business/lenergia/  
**Data:** 2026-06-09  
**Pipeline:** Stage A (Ollama, 4 pillar text-only) + Stage B (Opus/Sonnet, fact-check web)

---

## Findings — Fact-check (Stage B · Opus/Sonnet)

**[NOTA]** Nessun errore fattuale negativo sulla pagina (overview fornitore, pochi claim hard). Confermati da fonte primaria: sede principale a Terni e segmento clienti (domestici, PMI, enti pubblici) — Lenergia S.p.A. fondata a Terni nel 2010 (lenergia.eu, LinkedIn); l'Infopoint esiste realmente (infopoint.lenergia.eu). Nessun numero/prezzo da verificare in pagina.

Fonti: [lenergia.eu](https://www.lenergia.eu/) · [lenergia.eu/infopoint](https://www.lenergia.eu/infopoint-informazioni-lenergia/) · [linkedin.com/company/lenergiaspa](https://it.linkedin.com/company/lenergiaspa)

## Findings — Italiano / AI-Spam / Internal-link / Mobile (Stage A · Ollama)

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

`4 critici | 6 medi | 2 bassi — Verdetto: Da revisionare ✗`
