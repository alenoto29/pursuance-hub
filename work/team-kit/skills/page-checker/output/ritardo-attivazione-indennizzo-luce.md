# Page Check Report

**URL**: https://www.papernest.it/luce-gas/operazioni/attivazione-fornitura-luce-gas/ritardo-attivazione-indennizzo-luce/
**Data analisi**: 2026-04-21
**Link pool version**: `data/link_pool.json` modificato 2026-04-17 (4 giorni fa, OK entro 30 giorni)
**Verdetto**: **Fix necessari** ⚠

---

## Riepilogo

**2 critici | 7 medi | 6 bassi**

| Metrica | Valore |
|---|---|
| Score italiano | 3,5/5 |
| Gulpease media | 47,4 (OUT OF TARGET, banda `hard`) |
| page_avg_ai | 2,0 |
| page_avg_spam | 2,5 |
| page_verdict heading | GREEN |

Pass 2 eseguiti: P1 **si** (obbligatorio, page_verdict GREEN con avg < 10) | P2 **si** (pass 2 su claim verifiche) | P3 **no** (score < 4, non richiesto) | P4 **si** (count al minimo 10, soglia abbassata per missed opportunities) | P5 **si** (0 finding al pass 1 inventory CTA → ri-check contro live contact)

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading (output `score_headings.py`)

| Heading | Chars | Words | ai | spam | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Indennizzo ritardo attivazione luce: quando spetta, importi e come richiederlo" | 78 | 10 | 0 | 15 | GREEN | kw_heavy:density=0.40 |
| H2 #1: "Cos'è l'indennizzo per ritardo attivazione luce e quando ne hai diritto" | 70 | 12 | 0 | 0 | GREEN | — |
| H2 #2: "Tempi massimi di attivazione" | 28 | 4 | 0 | 0 | GREEN | — |
| H2 #3: "Quanto ti spetta: importi, scaglioni e tabella ARERA" | 52 | 8 | 0 | 0 | GREEN | — |
| H2 #4: "Quando il rimborso è automatico e quando va richiesto" | 53 | 9 | 5 | 0 | GREEN | query_like_start |
| H2 #5: "Come richiedere l'indennizzo: la guida passo dopo passo" | 55 | 9 | 5 | 0 | GREEN | query_like_start |
| H2 #6: "Indennizzo e risarcimento danni: differenze pratiche" | 52 | 6 | 0 | 0 | GREEN | — |
| H2 #7: "Casi frequenti: a quanto ammonta il tuo indennizzo?" | 51 | 8 | 10 | 0 | GREEN | double_structure |
| H2 #8: "Articoli correlati che potrebbero interessarti" | 46 | 5 | 0 | 0 | GREEN | — |
| H2 #9: "FAQ" | 3 | 1 | 0 | 10 | GREEN | too_short |

### Aggregates

- `page_avg_ai`: 2,0
- `page_avg_spam`: 2,5
- `page_verdict`: GREEN
- `repeated_h2_starter`: null

### Pass 2 (obbligatorio — page_verdict GREEN con avg < 10)

Controllo filler subtle, monotony di lunghezza, topic drift:

