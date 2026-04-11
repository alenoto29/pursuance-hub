# Giorno 6 — Esercizio Pratico: Plan Mode su Task Reale

## Obiettivo
Usare /plan su un task complesso. NON guidare gli step — dare l'obiettivo e valutare il piano che Claude produce.

---

## Esercizio (20 min)

Ciascuno da a Claude Code un obiettivo di alto livello e usa /plan.

### Matteo (Growth)

```
/plan

Crea un report HTML interattivo che analizza le performance delle campagne Google Ads del mercato italiano.

INPUT: il file campagne-q1.csv nella cartella corrente

IL REPORT DEVE INCLUDERE:
- Tabella comparativa di tutte le campagne (ordinabile)
- Grafico CPA per campagna (bar chart con Chart.js)
- Grafico trend CTR (line chart)
- Sezione "Insight" con 3 pattern identificati dai dati
- Sezione "Next Steps" con 3 azioni concrete

CRITERI DI SUCCESSO:
- File HTML autonomo (solo CDN Chart.js come dipendenza)
- Dati reali dal CSV, non inventati
- Design professionale dark theme
- Lingua italiana
```

### Alessandro (SEO)

```
/plan

Crea un'analisi competitor completa per la keyword "offerte luce" con confronto tra papernest.it e i top 3 competitor.

COMPETITOR: segugio.it, facile.it, selectra.net

PER OGNI COMPETITOR ANALIZZA:
- Title tag, meta description, H1
- Struttura heading (H2/H3)
- Tipo di contenuto e word count stimato
- Presenza tabella comparativa, filtri, CTA
- Structured data (FAQ, Product schema)

OUTPUT: report HTML con tabella comparativa, 3 gap dove siamo indietro, 3 punti di forza nostri, 5 azioni prioritizzate con impatto/effort.

CRITERI: dati basati su ricerca reale (WebSearch), non inventati. Report presentabile al team.
```

---

## Cosa fare durante il Plan Mode

1. **Claude esplora** — osserva senza intervenire
2. **Claude presenta il piano** — LEGGILO TUTTO
3. **Valuta il piano** con queste domande:
   - [ ] Il piano e completo? Copre tutti i requisiti?
   - [ ] L'ordine degli step ha senso?
   - [ ] Mancano edge case? Mancano vincoli specifici (non generici)? I criteri di successo sono misurabili?
   - [ ] La stima di complessita e realistica?
   - [ ] C'e qualcosa che farei diversamente?
4. **Dai feedback strutturato** (se serve): "Il piano e buono ma manca X" oppure "Aggiungi uno step per Y"
5. **Approva** e lascia eseguire

---

## Debrief (10 min)

Confrontate i piani:
- Chi ha ottenuto un piano migliore? Perche?
- L'obiettivo era sufficientemente chiaro?
- Cosa cambiereste nella prossima spec?
- Avete resistito alla tentazione di guidare gli step? (onesta!)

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
| Ho usato /plan (non prompt normale)? | |
| NON ho guidato gli step durante la pianificazione? | |
| Ho valutato il piano con le 5 domande? | |
| Ho dato feedback strutturato (non generico)? | |
| So spiegare la differenza tra Spec (specifica eseguibile con criteri misurabili) e Prompt (richiesta generica)? | |

---

## Progressi

```markdown
## Giorno 6 — [data di oggi]
**Esercizio**: Plan Mode su task reale
**Punteggio auto**: __/40
**Punteggio revisore**: __/40
**Cosa ho imparato**:
**Cosa migliorare domani**:
```
