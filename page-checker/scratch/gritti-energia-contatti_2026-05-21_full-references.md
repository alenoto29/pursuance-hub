# Page Checker full references - Gritti Energia contatti

URL: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/gritti-energia/numero-verde-contatti-assistenza/
Audit date: 2026-05-21

References executed:
- `references/verifica-claims.md`
- `references/spam-ai-detection.md`
- `references/internal-linking-rules.md`
- `references/italian-patterns.md`
- `references/italian-exemplars.md`
- `references/link_pool.json` used as data source for internal linking

## Findings

**[CRITICO]** Orari servizio clienti errati - intro + H2 "Qual e il numero verde..." + H2 "Orari di maggiore disponibilita del centralino" - la pagina indica `lunedi-venerdi 9:00-18:00` e "chiusura nel weekend"; il sito ufficiale Gritti indica servizio clienti `lunedi-venerdi 8:00-20:00` e `sabato 9:00-14:00`. Fix: aggiornare gli orari e rimuovere "chiusura nel weekend".

**[CRITICO]** Link interno rotto/non in pool - anchor "metodo di saldo" - target `https://www.papernest.it/luce-gas/bolletta/come-pagare/` non compare in `link_pool.json` e restituisce HTTP 404; nel pool esiste `https://www.papernest.it/luce-gas/bolletta/luce/come-pagare/`. Fix: sostituire target o rimuovere link.

**[MEDIO]** Claim non supportato sui momenti migliori per chiamare - H2 "Orari di maggiore disponibilita del centralino" - "i dati sulle chiamate mostrano..." e "giovedi e venerdi" non hanno fonte visibile; inoltre si basano sugli orari errati sopra. Fix: citare dati reali o trasformare in consiglio prudente senza riferimento a dati.

**[MEDIO]** Anchor generiche nei related article - 3 link "Leggi l'articolo" - target Etra Energia, Amgas Bari e Umbria Energy sono nel pool, ma l'anchor e generica e overlap 0. Fix: usare anchor descrittive, es. "numero verde Etra Energia", "contatti Amgas Bari", "contatti Umbria Energy".

**[MEDIO]** Link `contattaci` ambiguo nel corpo - target `https://www.papernest.it/reclami/` e live 200 ma non e nel `link_pool.json`; l'anchor e generica. Fix: se e CTA, tenerlo fuori dal blocco editoriale; se e link editoriale, usare anchor esplicita e valutare inserimento nel pool.

**[MEDIO]** Prosa/meccanica da componente - sezione "Orari..." + blocchi related - rispetto a `italian-exemplars.md`, ritmo poco naturale: molte frasi-frammento generate da liste/tabelle, connettori limitati, punteggiatura dominata dai due punti. Fix: compattare la tabella e riscrivere il paragrafo "Orari..." come testo informativo semplice, non come dato statistico.

**[BASSO]** Anchor debole - "offerta per l'energia elettrica" verso offerte luce convenienti - overlap 0,33. Fix: "offerte luce piu convenienti".

**[BASSO]** Anchor debole - "servizio di tutela della vulnerabilita" verso mercato tutelato - overlap 0,00. Fix: puntare a pagina piu specifica sulla tutela vulnerabili, se disponibile, oppure cambiare anchor/contesto.

**[BASSO]** Micro-stile italiano - CTA ripetuta nel render usa "Lunedi", "Venerdi", "Sabato" maiuscoli e "ed il Sabato"; reference: giorni minuscoli e `ed` solo davanti a vocale identica. Fix: `dal lunedi al venerdi ... e il sabato`.

**[BASSO]** H2 "FAQ" troppo secco - heading scoring segnala `too_short:3ch`, anche se resta GREEN. Fix: "Domande frequenti sui contatti Gritti Energia".

## Verifica Claims

