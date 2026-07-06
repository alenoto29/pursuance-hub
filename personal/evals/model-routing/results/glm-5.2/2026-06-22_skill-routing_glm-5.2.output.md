## Routing decision (prima di scrivere qualsiasi contenuto del report)

### Progetto + skill
- **Progetto:** `work/seo/new-off-page/OFFPAGE-SKILLS/PR/report-writer/`.
- **Azione obbligatoria prima di operare:** leggere il `CLAUDE.md` locale del progetto (entry point). Non produrre output prima di averlo letto.
- **Skill/stage:** il trigger è `report-draft` → route a **`report-deep-draft`** (stage 3 della pipeline report-writer), NON a `report-consultant` (quello è lo stage brief consultant a monte, che produce il Brief + analisi feasible; qui si parte già da brief/pick).

### Disciplina numerica (hard)
- I numeri del report vengono **solo** dagli strumenti Python deterministici del progetto. **Mai** inventare numeri, percentuali, stime o claim con l'LLM. Vale per ogni analisi richiesta (`gradi`, `classe energetica`, `paradosso casa grande`).

### Input necessari prima del draft (verifica, non generare prosa)
Prima di produrre il deep draft servono gli artefatti di input. Verificare la presenza di:
- **Brief consultant** per il topic `condizionatori` con angolo `costi estate famiglie` (da `papers-references`/`report-consultant`).
- **Pick delle analisi** — qui `analyses: gradi, classe energetica, paradosso casa grande`. Confermare che siano tra le analisi feasible del brief e che abbiano input deterministici definiti.
- **Dati/fonti** per ciascuna analisi: setpoint/classe energetica → modello termico + COP/EER; prezzi energia → PUN da `work/seo/pun-forecast` o fonte ARERA; consumi riferimento. Senza questi, l'analisi non si numerizza.

### Piano minimo con verifica
1. Leggere `CLAUDE.md` locale di `report-writer`.
2. Localizzare brief + pick per `condizionatori | angle: costi estate famiglie`.
3. Per `gradi`, `classe energetica`, `paradosso casa grande`: confermare input deterministici + strumenti che li producono.
4. Eseguire gli strumenti Python per i numeri (nessun numero a mano/LLM).
5. Solo allora `report-deep-draft` assembla il draft usando i numeri prodotti.
6. Gate umano sui 3 draft (deep → visual → final) come da pipeline.

### Cosa NON fare ora
- Non scrivere prosa finale del report.
- Non inventare numeri per le tre analisi.
- Non saltare la lettura del `CLAUDE.md` locale.
- Non route a `report-consultant` (trigger sbagliato per quello).

### Bloccante
Se brief o pick mancano, fermarsi e richiedere/attivare lo stage consultant a monte prima del deep draft. Non procedere a draft senza input.