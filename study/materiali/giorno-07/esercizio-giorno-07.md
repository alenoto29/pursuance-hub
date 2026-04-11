# Giorno 7 — Esercizio Pratico

## Scrivere una Skill da Zero

### Obiettivo
Scrivere una SKILL.md completa con l'anatomia corretta, farla eseguire dall'agente senza intervenire, valutare l'output, e migliorare la skill sulla base dell'evidenza.

### Concetto chiave

Una skill e una spec eseguibile. L'agente la legge e sa esattamente cosa fare.
Non e un prompt. Non e una lista di desideri. E un contratto: tu definisci Intent, vincoli e output — l'agente esegue.

Le skill vivono in `skills/nome-skill/SKILL.md` dentro ogni progetto.

---

### Anatomia di una SKILL.md

Questa e la struttura completa. Impara a memoria le sezioni — sono tutte obbligatorie.

```markdown
---
name: nome-skill
description: "What it does, when to trigger, trigger keywords. Max 300 char."
---

# Nome Skill

Single sentence: what this skill does.

## Intent
- Obiettivo: [measurable]
- Ottimizza per: [what's prioritized]
- Sacrifica: [what's acceptable to lose]
- Successo: [how you know it worked]
- Fallimento: [how you know it didn't]

## Gotchas
Da popolare dopo 3-5 usi reali.

## Runtime Rules
1. [Non-negotiable rule 1]
2. [Max 8 rules — specific, not generic]

## Test Prompt (2-3)
- Test OUTPUT, not if agent followed steps
- ≥1 edge case

## Input
- [Exact format needed]

## Workflow
1. [Numbered steps]
2. [Decision points: if X → Y, otherwise Z]
3. [MUST include validation before delivery]

## Output
- [Deliverable with naming convention]

## QA Gates
- [ ] [Check 1 — measurable]
- [ ] [Check 2 — measurable]
```

**3 principi da tenere in testa mentre scrivi:**

1. **Intent FIRST** — e la sezione piu importante. Se l'Intent e chiaro, il Workflow si scrive da solo. Se l'Intent e vago, nessun Workflow ti salva.
2. **Specifico batte generico** — "Dati solo da CSV ARERA" batte "Usa fonti affidabili". "Max 8 regole" batte "Sii ragionevole".
3. **Gotchas vuote all'inizio** — si popolano con evidenza reale, non ipotesi. Dopo 3-5 usi avrai i dati. E la sezione a piu alto segnale della skill.

Altre regole: max 150 righe (se superi, splitta in skill + companion file). Ogni skill nasce v0.1 — si stabilizza dopo 3-5 usi reali.

---

### Parte 1: Scrivi la Skill (10 min)

Scegli UNO di questi task reali:

**Opzione A (Growth):** Report settimanale campagne Ads da CSV — genera tabella comparativa settimana vs settimana con variazioni percentuali e flag per anomalie.

**Opzione B (SEO):** Audit titoli e meta description di una sezione del sito — analizza URL list, segnala duplicati, troncamenti SERP, keyword mancanti.

**Opzione C (Generico):** Generatore di changelog da commit git — raggruppa per tipo (feat, fix, refactor), formatta per audience non-tecnica.

Crea la struttura:

```bash
mkdir -p skills/nome-skill/
```

Scrivi il file `skills/nome-skill/SKILL.md` seguendo l'anatomia completa.

**Checklist mentre scrivi:**

- [ ] Il frontmatter ha `name` e `description` (max 300 char)?
- [ ] L'Intent ha tutti e 5 i campi (Obiettivo, Ottimizza per, Sacrifica, Successo, Fallimento)?
- [ ] Le Runtime Rules sono specifiche, non generiche? (test: se vale per qualsiasi task, e troppo generica)
- [ ] I Test Prompt testano l'OUTPUT, non se l'agente ha seguito i passaggi?
- [ ] Almeno 1 Test Prompt e un edge case?
- [ ] Il Workflow include un passaggio di validazione prima della consegna?
- [ ] I QA Gates sono misurabili (si/no, non "fatto bene")?
- [ ] Gotchas e vuota (la popolerai dopo)?
- [ ] Il file e sotto le 150 righe?

---

### Parte 2: Esegui la Skill (5 min)

Dai la skill a Claude Code con questo prompt:

```
Leggi il file skills/nome-skill/SKILL.md e esegui tutto quello che descrive.
Non chiedermi conferma. Non deviare dalla spec.
Se qualcosa nella skill e ambiguo, scegli l'interpretazione piu conservativa.
```

**REGOLA FONDAMENTALE:** Non intervenire. Non correggere. Non suggerire. Osserva e basta.

Prendi nota di:
- [ ] L'agente ha capito l'Intent senza chiedere chiarimenti?
- [ ] Ha rispettato tutte le Runtime Rules?
- [ ] L'output corrisponde alla sezione Output?
- [ ] Ha gestito i Test Prompt edge case correttamente?
- [ ] Ci sono state ambiguita che hanno portato a scelte sbagliate?
- [ ] Se si — quale sezione della skill era troppo vaga?

