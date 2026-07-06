# Piano Architettura Spec-Driven — 4 Settimane

> 30 min/giorno | Lun-Ven | Inizio: 10 aprile 2026 | Obiettivo: dato un problema complesso, progettare pipeline L4 completa con skill, contratti, gotchas predittivi

---

## Perché questo piano

Hai costruito un sistema spec-driven con 4 meta-skill, 3 pattern L4, 12 progetti attivi. Ma c'è differenza tra "averlo costruito" e "pensare nativamente in quel modo". Oggi sei tra L2 e L3 (dirigi e fai review). Questo piano ti porta a L4: scrivi la spec, valuti l'outcome, il codice è una black box.

**Traguardo misurabile**: Davanti a un problema importante, sai:
1. Classificarlo (tame / wicked / mess)
2. Scegliere il pattern L4 giusto (pipeline / fan-out / gate)
3. Decomporre in sub-skill con intent misurabili
4. Scrivere output contracts tra le skill
5. Predire i 3 failure mode più probabili (gotchas predittivi)
6. Progettare recovery per ogni failure
7. Tutto in <30 minuti, su carta/markdown

---

## Risorse

| Risorsa | Tipo | Path / Link |
|---------|------|-------------|
| Skill Builder SKILL.md | "Textbook" — anatomia, pattern L4, principi | `personal/skills/skill-builder/SKILL.md` |
| Knowledge Base | Insight strategici, 5 Levels, quote | `personal/skills/skill-builder/knowledge-base.md` |
| SEO Audit (fan-out) | Esempio L4 completo, 4 sub-skill | `work/seo/skills/seo-audit/` |
| Lead-Gen (pipeline) | Esempio L4 pipeline con checkpoint | `work/seo/lead-gen/` |
| Spec Offerte Ready (gate) | Esempio L4 gate con approvazione umana | `work/seo/spec_offerte_ready/` |
| Problem Solver | Framework classificazione problemi | `personal/skills/problem-solver/SKILL.md` |
| Ontologia dei Problemi | Reference HTML per tassonomia | `personal/extra/ontologia_dei_problemi.html` |
| Output Schemas (seo-audit) | Template per .tmp/ e output finali | `work/seo/skills/seo-audit/data/output-schemas.md` |

