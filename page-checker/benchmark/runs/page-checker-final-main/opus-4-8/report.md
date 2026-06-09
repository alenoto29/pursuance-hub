# Page Checker — Opus 4.8 (run completo, 5 pillar + fact-check web)

**URL:** https://www.papernest.it/luce-gas/business/lenergia/
**Data:** 2026-06-09
**Modello:** claude-opus-4-8 (sessione Claude Code, WebSearch/WebFetch attivi)

---

**[MEDIO]** Anchor "Infopoint di Lenergia" punta al target sbagliato — internal-linking — "Infopoint: sportello virtuale Lenergia" — l'Infopoint reale di Lenergia è `infopoint.lenergia.eu` (✓ esistente), ma l'anchor linka a `/luce-gas/bolletta/gas/contestazione/` (pagina papernest sulla contestazione bolletta gas): destinazione fuorviante rispetto al testo. Fix: linkare alla pagina contatti Lenergia o rimuovere il link, non a "contestazione gas".

**[MEDIO]** Stesso URL riusato per due anchor diversi — internal-linking — "Area clienti" / "Infopoint" — sia "inviare segnalazioni scritte" sia "Infopoint di Lenergia" puntano a `/luce-gas/bolletta/gas/contestazione/`: due anchor semanticamente distinti verso lo stesso target, uno dei due è improprio. Fix: differenziare i target.

**[MEDIO]** Anchor "riattivazione del contatore" → /subentro-contatore/ deceptive — internal-linking — "Che servizi ti offre Lenergia?" — overlap anchor↔fingerprint target ~0 (subentro ≠ generica riattivazione). Fix: anchor "subentro del contatore" o target su riattivazione.

**[MEDIO]** Anchor generici "Leggi l'articolo" ×3 + "contattaci" — internal-linking — "Articoli correlati" / "portale agenti" — "Leggi l'articolo" identico per Etra/Astea/Amgas; "contattaci" → /reclami/ vago. Fix: anchor descrittivi ("Contatti Etra Energia", "Offerte Astea Energia", "Recensioni Amgas Bari"; "modulo reclami").

**[MEDIO]** Salto gerarchia H2→H4 — struttura/ai-spam — "Il portale agenti: cosa è e a cosa serve" — "Gestione della clientela", "Invio di proposte", "Monitoraggio" sono H4 diretti sotto H2, senza H3. Fix: convertire in H3 o elenco puntato.

**[BASSO]** Spazi prima della punteggiatura — italiano — "Che servizi…" / "Area clienti" — "voltura delle utenze ,", "riattivazione del contatore ,", "in autonomia ;": spazio prima di virgola/punto e virgola. Fix: rimuovere gli spazi.

**[BASSO]** Concordanza "incluso" — italiano — "Infopoint: sportello virtuale" — "fornire dati e informazioni … incluso su:" introduce un elenco plurale; meglio "inclusi". Fix: uniformare concordanza.

**[BASSO]** Emoji nelle heading — ai-spam — "🔍 Simula la tua bolletta", "⚡ Le offerte consigliate", "📈 Confronto costo annuale" — emoji in H3/H4 (riconducibili al box CTA Papernest; segnalazione marginale). Fix: rimuovere emoji dalle heading se non parte del blocco CTA.

---

Confermati da fonte primaria (note, non finding): sede principale a Terni e segmento clienti (domestici, PMI, enti pubblici) — Lenergia S.p.A. fondata a Terni nel 2010 (lenergia.eu, LinkedIn); l'Infopoint esiste realmente (infopoint.lenergia.eu / lenergia.eu/infopoint). Mobile UX ok (516 parole, nessuna tabella problematica).

`0 critici | 5 medi | 3 bassi — Verdetto: Fix necessari`

Fonti: [lenergia.eu](https://www.lenergia.eu/) · [lenergia.eu/infopoint](https://www.lenergia.eu/infopoint-informazioni-lenergia/) · [linkedin.com/company/lenergiaspa](https://it.linkedin.com/company/lenergiaspa)
