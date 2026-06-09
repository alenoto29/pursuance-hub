# Page Checker — Opus 4.8 (run completo, 5 pillar + fact-check web)

**URL:** https://www.papernest.it/luce-gas/business/lenergia/numero-verde-contatti-assistenza/
**Data:** 2026-06-09
**Modello:** claude-opus-4-8 (sessione Claude Code, WebSearch/WebFetch attivi)

---

**[CRITICO]** Numeri di guasto territoriali presentati come universali — fact-check — "Chi chiamare in caso di guasto?" — `800.055.330` (✓ TDE/ASM Terni, solo rete elettrica del territorio di Terni) e `800.900.999` (✓ Umbria Distribuzione Gas, solo Terni) sono confermati ma validi SOLO nella zona servita; Lenergia vende a livello nazionale → un cliente fuori territorio chiamerebbe il distributore sbagliato in emergenza. Fonti: asmtde.it, umbriadistribuzionegas.it. Fix: anteporre "solo se la tua fornitura è nel territorio servito da TDE / Umbria Distribuzione Gas" e rendere primario l'invito a usare il distributore in bolletta.

**[MEDIO]** `0744.817.176` etichettato "numero da mobile" — fact-check — Contatti principali — è il telefono FISSO della sede di Terni (prefisso 0744); lenergia.eu invita a diffidare di numeri diversi da 0744. Definirlo "mobile" è errato. Fix: "telefono sede (rete fissa)".

**[MEDIO]** Durata conciliazione "30-90 giorni" imprecisa — fact-check — "Quali sono i moduli utili?" — ARERA/Acquirente Unico: media ~60 gg, termine massimo 90 gg, proroga fino a +60 gg nei casi complessi; "media di 30-90" confonde media e termine massimo. Fonti: arera.it, sportelloperilconsumatore.it. Fix: "di norma entro 60 giorni, massimo 90 (prorogabili di 60 nei casi complessi)".

**[MEDIO]** Menu IVR Lenergia 1-5 non confermato da fonte primaria — fact-check — "Supporto telefonico" — opzioni (1 assistenza, 2 morosità, 3 legale, 4 commerciale, 5 riascolto) non pubblicate su lenergia.eu / supporto.lenergia.eu (unconfirmed). Fix: verificare con chiamata o rimuovere l'elenco.

**[MEDIO]** Anchor deceptive verso target non corrispondenti — internal-linking — varie sezioni — "riattivazione del contatore" → /subentro-contatore/, "storico delle fatture" → /bolletta/, "servizio di conciliazione" → /sportello-del-consumatore/: overlap fingerprint anchor↔target ~0 in tutti e tre i casi. Fix: allineare anchor al target (es. "subentro contatore", "guida alla bolletta", "Sportello del Consumatore ARERA").

**[MEDIO]** H2 "Che operazioni è possibile effettuare attraverso l'area clienti e l'app ufficiale?" sopra soglia — ai-spam — heading area clienti — 81-86 caratteri (oltre 80), struttura domanda-lunga AI-like. Fix: "Operazioni disponibili in area clienti e app".

**[MEDIO]** Salto gerarchia H2→H4 — italiano/struttura — sezione area clienti — "Bollette", "Pagamenti", "Autolettura", "Consumi" sono H4 diretti sotto un H2, senza H3. Fix: convertire in H3 o in elenco puntato.

**[MEDIO]** Anchor generico "Leggi l'articolo" ripetuto 3× + "contattaci" — internal-linking — "Chi chiamare in caso di guasto?" / articoli correlati — anchor non descrittivi. Fix: anchor specifici ("Contatti Umbria Energy", "Assistenza Amgas Bari", "Supporto Etra Energia"; "modulo reclami").

**[BASSO]** Refusi diffusi — italiano — varie sezioni — "uffciale" (→ufficiale), "segnaliazioni" (→segnalazioni), "qualsasi" (→qualsiasi), spazi prima di punteggiatura. Fix: correzione ortografica e pulizia spazi.

**[BASSO]** Concordanza "incluso" — italiano — area clienti — "molte operazioni, incluso:" introduce una lista plurale; meglio "incluse". Fix: uniformare concordanza.

**[BASSO]** H2 "FAQ" 3 caratteri — ai-spam — fine pagina — sotto soglia 15 caratteri. Fix: "Domande frequenti su Lenergia".

**[BASSO]** Anchor "Comunicare i dati di lettura" → /contatore/luce/ (generico) — internal-linking — area clienti — overlap debole con target specifico autolettura. Fix: puntare a /contatore/luce/lettura/.

**[BASSO]** Leggibilità sotto target in 2 campioni su 3 — italiano/Gulpease — area clienti (48,1) e moduli/conciliazione (44,1); target 55-70. Fix: spezzare periodi lunghi, ridurre nominalizzazioni.

---

Confermati da fonte primaria (note, non finding): `800.736.330` numero verde, email `servizioclienti@lenergia.eu` / `info@lenergia.eu`, PEC `lenergiaspa@pec.it`, indirizzo `Strada di Cardeto, 61 — 05100 Terni (TR)` (lenergia.eu/contattaci); `803.500` E-Distribuzione guasti 24/7 (e-distribuzione.it); tabelle contatti/orari con wrapper responsive (mobile UX ok).

`1 critico | 7 medi | 5 bassi — Verdetto: Da revisionare`

Fonti: [lenergia.eu/contattaci](https://www.lenergia.eu/contattaci) · [e-distribuzione.it](https://www.e-distribuzione.it/numero-verde-assistenza-clienti.html) · [asmtde.it](https://www.asmtde.it/index.php/contatti/) · [umbriadistribuzionegas.it](https://www.umbriadistribuzionegas.it/sicurezza/pronto-intervento/) · [arera.it](https://www.arera.it/consumatori/conciliazione) · [sportelloperilconsumatore.it](https://www.sportelloperilconsumatore.it/lo-sportello/i-servizi/servizio-conciliazione)
