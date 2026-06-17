# HTML Visible Text Rules

Usa queste regole quando devi decidere cosa controllare in un HTML completo o in una pagina letta da URL.

## Da Controllare

- Testo dentro heading `h1`-`h6`.
- Paragrafi, liste, tabelle, didascalie, summary, details, button e link.
- CTA testuali, badge, label, note, disclaimer e FAQ visibili.
- Attributi visibili o letti da screen reader: `alt`, `title`, `aria-label`, `placeholder`.
- Testo dentro componenti WordPress o custom element quando è visibile all'utente.

## Da Ignorare

- CSS, JS, JSON-LD, commenti HTML tecnici.
- Classi, id, data attribute, inline style, nomi di funzioni.
- URL e slug.
- Shortcode o placeholder WordPress, salvo testo umano dentro il placeholder.
- SVG path, icon label tecniche, config di grafici.

## Da Proteggere

Non modificare senza richiesta esplicita:

- Prezzi, numeri, percentuali, date e fonti.
- Numeri verdi, indirizzi, email e link.
- Nomi brand, nomi offerte e sigle.
- CTA standard di template.
- Formule e unità di misura.

## Metodo Consigliato

1. Esegui `python3 scripts/extract_html_text.py <file.html|url> --markdown`.
2. Se lavori su HTML, usa le righe indicate dallo script per tornare al file originale.
3. Se lavori da URL, usa heading e blocchi estratti per creare un `.txt` revisionato in ordine di pagina.
4. Correggi solo i nodi testuali o, nel `.txt`, solo il testo visibile estratto.
5. Riesegui lo script se l'output è HTML; per URL, rileggi il `.txt` contro il report di estrazione.
