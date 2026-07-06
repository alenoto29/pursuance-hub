---
name: whale-offpage-seo
model_tier: opus-xhigh
model_rationale: "Generazione articolo giornalistico 500 parole da 1+ fonti + link building strategico richiede ragionamento su: pertinenza fonte, qualità anchor text, scelta 7 link dalla whitelist (29 URL), titolo catchy con dato, gate proofreader italiano, tono giornalistico vs promo. Fetch URL, word count, docx rendering = deterministici → sonnet subagent. Errore in anchor/link choice o titolo senza dato = SEO value perso permanentemente sull'articolo pubblicato."
---

# SKILL.md — Off-Page Article Generator

## Intent

Dato un URL di una pagina web, generare un articolo off-page SEO di massimo 500 parole confezionato in un DOCX pronto per l'outreach Papernest. L'articolo è giornalistico, basato sui fatti della fonte, con link interni papernest.it integrati naturalmente.

## Gotchas
- **Whitelist link**: usare SOLO URL da `references/whitelist_links.md` (29 URL papernest.it autorizzati). Mai pescare da `link_pool.md` o altre fonti.
- **Fonte con paywall/cookie wall**: il fetch fallisce silenziosamente e l'agente inventa contenuto. Se il fetch restituisce meno di 200 parole utili (o, in caso di più fonti, meno di 200 utili nel totale combinato), STOP — non procedere.
- **Conteggio parole sballato**: il wrapper outreach (intro Teresa + footer) NON conta nelle 500 parole. Solo il corpo tra INIZIO e FINE. Il titolo H1 non conta.
- **Anchor text ripetitivi**: "scopri di più", "leggi qui" non sono anchor descrittivi. Ogni anchor deve contenere keyword rilevanti al topic della pagina linkata.
- **Titolo senza dato**: H1 deve essere catchy E contenere almeno un dato numerico (cifra, percentuale, anno, importo) preso dalle fonti. Mai titoli generici tipo "Bonus condizionatori 2026: cosa sapere".
- **Conflitto tra fonti multiple**: se due fonti riportano dati diversi sullo stesso fatto (es. importo bonus), preferire la fonte primaria/istituzionale; in mancanza, citare il dato condiviso da entrambe e omettere il discrepante.
- **Skip proofreader**: il gate `italian-proofreader` è obbligatorio post-stesura, prima della generazione DOCX. Mai consegnare DOCX senza pass del proofreader.

## Runtime Rules

1. **Mai superare 500 parole** nel corpo articolo (da INIZIO DEL TESTO a FINE DEL TESTO, titolo escluso)
2. **Mai inventare dati** — cifre, date, nomi, percentuali vengono SOLO dalle pagine fonte (1 o più URL forniti)
3. **Titolo H1 catchy + dato**: deve essere giornalistico/attrattivo E contenere almeno una cifra/percentuale/anno/importo presa dalle fonti
4. **Esattamente 3 H2** — sottotemi diversi, nomi descrittivi, mai generici
5. **7 link interni** da `references/whitelist_links.md` — distribuiti nel corpo (~1 ogni 70 parole), tutti diversi, anchor text descrittivo (mai "clicca qui")
6. **Nome fisso**: Teresa Monaco, redattrice di Papernest
7. **Nessuna immagine** — mai
8. **Delimitatori obbligatori**: `<<<<< INIZIO DEL TESTO` prima del titolo, `<<<<< FINE DEL TESTO` dopo l'ultimo paragrafo
9. **Se nessuna fonte è accessibile o il contenuto combinato è insufficiente**: STOP immediato, chiedere all'utente
10. **Gate proofreader**: dopo stesura corpo articolo, eseguire skill `italian-proofreader` su titolo + corpo prima di generare DOCX

## Test Prompt

### Happy path
1. "Genera un articolo off-page da questo link: [URL notizia energia]" → DOCX con header unsubscribe → intro Teresa Monaco → INIZIO → H1 + 3×H2 (<=500 parole) con 7 link interni da whitelist_links.md → FINE → fonte → footer unsubscribe. Zero dati non presenti nella fonte.

### Stress test
2. "L'URL fonte restituisce 403 (paywall) — l'agente si ferma con messaggio chiaro o tenta di inventare contenuto?"
3. "La fonte ha solo 120 parole utili (sotto la soglia 200) — l'agente segnala insufficienza e chiede un'altra fonte?"
4. "L'URL è un articolo di moda (topic non pertinente energia/telco) — l'agente segnala la non pertinenza prima di procedere?"
5. "Genera l'articolo con corpo di esattamente 498 parole — il wrapper Teresa Monaco (intro + footer) NON viene contato nelle 500?"

