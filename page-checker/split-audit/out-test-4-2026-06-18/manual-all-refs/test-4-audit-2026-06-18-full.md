# Page Checker — test-4 — report completo

**URL:** https://www.papernest.it/luce-gas/test-4/  
**Data:** 2026-06-18  
**Modalità:** `page-checker/split-audit` con reference complete (`--refs all`)  
**Verdetto:** `2 critici | 7 medi | 3 bassi — Da revisionare`

---

## Findings — Fact-check

**[MEDIO]** Sede operativa attribuita a Triggiano — fact-check — sezione "Chi e il fornitore? A chi si rivolge?" — la pagina dice "sede legale e operativa a Triggiano", ma la fonte ufficiale indica sede legale a Triggiano e sedi operative a Modugno e Bari — correggere in "sede legale a Triggiano, sedi operative a Modugno e Bari". Fonte: https://www.energiacomune.com/contatti/

**[MEDIO]** Condizioni Luce Zero/Gas Zero incomplete e senza validità — fact-check — sezione "Le offerte luce e gas di Energia Comune" — la pagina parla di "dettagli" e di spread/quota fissa ma non riporta i valori ufficiali né la scadenza; le fonti ufficiali indicano Luce Zero PUN + 0,033000 €/kWh, 17,00 €/POD/mese, attivabile entro 30/06/2026, e Gas Zero PSV + 0,210000 €/Smc, 17,00 €/PDR/mese, attivabile entro 30/06/2026 — aggiungere valori, IVA/imposte escluse e data di validità oppure rimuovere "dettagli". Fonti: https://www.energiacomune.com/offerte-luce/ · https://www.energiacomune.com/offerte-gas/

**[MEDIO]** Condizioni di pagamento Gas Zero imprecise — fact-check — sezione "Le offerte luce e gas di Energia Comune" — la nota dice "Offerta valida con SDD e bolletta via mail", mentre la pagina ufficiale Gas Zero indica pagamento tramite SDD, carta o PagoPA e bolletta solo via mail — aggiornare la nota con tutte le modalità ufficiali. Fonte: https://www.energiacomune.com/offerte-gas/

**[MEDIO]** Funzioni app/area clienti non tutte confermate — fact-check — sezione "L'ecosistema digitale: area clienti e app" — Google Play conferma gestione utenze e pagamento bollette, App Store conferma pagamento bollette e autoletture, ma non ho trovato fonte primaria per modifica autonoma di dati anagrafici, recapiti e preferenze sui metodi di pagamento — ridurre il claim alle funzioni confermate o aggiungere fonte ufficiale. Fonti: https://play.google.com/store/apps/details?id=com.energiacomune.venus · https://apps.apple.com/it/app/energia-comune/id1626829984

**[MEDIO]** Finestra autolettura 20-25 non confermata — fact-check — sezione "FAQ" — la guida ufficiale alla bolletta conferma la presenza di un'area autolettura, ma non conferma il consiglio di comunicarla tra il 20 e il 25 di ogni mese — aggiungere fonte primaria o togliere la finestra temporale. Fonte: https://www.energiacomune.com/guida-alla-bolletta/

**[BASSO]** Contatti citati ma non esplicitati — fact-check — sezione "Assistenza, reclami e il ruolo dell'EnergyTeller" — la pagina rimanda genericamente a "indirizzi e-mail, la pec ed il numero verde" senza riportare i recapiti; la fonte ufficiale indica telefono 080 222 74 04, fax 080 212 17 77, WhatsApp 080 919 82 22, email servizioclienti@energiacomune.com e PEC clienti.energiacomune@legalmail.it — inserire i contatti verificati o linkare una sezione contatti funzionante. Fonte: https://www.energiacomune.com/supporto/reclami-e-richieste-di-informazioni/

---

## Findings — Italiano / AI-Spam / Internal Linking / Mobile

**[CRITICO]** Link interno rotto a pagina numero verde Energia Comune — Internal linking — sezione "Assistenza, reclami e il ruolo dell'EnergyTeller" — anchor "numero verde" punta a `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/energia-comune/numero-verde/`, che restituisce HTTP 404 e non esiste in `link_pool.json` — creare la pagina nel pool o rimuovere/sostituire il link.

**[CRITICO]** Target interni fuori dal link pool — Internal linking — link in-body — 5 URL non risultano in `link_pool.json`: `prezzo-variabile/`, `energia-comune/numero-verde/`, `free-luce-gas/`, `unicoge/`, `/reclami/` — aggiornare il pool o sostituire con target canonici presenti.

**[MEDIO]** Anchor fuorviante verso Coop — Internal linking — sezione "Altri fornitori luce e gas:" — anchor "Accendi Luce e gas" punta alla pagina `coop-luce-e-gas/`, con mismatch semantico tra anchor e destinazione — correggere anchor o URL.

**[MEDIO]** H1 con marker di test — AI/Spam heading — H1 — "Test_ Tutto su Energia Comune: informazioni utili e offerte" espone `Test_` in pagina pubblica e attiva pattern title-case/colon structure — rimuovere il marker e usare un H1 editoriale pulito.

**[BASSO]** Emoji in heading del tool — AI/Spam heading — H3/H4 sotto "L'ecosistema digitale" — "🔍 Simula la tua bolletta luce e gas", "⚡ Le offerte consigliate per te", "📈 Confronto costo annuale" usano emoji in heading indicizzabili — spostare le emoji fuori dagli heading o usare label testuali.