| Sezione | Claim verificato | Stato | Esito/Fix |
|---|---|---|---|
| Intro / Numero verde | `800.09.87.27` da rete fissa e `02.829.00.192` da mobile | Confermato | Fonte primaria Gritti Contatti: `800 09 87 27`, `02 829 00 192`. |
| Intro / Numero verde | Call center attivo `lunedi-venerdi 9:00-18:00` | Errato | Fonte primaria Gritti Contatti: `8.00-20.00` lunedi-venerdi e `9.00-14.00` sabato. Correggere. |
| Numero verde assistenza | Supporto per voltura, subentro, allaccio, bollette, pagamenti, dati personali | Approssimato | Operazioni plausibili per servizio clienti, ma non tutte sono confermate atomizzate nella pagina Contatti. Evitare lista troppo ampia se non supportata da fonte. |
| Numero verde autolettura | Autolettura gas dal 20 al 26 di ogni mese | Confermato | Fonte primaria Gritti Autolettura/Contatti. |
| Numero verde autolettura | `800.91.21.21` fisso e `02.94.34.00.99` mobile | Confermato | Fonte primaria Gritti Contatti. |
| Numero verde autolettura | Area privata e app Android/iOS come alternative | Confermato | Fonte primaria Gritti Autolettura: area privata e app. |
| Orari centralino | "dati sulle chiamate" e fasce piu libere giovedi/venerdi | Non confermato | Nessuna fonte primaria o metodologia visibile. Rimuovere o citare fonte reale. |
| Sportelli | Prenotazione tramite `800 09 87 27`, `02 829 00 192`, email | Confermato | Fonte primaria Gritti Punti vendita per gli sportelli citati. |
| FAQ mail | `servizioclienti@grittienergia.it` e PEC `commerciale@pec.grittienergia.it` | Confermato | Fonte primaria Gritti Contatti. |
| FAQ reclami | `reclami@grittienergia.it`, fax `848.000.032`, consegna uffici | Confermato | Fonte primaria modulo reclami Gritti. |
| FAQ pronto intervento | Gritti non gestisce guasti rete/contatore; usare distributore locale | Confermato | Coerente con distinzione fornitore/distributore e con sezione Pronto intervento Gritti. |

Verdetto fact-check: Fix necessari.

## Heading AI/Spam

| Heading | chars | words | ai | spam | verdict | note |
|---|---:|---:|---:|---:|---|---|
| Il numero verde di Gritti Energia per chiamare da fisso e da cellulare | 70 | 13 | 0 | 0 | GREEN | - |
| Qual e il numero verde di Gritti Energia per contattare l'assistenza clienti? | 77 | 13 | 0 | 15 | GREEN | keyword heavy 0,38, sotto soglia |
| Numero verde per comunicare l'autolettura | 41 | 6 | 0 | 0 | GREEN | - |
| Orari di maggiore disponibilita del centralino | 46 | 6 | 0 | 0 | GREEN | claim interno da correggere, non heading |
| Sportelli in cui e possibile prenotare telefonicamente un appuntamento | 70 | 9 | 0 | 0 | GREEN | - |
| FAQ | 3 | 1 | 0 | 10 | GREEN | troppo corto, basso |

Aggregati: `page_avg_ai=0,0`, `page_avg_spam=4,2`, `page_verdict=GREEN`.

Structural checks: nessun repeated starter, nessun near-duplicate H2, gerarchia H2/H3 accettabile. Pass 2: non emergono RED/YELLOW, ma `FAQ` resta heading povero e il blocco H3 con emoji e quiz e piu UI che heading editoriale.

## Internal Linking

Summary:
- Internal links in article body, excluding hash TOC: 14
- Target minimo: 10, raggiunto
- Broken / not in pool critical: 1 certo (`/bolletta/come-pagare/`)
- Generic anchors: 4 (`Leggi l'articolo` x3, `contattaci`)
- Weak/mismatch anchors: 2 principali
- `link_pool.json`: 674 entries, aggiornato 2026-05-21, non stale

Per-link findings:

