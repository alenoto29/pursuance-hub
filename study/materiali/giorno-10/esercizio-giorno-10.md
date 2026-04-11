# Giorno 10 — Progetto Finale: Full Level 4

> **Durata totale:** 30 minuti
> **Partecipanti:** Matteo (Growth/Ads), Alessandro (SEO)
> **Obiettivo:** Completare un task reale end-to-end in modalita Level 4 pura

---

## Struttura della Sessione

| Fase | Durata | Cosa fate |
|------|--------|-----------|
| 1. SPEC | 5 min | Ognuno scrive una spec completa per un task reale |
| 2. EXECUTION | 10 min | Lanciate la spec su Claude Code — zero intervento |
| 3. CROSS-EVALUATION | 10 min | Scambiatevi output e valutate con la rubrica |
| 4. DEBRIEF | 5 min | Discussione e lesson learned |

---

## Fase 1: SPEC (5 minuti)

### Regole
- Scrivete la spec **prima** di aprire Claude Code
- La spec deve essere autosufficiente: un collega che non sa nulla del task deve capire cosa serve
- Non comunicate tra voi durante la scrittura

### Spec Template (anatomia completa SKILL.md)

```markdown
---
name: nome-skill
description: "Cosa fa e quando attivarla. Max 300 char."
---

# Nome Skill

Frase singola: cosa fa.

## Intent
- Obiettivo: [misurabile]
- Successo: [come sai che ha funzionato]
- Fallimento: [come sai che non ha funzionato]

## Gotchas
Da popolare dopo il primo test.

## Runtime Rules
1. [Regola specifica 1]
2. [Regola specifica 2]

## Input
- [Cosa serve — formato esatto]

## Workflow
1. [Step 1]
2. [Step di validazione prima della consegna]

## Output
- [Formato esatto del deliverable]

## QA Gates
- [ ] [Criterio misurabile 1]
- [ ] [Criterio misurabile 2]
```

