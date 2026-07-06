---
name: report-consultant
description: "Advisor off-page che trasforma un topic energia in un brief consultant per report papernest: harvest paper free-API + 2 angoli distinti + 10 analisi feasible (feed open x metodo paper-grade), scored per pickup top-tier IT. Usare quando Alessandro scrive 'report-brief <topic>', 'advisor', 'brief paper <topic>', 'consultant report', o chiede angoli/analisi per un report energia da far prendere a Il Sole/Corriere/ANSA. Vertical = solo energia."
model_tier: opus-xhigh
model_rationale: "Opus = consultant. Tutto il giudizio editoriale (scelta angoli, selezione 10 analisi, scoring pickup, feasibility) è ragionamento non delegabile. Solo l'harvest paper è deterministico (script, no LLM)."
---

# Report Consultant (advisor off-page)

Dato un **topic** energia (+ angolo opzionale), produce un brief: **2 angoli distinti + 10 analisi feasible**, ognuna = feed open x metodo paper-grade, scored per pickup top-tier IT. Output = `<TOPIC>/brief.md`, input al (futuro) stage-3 report writer.

> Distinto dai sibling: `PR/` scopre i *giornalisti*; `outreach-publishers/` è il DB contatti. **Questa** forma il *contenuto del report*.

## Quick start
```
report-brief caro-bollette estate 2026 | angle: condizionatori
```
→ legge questa skill → harvest paper → scrive `caro-bollette-estate-2026/brief.md` (2 angoli + tabella 10 analisi + combo consigliata).

## La firma (cosa dà autorità)
```
open-source raw data   x   paper-grade method   =   un numero che nessun altro ha
(GME, ARERA, ISTAT,        (event study, GARCH,      (calcolo proprio / indice branded)
 Terna, GSE, Eurostat)      pass-through, index)
        └────── i paper danno il METODO, non il dato ──────┘
```

## Intent
- **Obiettivo:** topic+angolo → `brief.md` usabile da Alessandro senza rielaborazione (picka 1 angolo + 3-4 analisi → report).
- **Ottimizza per:** editorial pickup top-tier IT > completezza accademica.
- **Sacrifica:** esaustività dei paper, rigore academico di superficie.
- **Successo:** Alessandro sceglie dalla tabella in <60s; ≥3 analisi Pickup=High.
- **Fallimento:** analisi infeasible, numeri asseriti/inventati, 2 angoli = rewording.

## Gotchas
- **arXiv è sidecar magro per energy-econ.** Backbone = OpenAlex + Semantic Scholar. Non giudicare il corpus dalla sola resa arXiv.
- **Corpus magro = flag, non riempimento.** Se il topic harvesta pochi paper rilevanti, segnalarlo e ridurre le analisi — MAI inventare analisi per arrivare a 10.
- **`--angle` non collassa i 2 angoli.** Anche con angolo dato, produci 2 angoli distinti, entrambi biased verso l'angolo, e pesa le analisi che lo servono (QA gate notes).
- **Numero ISTAT/ARERA citato ≠ numero inventato.** Puoi citare dati di fonte (es. "poverta energetica 9,1%"); ciò che NON puoi è asserire il risultato di un'analisi proposta — quello è sempre *target da calcolare*.
- Da popolare dopo altri usi reali (2 run finora: war-energy, poverta-energetica ISTAT).

## Runtime Rules
- **MAI inventare un numero.** Suggerisci l'analisi, mai asserire il suo risultato.
- Ogni analisi = feed reale da `references/energy_data_sources.md` + metodo da `references/methods_toolkit.md`, else **drop** (QA gate 2-3).
- **2 angoli genuinamente distinti** (thesis diversa, non variante).
- Cita **solo paper reali** dal digest harvested — mai inventare un titolo.
- Method in box, number in lede — stile leggibile papernest, rigore è la spina non la superficie.
- **Vertical = solo energia.** Topic non-energy → rifiuta.
- Se `.tmp/papers.*` manca → rieseguire step 1 (checkpoint, non committato).

