# Page Checker (split-audit) — report unito
**URL:** https://www.papernest.it/luce-gas/test-4/  
**Data:** 2026-06-18  
**Pipeline:** Stage A (Ollama, 4 pillar text-only) + Stage B (Opus/Sonnet, fact-check web)

---

## Findings — Fact-check (Stage B · Opus/Sonnet)

**[MEDIO]** Sede operativa attribuita a Triggiano — fact-check — sezione "Chi e il fornitore? A chi si rivolge?" — la pagina dice "sede legale e operativa a Triggiano", ma la fonte ufficiale indica sede legale a Triggiano e sedi operative a Modugno e Bari — correggere in "sede legale a Triggiano, sedi operative a Modugno e Bari". Fonte: https://www.energiacomune.com/contatti/
**[MEDIO]** Condizioni Luce Zero/Gas Zero incomplete e senza validita — fact-check — sezione "Le offerte luce e gas di Energia Comune" — la pagina parla di "dettagli" e di spread/quota fissa ma non riporta i valori ufficiali ne la scadenza; le fonti ufficiali indicano Luce Zero PUN + 0,033000 €/kWh, 17,00 €/POD/mese, attivabile entro 30/06/2026, e Gas Zero PSV + 0,210000 €/Smc, 17,00 €/PDR/mese, attivabile entro 30/06/2026 — aggiungere valori, IVA/imposte escluse e data di validita oppure rimuovere "dettagli". Fonti: https://www.energiacomune.com/offerte-luce/ · https://www.energiacomune.com/offerte-gas/
**[MEDIO]** Condizioni di pagamento Gas Zero imprecise — fact-check — sezione "Le offerte luce e gas di Energia Comune" — la nota dice "Offerta valida con SDD e bolletta via mail", mentre la pagina ufficiale Gas Zero indica pagamento tramite SDD, carta o PagoPA e bolletta solo via mail — aggiornare la nota con tutte le modalita ufficiali. Fonte: https://www.energiacomune.com/offerte-gas/
**[MEDIO]** Funzioni app/area clienti non tutte confermate — fact-check — sezione "L'ecosistema digitale: area clienti e app" — Google Play conferma gestione utenze e pagamento bollette, App Store conferma pagamento bollette e autoletture, ma non ho trovato fonte primaria per modifica autonoma di dati anagrafici, recapiti e preferenze sui metodi di pagamento — ridurre il claim alle funzioni confermate o aggiungere fonte ufficiale. Fonti: https://play.google.com/store/apps/details?id=com.energiacomune.venus · https://apps.apple.com/it/app/energia-comune/id1626829984
**[MEDIO]** Finestra autolettura 20-25 non confermata — fact-check — sezione "FAQ" — la guida ufficiale alla bolletta conferma la presenza di un'area autolettura, ma non conferma il consiglio di comunicarla tra il 20 e il 25 di ogni mese — aggiungere fonte primaria o togliere la finestra temporale. Fonte: https://www.energiacomune.com/guida-alla-bolletta/
**[BASSO]** Contatti citati ma non esplicitati — fact-check — sezione "Assistenza, reclami e il ruolo dell'EnergyTeller" — la pagina rimanda genericamente a "indirizzi e-mail, la pec ed il numero verde" senza riportare i recapiti; la fonte ufficiale indica telefono 080 222 74 04, fax 080 212 17 77, WhatsApp 080 919 82 22, email servizioclienti@energiacomune.com e PEC clienti.energiacomune@legalmail.it — inserire i contatti verificati o linkare una sezione contatti funzionante. Fonte: https://www.energiacomune.com/supporto/reclami-e-richieste-di-informazioni/

Fonti consultate: https://www.energiacomune.com/ · https://www.energiacomune.com/contatti/ · https://www.energiacomune.com/offerte-luce/ · https://www.energiacomune.com/offerte-gas/ · https://www.energiacomune.com/supporto/ · https://www.energiacomune.com/supporto/reclami-e-richieste-di-informazioni/ · https://www.energiacomune.com/guida-alla-bolletta/ · https://play.google.com/store/apps/details?id=com.energiacomune.venus · https://apps.apple.com/it/app/energia-comune/id1626829984

## Findings — Italiano / AI-Spam / Internal-link / Mobile (Stage A · Ollama)

**[CRITICO]** Link interno rotto a pagina numero verde Energia Comune — Internal linking — sezione "Assistenza, reclami e il ruolo dell'EnergyTeller" — anchor "numero verde" punta a `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/energia-comune/numero-verde/`, che restituisce HTTP 404 e non esiste in `link_pool.json` — creare la pagina nel pool o rimuovere/sostituire il link.
**[CRITICO]** Target interni fuori dal link pool — Internal linking — link in-body — 5 URL non risultano in `link_pool.json`: `prezzo-variabile/`, `energia-comune/numero-verde/`, `free-luce-gas/`, `unicoge/`, `/reclami/` — aggiornare il pool o sostituire con target canonici presenti.
**[MEDIO]** Anchor fuorviante verso Coop — Internal linking — sezione "Altri fornitori luce e gas:" — anchor "Accendi Luce e gas" punta alla pagina `coop-luce-e-gas/`, con mismatch semantico tra anchor e destinazione — correggere anchor o URL.
**[MEDIO]** H1 con marker di test — AI/Spam heading — H1 — "Test_ Tutto su Energia Comune: informazioni utili e offerte" espone `Test_` in pagina pubblica e attiva pattern title-case/colon structure — rimuovere il marker e usare un H1 editoriale pulito.
**[BASSO]** Emoji in heading del tool — AI/Spam heading — H3/H4 sotto "L'ecosistema digitale" — "🔍 Simula la tua bolletta luce e gas", "⚡ Le offerte consigliate per te", "📈 Confronto costo annuale" usano emoji in heading indicizzabili — spostare le emoji fuori dagli heading o usare label testuali.
**[BASSO]** Refusi e spaziatura italiana — Italiano — più sezioni — spazi prima della punteggiatura ("business .", "Ecom S.p.A. ,", "utenti :"), "bolleta", "sopratutto", "pec" minuscolo, "Brand" in maiuscolo inglese — correggere refusi e normalizzare punteggiatura/registro.

---

`2 critici | 7 medi | 3 bassi — Verdetto: Da revisionare ✗`