Usate questa struttura completa. Le sezioni chiave che mancavano nel template semplice: **Intent** (definisce successo e fallimento), **Gotchas** (si popola con l'uso), **QA Gates** (checklist binaria, non review aperta).

### Task suggeriti per Matteo
1. **Report campagna Ads** — Genera un report settimanale per una campagna Google Ads con metriche, trend, e 3 raccomandazioni actionable
2. **Landing page copy** — Scrivi il copy completo per una landing page di un prodotto/servizio con CTA, headline, e struttura
3. **Audience analysis** — Analizza un target audience e proponi 5 angoli di comunicazione con copy di esempio per ognuno

### Task suggeriti per Alessandro
1. **SEO audit checklist** — Crea un audit tecnico completo per una pagina specifica con priorita e fix suggeriti
2. **Content brief** — Genera un brief completo per un articolo SEO con keyword strategy, struttura, e competitor analysis
3. **Internal linking map** — Analizza una struttura di pagine e proponi una strategia di internal linking con anchor text

---

## Fase 2: EXECUTION (10 minuti)

### Regole ferree
1. **Lanciate la spec e basta.** Non aggiungete contesto a voce, non riformulate
2. **Non toccate l'output** mentre Claude sta generando
3. Se Claude chiede chiarimenti, rispondete brevemente — ma segnatevi che la spec era incompleta
4. **Cronometrate.** Se dopo 10 minuti Claude non ha finito, fermatevi comunque

### Cosa osservare durante l'esecuzione
- Claude ha capito subito o ha chiesto chiarimenti?
- L'output sta andando nella direzione giusta?
- Ci sono segnali di "allucinazione" o drift?
- La struttura dell'output corrisponde a quello che avevate in mente?

---

## Fase 3: CROSS-EVALUATION (10 minuti)

### Come funziona
1. Matteo prende l'output di Alessandro, Alessandro prende quello di Matteo
2. Leggete la spec originale del collega
3. Valutate l'output usando la rubrica sotto
4. Scrivete il feedback in forma strutturata

### Rubrica di Valutazione

| Criterio | 1-3 (Insufficiente) | 4-6 (Sufficiente) | 7-9 (Buono) | 10 (Eccellente) |
|----------|---------------------|---------------------|--------------|------------------|
| **Aderenza alla spec** | Output ignora vincoli chiave | Rispetta la maggior parte dei vincoli | Rispetta tutti i vincoli | Rispetta tutto + aggiunge valore |
| **Qualita del contenuto** | Errori evidenti o generico | Corretto ma superficiale | Accurato e utile | Pronto per l'uso senza modifiche |
| **Struttura** | Disorganizzato | Struttura base presente | Ben organizzato | Struttura ottimale per il caso d'uso |
| **Azionabilita** | Non si capisce cosa fare | Indicazioni vaghe | Azioni chiare | Piano d'azione step-by-step |
| **Feedback loop** | Nessun errore documentato | Errori notati ma non documentati | Errori documentati come Gotcha | Gotcha + fix proposto per iterazione successiva |

### Template Feedback Strutturato

```markdown
## Evaluation: [nome del task]

**Valutatore:** [nome]
**Autore della spec:** [nome]

### Punteggi
- Aderenza alla spec: _/10
- Qualita del contenuto: _/10
- Struttura: _/10
- Azionabilita: _/10
- **TOTALE: _/40**

### Cosa ha funzionato
- [punto 1]
- [punto 2]

### Cosa migliorare
- [problema specifico + suggerimento]
- [problema specifico + suggerimento]

### Errori di spec (non di esecuzione)
- [cosa mancava nella spec che ha causato un output sbagliato]

### Feedback per iterazione
Se dovessi rilanciare questo task, direi a Claude:
> "[feedback da copiare-incollare direttamente]"
```

---

## Fase 4: DEBRIEF (5 minuti)

### Domande guida
1. **La spec era sufficiente?** Se Claude ha chiesto chiarimenti o ha sbagliato, il problema era la spec o l'esecuzione?
2. **Avete resistito alla tentazione di intervenire?** Se no, in quale momento e perche?
3. **L'output era usabile?** Su una scala 1-10, quanto lavoro manuale serviva per renderlo production-ready?
4. **Cosa cambiereste nella spec?** Se rifaceste il task, cosa scrivereste diversamente?
5. **Qual e stato il momento Level 2?** C'e stato un istante in cui avete pensato "faccio prima a farlo a mano"? Come avete reagito?
6. **Avete documentato almeno un errore come Gotcha?** Se Claude ha sbagliato qualcosa, l'avete scritto nella sezione Gotchas della skill? Questo e il pattern che fa migliorare il sistema nel tempo.

### Lesson Learned da documentare
```markdown
## Lesson Learned — Day 10

**Data:** [data]
**Task Matteo:** [nome]
**Task Alessandro:** [nome]

### Insight principali
1. [cosa abbiamo imparato]
2. [cosa abbiamo imparato]
3. [cosa abbiamo imparato]

### Pattern da replicare
- [cosa ha funzionato e vogliamo rifare]

### Anti-pattern da evitare
- [cosa non ha funzionato]

### Prossimo esperimento
- [cosa proviamo la prossima volta]
```

---

## Weekend 2: Homework

### Per ognuno
- [ ] Completa la scorecard in modo onesto
- [ ] Scegli 1 task reale della prossima settimana e scrivi una spec completa (usa il template SKILL.md)
- [ ] Esegui il task con Claude Code senza intervenire
- [ ] Auto-valutati con la rubrica
- [ ] Documenta il risultato con: spec originale, output, valutazione, lesson learned
- [ ] Esegui la skill creata almeno 2 volte su input diversi. Dopo ogni esecuzione, aggiorna le Gotchas con errori reali trovati

### Extra
- [ ] Fai un audit del tuo CLAUDE.md — elimina tutto il superfluo
- [ ] Rivedi la tua skill library — ogni skill ha le sezioni obbligatorie (Intent, Gotchas, QA Gates)?
- [ ] Prova a configurare l'ambiente Claude Code per un collega (documenta i passi)

### Per entrambi
- [ ] Rileggete i vostri progress log dal Day 1 al Day 10
- [ ] Identificate il momento esatto in cui siete passati da Level 2 a Level 3
- [ ] Identificate cosa vi manca per essere solidamente Level 4
- [ ] Pianificate 1 azione concreta per la prossima settimana

---

## Progress Entry — Day 10

```markdown
## Day 10 — Progetto Finale

**Data:** ___
**Durata effettiva sessione:** ___ minuti

### Spec scritta
[incolla qui la tua spec]

### Punteggio ricevuto dal collega
- Aderenza: _/10
- Qualita: _/10
- Struttura: _/10
- Azionabilita: _/10
- **Totale: _/40**

### Scorecard finale
- **Punteggio totale:** _/80
- **Livello raggiunto:** Level _

### Riflessione finale
**Cosa so fare oggi che non sapevo fare 10 giorni fa:**
[risposta]

**Il mio piu grande shift mentale:**
[risposta]

**La cosa che faro diversamente da lunedi:**
[risposta]

### Status
[x] Sessione completata
[ ] Scorecard compilata
[ ] Homework Weekend 2 pianificato
```

---

## Nota finale

Questo e l'ultimo giorno strutturato del corso. Da qui in poi, il vostro miglioramento dipende da una sola cosa: **la disciplina di non tornare al Level 2**.

Ogni volta che fate copia-incolla nell'output di Claude, ogni volta che editate a mano invece di riscrivere la spec, ogni volta che "fate prima a farlo voi" — state scegliendo il Level 2.

Il Level 4 non e comodo. Richiede la pazienza di scrivere spec chiare, la disciplina di non intervenire, e l'onesta di valutare criticamente. Ma e l'unico livello che scala.

Il valore vero dell'approccio spec-driven e che **il sistema migliora con l'uso**. Ogni errore diventa una Gotcha, ogni Gotcha diventa un test di regressione, ogni test rende l'output migliore la volta dopo. Non state solo completando task — state costruendo un sistema che impara dai propri fallimenti.

Buon lavoro.
