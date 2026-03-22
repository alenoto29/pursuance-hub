# Giorno 7 — Esercizio Pratico

## Da Spec a Skill: Il Ciclo Completo

### Obiettivo
Scrivere una spec completa, eseguirla senza intervenire, valutare l'output, e trasformarla in una skill riutilizzabile.

---

### Parte 1: Scrivi la Spec (10 min)

Scegli UNO di questi task reali:

**Opzione A (Growth):** Report settimanale campagne Ads da CSV
**Opzione B (SEO):** Audit titoli e meta description di una sezione del sito
**Opzione C (Generico):** Generatore di changelog da commit git

Crea un file `spec-giorno-07.md` nella cartella corrente usando i 6 componenti:

```markdown
## Obiettivo
{Cosa deve fare e perche}

## Contesto
{Stack, audience, vincoli di business}

## Vincoli
{Limiti tecnici, formato, stile}

## Output atteso
{Struttura precisa: file, formato, sezioni}

## Criteri di successo
{Come valuti "fatto bene" — devono essere OGGETTIVI}

## Edge cases
{Cosa succede quando qualcosa va storto}
```

**Regola:** ogni sezione deve avere almeno 3 bullet point. Se scrivi meno, la spec non e completa.

---

### Parte 2: Esegui la Spec (5 min)

Dai la spec a Claude Code con questo prompt:

```
Leggi il file spec-giorno-07.md e esegui tutto quello che descrive.
Non chiedermi conferma. Non deviare dalla spec.
Se qualcosa nella spec e ambiguo, scegli l'interpretazione piu conservativa.
```

**REGOLA FONDAMENTALE:** Non intervenire. Non correggere. Non suggerire. Osserva e basta.

Prendi nota di:
- [ ] L'AI ha seguito tutti i 6 componenti?
- [ ] Ha rispettato i vincoli?
- [ ] L'output corrisponde alla sezione "Output atteso"?
- [ ] Ha gestito gli edge cases?
- [ ] Ci sono state ambiguita che hanno portato a scelte sbagliate?

---

### Parte 3: Valuta l'Output (5 min)

Usa la sezione "Criteri di successo" della tua spec per valutare l'output.

Per ogni criterio, segna:
- **PASS** — il criterio e soddisfatto
- **FAIL** — il criterio non e soddisfatto (annota perche)
- **AMBIGUO** — il criterio non era abbastanza chiaro per valutare

**Se hai piu di 1 AMBIGUO, la spec va riscritta.** L'ambiguita e il nemico del Level 4.

---

### Parte 4: Trasforma in Skill (5 min)

Prendi la spec validata e trasformala in una skill:

1. Crea la cartella se non esiste: `mkdir -p .claude/commands/`
2. Crea il file: `.claude/commands/{nome-task}.md`
3. Adatta la spec al formato skill:
   - Aggiungi sezione `## Input` con `$ARGUMENTS`
   - Trasforma "Contesto" in istruzioni operative
   - Rimuovi informazioni one-shot (date specifiche, ecc.)

4. Testa la skill:
```
/{nome-task} {argomento-di-test}
```

5. Se l'output non e perfetto: **migliora la spec**, non l'output.

---

### Auto-correzione

Dai a Claude Code questo prompt:

```
Valuta criticamente l'esercizio del Giorno 7 che ho appena completato.

CONTESTO: L'esercizio richiedeva di scrivere una spec con 6 componenti,
eseguirla senza intervenire, valutare l'output, e trasformarla in una skill.

CRITERI DI VALUTAZIONE (scala 1-10):

1. COMPLETEZZA SPEC: La spec ha tutti i 6 componenti con almeno 3 bullet ciascuno?
2. DISCIPLINA: L'utente ha lasciato fare l'AI senza intervenire durante l'esecuzione?
3. VALUTAZIONE: I criteri di successo erano davvero oggettivi e verificabili?
4. SKILL: La trasformazione in skill ha mantenuto la qualita della spec originale?
5. APPRENDIMENTO: L'utente ha capito la differenza tra scrivere un prompt e scrivere una spec?

Per ogni criterio con punteggio < 7:
- Spiega cosa manca
- Dai un esempio concreto di come migliorare

Punteggio totale: somma / 50.

LIVELLI:
- < 25: Insufficiente — ripeti l'esercizio
- 25-34: Sufficiente — hai capito i concetti ma manca pratica
- 35-42: Buono — stai ragionando da Level 4
- 43-50: Eccellente — pronto per il Giorno 8
```

---

### Rubrica "Superato"

| Criterio | Si / No |
|---|---|
| La spec ha tutti i 6 componenti? | |
| Ogni componente ha almeno 3 bullet point? | |
| Non sei intervenuto durante l'esecuzione? | |
| I criteri di successo sono oggettivi (non "fallo bene")? | |
| Gli edge cases coprono almeno 2 scenari di errore? | |
| La skill si invoca correttamente con /{nome}? | |
| La skill produce output coerente con la spec originale? | |

**Target Giorno 7**: almeno 5/7 check.

---

### Salva i progressi

Apri (o crea) il file `~/claude-study/progressi.md` e aggiungi:

```markdown
## Giorno 7 — [data di oggi]
**Esercizio**: Da Spec a Skill — ciclo completo
**Spec scritta per**: {opzione scelta: A/B/C}
**Punteggio auto**: __/50
**N. criteri PASS**: __
**N. criteri FAIL**: __
**N. criteri AMBIGUO**: __
**Skill creata**: .claude/commands/{nome}.md
**Cosa ho imparato**:
**Cosa miglioro nella prossima spec**:
```

---

### Bonus: La Checklist della Spec Perfetta

Prima di considerare una spec "pronta", passa questa checklist:

- [ ] **Test del collega**: Se la dessi a un collega che non sa niente del progetto, capirebbe cosa fare?
- [ ] **Test del "fatto bene"**: Puoi verificare oggettivamente ogni criterio di successo?
- [ ] **Test dell'edge case**: Hai pensato a cosa succede con input vuoto, enorme, o malformato?
- [ ] **Test della riusabilita**: Rimuovendo date e nomi specifici, la spec funziona ancora per il prossimo ciclo?
- [ ] **Test della misura**: Ogni vincolo ha un numero (max 50KB, non "leggero")?
