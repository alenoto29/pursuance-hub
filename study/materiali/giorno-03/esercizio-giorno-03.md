# Giorno 3 — Esercizio Pratico: CLAUDE.md + Test A/B

## Obiettivo
Creare il tuo CLAUDE.md per un progetto reale e misurare la differenza di qualita con e senza.

---

## Parte 1: Crea il tuo CLAUDE.md (10 min)

### Matteo (Growth)
Crea il file `CLAUDE.md` nella root del tuo progetto con queste sezioni:
1. **Ruolo**: Growth Analyst per papernest, mercato energia
2. **Stile output**: lingua, formato, tono
3. **Contesto aziendale**: cosa fa papernest, KPI, budget
4. **Workflow**: come analizzi campagne, come generi copy
5. **Vincoli**: cosa NON fare
6. **Skill disponibili**: lista delle skill presenti nel progetto (se esistono)

Usa il Builder interattivo (tab "Builder" nell'HTML) per comporlo, poi copialo nel file.

### Alessandro (SEO)
Rivedi il tuo CLAUDE.md esistente con queste domande:
- E' sotto i 500 parole? (se no, taglialo)
- Punta a file di reference esterni dove necessario?
- Usa "IMPORTANT" solo per regole davvero critiche?
- Ci sono info derivabili dal codice? (rimuovile)

Challenge: riducilo del 30% senza perdere qualita output.

---

## Parte 2: Test A/B (15 min)

### Step 1: Prompt SENZA CLAUDE.md
1. Rinomina temporaneamente il tuo CLAUDE.md: `mv CLAUDE.md CLAUDE.md.bak`
2. Apri Claude Code e dai questo prompt:

**Growth:**
```
Analizza le performance di una campagna Google Ads per il mercato energia in Italia e suggerisci 3 ottimizzazioni concrete.
```

**SEO:**
```
Analizza la pagina "offerte luce" di un comparatore energia e suggerisci 3 miglioramenti SEO.
```

3. Salva l'output (copialo in un file `output-senza.md`)
4. Usa /clear per resettare

### Step 2: Prompt CON CLAUDE.md
1. Ripristina: `mv CLAUDE.md.bak CLAUDE.md`
2. Dai lo STESSO identico prompt
3. Salva l'output in `output-con.md`

### Step 3: Confronta
- Apri i due file side-by-side
- Rispondi:
  - [ ] Quale output e piu specifico?
  - [ ] Quale ha dati concreti vs generalita?
  - [ ] Quale e utilizzabile nel lavoro reale?
  - [ ] La differenza e "leggera" o "drastica"?

---

## Parte 3: Scambio e Feedback (5 min)

1. Leggi il CLAUDE.md del tuo compagno
2. Dai feedback su:
   - E' chiaro? Capisco il contesto?
   - Manca qualcosa di importante?
   - C'e qualcosa di superfluo?
3. Discutete: cosa avete imparato?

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
| Ho creato un CLAUDE.md con almeno 4 sezioni? | |
| Il test A/B mostra una differenza MISURABILE? | |
| Ho letto e dato feedback al CLAUDE.md dell'altro? | |
| So spiegare cos'e il Context Engineering? | |
| So spiegare la gerarchia di CLAUDE.md (globale → progetto → sotto-cartelle) e perche il contesto persistente elimina la ripetizione? | |

**Target**: 5/5

---

## Progressi

```markdown
## Giorno 3 — [data di oggi]
**Esercizio**: CLAUDE.md + Test A/B
**Punteggio auto**: __/40
**Punteggio revisore**: __/40
**Cosa ho imparato**:
**Cosa migliorare domani**:
```
