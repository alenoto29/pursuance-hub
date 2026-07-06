---
name: content-differentiation-checker
description: "Verifica rischio crawler/indexing da contenuto duplicato nei build HTML pag-verticali-offerte con word 4-gram Jaccard. Usare per difference >= 85%, duplicate content, doorway/thin variation, spam update, codice_intro.html, codice_testo.html, offerte-vert e fornitori-vert."
---

# Content Differentiation Checker

Controlla che intro, body e pagine complete delle verticali offerte/fornitori siano almeno all'85% differenti tra loro.

## Intent

- Obiettivo: misurare in modo riproducibile la similarita testuale tra tutti i build HTML di `offerte-vert/` e `fornitori-vert/`, includendo `intro`, `text` e pagina completa `intro+testo`.
- Ottimizza per: individuare segnali di duplicate content, doorway page, thin variation e boilerplate rigenerato che un crawler puo interpretare come pagine troppo simili.
- Sacrifica: giudizio semantico fine; la metrica misura wording condiviso, non qualita editoriale o correttezza dei dati.
- Successo: ogni coppia di pagine ha Jaccard similarity `<= 0.15` su word 4-gram, quindi difference `>= 0.85`.
- Fallimento: almeno una coppia supera `0.15`, oppure il parser include CSS/JS/JSON-LD/shortcode falsando la misurazione.

## Gotchas

- La soglia si applica globalmente: `offerte-vert` contro `fornitori-vert`, non solo dentro la stessa cartella.
- Gli intro sono brevi e sensibili al boilerplate: una sola frase metodologica ripetuta puo spostare molto la metrica.
- Il body va controllato da solo: e il punto dove Google puo vedere template ripetuti su offerte, metodo, switch, voltura, subentro, allaccio, assistenza e recensioni.
- La pagina completa `intro+testo` va controllata separatamente: un intro molto diverso non compensa un body troppo uguale se il segnale complessivo resta da doorway/thin variation.
- Lo script misura testo visibile HTML: ignora `<style>`, `<script>`, `<noscript>`, `<svg>`, `<template>`, JSON-LD, shortcode WP e markup.
- Dati tecnici, prezzi, nomi offerte, codici ARERA, CTA, schema e link importanti non vanno alterati per superare la soglia.
- Se due pagine condividono molte offerte identiche, la soglia 85% richiede una vera architettura editoriale diversa, non sinonimi locali.
- Le pipeline possono rigenerare boilerplate duplicato: rieseguire questo gate dopo ogni rebuild.
- `metadata.json`, `schema_full.json` e `.validation/seo_frame_*.json` non entrano nella metrica, ma vanno verificati quando cambiano H2, FAQ o intent.
- File vuoti o placeholder vengono segnalati come warning: non violano Jaccard, ma non sono build editoriali validi.
- Aggiungere testo generico solo per abbassare la similarita e un rischio SEO: preferire sezioni realmente diverse per angolo, ordine argomentativo, esempi e ritmo.
- Citazioni/commenti reali possono restare identici se sono fonti utente; se causano match, segnalarlo invece di parafrasarle.

## Runtime Rules

1. Usa metrica primaria `word 4-gram Jaccard`: `similarity = intersection / union`, `difference = 1 - similarity`.
2. Threshold default: `--threshold 0.15`; sopra soglia lo script termina con exit code 1.
3. Scope default `--mode all`: controlla tre gruppi separati:
   - `intro`: `codice_intro.html`, `01_intro.html`, `*_intro.html`, `*_intro_WORKING.html`;
   - `text`: `codice_testo.html`, `*_testo.html`, `*_testo_WORKING.html`;
   - `page`: coppie complete `intro+testo` nella stessa directory build.
4. Non includere `.tmp/`, `__pycache__/`, `components/`, CSS, JS, SVG, JSON-LD, template o shortcode WP nel testo misurato.
5. Ordinare le violazioni per similarity decrescente e mostrare almeno le prime 20 coppie piu simili per ciascun gruppo.
6. Se una coppia fallisce, riscrivere wording e architettura editoriale; non toccare prezzi, offerte, CTA, schema o dati ARERA.
7. Dopo ogni riscrittura, rilanciare lo script e salvare nel report max similarity finale per `intro`, `text` e `page`.
8. Per debug usare `--show-overlap N` per vedere gli n-gram condivisi da riscrivere.

## Test Prompt

- "Controlla tutte le pagine offerte e fornitori: ogni coppia deve essere almeno 85% diversa e voglio il ranking dei rischi crawler."
- "Dopo aver rigenerato Edison gas, verifica che non sia tornato boilerplate duplicato rispetto a A2A, Enel, Eni, Sorgenia e offerte-vert."
- Edge case: "Esegui il controllo con un build vuoto o placeholder e segnala warning senza far passare una pagina come validata editorialmente."

## Input

- Root progetto: default `work/seo/pag-verticali-offerte/`.
- Opzionali:
  - `--threshold 0.15`
  - `--ngram 4`
  - `--top 30`
  - `--mode all|intro|text|page`
  - `--json`
  - `--show-overlap 10`

Esempio:

```bash
python3 work/seo/pag-verticali-offerte/skills/content-differentiation-checker/scripts/check_similarity.py --root work/seo/pag-verticali-offerte --threshold 0.15 --top 30
```

## Workflow

1. Scopri i build HTML nello scope default.
2. Raggruppa separatamente intro, testo e pagina completa `intro+testo`.
3. Estrai testo visibile con parser HTML, escludendo blocchi non editoriali e non visibili.
4. Normalizza lowercase, apostrofi, punteggiatura, URL e shortcode.
5. Genera word shingles da 4 parole.
6. Calcola Jaccard per ogni coppia dentro il gruppo.
7. Stampa ranking delle coppie piu vicine e warning sui file vuoti.
8. Se `similarity > threshold`, segnala rischio crawler/indexing e termina con exit code 1.
9. Se tutto passa, stampa max similarity e conferma `PASS`.

## Output

- Console report con:
  - root e soglia;
  - numero file in scope;
  - gruppo controllato (`intro`, `text`, `page`);
  - warning file vuoti;
  - top coppie per similarity;
  - violazioni sopra soglia;
  - verdict `PASS` o `FAIL`.
- JSON opzionale con `files`, `pairs`, `violations`, `warnings`, `threshold`, `ngram`.

## QA Gates

- `similarity <= 0.15` per ogni coppia.
- `difference >= 0.85` per ogni coppia.
- Gate applicato a `intro`, `text` e `page`.
- Nessun file editoriale vuoto ignorato senza warning.
- Script eseguibile solo con standard library Python 3.
- Exit code 1 quando esistono violazioni, exit code 0 quando tutte le coppie passano.