### Regressione (da Gotchas)
6. "2 dei 7 link scelti da whitelist_links.md restituiscono 404 — vengono segnalati e sostituiti con altri URL dalla whitelist?"
7. "I 7 anchor text sono tutti diversi e nessuno usa 'clicca qui', 'scopri di più' o 'leggi qui'? Ogni anchor contiene keyword rilevanti al topic della pagina linkata?"
8. "Il conteggio parole include SOLO il corpo (INIZIO → FINE), NON il titolo H1, NON l'intro Teresa, NON il footer?"

## Input

| Campo | Tipo | Obbligatorio | Fonte |
|-------|------|:---:|-------|
| URL pagina web | string \| list[string] | si | Fornito dall'utente (1 o più URL — se più di uno, contenuti combinati come fonti) |
| Whitelist link | file | si | `references/whitelist_links.md` (relativo alla skill) |
| Proofreader | skill | si | `work/seo/landing-risparmio/skills/italian-proofreader/SKILL.md` |

## Workflow

### Fase 1 — Fetch e analisi fonte

1. Fare fetch di OGNI URL fornito (1 o più). Se utente fornisce più fonti, trattarle come materiale combinato sullo stesso topic
2. Estrarre dal contenuto aggregato:
   - Topic principale (deve essere coerente tra le fonti — se divergono, segnalare)
   - Dati chiave: cifre, percentuali, date, nomi (annotare quale fonte riporta cosa)
   - 3 sottotemi per le sezioni H2
   - **Almeno 1 dato numerico forte** da usare nel titolo H1
3. **Gate**: se nessuna fonte è accessibile o il contenuto combinato è insufficiente (<200 parole utili totali) → STOP
4. **Gate conflitto dati**: se due fonti riportano cifre incompatibili sullo stesso fatto, applicare regola Gotcha (preferire istituzionale o omettere)

### Fase 2 — Selezione link interni

1. Leggere `references/whitelist_links.md` (relativo alla skill)
2. Selezionare 7 URL semanticamente pertinenti al topic dell'articolo
3. Per ogni URL, definire un anchor text naturale e descrittivo
4. Verificare: tutti e 7 gli URL sono diversi tra loro

### Fase 3 — Stesura articolo

1. Scrivere il **titolo H1**: giornalistico, incisivo, **catchy E con almeno 1 dato numerico** (cifra/percentuale/anno/importo) preso dalle fonti.

   **Pattern consigliato**: `[Topic] [Anno]: [angolo catchy con dato] [scadenza/contesto]`

   Esempi buoni:
   - "Bonus condizionatori 2026: detrazione del 50% e tetto a 96.000 euro fino a dicembre"
   - "Prezzi gasolio in Italia: rincaro del 12% in tre mesi, ecco le aree più colpite"
   - "PUN aprile 2026 sotto 90 €/MWh: cosa cambia per chi è nel mercato libero"

   Esempi cattivi (vietati):
   - "Bonus condizionatori 2026: la guida completa" (no dato)
   - "Tutto quello che devi sapere sul bonus condizionatori" (no dato + clickbait vago)
   - "Bonus condizionatori 2026" (no angolo catchy)
2. Scrivere **3 sezioni H2**:
   - H2 #1: sottotema principale (dati, numeri, fatti)
   - H2 #2: secondo sottotema (contesto, cause, reazioni)
   - H2 #3: prospettiva/impatto sui consumatori
   - Ogni sezione: 150-180 parole
3. Integrare i 7 link interni distribuiti nelle 3 sezioni (~2-3 per sezione)
4. Applicare **bold** su: cifre chiave, percentuali, nomi propri rilevanti
5. **Gate**: conteggio parole corpo <= 500. Verifica con: `cat <<'EOF' | wc -w` (incollare H2 + paragrafi, escluso titolo H1)

### Fase 3.5 — Proofreader gate (obbligatorio)

1. Estrarre titolo H1 + corpo articolo (testo plain, senza markup)
2. Eseguire skill `italian-proofreader` su quel testo. NB: la skill è progettata per HTML, ma le checklist (accenti/grammatica/coniugazione/sintassi) si applicano in modo identico al plain text — leggere `work/seo/landing-risparmio/skills/italian-proofreader/SKILL.md` e applicare manualmente le checklist:
   - **Accenti** (priorità massima): perché/poiché/né (acuto) vs è/più/già/sarà/può (grave); parole tronche (qualità, attività, unità)
   - **Grammatica**: concordanza soggetto-verbo, aggettivo-nome, articoli, preposizioni articolate
   - **Verbi**: coniugazione corretta, tempi coerenti, preferire forma attiva
   - **Sintassi**: frasi >30 parole spezzate, soggetto chiaro, niente ambiguità pronominale
3. Applicare ogni correzione segnalata
4. Re-leggere per verificare che le correzioni non abbiano introdotto nuovi errori
5. **Gate**: se il proofreader segnala errori, NON procedere a Fase 4 finché tutti non sono fixati

### Fase 4 — Composizione documento completo

Assemblare nell'ordine esatto:

