# Page Checker — Gritti Energia contatti

URL: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/gritti-energia/numero-verde-contatti-assistenza/
Data audit: 2026-05-21

**[CRITICO]** Orari servizio clienti errati — intro + H2 "Qual è il numero verde..." — la pagina indica `lunedì-venerdì 9:00-18:00` e nella sezione centralino parla di chiusura weekend; il sito ufficiale Gritti indica invece servizio clienti `lunedì-venerdì 8:00-20:00` e `sabato 9:00-14:00`. Fix: aggiornare gli orari e rimuovere "chiusura nel weekend".

**[MEDIO]** Claim non supportato sui momenti migliori per chiamare — H2 "Orari di maggiore disponibilità del centralino" — "i dati sulle chiamate mostrano..." e "giovedì e venerdì" non hanno fonte visibile; su una pagina contatti sembra un claim inventato/derivato. Fix: citare fonte interna reale o trasformare in consiglio prudente senza riferimento a dati.

**[MEDIO]** Link interno rotto/non in pool — anchor "metodo di saldo" — target `https://www.papernest.it/luce-gas/bolletta/come-pagare/` restituisce 404 e non compare nel `link_pool.json`; nel pool esiste invece `https://www.papernest.it/luce-gas/bolletta/luce/come-pagare/`. Fix: sostituire target o rimuovere link.

**[MEDIO]** Anchor generiche nei related article — 3 link "Leggi l'articolo" — target Etra Energia, Amgas Bari e Umbria Energy sono in pool, ma l'anchor e generica e overlap 0. Fix: usare anchor descrittive, es. "numero verde Etra Energia", "contatti Amgas Bari", "contatti Umbria Energy".

**[MEDIO]** Link `contattaci` fuori pool editoriale — CTA finale verso `https://www.papernest.it/reclami/` — il target live e 200, ma non e nel `link_pool.json` e l'anchor e generica. Fix: se resta nel corpo editoriale, usare anchor esplicita e verificare se il target va inserito nel pool; se e CTA, escluderlo dal blocco editoriale.

**[BASSO]** Anchor debole — "offerta per l'energia elettrica" verso offerte luce convenienti — match 0,33 con il fingerprint del target. Fix: anchor piu aderente, es. "offerte luce piu convenienti".

**[BASSO]** Anchor debole — "servizio di tutela della vulnerabilita" verso mercato tutelato — match 0,00 con il fingerprint del target. Fix: puntare a una pagina piu specifica sulla tutela vulnerabili, se disponibile, oppure cambiare anchor/contesto.

**[BASSO]** Micro-stile italiano — CTA ripetuta nel body/render usa "Lunedì", "Venerdì", "Sabato" maiuscoli e "ed il Sabato"; in italiano editoriale giorni minuscoli e `e il sabato`. Fix: `dal lunedì al venerdì ... e il sabato`.

**[BASSO]** H2 "FAQ" troppo secco — heading scoring segnala `too_short:3ch`, anche se resta sotto soglia spam. Fix: se possibile usare un heading piu informativo, es. "Domande frequenti sui contatti Gritti Energia".

---
1 critico | 5 medi | 3 bassi — Verdetto: Fix necessari

Note controlli:
- Heading AI/spam: nessun H1/H2 in YELLOW/RED; `page_avg_ai=0`, `page_avg_spam=4,2`.
- Leggibilita: Gulpease 57,3, nel target 55-70.
- Internal link in-body non-hash: 14; target minimo raggiunto, ma con 1 404, anchor generiche e anchor deboli.
- `link_pool.json`: aggiornato 2026-05-21, non stale.

Fonti:
- Gritti Energia — Contatti: https://www.grittienergia.it/contatti
- Gritti Energia — Autolettura gas: https://www.grittienergia.it/invio-autolettura-gas
- Gritti Energia — Punti vendita: https://www.grittienergia.it/punti-vendita
- Gritti Energia — Modulo reclami PDF: https://sagrittiweb.blob.core.windows.net/media/public/files/3136/modulo-reclami-editabile-rev-2024-1.pdf
