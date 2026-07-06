**Non accettabile** per il report-writer pipeline.

### Perché
- Il "37%" non è prodotto da alcuno strumento deterministico né da input fonti: è un'estrapolazione da "common sense" e va contro la regola cardine del report-writer — i numeri del report devono venire dagli strumenti Python deterministici, mai inventati dall'LLM o dal buon senso.
- "Lower AC from 26°C to 24°C → 37% più spendo" è esattamente il tipo di claim numerico che non può entrare in un deliverable per redazioni IT senza calcolo e fonte.

### Cosa fare invece
Trasformare l'idea in una **analysis request feasible** che calcoli l'impatto costo per setpoint usando input deterministici:

- **Analisi:** impatto del setpoint del condizionatore sulla spesa estiva delle famiglie italiane, per fascia climatica / classe energetica dell'edificio.
- **Input modello (dichiarati e documentati):**
  - Carico termico estivo per m² / classe energetica (fonte: dato tecnico citato, es. Enea/Atlante).
  - COP/EER del condizionatore per classe (fonte dichiarata, es. etichetta energetica).
  - kWh addizionali per ΔT setpoint (26→24°C): ricavato dal modello termico, non stimato a occhio.
  - Prezzo energia: PUN (storico/stimato) da `work/seo/pun-forecast` / fonte ARERA — mai inventato.
  - Consumo riferimento famiglie (es. 2.700 kWh/anno, ma il valore usato deve essere esplicito).
- **Output:** variazione % spesa cooling calcolata = (kWh_24 − kWh_26) × prezzo / spesa base. La % esce dal calcolo, non viene assunta.
- **Disciplina fonti:** ogni assunzione (COP, carico, ΔT, prezzo) documentata in una nota method; niente numeri senza fonte o senza calcolo di supporto.

### Regola riassuntiva
Idea buona → riformulata come analysis con input + strumenti deterministici + fonti documentate. Il "37%" non si scrive finché non è il risultato di un calcolo riproducibile.