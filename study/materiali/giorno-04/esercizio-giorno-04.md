# Giorno 4 — Esercizio Pratico: Pipeline 3 Step vs Prompt Singolo

## Obiettivo
Sperimentare in prima persona la differenza tra un prompt singolo e una pipeline a step. Stesso task, due approcci.

---

## Parte 1: Pipeline (15 min)

Esegui la pipeline sul TUO dominio. Tra ogni step, leggi l'output e valuta prima di procedere (gate check).

> Questo e il pattern **Gate Check**: valutare l'output di ogni step prima di procedere al successivo. Nei sistemi avanzati, questo diventa un **Human Gate** — approvazione umana obbligatoria prima di passare alla fase successiva.

### Matteo (Growth) — 3 Step

**Step 1:**
```
Leggi il file campagne.csv nella cartella corrente. Riassumi: quante campagne ci sono, budget totale, range di CPA, campagna migliore e peggiore. Solo fatti, niente opinioni.
```
*Gate check: i numeri sono corretti? Manca qualcosa?* (salva l'output in `.tmp/` se vuoi riprendere da qui)

**Step 2:**
```
Basandoti sul riassunto precedente, identifica 3 pattern: cosa accomuna le campagne con CPA basso? E quelle con CPA alto? Ci sono correlazioni budget-performance? Supporta ogni pattern con dati concreti dall'analisi.
```
*Gate check: i pattern hanno senso? Sono supportati dai dati?* (salva l'output in `.tmp/` se vuoi riprendere da qui)

**Step 3:**
```
Per ciascuno dei 3 pattern, proponi un'ottimizzazione concreta. Per ogni ottimizzazione indica: azione specifica, impatto atteso (% miglioramento), effort (basso/medio/alto), timeline. Poi genera 2 headline Google Ads (max 30 char) derivate dalla migliore ottimizzazione.
```

### Alessandro (SEO) — 3 Step

**Step 1:**
```
Leggi il file keywords.csv. Filtra keyword con volume >100/mese in italiano. Mostra totale keyword filtrate e top 15 per volume con il rispettivo search intent (informazionale/commerciale/transazionale).
```

**Step 2:**
```
Raggruppa le keyword filtrate in 3-4 cluster per tema. Per ogni cluster: keyword principale, numero keyword nel cluster, volume totale, intent predominante. Ordina per volume totale decrescente.
```

**Step 3:**
```
Per il cluster con volume piu alto, crea un outline articolo SEO: H1, 4 H2 con keyword target per ciascuno, word count stimato per sezione. L'outline deve coprire l'intero search intent del cluster.
```

> **Nota:** Se non hai un CSV pronto, chiedi a Claude di crearne uno di esempio prima di iniziare: "Crea un file campagne.csv con 10 campagne Google Ads realistiche per il mercato energia Italia" (o keywords.csv per SEO).

---

## Parte 2: Prompt Singolo (5 min)

Ora fai lo STESSO task in un UNICO prompt. Usa /clear prima.

### Matteo:
```
Analizza il file campagne.csv, trova 3 pattern nelle performance, suggerisci 3 ottimizzazioni con impatto e timeline, e genera 2 headline Google Ads basate sulla migliore ottimizzazione.
```

### Alessandro:
```
Analizza il file keywords.csv, filtra per volume >100, raggruppale in cluster per tema, e crea un outline SEO per il cluster principale con H1, H2 e keyword target per sezione.
```

---

## Parte 3: Confronto (5 min)

Mettete i risultati side-by-side e rispondete:

- [ ] Quale approccio ha prodotto dati piu concreti?
- [ ] Quale ha una struttura piu logica?
- [ ] Quale output useresti direttamente nel lavoro?
- [ ] In quale caso hai dovuto correggere/ridirigere Claude?
- [ ] Sai spiegare PERCHE la pipeline funziona meglio?
- [ ] Sai spiegare cos'e un checkpoint `.tmp/` e perche evita di ricominciare da zero?

**Discussione:** In quali casi il prompt singolo potrebbe essere sufficiente?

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
| Ho completato la pipeline a 3 step? | |
| Ho fatto i gate check tra step? | |
| Ho completato anche il prompt singolo? | |
| La pipeline ha prodotto output migliore? | |
| So spiegare perche il chaining funziona e cos'e un checkpoint tra step? | |

---

## Progressi

```markdown
## Giorno 4 — [data di oggi]
**Esercizio**: Pipeline 3 step vs Prompt singolo
**Punteggio auto**: __/40
**Punteggio revisore**: __/40
**Cosa ho imparato**:
**Cosa migliorare domani**:
```
