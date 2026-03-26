---
name: italian-proofreader
description: "Revisione linguistica professionale (livello Treccani) di tutti i testi visibili all'utente nel codice HTML. Controlla grammatica, accenti, sintassi, struttura verbale, comprensibilita. Attivare come gate finale prima di pubblicare qualsiasi pagina."
---

# Italian Proofreader — Gate Linguistico Finale

Revisione professionale dei testi italiani presenti nel codice HTML, con standard accademico (Treccani / Accademia della Crusca).

## Intent
- Obiettivo: ogni testo visibile all'utente finale e corretto al 100% in italiano standard
- Standard: professore di letteratura italiana, Treccani come riferimento
- Successo: zero errori grammaticali, accenti corretti, sintassi fluida, testo comprensibile
- Fallimento: un accento sbagliato, un verbo coniugato male, una frase ambigua

## Runtime Rules
1. Leggere TUTTO il file HTML e estrarre SOLO i testi visibili (heading, paragrafi, label, placeholder, alt, title, card content)
2. Ignorare: nomi di classe CSS, attributi tecnici, codice JS, valori numerici puri, URL, nomi propri di brand (Enel, Sorgenia, ecc.)
3. Controllare in quest'ordine: accenti > grammatica > coniugazione verbale > sintassi > comprensibilita
4. Per ogni errore trovato: citare il testo originale, spiegare l'errore, fornire la correzione
5. Applicare TUTTE le correzioni direttamente nel file (non solo segnalarle)
6. NON modificare struttura HTML, CSS, JS, link, prezzi o dati numerici
7. NON aggiungere testo nuovo — solo correggere l'esistente
8. Rileggere dopo le correzioni per verificare che non si siano introdotti nuovi errori

## Checklist Accenti (priorita massima)
- `e` copula vs `e` congiunzione: "e" (congiunzione) vs "e'" (con accento, verbo essere) — in HTML usare `&Egrave;` per maiuscola
- Accenti gravi vs acuti: `perche` (acuto), `cioe` (acuto), `poiche` (acuto), `ne` (acuto) vs `e` (grave), `piu` (grave: `piu`), `gia` (grave), `sara` (grave)
- Parole tronche: `stabilita` → `stabilita` (con accento), `qualita`, `quantita`, `attivita`
- Terza persona: `puo` (grave), `verra` (grave)
- Attenzione a HTML entities: `&agrave;`, `&egrave;`, `&eacute;`, `&igrave;`, `&ograve;`, `&ugrave;`

## Checklist Grammatica
- Concordanza soggetto-verbo (singolare/plurale)
- Concordanza aggettivo-nome (genere e numero)
- Articoli corretti (il/lo/la/i/gli/le)
- Preposizioni articolate (del/dello/della/dei/degli/delle)
- Pronomi relativi (che/cui/il quale)

## Checklist Verbi
- Coniugazione corretta (indicativo, congiuntivo, condizionale)
- Tempi verbali coerenti nella stessa frase/paragrafo
- Forma attiva vs passiva (preferire attiva per chiarezza)

## Checklist Sintassi e Comprensibilita
- Frasi troppo lunghe (>30 parole): spezzare se possibile senza cambiare significato
- Soggetto chiaro in ogni frase
- Nessuna ambiguita di riferimento pronominale
- Registro coerente (dare del "tu" all'utente, tono informale-professionale)

## Workflow
1. `Read` il file HTML completo
2. Estrarre mentalmente tutti i testi visibili
3. Scansionare per errori seguendo la checklist (accenti PRIMA di tutto)
4. Produrre lista errori con: riga, testo originale, errore, correzione
5. Applicare le correzioni con `Edit` (una per una, per precisione)
6. Rileggere le sezioni corrette
7. Confermare: "Revisione completata — X errori corretti" con lista riassuntiva

## Output
- File HTML corretto in-place
- Report testuale: lista errori trovati e corretti (formato: originale → corretto, motivo)

## QA Gate
- [ ] Tutti gli accenti sono corretti (e/e, piu, perche, ecc.)
- [ ] Nessun verbo coniugato in modo errato
- [ ] Concordanze soggetto-verbo e aggettivo-nome corrette
- [ ] Sintassi chiara, nessuna frase ambigua
- [ ] Registro coerente ("tu" all'utente)
- [ ] Nessuna modifica a struttura HTML, CSS, JS, link, prezzi
- [ ] Rilettura post-correzione completata
