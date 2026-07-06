# SPEC — Outreach Publishers v2

> Software condiviso per outreach giornalisti energia con knowledge graph, backend e scraping continuo.
> Brainstorm: Alessandro, aereo 8/4/2026. Analisi: Claude, problem-solver 8/4/2026.
> Formato: ispirato a spec-kit (GitHub) per user stories e acceptance criteria.

---

## 1. Problema

**Stato attuale**: dashboard statica (HTML + vanilla JS) con 838 giornalisti in 3 mercati. Il planner produce liste ranked + email personalizzate. Funziona, ma:
- Le entità sono piatte (28 campi JSON, nessuna relazione esplicita)
- Scraping di arricchimento parziale (molti journalist ancora "seed")
- Nessun feedback loop (risposte non tracciate → scoring non migliora)
- Solo Alessandro può usarlo (nessun backend, nessun input dai colleghi)

**Stato desiderato**: software condiviso con knowledge graph navigabile, input dal team, scoring che migliora con l'uso.

**Metrica di successo**: tempo da "ho un report" a "lista contatti pronta con email" < 20 minuti, con qualità superiore al processo manuale.

---

## 2. User Stories

### P0 — Must have (Fase 1-2)

#### US1 — Migrazione backend
**Come** Alessandro
**Voglio** che i dati esistenti (data.json, entities/) vivano in un database con API
**Così che** il sistema è pronto per accettare input dal team e servire la dashboard

