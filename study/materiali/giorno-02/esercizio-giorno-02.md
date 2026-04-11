# Giorno 2 — Esercizio Pratico: Prompt Grading

## Obiettivo
Sperimentare come la qualita del prompt influenza drasticamente la qualita dell'output. Stesso task, 3 prompt diversi.

---

## Esercizio A — Growth (Matteo)

### Prompt 1 — Vago
```
Dammi delle headline per Google Ads.
```

### Prompt 2 — Medio
```
Genera 5 headline per Google Ads per il servizio di comparazione energia di papernest in Italia. Target: famiglie che vogliono risparmiare sulla bolletta.
```

### Prompt 3 — Preciso
```
Genera 5 headline per Google Ads.

CONTESTO: papernest offre un servizio gratuito di comparazione e cambio fornitore energia in Italia. Siamo un comparatore, non un fornitore diretto.

TARGET: famiglie italiane 30-55 anni, proprietari di casa, che pagano troppo in bolletta e cercano alternative concrete.

VINCOLI:
- Max 30 caratteri per headline (limite Google Ads)
- Lingua italiana naturale, no inglesismi
- Almeno una con numero concreto (es. "Risparmia fino a €200/anno")
- Tono affidabile, no click-bait aggressivo
- Non usare "gratis" (politica aziendale)

OUTPUT: tabella con colonne: Headline | Caratteri | Hook emotivo | CTA implicita

Dopo le 5 headline, valuta ciascuna con punteggio 1-10 per CTR potenziale e spiega perche.
```

---

## Esercizio B — SEO (Alessandro)

### Prompt 1 — Vago
```
Analizza la keyword "offerte luce mercato libero".
```

### Prompt 2 — Medio
```
Analizza la keyword "offerte luce mercato libero" per il mercato italiano. Dimmi volume di ricerca stimato, difficulty, e suggerisci 5 keyword correlate.
```

### Prompt 3 — Preciso
```
Analizza la keyword "offerte luce mercato libero" per una strategia SEO.

CONTESTO: papernest.it e un comparatore di offerte energia. Abbiamo gia contenuti posizionati per "offerte luce" ma non per la variante con "mercato libero". Il mercato libero dell'energia in Italia e attivo dal 2024.

OBIETTIVO: capire se vale la pena creare una pagina dedicata o ottimizzare quella esistente.

ANALISI RICHIESTA:
1. Volume di ricerca stimato e trend (crescente/stabile/calante)
2. Search intent: informazionale, commerciale o transazionale?
3. SERP analysis: che tipo di contenuti rankano ora? (guide, comparatori, news?)
4. 10 keyword correlate con volume stimato e intent
5. Content gap: cosa manca nei contenuti attuali dei top 5?
6. Raccomandazione finale: nuova pagina, ottimizzazione, o skip?

OUTPUT: report strutturato con sezioni numerate. Per la raccomandazione, indica effort (basso/medio/alto) e impatto atteso.
```

---

## Istruzioni

1. Apri Claude Code in VS Code
2. Esegui i 3 prompt IN ORDINE (dal vago al preciso) — usa /clear tra uno e l'altro per resettare il contesto
3. Per ogni output, osserva:
   - [ ] Quanto e generico vs specifico?
   - [ ] Ci sono dati concreti o solo generalita?
   - [ ] L'output e utilizzabile cosi com'e nel lavoro reale?
   - [ ] Claude ha dovuto "inventare" o ha lavorato con vincoli chiari?

4. Confronta i 3 output side-by-side

---

## Auto-correzione

```
Valuta criticamente l'esercizio che ho appena completato.

CRITERI DI VALUTAZIONE:
- Completezza: tutti i requisiti sono stati soddisfatti? (1-10)
- Qualita prompt/spec: le istruzioni che ho dato erano chiare e complete? (1-10)
- Autonomia: ho lasciato fare l'AI o ho micro-gestito? (1-10)
- Output: il risultato finale e utilizzabile nel mondo reale? (1-10)

Per ogni criterio con punteggio < 7, suggerisci come migliorare.
Punteggio totale: somma / 40.
```

---

## Rubrica "Superato"

| Criterio | Si / No |
|---|---|
| Ho eseguito tutti e 3 i prompt per il mio dominio? | |
| La differenza di qualita tra P1, P2 e P3 e visibile? | |
| So spiegare PERCHE il P3 produce output migliore? | |
| Ho usato /clear tra un prompt e l'altro? | |
| So spiegare cos'e un'API, system prompt, e perche il contesto batte la formulazione del prompt? | |

**Target Giorno 2**: 5/5 check.

---

## Progressi

```markdown
## Giorno 2 — [data di oggi]
**Esercizio**: Prompt Grading (3 livelli)
**Punteggio auto**: __/40
**Punteggio revisore**: __/40
**Cosa ho imparato**:
**Cosa migliorare domani**:
```
