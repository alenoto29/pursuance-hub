# Giorno 5 — Esercizio Pratico: Reflection Loop

## Obiettivo
Sperimentare il ciclo Genera → Critica → Migliora e misurare il miglioramento tra v1 e v3.

---

## Esercizio A — Reflection su copy (15 min)

### Matteo (Growth): Headline Ads

**Step 1 — Genera:**
```
Genera 3 headline per Google Ads per papernest Italia (comparatore offerte energia). Target: famiglie 30-55 anni che pagano troppo in bolletta. Max 30 caratteri per headline.
```

**Step 2 — Critica:**
```
Valuta criticamente le 3 headline che hai appena generato. Per ciascuna, assegna un punteggio 1-10 su:
- CTR potenziale
- Chiarezza del messaggio
- Hook emotivo
- Differenziazione da competitor

Identifica i 3 problemi principali e cosa manca.
```

**Step 3 — Migliora:**
```
Riscrivi le 3 headline applicando i miglioramenti che hai suggerito nella critica. Per ogni headline riscritta, spiega cosa hai cambiato e perche.
```

**Confronta v1 vs v3:** mettile side-by-side. La v3 e davvero migliore?

### Alessandro (SEO): Meta Description

**Step 1 — Genera:**
```
Genera una meta description per la pagina papernest.it/offerte-luce. Keyword target: "offerte luce". Lunghezza: 150-155 caratteri.
```

**Step 2 — Critica:**
```
Valuta criticamente la meta description. Punteggio 1-10 su:
- Keyword positioning (e all'inizio?)
- Lunghezza (150-155 char?)
- CTA (c'e un invito all'azione?)
- Differenziatore (perche papernest e non un competitor?)
- Emotional hook (tocca un pain point?)

Identifica i problemi e suggerisci miglioramenti specifici.
```

**Step 3 — Migliora:**
```
Riscrivi la meta description applicando tutti i miglioramenti suggeriti. Spiega ogni cambiamento.
```

---

## Esercizio B — Reflection su HTML (10 min)

Esercizio cross (entrambi):

```
Leggi il file campagna-example.html (creato al Giorno 1) e valutalo criticamente su:
1. Design: e professionale? Leggibile? Responsive?
2. Dati: la tabella e chiara? I dati sono presentati bene?
3. UX: un collega potrebbe usarlo in una presentazione?

Per ogni punto sotto 7/10, migliora direttamente il file HTML.
```

Osservate: Claude legge il file, lo critica, e lo migliora — tutto in un ciclo di reflection.

---

## Debrief (5 min)

- [ ] La v3 e oggettivamente migliore della v1?
- [ ] I punteggi della critica erano equi?
- [ ] Quante iterazioni sono servite per un output soddisfacente?
- [ ] So spiegare perche gli LLM sono "migliori critici che creatori"?
- [ ] Saprei riprodurre questo ciclo su qualsiasi tipo di output?

---

## Connessione al Feedback Loop

Il ciclo Genera → Critica → Migliora che hai sperimentato e la base del **feedback loop** del sistema spec-driven:

```
Esecuzione → Output → Valutazione
    ↑                      ↓
    ←── Gotcha + fix ←── Errore trovato
```

Quando trovi un errore in una skill:
1. **Documenta** — aggiungi una Gotcha nella skill (cosa e successo, perche, come evitarlo)
2. **Fix** — modifica la skill per prevenire quell'errore
3. **Testa** — riesegui e verifica che non si ripeta
4. **Committa insieme** — Gotcha update + fix nello stesso commit

La differenza: il reflection loop e una tecnica per migliorare un singolo output. Il feedback loop con Gotchas migliora il **sistema** — la prossima esecuzione della skill non ripetera quell'errore.

---

## Auto-correzione

```
Valuta criticamente l'esercizio che ho appena completato.

CRITERI DI VALUTAZIONE:
- Completezza: tutti i requisiti sono stati soddisfatti? (1-10)
- Qualita prompt/spec: le istruzioni che ho dato erano chiare e complete? (1-10)
- Autonomia: ho lasciato fare l'AI o ho micro-gestito? (1-10)
- Output: il risultato finale e utilizzabile nel mondo reale? (1-10)

Punteggio totale: somma / 40.
```

---

## Rubrica "Superato"

| Criterio | Si / No |
|---|---|
| Ho completato il ciclo Genera → Critica → Migliora? | |
| La v3 e misurabilmente migliore della v1? | |
| So identificare i miglioramenti specifici? | |
| Ho provato anche la reflection sull'HTML? | |
| So spiegare la differenza tra Reflection (migliora un output) e Gotcha feedback loop (migliora il sistema)? | |

---

## Progressi

```markdown
## Giorno 5 — [data di oggi]
**Esercizio**: Reflection Loop (v1 vs v3)
**Punteggio auto**: __/40
**Punteggio revisore**: __/40
**Cosa ho imparato**:
**Cosa migliorare domani**:
```
