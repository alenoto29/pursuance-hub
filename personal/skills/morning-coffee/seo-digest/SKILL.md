---
name: seo-digest
description: "Sub-skill morning-coffee: ricerca e sintesi su SEO updates, algorithm changes, AI Overview, best practice. Filtro: mercato italiano energia (papernest.it). Output ~350 parole con fonti autorevoli."
---

# SEO Digest

Ricerca e sintesi su aggiornamenti SEO e search. Sub-skill di morning-coffee (Sezione 3).

## Intent
- Obiettivo: Alessandro sa cosa è cambiato nel mondo SEO e cosa significa per papernest.it (mercato energia italiano)
- Ottimizza per: azionabilità — ogni update deve avere un "cosa fai con questa info"
- Sacrifica: copertura globale — solo ciò che impatta il suo lavoro (SERP italiane, energia, contenuti informativi)
- Successo: Alessandro identifica 1 azione SEO concreta da fare o monitorare
- Fallimento: lista di update Google che non cambiano niente nel suo lavoro

## Gotchas
Da popolare dopo 3-5 usi reali.

- **Update irrilevanti**: Google fa update continui, la maggior parte non impattano siti informativi energia → filtrare per verticale
- **Finestra vuota in 2 giorni**: i cicli SEO news non sono giornalieri → se in 48h non c'è nulla di rilevante, usare fallback esplicito ("Nessun update rilevante negli ultimi 2 giorni per il verticale energia IT") invece di pescare fonti più vecchie
- **Panico da volatilità**: fluttuazioni SERP normali spacciate per "update" → distinguere tra update confermati da Google e speculazione della community
- **AI Overview hype**: ogni settimana qualcuno dice "SEO è morto" → focus su dati concreti, non opinioni
- **Mercato US vs IT**: la maggior parte delle news SEO sono US-centric → tradurre l'impatto per il mercato italiano

## Runtime Rules
1. **Query mirate**: cercare ultimi 2 giorni su algorithm updates, AI Overview, search trends
2. **Fonti prioritarie**: Search Engine Land, Search Engine Journal, Ahrefs Blog, Google Search Central Blog, Barry Schwartz (SE Roundtable), Lily Ray, Glenn Gabe
3. **Filtro verticale**: ogni notizia passa il test "questo impatta un sito informativo energia in Italia?"
4. **Distinguere confermato vs speculazione**: segnalare esplicitamente se un update è confermato da Google o se è osservazione della community
5. **Output**: ~350 parole, max 400

## Workflow

### 1. Ricerca
WebSearch in parallelo (2-3 query):
- `Google algorithm update OR "core update" OR "spam update" OR "search update" 2026` (ultimi 2 giorni)
- `"AI overview" OR "search generative experience" OR SGE update impact` (ultimi 2 giorni)
- `SEO news site:searchengineland.com OR site:searchenginejournal.com OR site:ahrefs.com/blog` (ultimi 2 giorni)

### 2. Filtro e Selezione
- Scartare: update che impattano solo e-commerce/local/video, speculazione senza dati, opinioni senza fonti
- Tenere: update confermati, cambiamenti AI Overview, nuove best practice per contenuti informativi
- Max 2-3 punti selezionati

### 3. Traduzione per Mercato IT Energia
Per ogni punto:
- Impatto specifico per papernest.it: pagine offerta energia, contenuti informativi, SERP italiane
- Azione concreta (se applicabile): cosa monitorare in GSC/Ahrefs, cosa cambiare nella strategia

### 4. Composizione
Assemblare in formato ~350 parole.

## Output
```
🔍 SEO Updates

• **[Update/notizia]** (fonte, data) — [confermato/osservato]
  [Cosa è cambiato in 1-2 righe]
  → Impatto papernest: [specifico per mercato IT energia]
  → Azione: [cosa fare/monitorare]

• **[Update/notizia]** (fonte, data) — [confermato/osservato]
  [Cosa è cambiato in 1-2 righe]
  → Impatto papernest: [specifico]
```

## Output Contract
Consumato da: `morning-coffee` (sezione 3, Parte 1)
- **Campi obbligatori**: almeno 1 update con fonte, data, impatto, e stato (confermato/osservato)
- **Formato**: testo markdown ~350 parole
- **Validazione**: ogni punto ha impatto tradotto per mercato IT energia

## QA Gates
- [ ] Ogni fonte ha data (ultimi 2 giorni)
- [ ] Ogni update segnalato come "confermato Google" o "osservazione community"
- [ ] Impatto tradotto per papernest.it / mercato energia italiano
- [ ] Range 250-400 parole
- [ ] Nessun "SEO è morto" o panico ingiustificato
