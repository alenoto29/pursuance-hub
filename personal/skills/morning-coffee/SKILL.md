---
name: morning-coffee
description: "Daily briefing via Telegram. Trigger: messaggio mattutino di Alessandro. Produce report 2-5 min con stato progetti, priorità, news (Claude updates, SEO, AI geopolitics, tech), progress piano studi, idea proattiva. Keywords: coffee, report, buongiorno, mattina, briefing."
---

# Morning Coffee

Briefing giornaliero personalizzato. Si attiva quando Alessandro manda un messaggio su Telegram al mattino.

## Intent
- Obiettivo: In 2-5 minuti di lettura, Alessandro sa cosa succede, cosa fare oggi, e ha almeno 1 spunto su cui ragionare
- Ottimizza per: Rilevanza e azionabilità — ogni riga deve valere il tempo di lettura
- Sacrifica: Completezza enciclopedica — meglio 3 cose utili che 10 generiche
- Successo: Alessandro legge e dice "ok, so cosa fare" + almeno 1 cosa lo fa pensare
- Fallimento: Report generico tipo newsletter che viene skippato dopo 3 giorni

## Gotchas
Da popolare dopo 3-5 usi reali.

- **Rischio newsletter**: il report diventa formulaico e prevedibile dopo 1 settimana → variare struttura, tono, focus. Alcuni giorni parti dalla news, altri dall'idea, altri dallo stato progetti
- **News irrilevanti**: notizia AI generica che non impatta il suo workflow → filtrare: "se Alessandro non può fare niente con questa info, non includerla"
- **Stato progetti ovvio**: dirgli cose che sa già perché ci ha lavorato ieri → focus su ciò che potrebbe non sapere (attività su branch paralleli, dipendenze cross-progetto, deadline dimenticate)
- **Idea forzata**: idea proattiva generica per riempire il campo → se non c'è una vera idea, non inventarla. Piuttosto fai una domanda provocatoria

## Runtime Rules
1. **Context scan obbligatorio**: `git log --oneline -20` + file modificati di recente per capire cosa è successo nel repo
2. **News esterne**: max 3, solo se azionabili o rilevanti. Cercare: Claude changelog/updates, Google algorithm update (SEO), AI regulation/geopolitics, tech news rilevante
3. **Lunghezza adattiva**: giornata tranquilla → 2 min (150 parole). Succede roba interessante → 5 min (400 parole). MAI oltre 400 parole
4. **Chiudere con 1 elemento proattivo**: idea collegata a quello che sta facendo, oppure domanda provocatoria, oppure connessione non ovvia tra due cose
5. **Piano studi**: se `study/architettura/PIANO.md` è attivo, includere reminder dell'esercizio del giorno (1 riga con link al piano)
6. **Tono**: collega che prende il caffè con te, non newsletter aziendale. Diretto, zero filler
7. **Se non c'è niente di interessante**: dirlo in 3 righe. "Giornata tranquilla, niente di nuovo. [esercizio del giorno]. Buon lavoro." Non inventare contenuto
8. **Risposta via Telegram**: usare il tool reply di Telegram con il chat_id del messaggio ricevuto

## Input
Messaggio Telegram di Alessandro (qualsiasi contenuto — il trigger è il messaggio stesso, non una keyword).

## Workflow

### 1. Context Scan
- `git log --oneline -20` — attività recente
- Glob file modificati nelle ultime 24-48h nei progetti attivi
- Check `.tmp/` dei progetti attivi per lavori in corso
- Leggere memory files per contesto persistente

### 2. Project Pulse
Per ogni progetto con attività recente (max 3-4):
- 1 riga di stato: cosa è cambiato, cosa è in progress
- Se c'è un blocco o una priorità → evidenziarlo
- Se c'è una dipendenza cross-progetto → segnalarla

### 3. External Scan
WebSearch per (in parallelo, max 2-3 query):
- `"Claude Code" OR "Anthropic" changelog update site:anthropic.com OR site:x.com` (ultimi 3 giorni)
- `Google algorithm update OR "core update"` (ultimi 7 giorni)
- `AI regulation OR "AI news"` (ultimi 3 giorni)

Filtrare: solo notizie dove Alessandro può fare qualcosa o che cambiano il suo contesto. Per ogni news inclusa: titolo + perché gli interessa (1 riga).

### 4. Study Plan Check
- Leggere `study/architettura/PIANO.md`
- Calcolare giorno corrente del piano (basato su data inizio e giorni feriali)
- Proporre esercizio del giorno con link al file

### 5. Proactive Element
Basato sui dati raccolti nei punti 1-4, scegliere UNO tra:
- **Idea**: connessione non ovvia tra qualcosa nel repo e una news/trend
- **Domanda**: "hai considerato che...?" su un aspetto del lavoro in corso
- **Suggerimento**: tool, pattern, approccio che migliorerebbe qualcosa di specifico
- **Provocazione**: sfida intellettuale collegata al piano studi

### 6. Compose & Send
Assemblare in formato Telegram-friendly. Inviare con il tool reply.

## Output

Messaggio Telegram, formato adattivo. Struttura base:

```
Buongiorno! ☀️

📊 Progetti
• [progetto]: [stato, 1 riga]
• [progetto]: [stato, 1 riga]

📰 News
• [titolo] — [perché ti interessa]

📖 Studio: [esercizio del giorno, 1 riga]

💡 [idea / domanda / suggerimento]
```

Regole formato:
- Omettere sezioni vuote (nessuna sezione con "niente di nuovo")
- Se una sezione è ricca, espanderla con sotto-bullet
- Emoji solo come separator di sezione, non nel testo
- No header markdown pesanti — Telegram li rende male, usare bold dove serve

## QA Gates
- [ ] Ogni news ha un "perché ti interessa" — no titoli buttati lì
- [ ] Stato progetti basato su dati reali (git log), non su ipotesi
- [ ] Lunghezza: 150-400 parole
- [ ] Tono conversazionale, non report aziendale
- [ ] Se piano studi attivo → reminder presente
- [ ] Almeno 1 elemento proattivo (idea/domanda/suggerimento)
