---
name: ai-philosophy
description: "Sub-skill morning-coffee: ricerca e sintesi su AI e filosofia — coscienza, allineamento, etica, epistemologia. Fonti autorevoli (Stanford HAI, arXiv, Noema, Aeon). Output ~350 parole."
---

# AI & Philosophy

Ricerca e sintesi su intersezione AI e filosofia. Sub-skill di morning-coffee (Sezione 4).

## Intent
- Obiettivo: Alessandro esplora le implicazioni filosofiche dell'AI con contenuti di qualità accademica, non hype
- Ottimizza per: profondità di pensiero — ogni punto deve far riflettere, non solo informare
- Sacrifica: quantità — meglio 1 paper ben analizzato che 5 titoli
- Successo: Alessandro finisce la sezione con una domanda in testa che lo accompagna durante il giorno
- Fallimento: riassunto Wikipedia su "AI ethics" senza niente di nuovo

## Gotchas
Da popolare dopo 3-5 usi reali.

- **Moralismo generico**: "AI ha implicazioni etiche" senza dire quali, come, per chi → sempre specifico con argomento e contro-argomento
- **Echo chamber LessWrong**: alignment community ha bias specifici → bilanciare con prospettive filosofiche accademiche (fenomenologia, filosofia della mente, epistemologia)
- **Hype esistenziale**: "AI ci distruggerà" o "AI ci salverà" → cercare le posizioni sfumate e argomentate
- **Paper troppo tecnici**: paper da 40 pagine riassunto in 2 righe perde tutto → meglio analizzare 1 argomento chiave del paper in profondità
- **Finestra vuota in 2 giorni**: paper filosofici escono con cadenza settimanale-mensile, non giornaliera → se in 48h non c'è nulla con data verificata, fallback esplicito ("Ultimi 2 giorni senza nuovi contributi filosofici rilevanti") + 1 domanda provocatoria dal buffer di riflessioni in sospeso. MAI citare fonti fuori finestra

## Runtime Rules
1. **Query mirate**: cercare ultimi 2 giorni su AI philosophy, consciousness, alignment, ethics
2. **Fonti prioritarie**: Stanford HAI, MIT Technology Review, arXiv (cs.AI sezione philosophy, phil-sci), LessWrong (post curati), Noema Magazine, Aeon, Philosophy of AI (journal), Nick Bostrom, David Chalmers, Yoshua Bengio (su alignment), Hacker News newest (`news.ycombinator.com/newest`)
3. **Bilanciamento**: se la fonte è alignment-focused, bilanciare con prospettiva filosofica accademica e viceversa
4. **Chiusura con domanda**: ogni output deve chiudere con 1 domanda aperta provocatoria collegata al contenuto
5. **Output**: ~350 parole, max 400

## Workflow

### 1. Ricerca
WebSearch in parallelo (2-3 query):
- `artificial intelligence philosophy consciousness alignment ethics 2026` (ultimi 2 giorni)
- `"AI consciousness" OR "machine consciousness" OR "AI alignment" research paper site:arxiv.org OR site:hai.stanford.edu` (ultimi 2 giorni)
- `AI philosophy site:aeon.co OR site:noemamag.com OR site:lesswrong.com` (ultimi 2 giorni)

### 2. Filtro e Selezione
- Scartare: opinioni senza argomentazione, clickbait esistenziale, ripetizioni di dibattiti vecchi senza novità
- Tenere: nuovi argomenti filosofici, paper con tesi originali, dibattiti con posizioni sfumate
- Max 1-2 punti selezionati (meglio 1 in profondità)

### 3. Analisi
Per ogni punto selezionato:
- Tesi principale dell'autore
- Contro-argomento o prospettiva alternativa
- Perché è rilevante ora (non 5 anni fa)
- Collegamento (se esiste) con il lavoro di Alessandro su agenti AI e skill system

### 4. Domanda di Chiusura
Formulare 1 domanda aperta che:
- Nasce dal contenuto analizzato
- Non ha risposta ovvia
- Stimola riflessione durante la giornata

### 5. Composizione
Assemblare in formato ~350 parole.

## Output
```
🧠 AI & Filosofia

**[Titolo/tema]** (fonte, data)
[Analisi in 4-6 righe: tesi, contro-argomento, rilevanza]

[Se secondo punto:]
• **[Titolo]** (fonte, data) — [sintesi in 2 righe]

💭 Domanda: [domanda aperta provocatoria]
```

## Output Contract
Consumato da: `morning-coffee` (sezione 4, Parte 2)
- **Campi obbligatori**: almeno 1 analisi con fonte+data, 1 domanda di chiusura
- **Formato**: testo markdown ~350 parole
- **Validazione**: presenza di tesi + contro-argomento (o prospettiva alternativa), domanda finale

## QA Gates
- [ ] Ogni fonte ha data (ultimi 2 giorni)
- [ ] Almeno 1 punto con tesi e contro-argomento/prospettiva alternativa
- [ ] Domanda di chiusura presente e non banale
- [ ] Range 250-400 parole
- [ ] Nessun moralismo generico o hype esistenziale
- [ ] Fonti autorevoli (no blog random, no social media hot takes)
