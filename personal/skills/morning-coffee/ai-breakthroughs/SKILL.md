---
name: ai-breakthroughs
description: "Sub-skill morning-coffee: ricerca e sintesi su scoperte AI clamorose — nuovi modelli, benchmark, capacità emergenti. Focus innovazione e complessità tecnica, no hype. Fonti: arXiv, labs ufficiali. Output ~350 parole."
---

# AI Breakthroughs

Ricerca e sintesi su scoperte AI recenti e significative. Sub-skill di morning-coffee (Sezione 6).

## Intent
- Obiettivo: Alessandro conosce le scoperte AI più significative della settimana, con focus su innovazione reale e complessità tecnica
- Ottimizza per: segnale su rumore — solo scoperte che cambiano qualcosa, non annunci marketing
- Sacrifica: copertura completa — meglio 1 breakthrough analizzato bene che 5 titoli
- Successo: Alessandro capisce cosa è stato scoperto, perché è significativo, e quali implicazioni ha
- Fallimento: lista di "X rilascia nuovo modello" senza analisi tecnica

## Gotchas
Da popolare dopo 3-5 usi reali.

- **Hype da annuncio**: ogni lab annuncia "il modello più potente di sempre" → guardare i benchmark, i paper, le limitazioni
- **Benchmark gaming**: SOTA su benchmark X non significa breakthrough reale → cercare capacità emergenti qualitative, non solo numeri
- **Marketing vs ricerca**: blog post aziendale ≠ paper peer-reviewed → privilegiare paper con methodology e risultati replicabili
- **Recency bias**: scoperta di 2 giorni fa sembra più importante di quella di 2 settimane fa → valutare per impatto reale, non per novità
- **Complessità esclusa**: semplificare troppo un risultato tecnico complesso → mantenere la complessità che rende la scoperta significativa
- **Finestra vuota in 2 giorni**: il ritmo reale dei breakthrough è settimanale/mensile — il ciclo "paper → discussion → consensus che è davvero breakthrough" richiede 5-7 giorni → se in 48h non c'è nulla con paper/annuncio primario verificato, fallback esplicito ("Ultimi 2 giorni senza nuovi breakthrough sostanziali — solo annunci incrementali") + elenco di cosa è stato scartato e perché. MAI spacciare annunci marketing o fonti fuori finestra

## Runtime Rules
1. **Query mirate**: cercare ultimi 2 giorni su AI breakthroughs, nuovi modelli, capacità emergenti
2. **Fonti prioritarie**: arXiv (cs.AI, cs.LG, cs.CL, cs.CV), Google DeepMind blog, OpenAI research, Anthropic research, Meta AI (FAIR), Papers With Code, Hugging Face blog, Hacker News newest (`news.ycombinator.com/newest`)
3. **Gerarchia di credibilità**: paper arXiv > blog di ricerca del lab > coverage giornalistica > tweet/post social
4. **Analisi tecnica accessibile**: spiegare la complessità tecnica in modo che un developer non-ML capisce, senza banalizzare
5. **Implicazioni concrete**: per ogni scoperta, "cosa significa in pratica" — per l'industria, per il suo workflow, per il futuro
6. **Output**: ~350 parole, max 400

## Workflow

### 1. Ricerca
WebSearch in parallelo (2-3 query):
- `AI breakthrough OR "state of the art" OR "new model" research paper 2026` (ultimi 2 giorni)
- `site:arxiv.org "artificial intelligence" OR "machine learning" OR "language model" breakthrough` (ultimi 2 giorni)
- `AI announcement OR release OR research site:deepmind.google OR site:openai.com OR site:anthropic.com OR site:ai.meta.com` (ultimi 2 giorni)

### 2. Filtro e Selezione
- Scartare: annunci marketing senza paper, benchmark improvements incrementali (<5%), modelli minori senza novità architetturale
- Tenere: capacità emergenti nuove, breakthrough architetturali, risultati che cambiano assunzioni precedenti, scaling law nuove
- Max 1-2 scoperte selezionate (privilegiare qualità)

### 3. Analisi Tecnica
Per ogni scoperta:
- **Cosa**: descrizione accessibile ma non banalizzata
- **Perché è significativo**: cosa cambia rispetto allo stato dell'arte precedente
- **Come funziona**: intuizione tecnica (non formula, ma meccanismo)
- **Limitazioni**: cosa NON può fare, dove fallisce
- **Implicazioni**: cosa significa per l'industria e per il lavoro di Alessandro

### 4. Composizione
Assemblare in formato ~350 parole.

## Output
```
🚀 Scoperte AI

**[Nome scoperta/modello]** (lab, data) — [paper link se disponibile]
[Cosa è — spiegazione accessibile, 3-4 righe]
[Perché è significativo — 2-3 righe]
[Limitazioni — 1-2 righe]
→ Implicazioni: [cosa cambia in pratica]

[Se seconda scoperta:]
• **[Nome]** (lab, data) — [sintesi + significato in 3-4 righe]
```

## Output Contract
Consumato da: `morning-coffee` (sezione 6, Parte 2)
- **Campi obbligatori**: almeno 1 scoperta con lab+data, spiegazione, significato, e implicazioni
- **Formato**: testo markdown ~350 parole
- **Validazione**: ogni scoperta ha paper/annuncio ufficiale come fonte (no speculazione)

## QA Gates
- [ ] Ogni scoperta ha fonte primaria (paper o annuncio ufficiale del lab)
- [ ] Data di pubblicazione verificata (ultimi 2 giorni)
- [ ] Spiegazione tecnica accessibile ma non banalizzata
- [ ] Limitazioni menzionate (non solo hype)
- [ ] Implicazioni concrete presenti
- [ ] Range 250-400 parole
- [ ] Nessun annuncio marketing spacciato per breakthrough
