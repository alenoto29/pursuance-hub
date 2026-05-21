**[CRITICO]** Numero dall'estero errato — pagina dice `+39 02.444.141`, ma il numero internazionale dedicato è `+39 02 8967 4181` (fonte: Selectra, TagliaBolletta, Contatti-Energia). Il numero riportato è il cellulare italiano con prefisso internazionale, non un numero estero dedicato. — Fix: sostituire con `+39 02 8967 4181` o chiarire che +39 02.444.141 funziona anche da estero ma non è il numero dedicato.

**[CRITICO]** WhatsApp mancante — pagina non menziona il canale WhatsApp ufficiale (334 508 8552), confermato da eniplenitude.com e multipli aggregatori. Canale significativo per utenti mobili. — Fix: aggiungere sezione WhatsApp con numero 334 508 8552 e link wa.me/393345088552.

**[CRITICO]** Fax mancante — pagina non riporta il fax 02 210 710 00, presente nell'informativa privacy ufficiale eniplenitude.com e in multipli aggregatori. — Fix: aggiungere fax 02 210 710 00 nella tabella contatti.

**[MEDIO]** Numero autolettura dedicato mancante — pagina dice "chiama i numeri principali" per autolettura, ma non menziona il numero dedicato 800 999 800 (servizio automatico, h6-24). Numero verificato su eniplenitude.com/autolettura-bot. — Fix: aggiungere 800 999 800 con orari 6:00-24:00.

**[MEDIO]** Orari autolettura imprecisi — sezione autolettura dice "tutti i giorni dalle 6 alle 24" riferito al servizio principale, ma il servizio principale (800 900 700) è Lun-Sab 8-20. Gli orari 6-24 si applicano al numero dedicato 800 999 800, non ai numeri principali. — Fix: associare orari 6-24 esclusivamente a 800 999 800.

**[MEDIO]** Email servizio clienti mancante — pagina non menziona servizioclienti@eniplenitude.com (email non-PEC per assistenza), né il form online eniplenitude.com/scrivici. Fonte: eniplenitude.com e aggregatori. — Fix: aggiungere email e link al form contatti nella tabella.

**[MEDIO]** Anchor relevance bassa su 5/6 link in-body — overlap fingerprint < 0.30 per: "servizio per l'autolettura" (0.00), "richiedere la rateizzazione" (0.00), "area clienti" (0.22), "stato delle tue fatture" (0.00), "entrerai in contatto è E-Distribuzione" (0.00). Solo "voltura a Eni Plenitude" raggiunge 0.30. — Fix: riscrivere anchor con keyword target (es. "autolettura Eni Plenitude", "rateizzazione bolletta Eni Plenitude", "area clienti Eni Plenitude", "bolletta Eni Plenitude", "numero verde E-Distribuzione").

**[MEDIO]** Link in-body insufficienti — 6 link interni in-body (esclusi header/footer/breadcrumb/esterni), target ≥10. Mancano almeno 4 link. — Fix: aggiungere link a recensioni, offerte, subentro, reclami dal pool.

**[MEDIO]** Gulpease fuori target (3/3 campioni) — campioni a 54.8, 49.8, 48.5 (target 55-70). Frasi troppo lunghe e parole complesse. — Fix: accorciare frasi media 20+ parole, semplificare lessico.

**[MEDIO]** PEC prescrizione — pagina riporta `clienti@pec.eniplenitude.com` (corretto), ma non specifica che è esclusivamente per istanza di prescrizione consumi, non per reclami generici. Fonte: eniplenitude.com/info/diritti-consumatore/istanza-di-prescrizione-consumi. — Fix: etichettare PEC come "PEC Istanza di Prescrizione Consumi".

**[BASSO]** H2 troppo lunga — "Quando conviene chiamare il centralino per trovare subito un operatore disponibile?" (83ch) e "Esiste un numero verde per inviare una segnalazione o riportare un guasto a Eni Plenitude?" (90ch) superano 80ch. Score_headings.py flag spam_score 15 per entrambe. — Fix: accorciare a "Quando chiamare il centralino?" e "Segnalazioni e guasti: chi contattare?".

**[BASSO]** H2 query-like — 3 H2 iniziano con "Come/Quando/Esiste": pattern AI-filler (ai_score +5 each). Non critico ma cumulativamente rilevabile. — Fix: riformulare almeno 2 in forma affermativa.

**[BASSO]** "Gli altri contatti: PEC, area clienti, app" — colon_ai_structure (ai_score +20). Struttura tipica AI. — Fix: riformulare es "PEC, area clienti e app di Eni Plenitude".

**[BASSO]** Mobile UX — tabella orari (6x8 celle "Ottimale/Moderata/Dubbia/Chiuso") risk overflow su mobile senza scroll wrapper. — Fix: aggiungere wrapper con overflow-x: auto o convertire in lista accordion.

**[BASSO]** Numero verde estero seconda interpretazione — `+39 02.444.141` funziona da estero come cellulare italiano, ma fonti secondarie elencano anche `+39 02 8967 4181` per autolettura da estero. Pagina non distingue. — Fix: aggiungere nota esplicita su numeri da estero.

**[BASSO]** PEC generica mancante — pagina non menziona `eniplenitude@pec.eniplenitude.com` (PEC societaria per comunicazioni non-cliente). Fonte: aggregatori. — Fix: aggiungere se rilevante per il target (business/legale).

---
4 critici | 5 medi | 6 bassi — Verdetto: Fix necessari ⚠

Fonti: [Eni Plenitude Contatti Ufficiali](https://eniplenitude.com/contatti) · [Eni Plenitude Telefonate Sospette](https://eniplenitude.com/info/telefonate-sospette) · [Eni Plenitude Prescrizione Consumi](http://www.eniplenitude.com/info/diritti-consumatore/istanza-di-prescrizione-consumi) · [Selectra Contatti](https://selectra.net/energia/fornitori/eni/numero) · [TagliaBolletta](https://taglialabolletta.it/energia/eni-plenitude-numero-verde) · [PuntiEnergia](https://puntienergia.com/fornitori/eni/servizio-clienti) · [Luce-Gas.it](https://luce-gas.it/fornitori/eni/numero-servizio-clienti) · [Contatti-Energia.it](https://www.contatti-energia.it/numero-verde/eni-plenitude/)