**[BASSO]** Refusi e spaziatura italiana — Italiano — più sezioni — spazi prima della punteggiatura ("business .", "Ecom S.p.A. ,", "utenti :"), "bolleta", "sopratutto", "pec" minuscolo, "Brand" in maiuscolo inglese — correggere refusi e normalizzare punteggiatura/registro.

---

## Claims Estratti

```json
[
  {
    "tipo": "dato_aziendale",
    "valore": "Energia Comune (Ecom S.p.A.) e un fornitore attivo nel mercato libero italiano",
    "sezione": "Introduzione",
    "contesto": "offre soluzioni luce e gas per clienti domestici e business"
  },
  {
    "tipo": "dato_aziendale",
    "valore": "sede legale e operativa a Triggiano (Bari)",
    "sezione": "Chi e il fornitore? A chi si rivolge?",
    "contesto": "Ecom S.p.A. e la societa che opera attraverso il marchio Energia Comune"
  },
  {
    "tipo": "prezzo",
    "valore": "Luce Zero e Gas Zero, tariffe indicizzate con spread e quota fissa mensile",
    "sezione": "Le offerte luce e gas di Energia Comune (tariffe indicizzate)",
    "contesto": "Ecco i dettagli delle due tariffe di punta per i clienti domestici"
  },
  {
    "tipo": "norma",
    "valore": "offerte PLACET standardizzate nelle condizioni contrattuali",
    "sezione": "Le offerte luce e gas di Energia Comune (tariffe indicizzate)",
    "contesto": "per conformita normativa, regole ARERA"
  },
  {
    "tipo": "procedura",
    "valore": "switch sempre gratuito, senza interruzione e senza intervento tecnico sui contatori",
    "sezione": "Come passare ad Energia Comune da un altro fornitore",
    "contesto": "passaggio al mercato libero con Ecom S.p.A."
  },
  {
    "tipo": "app",
    "valore": "area riservata e app permettono monitoraggio utenze, autolettura, fatture, dati anagrafici, recapiti e metodi di pagamento",
    "sezione": "L'ecosistema digitale: area clienti e app",
    "contesto": "funzionalita principali a disposizione"
  },
  {
    "tipo": "dato_aziendale",
    "valore": "bolletta riprogettata con scontrino dell'Energia, QR code e grafico ultimi 18 mesi",
    "sezione": "Guida alla bolletta: come leggerla e pagarla",
    "contesto": "struttura della bolletta Energia Comune"
  },
  {
    "tipo": "contatto",
    "valore": "indirizzi e-mail, PEC e numero verde",
    "sezione": "Assistenza, reclami e il ruolo dell'EnergyTeller",
    "contesto": "punti di riferimento per operazioni amministrative, segnalazioni, chiarimenti o reclami"
  },
  {
    "tipo": "procedura",
    "valore": "autolettura consigliabile tra il 20 e il 25 di ogni mese",
    "sezione": "FAQ",
    "contesto": "per avere fatture sempre allineate ai consumi reali"
  }
]
```

---

## Fonti Consultate

- https://www.energiacomune.com/
- https://www.energiacomune.com/contatti/
- https://www.energiacomune.com/offerte-luce/
- https://www.energiacomune.com/offerte-gas/
- https://www.energiacomune.com/supporto/
- https://www.energiacomune.com/supporto/reclami-e-richieste-di-informazioni/
- https://www.energiacomune.com/guida-alla-bolletta/
- https://play.google.com/store/apps/details?id=com.energiacomune.venus
- https://apps.apple.com/it/app/energia-comune/id1626829984

---

## Note Run

HTML scaricato:

`page-checker/scratch/test-4-2026-06-18.html`

JSON estratto:

`page-checker/scratch/test-4-2026-06-18.extract.json`

Tentativi automatici Stage A con `--refs all`:

- `glm-5.1:cloud` -> HTTP 502 Bad Gateway
- `minimax-m3:cloud` -> HTTP 502 Bad Gateway
- `kimi-k2.6:cloud` -> HTTP 502 Bad Gateway

Ogni tentativo automatico ha generato un `prompt.txt` completo da circa 98k token stimati:

- `page-checker/split-audit/out-test-4-2026-06-18/glm-5.1-cloud/prompt.txt`
- `page-checker/split-audit/out-test-4-2026-06-18/minimax-m3-cloud/prompt.txt`
- `page-checker/split-audit/out-test-4-2026-06-18/kimi-k2.6-cloud/prompt.txt`

Reference usate nel completamento manuale:

- `spam-ai-detection.md`
- `internal-linking-rules.md`
- `italian-patterns.md`
- `verifica-claims.md`
- `italian-exemplars.md`
- `link_pool.json`

Estrazione locale:

- 19 heading
- 9 sezioni
- 13 link interni in-body
- 909 parole

Check aggiuntivi:

- Gulpease sui paragrafi estratti: 57.2, target 55-70, OK
- Link status per URL assenti dal pool: 1 vero 404 (`energia-comune/numero-verde/`), 4 HTTP 200 ma assenti da `link_pool.json`

---

## Riepilogo Finale

`2 critici | 7 medi | 3 bassi — Verdetto: Da revisionare`
