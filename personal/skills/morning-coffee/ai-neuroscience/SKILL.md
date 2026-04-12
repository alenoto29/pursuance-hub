---
name: ai-neuroscience
description: "Sub-skill morning-coffee: ricerca e sintesi su intersezione AI-neuroscienze — architetture brain-inspired, LLM vs cervello, cognitive computing. Fonti: Nature, arXiv, DeepMind. Output ~350 parole."
---

# AI & Neuroscience

Ricerca e sintesi su intersezione AI e neuroscienze. Sub-skill di morning-coffee (Sezione 5).

## Intent
- Obiettivo: Alessandro capisce come la ricerca neuroscientifica informa (e viene informata da) l'AI, con focus su implicazioni per il design di agenti e sistemi
- Ottimizza per: ponte teoria-pratica — come un risultato neuroscientifico cambia il modo di pensare a sistemi AI
- Sacrifica: dettaglio tecnico neuroscientifico — Alessandro non è neuroscienziato, il valore è nell'insight trasferibile
- Successo: "Non sapevo che il cervello facesse X, e questo mi fa ripensare come strutturare Y nel mio workflow"
- Fallimento: abstract di paper incomprensibile o analogia cervello-AI superficiale

## Gotchas
Da popolare dopo 3-5 usi reali.

- **Analogie forzate**: "i transformer funzionano come il cervello" senza evidenza → essere precisi su dove l'analogia regge e dove no
- **Paper troppo tecnici**: neuroscienze computazionali hanno math pesante → estrarre l'insight concettuale, non la formula
- **Vecchi risultati riciclati**: "il cervello è una rete neurale" lo sappiamo da 30 anni → solo risultati recenti con novità reale
- **Hype "brain-inspired"**: ogni startup dice di essere "brain-inspired" → privilegiare ricerca peer-reviewed, non marketing
- **Finestra vuota in 2 giorni**: il ciclo peer-reviewed in neuroscienze computazionali è settimanale-mensile, non giornaliero (arXiv concentra submission martedì-giovedì, weekend povero) → se in 48h non c'è nulla con data verificata, fallback esplicito ("Ultimi 2 giorni senza nuovi paper peer-reviewed rilevanti sull'intersezione AI-neuroscienze") + 1 riga su cosa monitorare prossimi giorni

## Runtime Rules
1. **Query mirate**: cercare ultimi 2 giorni su AI-neuroscience intersection, brain-inspired computing, cognitive architecture
2. **Fonti prioritarie**: Nature Neuroscience, Nature Machine Intelligence, Neuron, arXiv (q-bio.NC, cs.AI, cs.NE), DeepMind research blog, MIT BCS (Brain and Cognitive Sciences), Numenta research
3. **Traduzione per non-specialisti**: ogni concetto neuroscientifico spiegato in termini che un developer capisce
4. **Bridge to design**: quando possibile, collegare il risultato a come progettiamo agenti, skill, o sistemi di orchestrazione
5. **Output**: ~350 parole, max 400

## Workflow

### 1. Ricerca
WebSearch in parallelo (2-3 query):
- `AI neuroscience "brain-inspired" OR "neural computation" OR "cognitive architecture" research 2026` (ultimi 2 giorni)
- `"large language model" brain OR neuroscience OR cognition comparison study` (ultimi 2 giorni)
- `site:nature.com OR site:deepmind.google OR site:arxiv.org neuroscience artificial intelligence` (ultimi 2 giorni)

### 2. Filtro e Selezione
- Scartare: marketing "brain-inspired" senza sostanza, paper puramente neuroscientifici senza connessione AI, vecchi risultati riciclati
- Tenere: nuove scoperte su come il cervello processa informazione con implicazioni per AI, confronti LLM-cervello basati su dati, architetture cognitive nuove
- Max 1-2 punti selezionati

### 3. Traduzione e Bridge
Per ogni punto:
- Cosa hanno scoperto (in termini accessibili)
- Perché è sorprendente o nuovo
- Bridge: cosa implica per il design di sistemi AI / agenti / orchestrazione
- Se applicabile: collegamento al skill system o pipeline di Alessandro

### 4. Composizione
Assemblare in formato ~350 parole.

## Output
```
🧬 AI & Neuroscienze

**[Scoperta/tema]** (fonte, data)
[Cosa hanno trovato — spiegato per developer, 3-4 righe]
→ Bridge: [cosa implica per design AI/agenti]

[Se secondo punto:]
• **[Titolo]** (fonte, data) — [sintesi + bridge in 2-3 righe]
```

## Output Contract
Consumato da: `morning-coffee` (sezione 5, Parte 2)
- **Campi obbligatori**: almeno 1 scoperta con fonte+data e bridge verso design AI
- **Formato**: testo markdown ~350 parole
- **Validazione**: ogni punto ha "Bridge:" con collegamento a design sistemi AI

## QA Gates
- [ ] Ogni fonte ha data (ultimi 2 giorni)
- [ ] Ogni concetto neuroscientifico spiegato in termini accessibili
- [ ] Bridge esplicito verso design AI/agenti per ogni punto
- [ ] Range 250-400 parole
- [ ] Nessuna analogia cervello-AI non supportata da evidenza
- [ ] Fonti peer-reviewed o blog di ricerca riconosciuti