**Acceptance criteria:**
- [ ] `python3 main.py` avvia il server su `localhost:8000`
- [ ] La dashboard attuale è servita da FastAPI come static files
- [ ] `GET /api/journalists` ritorna la lista completa con filtri (market, DR min/max, topic, email_status)
- [ ] `GET /api/publishers` ritorna lista publisher con conteggio giornalisti e DR medio
- [ ] `GET /api/stats` ritorna KPI: totale giornalisti, publisher, contattati, con report
- [ ] I dati in SQLite corrispondono 1:1 ai dati attuali in data.json (838 journalist, 328 publisher)
- [ ] Le enrichment data da entities/*.json sono migrate (bio, articoli, inferred_topics)

**Edge cases:**
- Giornalista senza email → presente in DB con email_status="Not Email", escluso dal planner
- DR=0 → trattato come "dato mancante", non come "DR basso"
- Campi vuoti nei CSV → NULL in SQLite, non stringa vuota
- Encoding rotto nei nomi (accenti FR/ES) → UTF-8 normalizzato in migrazione

---

#### US2 — Consultazione lista giornalisti
**Come** collega SEO
**Voglio** filtrare e ordinare i giornalisti per mercato, DR, topic e stato email
**Così che** trovo velocemente chi contattare per un report specifico

**Acceptance criteria:**
- [ ] Given filtro market="IT" e DR>=50, When applico i filtri, Then vedo solo giornalisti IT con DR≥50
- [ ] Given un topic "rinnovabili", When filtro per topic, Then appaiono giornalisti che coprono quel topic + topic correlati
- [ ] Given la lista filtrata, When clicco su un giornalista, Then vedo il suo profilo completo (bio, articoli recenti, storico contatti)
- [ ] Given nessun filtro, When carico la pagina, Then vedo tutti gli 838 giornalisti ordinabili per colonna

---

#### US3 — Knowledge graph navigabile
**Come** Alessandro
**Voglio** visualizzare il grafo di relazioni testata↔giornalista↔topic nel browser
**Così che** scopro connessioni non ovvie e il team capisce la struttura del network

**Acceptance criteria:**
- [x] Given la tab "Grafo", When la apro, Then vedo 3 cluster (IT/ES/FR) con nodi testate, giornalisti e topic
- [x] Given un nodo testata, When ci clicco, Then vedo pannello dettaglio (basso-sinistra) con: nome, DR, giornalisti collegati, topic. "Mostra altri N" se >8 connessioni
- [x] Given un nodo giornalista, When ci clicco, Then vedo: nome, email, bio, articoli recenti, topic, connessioni navigabili
- [x] Given filtro mercato="IT" (sidebar destra), When lo applico, Then il grafo mostra solo nodi IT + topic collegati
- [x] Given un topic + mercato, When li combino, Then vedo solo giornalisti di quel mercato che coprono quel topic + testate
- [x] Given filtro testata, When seleziono "La Repubblica", Then vedo solo giornalisti della testata + topic che coprono
- [x] Il grafo è navigabile: zoom, pan, drag nodi, search, undo, reset
- [ ] Zoom semantico: vista macro (solo testate) → media (testate + giornalisti) → micro (+ articoli) — P2

**Edge cases:**
- Giornalista senza topic → nodo piccolo, visibile ma non collegato a topic
- Testata con 1 solo giornalista → nodo piccolo, non nascosto
- ~400 nodi + ~2400 archi → vis.js regge con barnesHut -18000, physics disabilitata post-stabilizzazione
- Campagne e regioni nascosti dal grafo → zero rumore, info in sidebar dettaglio

---

### P1 — Should have (Fase 3)

#### US4 — Registrare risposte dei giornalisti
**Come** collega SEO
**Voglio** registrare se un giornalista ha risposto, e come
**Così che** il sistema traccia le interazioni e migliora lo scoring futuro

**Acceptance criteria:**
- [ ] Given la tab "Input Risposte", When seleziono un giornalista (autocomplete per nome), Then vedo il form
- [ ] Given il form, When scelgo tipo risposta (positiva/negativa/nessuna risposta/pubblicato), aggiungo note opzionali, e salvo, Then il contatto è registrato in DB
- [ ] Given un contatto registrato, When vado al profilo del giornalista, Then vedo lo storico completo (data, report, tipo risposta, note)
- [ ] Given una risposta "pubblicato", When il planner ricalcola, Then quel giornalista ha score più alto per topic simili
- [ ] Given >2 invii senza risposta, When il planner ricalcola, Then quel giornalista ha penalità -10

**Edge cases:**
- Risposta registrata per giornalista mai contattato → warning "nessun contatto precedente registrato", salva comunque
- Doppia registrazione stesso giornalista/stesso report → permessa (update, non duplicato)
- Risposta senza selezionare giornalista → form non si invia, campo obbligatorio evidenziato

---

#### US5 — Lanciare planner dal browser
**Come** Alessandro
**Voglio** inserire la descrizione di un report e ottenere la lista ranked nel browser
**Così che** non devo usare la CLI per lanciare il planner

**Acceptance criteria:**
- [ ] Given la sezione planner, When inserisco "Report rinnovabili Italia Q1 2026" e clicco "Run", Then il planner parte
- [ ] Given il planner in esecuzione, When completa, Then vedo la lista ranked con: tier, score, giornalista, testata, DR, email subject, email body
- [ ] Given i risultati, When clicco "Vedi nel grafo", Then la tab Grafo evidenzia i nodi dei giornalisti selezionati
- [ ] Given i risultati, When li approvo, Then vengono salvati in DB (planner_runs + planner_results) e visibili nello storico
- [ ] Il planner traversa il knowledge graph (non filtra un JSON piatto)

**Edge cases:**
- Input vuoto → errore "Descrivi il report"
- Input senza mercato specificato → planner chiede conferma o default a tutti i mercati
- Nessun giornalista rilevante trovato → messaggio "0 risultati, prova con topic più ampio"

---

#### US6 — KPI per il CMO
**Come** CMO
**Voglio** vedere metriche aggregate sull'outreach
**Così che** valuto l'efficacia del programma

**Acceptance criteria:**
- [ ] Given la home dashboard, When la apro, Then vedo: totale contatti inviati, response rate %, conversion rate (pubblicato/inviato), funnel per fase
- [ ] Given i KPI, When filtro per mercato, Then le metriche si aggiornano per quel mercato
- [ ] Given lo storico, When confronto due periodi, Then vedo trend (miglioramento/peggioramento)
- [ ] I numeri si aggiornano in tempo reale quando i colleghi registrano risposte

---

### P2 — Nice to have (Fase 4-5)

#### US7 — Scraping batch entità
**Come** Alessandro
**Voglio** lanciare scraping batch che arricchisce N entità al giorno
**Così che** i profili giornalisti restano aggiornati senza lavoro manuale

**Acceptance criteria:**
- [ ] Given il comando `python3 tools/scrape_entities.py --batch 20 --market IT`, When lo eseguo, Then scrapa le 20 entità IT meno recenti (o mai scrapate)
- [ ] Given uno scraping completato, When il grafo viene ricostruito, Then i nuovi dati (bio, articoli, topic inferiti) sono nei nodi
- [ ] Given un'entità non scrapabile (404, paywall, timeout), When fallisce, Then segna enrichment_status="failed" e passa alla prossima
- [ ] Rate limiting: minimo 2 secondi tra richieste
- [ ] Progress visibile: log inline con entità corrente, successo/fallimento, % completamento

**Edge cases:**
- Author page cambiata struttura → parser fallisce gracefully, segna "partial"
- Sito che blocca scraping (403) → rispetta il blocco, non riprova
- Articolo senza data → inferisci da URL se possibile, altrimenti NULL

---

#### US8 — Profilo testata ricco
**Come** Alessandro
**Voglio** che ogni testata abbia un profilo editoriale (tono, topic focus, apertura PR, schieramento)
**Così che** la personalizzazione delle email è più precisa

**Acceptance criteria:**
- [ ] Given una testata, When la consulto nel grafo o nella lista, Then vedo: tono editoriale, topic principali, apertura a PR, schieramento
- [ ] Given il planner, When genera un'email per un giornalista di quella testata, Then il tono dell'email è calibrato sulla testata (formale se testata istituzionale, diretto se testata trade)
- [ ] Dati derivati da: homepage, categorie, 5 articoli recenti + Claude classification

---

#### US9 — Scoring con feedback loop
**Come** Alessandro
**Voglio** che lo scoring del planner migliori automaticamente in base alle risposte reali
**Così che** nel tempo contattiamo prima chi è più probabile che risponda

**Acceptance criteria:**
- [ ] Given 10+ risposte registrate per un mercato, When il planner calcola gli score, Then il fattore "response history" pesa nel ranking
- [ ] Given un giornalista che ha risposto positivamente 3 volte, When appare in una nuova lista, Then ha bonus +25 rispetto alla baseline
- [ ] Given un giornalista contattato 3+ volte senza risposta, When appare in una nuova lista, Then ha penalità -10
- [ ] Given 50+ risposte tracciate, When confronto i risultati del planner v1 vs v2, Then la precision (% risposte positive su contatti suggeriti) è misurabilmente migliore

---

## 3. Entità del dominio

### Nodi (knowledge graph)

| Tipo nodo | Campi chiave | Fonte dati |
|---|---|---|
| **Testata** | nome, domain, DR, media_type, media_group, mercato, tono, topic focus, apertura PR | entities/ + scraping |
| **Giornalista** | nome, email, email_type, job_title, seniority, topic, bio, articoli recenti, linkedin | data.json + entities/ + scraping |
| **Topic** | nome, varianti cross-lingua (IT/ES/FR), categoria | estratto da journalist topics + articoli |
| **Articolo** | titolo, URL, data, topic inferiti, testata, autore | scraping author pages |
| **Report** (nostro) | titolo, data, mercato, topic | outreach_history + DB |
| **Contatto** (evento) | data invio, report, giornalista, canale, risposta, esito | input colleghi |

### Relazioni (archi)

| Da | A | Relazione | Proprietà |
|---|---|---|---|
| Giornalista | Testata | SCRIVE_PER | job_title, attivo_da |
| Giornalista | Topic | COPRE | frequenza, recency |
| Giornalista | Articolo | HA_SCRITTO | data |
| Articolo | Topic | TRATTA | topic_score |
| Articolo | Testata | PUBBLICATO_SU | data |
| Testata | Topic | FOCUS | peso editoriale |
| Testata | Testata | STESSO_GRUPPO | media_group |
| Contatto | Giornalista | INVIATO_A | — |
| Contatto | Report | RIGUARDA | — |
| Report | Topic | COPRE | — |

### Traversal d'esempio

**Input**: "Report rinnovabili Italia Q1 2026"
1. Trova nodo Topic "rinnovabili" (+ varianti: "energie rinnovabili", "renewables", "renovables")
2. Traversa COPRE → lista giornalisti
3. Per ogni giornalista: SCRIVE_PER → testata → DR, apertura
4. Traversa INVIATO_A → storico contatti (ha già ricevuto report simili? ha risposto?)
5. Score = f(topic_match, DR, recency_contatto, response_history, seniority)
6. Output: lista ranked + email personalizzate arricchite dal contesto del grafo

---

## 4. Architettura tecnica

```
┌─────────────────────────────────────────────────────┐
│                    FRONTEND                          │
│  Dashboard HTML + vanilla JS + vis.js (grafo)       │
│  - Tab: Home, Database, Publishers, Grafo,          │
│         Storico, Input Risposte                     │
│  Servito da FastAPI come static files               │
├─────────────────────────────────────────────────────┤
│                    BACKEND                           │
│  FastAPI (Python)                                    │
│  - GET  /api/graph            → grafo JSON          │
│  - GET  /api/journalists      → lista filtrata      │
│  - GET  /api/journalists/:id  → profilo completo    │
│  - GET  /api/publishers       → lista publisher     │
│  - GET  /api/publishers/:id   → profilo testata     │
│  - POST /api/contacts         → registra contatto   │
│  - POST /api/responses        → registra risposta   │
│  - POST /api/planner/run      → lancia planner      │
│  - GET  /api/planner/results  → ultimo run          │
│  - GET  /api/history          → storico outreach    │
│  - GET  /api/stats            → KPI aggregati       │
├─────────────────────────────────────────────────────┤
│                  DATA LAYER                          │
│  SQLite (file singolo, zero config)                  │
│  - journalists, publishers, topics, articles        │
│  - contacts, responses                              │
│  - planner_runs, planner_results                    │
│                                                      │
│  NetworkX (in memoria, costruito da SQLite)          │
│  - Traversal per il planner                         │
│  - Export JSON per vis.js                           │
├─────────────────────────────────────────────────────┤
│                    TOOLS (CLI)                        │
│  - scrape_entities.py  → arricchisce entità         │
│  - normalize_csv.py    → import CSV → SQLite        │
│  - build_graph.py      → SQLite → NetworkX → JSON   │
│  - migrate.py          → migrazione dati v1 → v2    │
└─────────────────────────────────────────────────────┘
```

### Decisioni tecniche

| Scelta | Alternativa scartata | Motivo |
|---|---|---|
| SQLite | JSON files | Colleghi scrivono dati → serve persistenza transazionale. File singolo, zero config |
| FastAPI | Flask / Express | Python (coerente con stack), async nativo, auto-docs Swagger a /docs |
| NetworkX | Neo4j | ~3000 nodi, gestisce 100K+ in memoria. Zero infrastruttura. Migrazione a Neo4j possibile dopo |
| vis.js | D3.js / Cytoscape | API più semplice per grafi, interattività built-in, buona performance |
| Claude API | Gemma 4 locale | 838 entità = costo trascurabile. No GPU necessaria. Qualità superiore |

---

## 5. Scoring v2 (con feedback loop)

| Fattore | Peso | Fonte |
|---|---|---|
| Topic match diretto | +30 | Grafo: giornalista → topic |
| Topic correlato (co-occorrenza articoli) | +15 | Grafo: topic → topic |
| DR testata | +(DR/2) | Grafo: giornalista → testata |
| Ha risposto in passato | +25 | DB: contacts → responses |
| Non ha mai risposto (>2 invii) | -10 | DB: contacts senza response |
| Contatto personale (non REDAZIONE) | +10 | Grafo: email_type |
| Articolo recente sul topic (<30gg) | +20 | Grafo: giornalista → articolo → data |
| Seniority alta | +5 | Grafo: job_title |
| Ultima interazione >3 mesi fa | +5 | DB: contacts → data |

---

## 6. Scraping — vincoli e piano

### Per giornalista
| Dato | Fonte | Come |
|---|---|---|
| Bio | Author page | CSS selectors (.author-bio, meta description) |
| Articoli recenti (10) | Author page | Parser generico (article tags, heading+link) |
| Topic inferiti | Articoli | Keyword matching + Claude summarization |
| LinkedIn headline | LinkedIn URL | Solo testo pubblico, no login |

### Per testata (P2)
| Dato | Fonte | Come |
|---|---|---|
| Tono editoriale | Homepage + 5 articoli | Claude summarization |
| Topic focus | Categorie sito | Parsing + Claude classification |
| Apertura a PR | Pagina "collabora"/"contatti" | Heuristic + Claude |

### Vincoli
- Rate limiting: 2 sec tra richieste (già implementato)
- Batch: 20 entità/giorno
- Costo Claude API: ~$0.01-0.02/entità con Haiku → ~$10-15 totali per 838 entità
- No scraping con login (no LinkedIn API, no paywall)
- Fallback: se non scrapabile → enrichment_status="failed", avanti

### Ordine
1. 279 giornalisti IT (mercato principale)
2. 382 ES, poi 177 FR
3. Per mercato: prima chi ha author_page, poi chi ha solo email
4. Testate: dopo i giornalisti

---

## 7. Fasi di implementazione

### Fase 1 — Backend + migrazione dati
**User stories coperte**: US1, US2
**Deliverable**: `python3 main.py` → dashboard su `localhost:8000`, stessi dati di prima ma con API

- [ ] Setup FastAPI (main.py, struttura progetto)
- [ ] SQLite schema
- [ ] Script migrazione: data.json + entities/*.json → SQLite
- [ ] API: GET journalists (con filtri), GET publishers, GET stats
- [ ] Dashboard servita come static files
- [ ] Verifica: dati identici alla v1

### Fase 2 — Knowledge graph + visualizzazione ✅ (completata pre-backend)
**User stories coperte**: US3
**Deliverable**: grafo navigabile nel browser

- [x] build_graph.py: data.json → NetworkX → JSON (con enrichment merge)
- [ ] API: GET /api/graph (da fare con backend)
- [x] Tab "Grafo" con vis.js — 3 cluster mercato, gerarchia Mercato>Topic>Publisher>Giornalista
- [x] Nodi: testate + giornalisti + topic + 3 hub mercato, campagne/regioni nascosti
- [x] Click nodo → dettaglio pannello laterale
- [x] Filtri cumulativi: mercato + topic + testata + tipo (sidebar destra)
- [x] Edge publisher→topic aggregati da giornalisti
- [x] Undo/Reset toolbar
- [x] Physics statica post-stabilizzazione
- [ ] Zoom semantico (P2, non prioritario)

### Fase 3 — Input colleghi + feedback loop
**User stories coperte**: US4, US6
**Deliverable**: il team registra risposte, KPI aggiornati

- [ ] API: POST /api/contacts, POST /api/responses
- [ ] Tab "Input Risposte" con form
- [ ] Storico contatti nel profilo giornalista
- [ ] KPI: response rate, conversion, funnel

### Fase 4 — Scraping avanzato
**User stories coperte**: US7, US8
**Deliverable**: entità ricche, profili testata

- [ ] Estensione scrape_entities.py per testate
- [ ] Batch scraping con progress tracking
- [ ] Nodi Articolo nel grafo
- [ ] Profilo testata nella dashboard

### Fase 5 — Planner v2 su grafo
**User stories coperte**: US5, US9
**Deliverable**: planner grafo-based con scoring v2

- [ ] Planner v2: traversal grafo → scoring v2 → email
- [ ] API: POST /api/planner/run
- [ ] Risultati in dashboard + highlight nel grafo
- [ ] Scoring con feedback loop attivo

---

## 8. Cosa NON fare (adesso)

| Idea | Perché no | Quando rivalutare |
|---|---|---|
| Gemma 4 / modello locale | GPU necessaria, dati insufficienti per training | Dopo fase 5, se >10K query/giorno |
| Reinforcement learning | Serve ciclo reward massiccio, non abbiamo abbastanza risposte | Dopo 6+ mesi di risposte tracciate |
| Neo4j | Overkill per <5000 nodi | Se grafo supera 50K nodi |
| Multi-agent (10 agenti) | Più costi, errori, debug. 3 step bastano | Mai, probabilmente |
| Autenticazione complessa | Rete interna sufficiente | Se il tool esce dalla VPN |
| Deploy cloud | Localhost basta per uso team | Se serve accesso remoto stabile |

---

## 9. Stack

| Componente | Tecnologia | Motivo |
|---|---|---|
| Backend | FastAPI | Python, minimale, async, auto-docs |
| Database | SQLite | Zero config, file singolo, backup = copia |
| Knowledge Graph | NetworkX | In memoria, ~3000 nodi, export JSON |
| Frontend | HTML + vanilla JS + vis.js | Evoluzione dashboard attuale |
| LLM | Claude API (Max) | Scoring, summarization, email. Zero costo extra |
| Scraping | httpx + BeautifulSoup | Già in uso |
| CLI | Python scripts, prefisso numerico | Convenzione repo |

---

## 10. Rischi e mitigazioni

| Rischio | Impatto | Mitigazione |
|---|---|---|
| No esperienza backend | Blocco su FastAPI/SQLite | Claude guida step-by-step |
| Colleghi non usano il tool | Zero feedback loop | Form minimale, zero friction |
| Scraping bloccato | Entità incomplete | Fallback graceful, segna "failed" |
| Scope creep | Non finisce nulla | SPEC è la reference, extra → "dopo fase 5" |
| Dati persi | Tutto il lavoro | SQLite backup + git |

---

## 11. Successo del progetto

| Criterio | Come si misura | Target |
|---|---|---|
| Tempo outreach | Da input report a lista pronta | < 20 minuti (da ore/giorni) |
| Qualità contatti | Response rate sui suggeriti dal planner | > response rate attuale |
| Adozione team | Colleghi che usano il form risposte | ≥ 2 colleghi attivi |
| Copertura entità | % giornalisti con enrichment completo | > 60% mercato IT entro fase 4 |
| Valore portfolio | Progetto pubblicabile/presentabile | Backend + grafo + scraping + NLP |

---

*v0.2 — 2026-04-08. Ristrutturata con user stories e acceptance criteria (ispirazione spec-kit). Evolve con l'implementazione.*