- **Filler subtle in body, non heading**: rilevato uso di "È fondamentale" (pattern AI blacklist). Occorrenza: paragrafo introduttivo sezione "Indennizzo e risarcimento danni" → *"Questa distinzione è fondamentale per non impostare una richiesta sbagliata"*. → **Finding Basso #B1** (vedi Pilastro 3).
- **Monotony lunghezza H2**: distribuzione 28/52/53/55/52/51/46/70/3 chars. Varia abbastanza, ma due H2 consecutivi sono 52 e 53 caratteri (H2 #3 e #4). OK, non monotonia.
- **Topic drift H2 vs H1**: H1 "indennizzo ritardo attivazione luce". Tutti gli H2 restano sul topic (cos'è, tempi, importi, automatismo, come richiederlo, vs risarcimento, casi frequenti, articoli correlati, FAQ). Nessun drift.
- **H2 #8 "Articoli correlati che potrebbero interessarti"**: heading filler tipico da template WP. Scoring GREEN ma concettualmente molto debole — **Finding Basso #B2**.
- **H2 #9 "FAQ"**: spam flag `too_short` attivo ma irrilevante (è un blocco strutturale). Non finding.

### Struttura H2 / H3

- H1 + 9 H2 + 15 H3/H4: gerarchia OK, no hierarchy skip.
- Sotto H2 #5 "Come richiedere l'indennizzo" ci sono H3 coerenti con la pipeline (Accredito automatico / Reclamo / PEC / Raccomandata / Area Clienti / Call Center).
- Sotto H2 #7 "Casi frequenti: a quanto ammonta il tuo indennizzo?" compaiono H3 "Ritardo allaccio con Enel e altri fornitori", "Attivazione impianto fotovoltaico", "Interruzione energia senza preavviso", ma **nel body estratto non risulta testo sotto questi H3** (solo heading). → **Finding Critico #C1**: sezioni apparentemente vuote o con contenuto non renderizzato. Da verificare nel backoffice WP; se davvero vuote, l'H2 #7 promette "casi frequenti spiegati con cifre alla mano" e poi non li fornisce.
- Sotto H2 #8 "Articoli correlati" gli H3 "Attivazione fornitura luce e gas: tempi e passaggi", "Cambio fornitore", "Fornitore e distributore" sono corretti (link hub).

### Rewrite proposte (YELLOW/RED)

Nessun heading YELLOW/RED. Non richieste.

### Rewrite consigliato (opzionale, Basso)

**H2 #8** original (ai=0 spam=0 GREEN ma debolissimo):
> "Articoli correlati che potrebbero interessarti"

**Rewrite proposto** (più diretto, stesso verdict):
> "Approfondimenti utili su attivazione e fornitura"

(cambia "correlati" generico → topic esplicito)

---

## 2. Fact-Check

Ogni claim verificabile è classificato ✓ / ⚠ / ✗ / ⏰.

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| 1 | Indennizzo base €40,25 (entro il doppio del tempo) | [arera.it atlante elettricità](https://www.arera.it/atlante-per-il-consumatore/elettricita/la-fornitura/attivazione/sono-previsti-indennizzi-in-caso-di-ritardi-nellattivazione) | ✓ | Confermato. Testo ARERA: *"indennizzo automatico di 40,25 euro"*. |
| 2 | Indennizzo €80,50 (oltre il doppio, entro il triplo) | ARERA atlante | ✓ | Confermato — importo raddoppiato. |
| 3 | Indennizzo €120,75 (oltre il triplo) | ARERA atlante | ✓ | Confermato — importo triplicato. |
| 4 | Indennizzo gas €35 automatico | [arera.it atlante gas](https://www.arera.it/atlante-per-il-consumatore/gas/la-fornitura/attivazione/sono-previsti-indennizzi-in-caso-di-ritardi-nellattivazione) | ✓ | Confermato per contatori fino a classe G6 (domestici). |
| 5 | Tempo tecnico attivazione 5 gg lavorativi | TIQE/TIQV ARERA | ✓ | Confermato per prima attivazione bassa tensione domestico. |
| 6 | Venditore invia pratica al distributore in 2 gg lavorativi | TIQV ARERA | ✓ | Confermato. |
| 7 | Gas: attivazione entro 10 gg lavorativi | ARERA atlante gas | ✓ | Confermato per G6. |
| 8 | Riscontro fornitore a reclamo entro 30 gg solari | TIQV (delibera 413/2016/R/com) | ✓ | Confermato — standard generale ARERA reclami. |
| 9 | Conciliazione ARERA "procedura gratuita" | [arera.it Conciliazione](https://www.arera.it/consumatori/conciliazione) | ✓ | Confermato, gratuita per il cliente. |
| 10 | "Più di 1 Milione di clienti si rivolgono a noi" (Papernest) | nessuna fonte sulla pagina | ⚠ | Claim marketing non verificabile nella pagina. Usato su altre landing Papernest con stessa wording. Fonte interna probabile, ma *non dichiarata*. → **Finding Basso #B3**. |
| 11 | "4,8/5 su Trustpilot" | trustpilot.com/review/papernest.it | ⚠ | Trustpilot papernest mostra rating variabile nel tempo; 4,8/5 è plausibile ma va bloccata la data per evitare claim obsoleto. Nessuna data visibile in pagina. → **Finding Medio #M1** (claim numerico senza data). |
| 12 | "Servizio senza costo aggiuntivo: dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00" | [papernest.it/contact/](https://www.papernest.it/contact/) live (verifica 2026-04-21) | ✗ | **ERRATO**. Contact page ufficiale dice: *"Da lunedì a venerdì dalle 9:00 alle 20:00 e il sabato dalle 9:00 alle 17:30"* (linea consulenti) — **sabato 17:30, non 17:00**. Cfr. Gotcha #7 SKILL.md. → **Finding Critico #C2** (vedi Pilastro 5). |
| 13 | Autore "Daniele Tarantino (SEO Manager...)" | interno papernest | ⚠ | Non verificabile esternamente. Basso priority. |
| 14 | Ultima modifica "27 marzo 2026 alle ore 11:04" | meta pagina | ✓ | Plausibile, data recente (< 1 mese). |
| 15 | Importi indennizzo **senza data esplicita di validità** nella pagina | — | ⚠ | I tre scaglioni €40,25 / €80,50 / €120,75 sono corretti al 2026-04, ma in pagina non c'è riferimento *"ai sensi della delibera XXX/AAAA"* né indicazione *"aggiornato al …"*. Cfr. Gotcha #5 SKILL.md (prezzi senza data = Medio minimo). → **Finding Medio #M2**. |

### Pass 2 (documentato)

Recheck su: citazioni datate nel testo, unità di misura, tautologie.

- Nessuna citazione temporale puntuale (es. "aprile 2025") rischio-obsoleta trovata in body (buono).
- Unità: "€" e "euro" usati in forme miste — *"40,25 €"*, *"35 €"* in parti diverse, *"€40,25"* assente. Coerenza parziale, non critica → già copertura in P3.
- "Il distributore ha l'obbligo di fornirti un riscontro scritto entro 30 giorni solari" — dicitura corretta, non tautologica.
- **Claim aggiuntivo rilevato in pass 2**: frase *"Se la richiesta completa è stata ricevuta dal venditore e dopo 7 giorni lavorativi complessivi (2 + 5) la luce non è ancora attiva, è opportuno aprire subito un reclamo scritto."* La somma è meccanicamente corretta (2+5=7) ma **semanticamente fuorviante**: i 5 gg tecnici decorrono *dalla ricezione della pratica da parte del distributore*, non dall'invio commerciale. Se il venditore ci mette i 2 gg pieni e la consegna avviene a fine giornata, il conteggio tecnico parte il giorno successivo; "7 giorni complessivi" è un'approssimazione. → **Finding Basso #B4** (precisazione editoriale).

---

## 3. Qualità Italiano

### Metriche quantitative (benchmark Paisà)

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Gulpease media 5 campioni | 47,4 | 55-70 | ✗ OUT OF TARGET (hard band) |
| Avg sentence length (campioni) | ≈ 22,8 parole | 15-22 | ⚠ leggermente alto |
| Avg word length | ≈ 5,5 | 4,5-5,2 | ⚠ alto (testo denso, tecnico) |
| Registro | "tu" | "tu" | ✓ |
| Distribuzione frasi (stima su 25 frasi campionate) | S ~12% / M ~44% / L ~32% / VL ~12% | 27/28/25/19% | ⚠ deficit short (S) |

### Gulpease — 5 campioni

| # | Paragrafo | Parole | Frasi | Gulpease | Banda |
|---|---|---|---|---|---|
| 1 | Intro "L'indennizzo per ritardo…" | 42 | 2 | **48,5** | hard |
| 2 | Intro H2 "Tempi massimi" | 42 | 2 | **51,6** | hard |
| 3 | Intro H2 "Importi, scaglioni…" | 49 | 3 | **47,8** | hard |
| 4 | Intro H2 "Indennizzo e risarcimento danni" | 50 | 2 | **42,8** | hard |
| 5 | FAQ "forza maggiore" | 61 | 2 | **46,4** | hard |

**Media pagina**: 47,4 — **Out of target** (55-70). Tutti i 5 campioni sono in banda `hard`. Pagina mediamente densa per un consumer; **non c'è un singolo campione in range**, quindi non è questione di una sola sezione → problema di pagina. → **Finding Medio #M3**.

### Grammatica (pass dedicato)

Controllate: concordanze, congiuntivi, reggenze, pronomi, articoli.

| # | Issue | Posizione | Severità | Fix |
|---|---|---|---|---|
| G1 | Concordanza aggettivo-sostantivo: *"conservare ogni comunicazione ricevuta, **inclusi** eventuali SMS o **email informative**"* | Pilastro 5 "Come richiedere l'indennizzo", step 4 | **Medio** | "inclusi" è maschile plurale ma concorda con "SMS" + "email" (fem plur). Soluzione corretta: *"inclusi eventuali SMS o comunicazioni email informative"* oppure *"incluse eventuali email informative o SMS"*. La concordanza del participio va al sostantivo più vicino nel costrutto misto: qui preferibile ribaltare l'ordine → **"incluse eventuali email informative o SMS"**. |
| G2 | Uso del gerundio/participio "blindare la tua richiesta" | H2 #5 step 3 | **Basso** | Registro troppo colloquiale-marketing ("blindare"). Sostituire: *"rafforzare la tua richiesta"* o *"rendere la tua richiesta incontestabile"*. |
| G3 | *"Sbagliare categoria **può** portare al rigetto"* | H2 #1 chiusura | — | Corretto (indicativo). Nessun errore. |
| G4 | Periodo ipotetico tutto con indicativo | FAQ "Se decido…" / "Se il blocco tecnico persiste…" | — | Corretti (ipotesi della realtà → indicativo). OK. |

### Sintassi (pass dedicato)

| # | Issue | Posizione | Severità | Fix |
|---|---|---|---|---|
| S1 | Frase lunga con nesting: *"Il rimborso dell'indennizzo viene accreditato automaticamente… se noti un ritardo evidente ma la cifra non compare nella prima bolletta utile, ti consigliamo di procedere subito con una contestazione scritta."* — subordinata ipotetica + avversativa + dichiarativa in sequenza. | H2 #7 chiusura | **Basso** | Spezzare in 2 frasi: *"Se noti un ritardo evidente ma la cifra non compare nella prima bolletta utile, procedi subito con una contestazione scritta."* (eliminare "ti consigliamo di" = più diretto). |
| S2 | Ambiguità soggetto: *"Recupera il numero di protocollo: contatta il venditore per segnalare il problema e **fatti comunicare** il codice identificativo della segnalazione. **Questo numero** è la prova che la tua richiesta è entrata ufficialmente nei sistemi del fornitore."* — "Questo numero" ripete "codice identificativo della segnalazione": ambiguo se sia il protocollo o il codice. | H2 #5 step 2 | **Basso** | Riformulare: *"Fatti comunicare il numero di protocollo della segnalazione: è la prova che la tua richiesta è entrata ufficialmente nei sistemi del fornitore."* |
| S3 | Connettore "Tuttavia" seguito da virgola e periodo molto lungo (FAQ 1). | FAQ "forza maggiore" | **Basso** | Spezzare dopo "provare il nesso causale tra l'evento e il ritardo specifico." Punto. Poi: *"Se il blocco tecnico persiste oltre la fine dell'emergenza, puoi procedere con la richiesta di rimborso."* |
| S4 | Connettore "Infatti" mancante dove sarebbe naturale (sezione automatismo) — prosa "piatta", nessun collegamento logico esplicito tra frase 1 e frase 2. | H2 #4 "Quando il rimborso è automatico" | — | Non errore, stile. Basso priority. |
| S5 | Deficit frasi short (12% vs 27% benchmark) → testo appesantito. | generale | **Basso** | Introdurre 3-4 frasi brevi (5-10 parole) ad aperture di paragrafo per ritmo. Es. *"Ecco come procedere."*, *"Serve attenzione al tempo."* |

### Ortografia (pass dedicato)

Controlli: accenti (acuto vs grave), apostrofi, maiuscole, ed/ad, elisioni.

| # | Issue | Posizione | Severità | Fix |
|---|---|---|---|---|
| O1 | *"ed il Sabato"* (footer CTA) | Box servizio | **Medio** | `ed` solo davanti a vocale identica (qui davanti a consonante "il"). Sostituire → *"e il sabato"*. Cfr. italian-patterns §C4. Inoltre "Sabato" con maiuscola: giorni della settimana vanno **minuscoli** (§C3). → **`e il sabato`**. |
| O2 | *"dal Lunedì al Venerdì"* (footer CTA) | Box servizio | **Medio** | Giorni settimana minuscoli → *"dal lunedì al venerdì"*. |
| O3 | *"dal Lunedì"* con L maiuscola ripetuta | Più occorrenze box servizio | — | Stessa istanza di O2, conteggiato una volta. |
| O4 | *"è fondamentale"* (filler pattern) | H2 #6 par.1 | **Basso** | Cfr. AI_PHRASES blacklist (§ `e fondamentale`). Sostituire con frase più specifica: *"Distinguere le due tutele evita di impostare una richiesta sbagliata"*. → copre anche #B1. |
| O5 | *"Più di 1 Milione di clienti"* con "M" maiuscola | Box servizio | **Basso** | "milione" va minuscolo (sostantivo comune). *"Più di 1 milione di clienti"*. |
| O6 | Uso inconsistente di spaziature e simbolo €: *"40,25 €"* (pagina) vs *"€40,25"* (alcuni copy-paste); *"35 €"* vs *"35,00 euro"* (FAQ). | Tabella scaglioni e FAQ gas | **Basso** | Stabilire convenzione unica: *"40,25 €"* (cifra + spazio + simbolo), replicare su FAQ gas come *"35 €"* anziché *"35,00 euro"*. |
| O7 | *"SMS"* (maiuscolo) e *"email"* (minuscolo) nella stessa frase | H2 #5 step 4 | **Basso** | Acronimi coerenti: *"SMS o e-mail"* oppure *"sms o email"* in tutto il documento. Meglio: *"SMS o e-mail"*. |

### Coerenza (registro + tono + topic + lessico)

| # | Issue | Posizione | Severità | Fix |
|---|---|---|---|---|
| C1-ling | Mix registro tu/impersonale: il corpo usa "tu" (*"hai diritto"*, *"ti consigliamo"*), ma frasi come *"nonostante ciò si è valutato"* non presenti qui; tuttavia: *"è opportuno aprire subito un reclamo"* → impersonale. | H2 #2 chiusura | **Medio** | Usare "tu": *"ti conviene aprire subito un reclamo scritto"* oppure *"apri subito un reclamo scritto"*. Cfr. italian-patterns §D1 (tu vs impersonale = Medio). |
| C2-ling | Tono marketing nel footer CTA: *"attiva la migliore offerta luce e gas per te per risparmiare in bolletta"* — "migliore offerta" superlativo non contestualizzato. | Footer CTA | **Basso** | Riformulare: *"confronta le offerte luce e gas e attiva quella più adatta a te"*. |
| C3-ling | Coerenza lessicale: la pagina alterna "venditore" / "fornitore" spesso, a volte per lo stesso attore. Esempi: *"fatti comunicare dal venditore"* / *"il tuo attuale fornitore"*. | H2 #5 step 2 e 3 | **Basso** | Scegliere un termine o chiarire che "venditore = fornitore commerciale, distinto dal distributore". La pagina ha comunque H2 #8 che rimanda alla guida fornitore/distributore (buono), ma nel corpo conviene usare "venditore" in modo consistente per mantenere il parallelismo con la normativa ARERA. |
| C4-ling | Coerenza numerica: tabella indennizzo usa esempio *"su standard 5 giorni"*, poi parla di *"6° al 10° giorno lavorativo (entro il doppio)"*. Il doppio di 5 è 10 quindi "dal 6° al 10°" è corretto (5+1 → 2×5 = 10). Coerente. | H2 #3 tabella | — | OK. |
| C5-ling | Sezione "Casi frequenti: a quanto ammonta il tuo indennizzo?" promette cifre "alla mano" per 3 casi ma il body rilevato non le contiene (solo H3 titoli). Rottura patto lettore. | H2 #7 | **Medio** | → già coperto da **Finding Critico #C1**. Se c'è contenuto sotto gli H3 (WP), documentarlo in pagina con cifre + riferimento tabella. |

### Score complessivo: **3,5/5**

Rubrica pesata:

| Fattore | Peso | Nota |
|---|---|---|
| Grammatica/ortografia | 30% | 3/5 — O1/O2 (ed/Lunedì/Sabato) medi, G1 medio, O4/O5/O6/O7 bassi. |
| Sintassi | 25% | 3,5/5 — periodi lunghi, deficit short, 2 ambiguità minori. |
| Registro/tono | 15% | 4/5 — quasi sempre "tu", 1 slittamento impersonale. |
| Coerenza topica | 15% | 3/5 — H2 #7 "casi frequenti" potenzialmente vuoto. |
| Ritmo/varietà | 15% | 3/5 — frasi mediamente lunghe, Gulpease 47 (hard). |

Media pesata ≈ **3,35 → arrotondato 3,5/5**.

### Pass 2

Non richiesto (score < 4). Documentato comunque un campione extra (n°5 FAQ) oltre ai 3 minimi richiesti dalle gotchas. 5 campioni totali ≥ 3.

---

## 4. Internal Linking

### Summary

- **Total in-body internal links**: **10** (target ≥ 10 → **OK al minimo**)
- Broken (target non nel pool): 0 ✓
- Weak anchor (overlap 0.30-0.59): 0
- Mismatch (0.10-0.29): 0
- Generic anchors: 0
- Link density: ≈ 1 link / 100 parole (body ~950-1000 parole stimate) → **OK (range 1-3)**

### Findings per-link (L1-L3)

| # | Anchor | Target | Match ratio | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "voltura" | /luce-gas/trasloco/voltura-contatore/ | 1.00 (1/1, "voltura" in fingerprint) | OK | — |
| 2 | "subentro" | /luce-gas/trasloco/subentro-contatore/ | 1.00 | OK | — |
| 3 | "prima attivazione" | /luce-gas/trasloco/attivazione-contatore/ | 1.00 (2/2 — "prima", "attivazione") | OK | — |
| 4 | "ARERA" | /luce-gas/mercato-energetico/arera/ | 1.00 | OK | — |
| 5 | "codice POD" | /luce-gas/contatore/luce/pod/ | 1.00 (2/2 — "codice", "pod") | OK | — |
| 6 | "Sportello del Consumatore" | /luce-gas/mercato-energetico/arera/sportello-del-consumatore/ | 1.00 (3/3) | OK | — |
| 7 | "Conciliazione ARERA" | /luce-gas/mercato-energetico/arera/#servizio-conciliazione | — (fragment) | **Medio** | Target è **fragment** su pagina ARERA, non pagina dedicata. Il pool contiene `/arera/sportello-del-consumatore/` ma non un URL dedicato conciliazione. Verificare se il fragment `#servizio-conciliazione` esiste davvero nella pagina `/arera/`; se no → broken anchor. Se esiste ma non è una pagina WP dedicata, l'esperienza utente è zoppa (scroll-jump senza landing). → Proposta: linkare direttamente `https://www.arera.it/consumatori/conciliazione` (link esterno ARERA) come alternativa; oppure creare una pagina pool `/conciliazione-arera/` ad hoc. |
| 8 | "Attivazione fornitura luce e gas: tempi e passaggi" | /luce-gas/operazioni/attivazione-fornitura-luce-gas/ | ≈ 0.60 (3/5: "attivazione","fornitura","luce","gas" ↔ fingerprint target) | OK | — |
| 9 | "Cambio fornitore luce e gas: cosa sapere" | /luce-gas/operazioni/cambio-fornitore-luce-gas/ | ≈ 0.71 | OK | — |
| 10 | "Fornitore e distributore: differenze e responsabilità" | /luce-gas/guida/differenza-fornitori-distributori/ | ≈ 0.83 | OK | — |

**Unico finding link**: #7 **Medio** (fragment anchor su pagina non-dedicata).

### Pass 2 — missed opportunities con soglia abbassata (0.50 anziché 0.70)

Obbligatorio: count 10 al minimo → ricercare upgrade con soglia 0.50. **Min 5 upgrade/proposte**. Il body contiene diverse frasi che citano concetti con pagina pool dedicata ma non linkata:

| # | Phrase nel body | Contesto | Target proposto (pool) | Match | Posizione esatta |
|---|---|---|---|---|---|
| MO1 | "allacciamento standard" | Tabella operazioni: *"Allacciamento standard — È previsto se l'esecuzione dei lavori o la posa del contatore…"* | https://www.papernest.it/luce-gas/trasloco/allacciamento-contatore/ (Title: "Allacciamento luce e gas: guida pratica a procedure, tempi e costi") | 0.85 | Sotto H2 #1 "Cos'è l'indennizzo…", riga 3 della tabella. Anchor: **"allacciamento standard"**. |
| MO2 | "distributore" (concetto centrale ripetuto) | *"…il ritardo sia imputabile al distributore"*, *"pratica ricevuta dal distributore"* | https://www.papernest.it/luce-gas/distributori/e-distribuzione/ (default leader) o pagina hub distributori | 0.55-0.70 | Sotto H2 #1, par. 1, frase 1 oppure sotto H2 #2, tabella riga 1. Anchor: **"distributore"** (prima occorrenza) → pagina hub. Preferibile usare `/luce-gas/guida/differenza-enel-e-distribuzione/` se l'intento è chiarire il ruolo. |
| MO3 | "bolletta" (prima occorrenza) | *"in molti casi viene accreditato in bolletta senza una trattativa sull'importo"* | https://www.papernest.it/luce-gas/bolletta/luce/ | 0.60 | Sotto H2 #6 "Indennizzo e risarcimento danni", primo bullet (Indennizzo), ultima frase. Anchor: **"accreditato in bolletta"** → target `/bolletta/luce/`. |
| MO4 | "reclamo (scritto)" / "contestazione scritta" | *"aprire subito un reclamo scritto"*, *"procedere subito con una contestazione scritta"* | https://www.papernest.it/luce-gas/bolletta/gas/contestazione/ (Title: *"A chi rivolgersi per contestare una bolletta…"*) | 0.55 (match: "contestare", "reclamo") | Sotto H2 #2 "Tempi massimi", chiusura ("*è opportuno aprire subito un reclamo scritto*"). Anchor: **"reclamo scritto"** → target su come contestare. Nota: pagina pool è specifica gas/bolletta ma contenuto reclami adattabile. Se esiste hub reclami più generico in pool (non trovato in filtro), preferire quello; in assenza, questa è la scelta migliore. |
| MO5 | "E-distribuzione" / "distributore luce" | Implicito in H2 #7 H3 *"Ritardo allaccio con Enel e altri fornitori"* | https://www.papernest.it/luce-gas/distributori/e-distribuzione/ (Title: "E-distribuzione: la guida completa sul distributore") | 0.70 | Sotto H2 #7 H3 "Ritardo allaccio con Enel…" nel paragrafo che segue (da produrre — cfr. Critico #C1). Anchor: **"E-distribuzione"**. |
| MO6 | "fotovoltaico" | H3 "Attivazione impianto fotovoltaico" sotto H2 #7 | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/fotovoltaico/ oppure hub fotovoltaico se presente in pool | 0.50 | Sotto H2 #7 H3 "Attivazione impianto fotovoltaico", primo paragrafo (da produrre — #C1). Anchor: **"impianto fotovoltaico"**. |
| MO7 | "Interruzione energia elettrica senza preavviso" | H3 diretto | https://www.papernest.it/luce-gas/operazioni/interruzione-energia-elettrica-senza-preavviso/ | 1.00 (pagina esiste nel pool!) | Sotto H2 #7 H3 "Interruzione energia senza preavviso", primo paragrafo (da produrre — #C1). Anchor: **"interruzione energia senza preavviso"**. → **Priorità ALTA**: target presente nel pool e pertinente al 100%. Non sfruttarlo è uno spreco. |
| MO8 | "Indennizzo ritardo attivazione gas" | FAQ *"L'indennizzo per il ritardo è previsto anche per le forniture gas?"* | https://www.papernest.it/luce-gas/operazioni/attivazione-fornitura-luce-gas/ritardo-attivazione-indennizzo-gas/ (pagina gemella) | 1.00 | Sotto H2 #9 FAQ, risposta alla Q2, dopo *"Sì, anche per il gas esistono standard di qualità ARERA"*. Anchor: **"indennizzo ritardo attivazione gas"**. → **Priorità ALTISSIMA**: è la pagina sorella gas. Non linkarla è grave per internal linking cluster. |
| MO9 | "prima attivazione luce" | Frase della FAQ potenzialmente vuota sotto #C1 + *"la voltura è un cambio d'intestazione su contatore attivo, il subentro riguarda la riattivazione, mentre la prima attivazione si riferisce a un contatore mai utilizzato"* (già linkato come #3 /luce-gas/trasloco/attivazione-contatore/) | https://www.papernest.it/luce-gas/trasloco/attivazione-contatore/luce/ (pagina più specifica "luce") | 1.00 | Sotto H2 #1 chiusura, frase finale — già linkato al parent ma disponibile variante più precisa luce-only. Considerare upgrade. |
| MO10 | "cambio intestatario" (concetto legato a "voltura") | *"la voltura è un cambio d'intestazione"* | https://www.papernest.it/luce-gas/bolletta/cambio-intestatario/ | 0.67 | Sotto H2 #1, riga chiusura. Anchor: **"cambio intestatario"** → pagina `/bolletta/cambio-intestatario/`. Complementare al link voltura già presente. |

### Verdetto Pilastro 4

**Medio × 2**:
- **#M4**: link Conciliazione ARERA usa fragment invece di pagina dedicata (verificare che il fragment esista).
- **#M5**: manca link alla **pagina gemella gas** (ritardo-attivazione-indennizzo-gas) all'interno della FAQ Q2 — errore di internal linking cluster (obbligatorio linkare le sister page).

**Basso × 1**:
- **#B5**: manca link alla pagina `/luce-gas/operazioni/interruzione-energia-elettrica-senza-preavviso/` che esiste nel pool ed è citata letteralmente come H3 — 1.00 match, spreco evidente.

### Cannibalization flags

Coppia monitorata: questa pagina (H1 "Indennizzo ritardo attivazione luce") vs. `/ritardo-attivazione-indennizzo-gas/` (H1 "Indennizzo ritardo attivazione gas"). Condividono 5 token sul fingerprint principale ("indennizzo", "ritardo", "attivazione") ma differenziate da luce/gas. **Risk: basso** (intent chiaramente separato). Tuttavia proprio per questo dovrebbero essere cross-linkate (vedi MO8). Nessun flag cannibalizzazione.

---

## 5. CTA Consistency + Gulpease verdict

### Intent H1

- H1: *"Indennizzo ritardo attivazione luce: quando spetta, importi e come richiederlo"*
- **Primary intent**: **Informare** (guida informativa su procedura di indennizzo). Sub-intent: Attivare/Richiedere (procedurale).

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama Papernest e attiva la migliore offerta luce e gas per te per risparmiare in bolletta!" | call box | top (dopo H1/intro) | numero Papernest (non visibile nel testo estratto — box ppn-callout standard) |
| 2 | "Servizio senza costo aggiuntivo: dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00" | hours statement nella stessa box | top (e ripetuto in footer) | — |
| 3 | "Attiva gratis un'offerta in 5 minuti" | button | sticky/inline | (interno) |
| 4 | "Chiama Papernest…" (ripetizione footer) | call box | bottom | come #1 |
| 5 | "Annuncio: Servizio senza costi aggiuntivi. 4,8/5 su Trustpilot ⭐⭐⭐⭐⭐" | trust banner | diffuso | — |

### Findings

| # | Issue | Severità | Fix |
|---|---|---|---|
| C1-cta | **Orari errati su Sabato**: box dice *"Sabato dalle 9:00 alle 17:00"* ma la contact page ufficiale live ([papernest.it/contact/](https://www.papernest.it/contact/)) indica *"sabato dalle 9:00 alle 17:30"* per la linea consulenti. **30 minuti di difformità**. È esattamente il pattern-tipo citato nel Gotcha #7 SKILL.md. | **Critico** | Aggiornare il box CTA a: *"dal lunedì al venerdì dalle 9:00 alle 20:00 e il sabato dalle 9:00 alle **17:30**"*. Fix anche `ed il Sabato` → `e il sabato` (O1, O2). → **#C2** (già contato in Fact-Check #12). |
| C2-cta | CTA dice *"attiva la **migliore** offerta luce e gas per te per risparmiare in bolletta"* — **topic mismatch medio**: la pagina è informativa sull'**indennizzo**, non su offerte. Utente cerca "quando scatta l'indennizzo" e trova "attiva una offerta". CTA corretto ma non allineato 100%. | **Medio** | Opzione A (meno invasiva): *"Hai avuto ritardi nell'attivazione? Chiama Papernest: ti aiutiamo a valutare la procedura e a confrontare offerte più affidabili."* Opzione B: aggiungere un secondo CTA contestuale *"Parla con un consulente per verificare il tuo caso"*. → **#M6**. |
| C3-cta | Numero di telefono non visibile nell'estrazione — **da verificare** nel template ppn-callout. Se è un numero diverso da quello standard consulenti (02 94 75 68 03 rilevato in contact), flag Critico. | **Basso** (in attesa verifica) | Verificare nel backoffice WP che il numero sia coerente con contact/. Se non è 02 94 75 68 03 → elevare a Medio. → **#B6** (verification required). |
| C4-cta | Superlativo *"migliore offerta"* e *"senza compromessi"* + *"semplice, veloce e senza compromessi"* — **tono marketing** non in linea con registro informativo-pratico della pagina. | **Basso** | Smussare: *"Confronta le offerte luce e gas con Papernest, servizio gratuito."* → riduce superlative_stack implicito. |
| C5-cta | Friction minima: il lettore arriva qui per capire *come ottenere l'indennizzo*, ma il CTA principale non offre aiuto su quel processo (richiesta reclamo, compilazione PEC, ecc.). È un CTA top-funnel piazzato in pagina bottom-funnel. | **Medio** | Introdurre una seconda CTA contestuale all'intent informativo: *"Hai bisogno di aiuto per compilare il reclamo? Contatta un consulente Papernest"* — trasforma il CTA generico in un CTA coerente. → **#M7**. |
| C6-cta | *"4,8/5 su Trustpilot"* senza data di snapshot → già contato in Fact-Check #11 (#M1). | — | — |
| C7-cta | Gulpease media 47 < 55 → già contato in P3 (#M3). | — | — |

### Pass 2 (documentato — inventory non "0 finding" al pass 1, ma eseguito per rigore)

Re-check phone + hours contro live contact:

- Hours sabato confermato errato **17:00 vs 17:30** — rimane Critico.
- Ulteriore verifica: la contact page ha 3 numeri (02 94 75 68 03, 351 573 58 11, 06 66 84 85 82). Su pagina audited nessun numero è visibile nell'estrazione → verificare che il template ppn-callout usi il numero primario **02 94 75 68 03** (linea consulenti, stesso fuso orario dichiarato). → **Action item #B6**.
- "Tutti i nostri numeri sono gratuiti" su contact vs *"Servizio senza costo aggiuntivo"* su pagina: coerente (traduzione diversa dello stesso claim). OK.

### Verdetto Pilastro 5

**Minor drift ⚠** — orari sbagliati (Critico), mismatch intent CTA (Medio), verifica numero da fare (Basso).

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico #C2 — P5/P2]** Correggere orario sabato nel box CTA: *"17:00"* → **"17:30"**. Aggiornare entrambe le occorrenze (top + footer).
2. **[Critico #C1 — P1/P3]** Verificare il contenuto sotto gli H3 di H2 #7 "Casi frequenti" (Enel/fotovoltaico/interruzione). Se davvero vuoti, produrre 2-3 paragrafi per ciascuno con cifre indennizzo o rimuovere gli H3. Il patto lettore *"spiegati con cifre alla mano"* è scoperto.
3. **[Medio #M5 — P4]** Linkare la **pagina gemella gas** dall'interno della FAQ Q2 *"L'indennizzo per il ritardo è previsto anche per le forniture gas?"*. Anchor **"indennizzo ritardo attivazione gas"** → `/luce-gas/operazioni/attivazione-fornitura-luce-gas/ritardo-attivazione-indennizzo-gas/`. Match 1.00, cluster internal-linking obbligatorio.
4. **[Medio #M3 — P3]** Abbassare densità lessicale: tutti e 5 i campioni Gulpease in banda `hard` (media 47,4). Spezzare 3-4 periodi lunghi in H2 #1, H2 #2, H2 #6, FAQ Q1. Introdurre frasi short (5-10 parole) per portare la media verso 55+.
5. **[Medio #M2 — P2]** Aggiungere nota su **data di validità degli importi** (es. sotto la tabella scaglioni): *"Importi aggiornati al 2026, ai sensi della delibera ARERA 617/2023/R/eel (TIQV/TIQE)."* — protegge da obsolescenza e aumenta E-E-A-T.

### Fix secondari (medio/basso)

6. [Medio #M1] Datare claim *"4,8/5 Trustpilot"* con snapshot (es. *"aggiornato ad aprile 2026"*).
7. [Medio #M4] Sostituire link fragment `/arera/#servizio-conciliazione` con una pagina dedicata o link esterno ARERA.
8. [Medio #M6] Allineare CTA con intent pagina (contestualizzare sul ritardo/reclamo, non "migliore offerta").
9. [Medio #M7] Introdurre seconda CTA specifica per aiuto al reclamo.
10. [Medio G1, O1, O2, C1-ling] Errori di concordanza (*"inclusi … email informative"*), ortografici (*"ed il Sabato"*), e registro (*"è opportuno aprire"* → *"apri"*).
11. [Basso B1/O4] Rimuovere *"è fondamentale"* (AI pattern).
12. [Basso B2] Rewrite H2 #8 *"Articoli correlati che potrebbero interessarti"* in un titolo topical.
13. [Basso B3] Citare fonte o anno per *"Più di 1 milione di clienti"*.
14. [Basso B4] Precisare il calcolo "7 giorni lavorativi complessivi (2+5)".
15. [Basso B5] Linkare `/operazioni/interruzione-energia-elettrica-senza-preavviso/` sotto H2 #7.
16. [Basso B6] Verificare che il numero di telefono nel CTA sia 02 94 75 68 03.
17. [Basso O5-O7] Normalizzare ortografia: *"1 Milione"* → *"1 milione"*, *"SMS o email"* → *"SMS o e-mail"*, convenzione euro unica.
18. [Basso S1-S5] Spezzare periodi lunghi e introdurre frasi brevi per migliorare ritmo e Gulpease.

---

## Conteggi finali

- **Critici: 2** (C1 contenuto H3 mancante; C2 orari sabato errati)
- **Medi: 7** (M1 claim Trustpilot senza data; M2 importi senza data validità; M3 Gulpease fuori target; M4 link fragment conciliazione; M5 manca link pagina gemella gas; M6 CTA mismatch intent; M7 seconda CTA mancante + errori grammaticali/registro raggruppabili G1/O1-O2/C1-ling)
- **Bassi: 6** (B1 filler AI; B2 H2 generico; B3 claim 1M non datato; B4 math "7 gg"; B5 link interruzione mancante; B6 verifica phone)

---

## Validazione pre-consegna

- [x] Tutti e 5 i pilastri analizzati
- [x] Pass 2 documentato per P1 (obbligatorio), P2, P4, P5; P3 non richiesto (score < 4) ma eseguito con 5 campioni ≥ 3
- [x] Ogni finding ha: problema + posizione + severità + fix concreto
- [x] Nessun H2 YELLOW/RED (quindi nessun rewrite scored obbligatorio)
- [x] Fact-check: 15 claim classificati ✓/⚠/✗
- [x] Score italiano 3,5/5 motivato con rubrica pesata
- [x] Gulpease calcolato su 5 campioni (≥ 3)
- [x] Link audit con link_pool.json (4 giorni, OK)
- [x] Count link in-body 10 (target ≥ 10 rispettato al minimo); proposte 10 upgrade documentate con posizione (H2/paragrafo/frase) + anchor
- [x] CTA inventario completo
- [x] Verdetto finale **Fix necessari ⚠** con 2 critici + 7 medi + 6 bassi

---

*Generato 2026-04-21 via page-checker v2.*