| Anchor | Target | Pool/live | Match | Verdict |
|---|---|---|---:|---|
| voltura | `/trasloco/voltura-contatore/` | in pool | 1,00 | OK |
| subentro | `/trasloco/subentro-contatore/` | in pool | 1,00 | OK |
| nuovo allaccio | `/trasloco/allacciamento-contatore/` | in pool | 0,00 | Basso: anchor lessicale debole, ma intento corretto |
| bollette | `/bolletta/` | in pool | 1,00 | OK |
| metodo di saldo | `/bolletta/come-pagare/` | 404 / not in pool | 0,00 | Critico |
| offerta per l'energia elettrica | `/compara/offerte-luce-piu-convenienti-mercato-libero/` | in pool | 0,33 | Basso |
| servizio di tutela della vulnerabilita | `/mercato-energetico/mercato-tutelato/` | in pool | 0,00 | Basso |
| comunicare l'autolettura del gas | `/contatore/gas/lettura/` | in pool | 0,67 | OK |
| conguagli | `/bolletta/conguaglio/` | in pool | 1,00 | OK |
| Gritti Energia | `/fornitori-energia-elettrica/gritti-energia/` | in pool | 1,00 | OK |
| Leggi l'articolo | Etra Energia contatti | in pool | 0,00 | Medio: generic |
| Leggi l'articolo | Amgas Bari contatti | in pool | 0,00 | Medio: generic |
| Leggi l'articolo | UmbriaEnergy contatti | in pool | 0,00 | Medio: generic |
| contattaci | `/reclami/` | live 200, not in pool | 0,00 | Medio/CTA ambiguity |

Missed opportunities / replacement suggestions:
- Sotto H2 "Qual e il numero verde...", frase "modificare il metodo di saldo": target `https://www.papernest.it/luce-gas/bolletta/luce/come-pagare/`, anchor "come pagare la bolletta luce".
- Sotto H2 "Qual e il numero verde...", frase "servizio di tutela della vulnerabilita": se disponibile una pagina specifica sulla vulnerabilita, usarla; altrimenti anchor "mercato tutelato energia".
- Related card Etra: sostituire "Leggi l'articolo" con "numero verde Etra Energia".
- Related card Amgas Bari: sostituire "Leggi l'articolo" con "contatti Amgas Bari".
- Related card UmbriaEnergy: sostituire "Leggi l'articolo" con "contatti Umbria Energy".

## Italian Patterns

Quantitative metrics on visible article text:
- Gulpease: 57,3, target 55-70, OK.
- Words: 1245; sentences/fragments detected: 89; average sentence length: 14,0 words.
- Sentence distribution: short 25,8%, medium 12,4%, long 13,5%, very long 14,6%, fragments under 5 words 33,7%.
- Punctuation per 100 words: comma 3,94; colon 9,48; semicolon 0; parentheses 2,41; dash 0; exclamation 0,48.

Findings:
- Fragments under 5 words are high because TOC/table/card UI is captured in article text. This makes the page read more like assembled components than continuous editorial prose.
- Colon frequency is far above the benchmark, mostly due tables/lists. Not a grammar error, but it supports the mechanical-read issue.
- CTA copy uses days capitalized and `ed il Sabato`: style/convention issue.
- No critical grammar/concordance errors found in the editorial prose.

Italian score: 3/5. Pubblicabile after factual/link fixes, but editorial flow is mechanical in the "Orari" and related-card areas.

## Italian Exemplars Comparison

Compared against `italian-exemplars.md`, the page lacks the main traits of natural prose: sentence variety, richer connector use, and punctuation variety. This is acceptable for a contact utility page, but the "Orari di maggiore disponibilita" paragraph tries to sound analytical without a source and becomes the weakest stylistic section.

Action: keep the contact page utilitarian. Replace the unsupported analytical paragraph with a short factual block based only on official hours, then let the table/sportelli do the operational work.

---
2 critici | 4 medi | 4 bassi - Verdetto: Da correggere prima della pubblicazione pulita.

Fonti:
- Gritti Energia - Contatti: https://www.grittienergia.it/contatti
- Gritti Energia - Autolettura gas: https://www.grittienergia.it/invio-autolettura-gas
- Gritti Energia - Punti vendita: https://www.grittienergia.it/punti-vendita
- Gritti Energia - Modulo reclami PDF: https://sagrittiweb.blob.core.windows.net/media/public/files/3136/modulo-reclami-editabile-rev-2024-1.pdf