### Da guardare (parallelo, quando mangi o in pausa)
- [Anthropic: Building effective agents](https://www.anthropic.com/research/building-effective-agents) — come Anthropic pensa i pattern agentici
- Video nella knowledge-base (Dark Factory, 5 Levels) — già analizzati, rivedere per consolidare
- Il tuo stesso repo: ogni progetto è un caso studio

---

## Settimana 1: Smontare — Cosa hai e perché funziona

**Focus**: Leggere le tue creazioni con occhi nuovi. Capire il *perché* dietro ogni scelta architetturale. Non "cosa fa" ma "perché è fatto così".

| Giorno | Data | Tema | Cosa fare (30 min) |
|--------|------|------|---------------------|
| 1 | Gio 10/4 | Anatomia di una skill | Leggi `skill-builder/SKILL.md` intero. Su un foglio disegna le 9 sezioni con una freccia dall'una all'altra. Per ogni sezione scrivi: *perché è in quella posizione e non un'altra?* Scoprirai che l'ordine non è casuale — è un funnel dall'intent alla validazione. |
| 2 | Ven 11/4 | Smontare fan-out | Leggi `seo-audit/` — orchestratore + tutte le 4 sub-skill + output-schemas. Disegna il flusso dati: input → classificazione → sub-skill parallele → .tmp/ → gap-finder → output. Segna dove il dato si **trasforma** (non solo dove passa). |
| 3 | Lun 14/4 | Smontare pipeline | Leggi `lead-gen/CLAUDE.md` + tutte le skill. Disegna: i checkpoint .tmp/ tra ogni fase, le frecce di approvazione umana. Cosa succede se fase 2 fallisce? Confronta con il fan-out di ieri — stessi principi, flusso diverso. |
| 4 | Mar 15/4 | Smontare gate | Leggi `spec_offerte_ready/CLAUDE.md` + skill_pre_analisi + skill_offerta. Disegna il punto di approvazione umana. Domanda chiave: *cosa potrebbe andare storto se approvi un Differentiation Report incompleto?* Cerca la risposta nell'output contract. |
| 5 | Mer 16/4 | Confronto pattern | Metti i 3 disegni affiancati. Per ciascuno scrivi: (1) quando lo usi, (2) il failure mode più probabile, (3) come si recupera da un errore. Scrivi la prima nota di riflessione in `notes/week1.md`. |

**Domande guida per tutta la settimana:**
- Perché Intent viene prima di Workflow?
- Perché i Gotchas stanno prima delle Runtime Rules?
- Cosa succederebbe se togliessi una sezione?

---

## Settimana 2: Connettere — Il tessuto che tiene insieme

**Focus**: Output contracts, validazione, .tmp/, gotchas feedback loop. La differenza tra "skill che funzionano da sole" e "pipeline che funziona end-to-end".

| Giorno | Data | Tema | Cosa fare (30 min) |
|--------|------|------|---------------------|
| 6 | Gio 17/4 | Output contracts | Leggi il contratto del Differentiation Report (`spec_offerte_ready`) e gli schema in `seo-audit/data/output-schemas.md`. Esercizio: scrivi un output contract per una skill ipotetica "competitor-monitor" che passa dati al gap-finder. Campi obbligatori, formato, regola di validazione. |
| 7 | Ven 18/4 | Architettura .tmp/ | Mappa TUTTI i file .tmp/ del repo (seo-audit, lead-gen, scheda-offerta). Per ciascuno: nome file, chi lo scrive, chi lo legge, cosa contiene, cosa succede se è vuoto. Esercizio: progetta lo schema .tmp/ per una pipeline di 3 step che non esiste ancora (scegli un problema reale). |
| 8 | Lun 21/4 | Tassonomia gotchas | Leggi TUTTI i gotchas di tutte le skill nel repo. Categorizzali: **(A)** errore dati/input, **(B)** errore comportamento agente, **(C)** errore umano nel loop, **(D)** errore servizio esterno. Conta: quale categoria domina? Cosa dice di dove si rompono le cose? |
| 9 | Mar 22/4 | Validation gates | Analizza i 3 tipi di validazione nel repo: pre-merge (.tmp/ check in seo-audit), reflection gate (score 90/100 in scheda-offerta), contract validation (pre-start in spec_offerte_ready). Per ciascuno: cosa cattura e cosa lascia passare? Esercizio: scrivi validation gates per la pipeline del giorno 7. |
| 10 | Mer 23/4 | Failure & recovery | Per ciascun L4 pattern, scrivi il protocollo di recovery completo: fase N fallisce → cosa succede? .tmp/ corrotto → cosa succede? Sub-skill ritorna vuoto → cosa succede? Output contract violato → cosa succede? Scrivi `notes/week2.md`. |

**Insight chiave della settimana**: Le skill sono neuroni. I contratti sono sinapsi. Se i contratti non funzionano, il cervello non pensa — anche se ogni neurone è perfetto.

---

## Settimana 3: Progettare — Da problema a pipeline

**Focus**: Pensiero architetturale puro. Prendi problemi reali e trasformali in design spec-driven. **Solo carta/markdown — non costruisci niente.** Il design è il deliverable.

| Giorno | Data | Tema | Cosa fare (30 min) |
|--------|------|------|---------------------|
| 11 | Gio 24/4 | Classificazione → Pattern | Usa il framework del problem-solver. Prendi 5 problemi reali dal tuo lavoro (passati o futuri). Per ciascuno: classifica (tame/wicked/mess), scegli il pattern L4, giustifica in 2 righe perché quello e non gli altri. |
| 12 | Ven 25/4 | Design #1: Fan-out | Scegli il problema che si presta meglio a fan-out. Progetta: orchestratore + N sub-skill. Per ciascuna sub-skill: intent (1 riga), input, output (.tmp/ con nome esatto). Scrivi la merge logic: come unisce i risultati? |
| 13 | Lun 28/4 | Design #2: Pipeline | Scegli un problema che richiede fasi sequenziali. Progetta: N fasi, checkpoint .tmp/ tra ciascuna, output contract tra le fasi, recovery protocol per ogni step. Domanda: se riparto dalla fase 3, il checkpoint della fase 2 è sufficiente? |
| 14 | Mar 29/4 | Design #3: Gate | Scegli un problema che richiede approvazione umana. Progetta: cosa produce la fase pre-gate, cosa deve validare l'umano (checklist esplicita), cosa fa la fase post-gate. Focus: come impedisci che l'umano approvi output difettoso? |
| 15 | Mer 30/4 | Predizione buchi | Per ciascun design (12, 13, 14): scrivi 3 gotchas **predittivi** — cose che sai andranno storte prima di eseguire. Per ciascuno: (1) cosa succede, (2) perché succede, (3) come mitighi. Scrivi `notes/week3.md`. |

**Regola d'oro della settimana**: Un design senza gotchas predittivi è un design che non hai pensato abbastanza.

---

## Settimana 4: Costruire e Rompere — Mastery

**Focus**: Prendi un design della settimana 3, costruiscilo per davvero, fallo fallire di proposito, iteralo con evidenze.

| Giorno | Data | Tema | Cosa fare (30 min) |
|--------|------|------|---------------------|
| 16 | Gio 1/5 | Build | Dei 3 design della settimana 3, scegli quello più utile per il tuo lavoro adesso. Scrivi le SKILL.md vere usando skill-builder. Ogni skill con intent, gotchas (dal giorno 15), runtime rules, workflow, output contract se in pipeline. |
| 17 | Ven 2/5 | Test run | Esegui la pipeline su un caso reale. NON fixare niente on-the-fly. Documenta tutto: cosa funziona, cosa si rompe, cosa è ambiguo, cosa l'agente ha interpretato diversamente da come intendevi. |
| 18 | Lun 5/5 | Gotchas-first fix | Per ogni failure del giorno 17: aggiorna gotchas PRIMA (hai il contesto fresco), poi fixa il workflow/le rules. Pattern sacro: `fallimento → gotcha update → fix → commit insieme`. Mai il contrario. |
| 19 | Mar 6/5 | Stress test | Lancia scenari edge di proposito: input malformato, sub-skill che ritorna vuoto, output contract violato, .tmp/ che manca. Per ciascuno: la pipeline si comporta come previsto? Se no → fix + gotcha. |
| 20 | Mer 7/5 | Architect's Checklist | Scrivi la tua checklist personale: **"Quando progetto una pipeline L4, verifico sempre..."** — basata su 4 settimane di lavoro. Salvala in `CHECKLIST.md`. Scrivi `notes/week4.md` — la riflessione finale. |

---

## Come si aggiorna questo piano

Il piano non è fisso. Man mano che lavori nel repo durante queste 4 settimane:
- Se fai qualcosa nel repo che è rilevante per l'esercizio del giorno → incorporalo
- Se un esercizio ti sembra troppo facile → saltalo e fai il prossimo
- Se scopri un gap non coperto → aggiungilo alla settimana corrente
- Ogni venerdì nella nota di riflessione: "cosa aggiungerei/toglierei dal piano?"

Claude aggiorna il piano con te nel morning coffee e nelle sessioni di lavoro.

---

## Regole

1. **30 min/giorno** di lavoro attivo. Costanza > intensità
2. **Disegna a mano** (carta o tablet) i flussi delle settimane 1-2 — il cervello connette meglio quando disegna
3. Quando analizzi le tue skill, chiediti sempre: **"perché ho fatto questa scelta?"** — se non sai rispondere, hai trovato un gap
4. Settimana 3: **solo design**, non costruire niente. La tentazione è forte, resisti
5. Se salti un giorno, riprendi dal punto esatto. Non ricominciare
6. Ogni venerdì scrivi `notes/weekN.md` — riflessione libera, nessun template
7. I problemi degli esercizi devono essere **reali** (dal tuo lavoro, non inventati)

---

## Tracking

```
Sett.1 (Smontare):   [ ] [ ] [ ] [ ] [ ]
Sett.2 (Connettere): [ ] [ ] [ ] [ ] [ ]
Sett.3 (Progettare): [ ] [ ] [ ] [ ] [ ]
Sett.4 (Costruire):  [ ] [ ] [ ] [ ] [ ]
```

Note settimanali:
```
[ ] notes/week1.md
[ ] notes/week2.md
[ ] notes/week3.md
[ ] notes/week4.md
```

Deliverable finale:
```
[ ] CHECKLIST.md — la tua checklist da architetto spec-driven
```

---

*Creato: 29 marzo 2026 | Aggiornato: 10 aprile 2026 (reset date)*
