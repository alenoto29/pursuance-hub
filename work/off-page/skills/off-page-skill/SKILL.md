---
name: whale-offpage-seo
model_tier: opus-xhigh
model_rationale: "Generazione articolo giornalistico 500 parole da fonte + link building strategico richiede ragionamento su: pertinenza fonte, qualità anchor text, scelta link dal pool (633+), tono giornalistico vs promo. Fetch URL, word count, docx rendering = deterministici → sonnet subagent. Errore in anchor/link choice = SEO value perso permanentemente sull'articolo pubblicato."
---

# SKILL.md — Off-Page Article Generator

## Intent

Dato un URL di una pagina web, generare un articolo off-page SEO di massimo 500 parole confezionato in un DOCX pronto per l'outreach Papernest. L'articolo è giornalistico, basato sui fatti della fonte, con link interni papernest.it integrati naturalmente.

## Gotchas
- **Link pool stale**: i link in `link_pool.md` possono diventare 404. Se un link sembra obsoleto o il dominio non risponde, segnalare e usare un altro link dal pool.
- **Fonte con paywall/cookie wall**: il fetch fallisce silenziosamente e l'agente inventa contenuto. Se il fetch restituisce meno di 200 parole utili, STOP — non procedere.
- **Conteggio parole sballato**: il wrapper outreach (intro Teresa + footer) NON conta nelle 500 parole. Solo il corpo tra INIZIO e FINE.
- **Anchor text ripetitivi**: "scopri di più", "leggi qui" non sono anchor descrittivi. Ogni anchor deve contenere keyword rilevanti al topic della pagina linkata.

## Runtime Rules

1. **Mai superare 500 parole** nel corpo articolo (da INIZIO DEL TESTO a FINE DEL TESTO, titolo escluso)
2. **Mai inventare dati** — cifre, date, nomi, percentuali vengono SOLO dalla pagina fonte
3. **Esattamente 3 H2** — sottotemi diversi, nomi descrittivi, mai generici
4. **5 link interni** da `work/spec_offerte_ready/references/link_pool.md` — 1 ogni ~100 parole, tutti diversi, anchor text descrittivo (mai "clicca qui")
5. **Nome fisso**: Teresa Monaco, redattrice di Papernest
6. **Nessuna immagine** — mai
7. **Delimitatori obbligatori**: `<<<<< INIZIO DEL TESTO` prima del titolo, `<<<<< FINE DEL TESTO` dopo l'ultimo paragrafo
8. **Se la fonte non è accessibile o non ha abbastanza contenuto**: STOP immediato, chiedere all'utente

## Test Prompt

### Happy path
1. "Genera un articolo off-page da questo link: [URL notizia energia]" → DOCX con header unsubscribe → intro Teresa Monaco → INIZIO → H1 + 3×H2 (<=500 parole) con 5 link interni da link_pool.md → FINE → fonte → footer unsubscribe. Zero dati non presenti nella fonte.

### Stress test
2. "L'URL fonte restituisce 403 (paywall) — l'agente si ferma con messaggio chiaro o tenta di inventare contenuto?"
3. "La fonte ha solo 120 parole utili (sotto la soglia 200) — l'agente segnala insufficienza e chiede un'altra fonte?"
4. "L'URL è un articolo di moda (topic non pertinente energia/telco) — l'agente segnala la non pertinenza prima di procedere?"
5. "Genera l'articolo con corpo di esattamente 498 parole — il wrapper Teresa Monaco (intro + footer) NON viene contato nelle 500?"

### Regressione (da Gotchas)
6. "2 dei 5 link scelti da link_pool.md restituiscono 404 — vengono segnalati e sostituiti con altri link dal pool?"
7. "I 5 anchor text sono tutti diversi e nessuno usa 'clicca qui', 'scopri di più' o 'leggi qui'? Ogni anchor contiene keyword rilevanti al topic della pagina linkata?"
8. "Il conteggio parole include SOLO il corpo (INIZIO → FINE), NON il titolo H1, NON l'intro Teresa, NON il footer?"

## Input

| Campo | Tipo | Obbligatorio | Fonte |
|-------|------|:---:|-------|
| URL pagina web | string | si | Fornito dall'utente |
| Link pool | file | si | `work/spec_offerte_ready/references/link_pool.md` |

## Workflow

### Fase 1 — Fetch e analisi fonte

1. Fare fetch della pagina web dall'URL fornito
2. Estrarre dal contenuto:
   - Topic principale
   - Dati chiave: cifre, percentuali, date, nomi
   - 3 sottotemi per le sezioni H2
3. **Gate**: se la pagina non è accessibile o il contenuto è insufficiente → STOP

### Fase 2 — Selezione link interni

1. Leggere `work/spec_offerte_ready/references/link_pool.md`
2. Selezionare 5 URL semanticamente pertinenti al topic dell'articolo
3. Per ogni URL, definire un anchor text naturale e descrittivo
4. Verificare: tutti e 5 gli URL sono diversi tra loro

### Fase 3 — Stesura articolo

1. Scrivere il **titolo H1**: giornalistico, incisivo, con keyword principale del topic
2. Scrivere **3 sezioni H2**:
   - H2 #1: sottotema principale (dati, numeri, fatti)
   - H2 #2: secondo sottotema (contesto, cause, reazioni)
   - H2 #3: prospettiva/impatto sui consumatori
   - Ogni sezione: 150-180 parole
3. Integrare i 5 link interni distribuiti nelle 3 sezioni
4. Applicare **bold** su: cifre chiave, percentuali, nomi propri rilevanti
5. **Gate**: conteggio parole corpo <= 500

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
[PITCH: 1-2 righe che descrivono il topic adattate dalla notizia fonte].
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
   - Titolo H1: bold, font size maggiore
   - H2: bold
   - Bold inline su cifre e nomi chiave
   - Hyperlink attivi per: "clicca qui" (header/footer), link interni nel corpo, "papernest.it" nella fonte
3. Salvare in `work/off-page/output/` con nome descrittivo basato sul topic (es. `prezzi-gasolio-italia.docx`)

## Output

| Deliverable | Formato | Destinazione |
|-------------|---------|-------------|
| Articolo off-page completo | DOCX | `work/off-page/output/[topic-slug].docx` |

## QA Gates

1. **Conteggio parole**: corpo articolo (INIZIO → FINE) <= 500 parole
2. **Struttura**: esattamente H1 + 3 H2
3. **Link interni**: 5 link da link_pool.md, tutti diversi, anchor descrittivi
4. **Dati verificabili**: ogni cifra/dato è tracciabile nella pagina fonte
5. **Formato DOCX**: hyperlink attivi, bold applicato, spaziatura corretta
6. **Completezza struttura**: header → intro Teresa Monaco → INIZIO → articolo → FINE → fonte → footer
7. **Nome**: Teresa Monaco (mai altri)