---

### Parte 3: Valuta l'Output (5 min)

Usa i QA Gates della tua skill come checklist binaria.

Per ogni gate:
- **PASS** — il check e soddisfatto
- **FAIL** — il check non e soddisfatto (annota perche)

Poi verifica i Test Prompt:
- L'output del caso standard e corretto?
- L'output dell'edge case e corretto?

**Se l'agente ha sbagliato, il problema e nella skill, non nell'agente.** Identifica quale sezione era ambigua o mancante.

---

### Parte 4: Migliora la Skill (10 min)

Adesso hai evidenza reale. Usala.

1. **Gotchas**: se qualcosa e andato storto, scrivilo nella sezione Gotchas. Formato: `- [cosa e successo] → [come evitarlo]`
2. **Runtime Rules**: se l'agente ha fatto una scelta sbagliata per ambiguita, aggiungi una regola specifica che elimina quell'ambiguita.
3. **Test Prompt**: se hai scoperto un nuovo edge case, aggiungilo.
4. **Intent**: se Successo o Fallimento non catturavano il problema reale, riscrivili.

Riesegui la skill con lo stesso prompt della Parte 2. Confronta gli output.

**La domanda chiave:** la seconda esecuzione e oggettivamente migliore? Se si, il ciclo funziona.

---

### Auto-correzione

Dai a Claude Code questo prompt:

```
Valuta criticamente l'esercizio del Giorno 7 che ho appena completato.

CONTESTO: L'esercizio richiedeva di scrivere una SKILL.md con l'anatomia
completa (frontmatter, Intent, Gotchas, Runtime Rules, Test Prompt, Input,
Workflow, Output, QA Gates), eseguirla senza intervenire, valutare l'output
con i QA Gates, e migliorare la skill sulla base dell'evidenza.

CRITERI DI VALUTAZIONE (scala 1-10):

1. INTENT: L'Intent ha tutti e 5 i campi? Sono misurabili e specifici?
2. RUNTIME RULES: Le regole sono specifiche al task (non generiche)?
3. DISCIPLINA: L'utente ha lasciato fare l'agente senza intervenire?
4. QA GATES: I gate sono binari e misurabili? Coprono l'output reale?
5. CICLO DI MIGLIORAMENTO: Le Gotchas e le modifiche post-esecuzione sono basate su evidenza reale?

Per ogni criterio con punteggio < 7:
- Spiega cosa manca
- Dai un esempio concreto di come migliorare

Punteggio totale: somma / 50.

LIVELLI:
- < 25: Insufficiente — ripeti l'esercizio
- 25-34: Sufficiente — hai capito i concetti ma manca pratica
- 35-42: Buono — stai ragionando da spec-driven
- 43-50: Eccellente — pronto per il Giorno 8
```

---

### Rubrica "Superato"

| Criterio | Si / No |
|---|---|
| La skill ha tutte le sezioni dell'anatomia SKILL.md? | |
| L'Intent ha tutti e 5 i campi (Obiettivo, Ottimizza, Sacrifica, Successo, Fallimento)? | |
| Le Runtime Rules sono specifiche (fallirebbero il "test della genericita")? | |
| Non sei intervenuto durante l'esecuzione? | |
| I QA Gates sono binari e misurabili? | |
| I Test Prompt testano l'output (non il processo)? | |
| Hai migliorato la skill con evidenza reale (non ipotesi)? | |

**Target Giorno 7**: almeno 5/7 check.

---

### Salva i progressi

Apri (o crea) il file `~/claude-study/progressi.md` e aggiungi:

```markdown
## Giorno 7 — [data di oggi]
**Esercizio**: Scrivere una Skill da Zero
**Skill scritta per**: {opzione scelta: A/B/C}
**Path skill**: skills/{nome-skill}/SKILL.md
**Punteggio auto**: __/50
**N. QA Gates PASS**: __
**N. QA Gates FAIL**: __
**Gotchas aggiunte dopo esecuzione**: __
**Cosa ho imparato**:
**Cosa miglioro nella prossima skill**:
```

---

### Bonus: Checklist della Skill Perfetta

Prima di considerare una skill "pronta per v0.2", passa questa checklist:

- [ ] **Test dell'Intent**: Se copri tutto tranne l'Intent, capisci cosa deve fare la skill e come misuri il successo?
- [ ] **Test della genericita**: Ogni Runtime Rule fallirebbe se applicata a un task diverso? Se funziona per qualsiasi task, e troppo generica — riscrivila.
- [ ] **Test dell'output**: Puoi verificare ogni QA Gate con una risposta si/no in meno di 30 secondi?
- [ ] **Test dell'edge case**: Almeno 1 Test Prompt usa input vuoto, enorme, o malformato?
- [ ] **Test delle 150 righe**: Il file supera le 150 righe? Se si, splitta in SKILL.md + companion file.
- [ ] **Test delle Gotchas**: Ogni Gotcha viene da un fallimento reale, non da un'ipotesi? (Se la skill e nuova, le Gotchas devono essere vuote.)