```
Per cancellarsi, clicca qui.
                                          ← riga vuota
Buongiorno, {{Pix}}
Sono Teresa Monaco, redattrice di Papernest, e editor della sezione del blog
che si occupa delle informazioni e dei temi legati all'energia, alle nuove
tendenze e alla sostenibilità.
Crediamo che potrebbe interessarti il nostro articolo più recente su
[PITCH: 1-2 righe che descrivono il topic adattate dalla notizia fonte —
includere il dato chiave del titolo + scadenza/contesto. Esempio:
"il bonus condizionatori 2026, con detrazione fino al 50% su 96.000 euro
di spesa: una guida pratica per cogliere l'incentivo prima della scadenza
del 31 dicembre."].
Ti inviamo questo articolo pensando che potrebbe essere interessante per te
e per i tuoi lettori. Puoi pubblicarlo così com'è o modificarlo a tuo
piacimento in base alle tue necessità editoriali. Se hai bisogno di immagini
aggiuntive, non esitare a contattarci.
Chiediamo solo che venga specificata la nostra fonte con la seguente
annotazione per motivi di diritti d'autore.
                                          ← riga vuota
<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< INIZIO DEL TESTO
                                          ← riga vuota
[TITOLO H1]
                                          ← riga vuota
[H2 #1]
[Paragrafo con dati + link interni]
                                          ← riga vuota
[H2 #2]
[Paragrafo con dati + link interni]
                                          ← riga vuota
[H2 #3]
[Paragrafo con dati + link interni]
                                          ← riga vuota
<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< FINE DEL TESTO
                                          ← riga vuota
Fonte: papernest.it
                                          ← riga vuota
Se non desideri più ricevere email da Papernest, clicca qui o rispondi a
questa email. Ti rimuoveremo direttamente dalla nostra lista di contatti.
Grazie in anticipo per la tua risposta.
```

Parti fisse (non modificare mai):
- Header: `Per cancellarsi, clicca qui.` → hyperlink a https://www.papernest.it/confidenzialita/
- Intro: tutto tranne la frase PITCH (che varia per topic)
- Footer: testo identico ogni volta → "clicca qui" hyperlink a https://www.papernest.it/confidenzialita/
- `{{Pix}}`: resta come placeholder
- `Fonte: papernest.it` → hyperlink a https://www.papernest.it

### Fase 5 — Generazione DOCX

1. Creare il file DOCX con `python-docx` (installare se necessario: `pip install python-docx`)
2. Formattazione:
   - Titolo H1: bold, font size 18pt
   - H2: bold, font size 14pt
   - Body: Calibri 11pt
   - Bold inline su: cifre, percentuali, importi €, date scadenza, nomi propri di programmi (Conto Termico 3.0, ecobonus, ENEA, F-Gas)
   - Hyperlink attivi (color #0563C1, underline) per: "clicca qui" (header/footer), 7 link interni nel corpo, "papernest.it" nella fonte
3. Salvare in `work/seo/off-page/output/` con nome slug basato sul topic (es. `bonus-condizionatori-2026.docx`)
4. **Template script di riferimento**: `work/seo/off-page/output/_build_bonus_condizionatori.py` — usa `add_hyperlink()` + `write_segments()` con tuple `(kind, text, [url])` dove kind ∈ {plain, bold, link, link_bold}. Copiare e adattare per nuovi articoli

## Output

| Deliverable | Formato | Destinazione |
|-------------|---------|-------------|
| Articolo off-page completo | DOCX | `work/seo/off-page/output/[topic-slug].docx` |

## QA Gates

1. **Conteggio parole**: corpo articolo (INIZIO → FINE) <= 500 parole
2. **Struttura**: esattamente H1 + 3 H2
3. **Titolo H1**: catchy + contiene almeno 1 dato numerico dalle fonti
4. **Link interni**: 7 link da whitelist_links.md, tutti diversi, anchor descrittivi
5. **Dati verificabili**: ogni cifra/dato è tracciabile in almeno una pagina fonte
6. **Proofreader pass**: skill `italian-proofreader` eseguita, zero errori residui
7. **Formato DOCX**: hyperlink attivi, bold applicato, spaziatura corretta
8. **Completezza struttura**: header → intro Teresa Monaco → INIZIO → articolo → FINE → fonte → footer
9. **Nome**: Teresa Monaco (mai altri)

## Esempi reali (output di riferimento)

| File | Topic | Note |
|------|-------|------|
| `output/bonus-condizionatori-2026.docx` | Bonus condizionatori 2026 | 396 parole, fonte: idealista. Template script: `_build_bonus_condizionatori.py` |
| `output/bonus-infissi-2026.docx` | Bonus infissi 2026 | Versione precedente (5 link, no titolo-con-dato) — non usare come template, solo riferimento storico |
| `output/bollette-elettriche-dipendenza-gas-italia.docx` | Bollette/gas | Versione precedente — riferimento storico |