## Test Prompt
1. `report-brief caro-bollette estate 2026 | angle: condizionatori` → 10 analisi, ognuna con feed+metodo nominati, 0 risultati asseriti, ≥3 Pickup=High.
2. Topic niche con corpus paper magro → la skill segnala thin corpus e riduce analisi, NON inventa per riempire la tabella.
3. Edge non-energy (es. `report-brief mercato auto elettriche vendite`) → distinguere: se è angolo energia (consumi/ricarica) procede; se è vendite/automotive puro → rifiuta (fuori vertical).

## Input
- **Topic** (obbligatorio) + **angolo** opzionale, via trigger `report-brief <topic> [| angle: <x>]`.
- Manca topic → errore + stop.

## Workflow
```
1  python3 scripts/fetch_papers.py "<topic query>" --since 2020 --limit 30 \
       --mailto notoalessandro01@gmail.com --out <TOPIC>/.tmp/papers
       → <TOPIC>/.tmp/papers.json + .md   (corpus ranked)

2  Opus legge, in ordine:
     references/methods_toolkit.md      # quale metodo per il topic
     references/energy_data_sources.md  # quale feed open lo rende feasible
     references/top_tier_targets.md     # cosa fa mordere un editor
     <TOPIC>/.tmp/papers.md             # i paper harvested

3  Opus scrive il brief per references/brief_template.md:
     2 angoli distinti + 10 analisi (feed x metodo, scored, feasibility-checked)
     → <TOPIC>/brief.md

4  Esegui le QA gates (sotto). Drop le analisi infeasible, sostituisci.

5  STOP. Alessandro picka 1 angolo + 3-4 analisi → stage-3 report writer (NON ancora built).
```

## Output
- `<TOPIC>/brief.md` — naming dir = topic kebab-case.
- `<TOPIC>/.tmp/papers.{json,md}` — checkpoint harvest (non committato).

## Output Contract (→ stage-3 report writer)
Schema completo in `references/brief_template.md`. Campi obbligatori:
- **Topic framing** (2-3 righe + hook).
- **Angle A / Angle B** — ognuno: Thesis, Headline number (target, non faked), Paper basis [#refs reali], Journalist hook, Why authority. A ≠ B.
- **Tabella 10 analisi** = `# | Analysis | Method | Data feed(s) | Output metric | Diff (E/M/H) | Pickup (H/M/L) | Feasible (yes/no)`. **La tabella è il contratto machine-friendly** per stage-3.
- **Recommended combo** — angolo + ids analisi + 1 riga perché.
- **Papers harvested** — tabella top ~8 dal digest, per tracciabilità.
- Stage-3 valida il contratto PRIMA di partire: campo mancante / tabella malformata → STOP.

## QA Gates (pre-consegna)
1. 2 angoli distinti — thesis diversa, non rewording.
2. 10 analisi, ognuna feasible — feed reale da `energy_data_sources.md`; infeasible droppata e sostituita.
3. Ogni analisi mappa un metodo in `methods_toolkit.md`.
4. ≥3 analisi Pickup=High — altrimenti topic troppo niche, **flag**.
5. Paper basis reale — citato dal digest, mai inventato.
6. Nessun risultato fabbricato — output descritti come *target*, mai asseriti.
7. Headline numbers wallet/national dove possibile (regola top-tier).

## Companion (progressive disclosure)
- `references/methods_toolkit.md` — metodi paper-grade + quando usarli.
- `references/energy_data_sources.md` — feed open IT/EU (GME, ARERA, ISTAT, Terna, GSE, Eurostat).
- `references/top_tier_targets.md` — outlet top-tier IT + cosa li fa mordere (grey-zone formula).
- `references/brief_template.md` — output contract completo.
- `references/apis.md` — endpoint OpenAlex/S2/arXiv/Crossref.
- `scripts/fetch_papers.py` — harvest free-API, stdlib only, zero deps, no key.
- `examples/war-energy_brief.md` — brief canonico validato.

---
Skill v0.1 — 2 run reali (war-energy, poverta-energetica ISTAT). Popolare Gotchas dopo altri 3-5 usi: cosa ha funzionato, cosa si è rotto, cosa era ambiguo. Aggiornare solo con evidenze.
