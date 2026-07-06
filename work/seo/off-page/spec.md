# Spec — Off-Page Article Generator (Whale)

## Obiettivo

Dato un URL di una pagina web (notizia, report, comunicato), generare un articolo off-page SEO confezionato in DOCX pronto per l'outreach email Papernest.

## Input

| Campo | Tipo | Obbligatorio | Note |
|-------|------|:---:|-------|
| URL fonte | string | si | Pagina web da cui estrarre il topic e i dati |

## Output

File DOCX con questa struttura esatta:

```
Per cancellarsi, clicca qui.

Buongiorno, {{Pix}}
Sono Teresa Monaco, redattrice di Papernest, e editor della sezione del blog
che si occupa delle informazioni e dei temi legati all'energia, alle nuove
tendenze e alla sostenibilità.
Crediamo che potrebbe interessarti il nostro articolo più recente su [PITCH
1-2 righe sul topic dell'articolo, adattato dalla notizia fonte].
Ti inviamo questo articolo pensando che potrebbe essere interessante per te
e per i tuoi lettori. Puoi pubblicarlo così com'è o modificarlo a tuo
piacimento in base alle tue necessità editoriali. Se hai bisogno di immagini
aggiuntive, non esitare a contattarci.
Chiediamo solo che venga specificata la nostra fonte con la seguente
annotazione per motivi di diritti d'autore.

<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< INIZIO DEL TESTO

[TITOLO H1: giornalistico, incisivo, con keyword principale]

[H2 #1: primo sottotema]
[Paragrafo 150-180 parole con dati dalla fonte + 1-2 link interni]

[H2 #2: secondo sottotema]
[Paragrafo 150-180 parole con dati dalla fonte + 1-2 link interni]

[H2 #3: terzo sottotema — prospettiva/impatto consumatori]
[Paragrafo 150-180 parole con dati dalla fonte + 1-2 link interni]

<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< FINE DEL TESTO

Fonte: papernest.it

Se non desideri più ricevere email da Papernest, clicca qui o rispondi a
questa email. Ti rimuoveremo direttamente dalla nostra lista di contatti.
Grazie in anticipo per la tua risposta.
```

## Regole contenuto

1. **500 parole max** nel corpo (da INIZIO a FINE, titolo escluso)
2. **3 H2 obbligatori** — nomi descrittivi, non generici
3. **Tono giornalistico** — informativo, autorevole, senza opinioni personali
4. **Dati dalla fonte** — cifre, nomi, date vengono SOLO dalla pagina sorgente. Zero invenzioni
5. **Nessuna immagine** — mai

## Regole link interni

1. **Fonte**: `work/seo/spec_offerte_ready/references/link_pool.md` (633+ URL)
2. **Densità**: ~1 link ogni 100 parole → 5 link nel corpo articolo
3. **Pertinenza**: ogni link deve essere semanticamente collegato alla frase in cui appare
4. **Anchor text**: descrittivo e naturale (es. "confrontare le offerte gas", "mercato libero dell'energia")
5. **Mai "clicca qui"** come anchor
6. **Tutti diversi**: nessun URL ripetuto

## Regole formattazione DOCX

1. Bold sui dati chiave (cifre, percentuali, nomi propri rilevanti)
2. Spaziatura corretta tra sezioni
3. "clicca qui" nel header e footer devono essere hyperlink attivi:
   - Header: https://www.papernest.it/confidenzialita/
   - Footer: https://www.papernest.it/confidenzialita/
4. `{{Pix}}` resta come placeholder (viene sostituito dal tool di invio)
5. Fonte "papernest.it" con hyperlink a https://www.papernest.it

## Pipeline di esecuzione

### Step 1 — Scraping e analisi fonte
- Fetch del contenuto dalla URL
- Estrarre: topic principale, dati/cifre chiave, sottotemi, date, nomi
- Se la pagina è vuota o non accessibile: STOP con errore

### Step 2 — Selezione link interni
- Leggere `link_pool.md`
- Selezionare 5 URL pertinenti al topic dell'articolo
- Per ogni link, definire l'anchor text

### Step 3 — Stesura articolo
- Scrivere titolo H1 + 3 sezioni H2
- Inserire dati dalla fonte (mai inventare)
- Integrare i 5 link interni con anchor text naturale
- Verificare: <= 500 parole corpo

### Step 4 — Composizione documento completo
- Assemblare: header unsubscribe + intro Teresa Monaco + delimitatori + articolo + footer
- Adattare il pitch nell'intro al topic specifico

### Step 5 — Generazione DOCX
- Creare file DOCX formattato
- Verificare hyperlink attivi (header, footer, link interni, fonte)
- Output nella directory `work/seo/off-page/output/`

## Criteri di accettazione

- [ ] Corpo articolo <= 500 parole
- [ ] Esattamente 3 H2
- [ ] 5 link interni da link_pool.md, tutti diversi, anchor descrittivo
- [ ] Zero dati inventati — tutto tracciabile alla fonte
- [ ] Struttura DOCX completa (header → intro → INIZIO → articolo → FINE → fonte → footer)
- [ ] Hyperlink funzionanti (clicca qui header/footer, link interni, fonte)
- [ ] Nome: Teresa Monaco (mai altri nomi)
- [ ] Nessuna immagine
