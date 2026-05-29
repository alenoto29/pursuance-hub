# Spec — pr-outreach-engine

## ADDED Requirements

### Requirement: Topic-driven journalist discovery
Dato un Topic di report, l'engine SHALL scoprire giornalisti IT che hanno scritto sul topic,
usando una discovery ibrida 2-fasi (seed list fissa + discovery aperta) via `WebSearch`/
`WebFetch` nativi, a costo zero. NON SHALL usare API a pagamento né leggere il DB live di
outreach-publishers a runtime.

#### Scenario: Seed publishers prima, discovery aperta poi
- **WHEN** parte un run per topic "Nucleare"
- **THEN** l'engine cerca prima dentro le testate della seed list, poi esegue discovery
  aperta sul web che aggiunge testate nuove SOLO se DR ≥ 50

#### Scenario: Topic core vs espansione
- **WHEN** un giornalista scrive di "rinnovabili" ma mai di "nucleare" (core)
- **THEN** entra nel pool (espansione amplia il recall) ma riceve `target_score` più basso
  perché `on_topic_articles` e `headline_match` pesano sul termine core

### Requirement: Deterministic target scoring
L'engine SHALL calcolare un `target_score` 0–100 deterministico da evidenze raccolte, con
pesi fissi: `on_topic_articles`=35, `headline_match`=25, `recency`=20, `author_page_exists`
=10, `topic_focus`=10. Stesso input SHALL produrre lo stesso score. Il giudizio LLM NON
SHALL modificare il numero.

#### Scenario: Ranking target over DR
- **WHEN** un verticale energia DR 52 ha `target_score` 80 e un generalista DR 90 ha
  `target_score` 35
- **THEN** il verticale è rankato sopra; il DR è usato solo come tie-breaker a parità di score

#### Scenario: LLM come gate, non boost
- **WHEN** lo scoring deterministico dà 70 a un candidato che l'LLM giudica falso positivo
- **THEN** l'LLM PUÒ azzerare il candidato (gate), ma NON PUÒ alzare il numero deterministico

### Requirement: Free email resolution with confidence tiers
L'engine SHALL risolvere l'email con tre tier di confidence senza verifica a pagamento:
tier A = email pubblicata dal giornalista (scraped) → `confirmed=true`; tier B = pattern
dedotto → `confirmed=false`; tier C = redazione generica → `confirmed=false`. NON SHALL mai
inventare un'email che non sia o scraped (A) o un pattern esplicitamente marcato (B).

#### Scenario: Tier A scraped
- **WHEN** l'author page del giornalista pubblica `ffubini@rcs.it`
- **THEN** l'email è scritta con tier `A-confirmed`, `confirmed=true`

#### Scenario: Tier B pattern marcato
- **WHEN** non esiste email pubblicata ma il dominio ha formato noto `nome.cognome@dominio`
- **THEN** l'email è un pattern dedotto, scritta con tier `B-pattern`, `confirmed=false`

#### Scenario: Nessuna email
- **WHEN** non c'è né email pubblicata né redazione né formato dominio noto
- **THEN** il giornalista è escluso (mai email inventata pur di riempire)

### Requirement: Locked CSV output contract
L'engine SHALL scrivere nella CSV locked del topic preservando le colonne A–K (AppScript-
connected, "DO NOT MOVE UP TO K") e aggiungendo il flag di confidence in una nuova colonna R.
Il flag NON SHALL essere inline nella cella email (K).

#### Scenario: Colonne A–K immutate
- **WHEN** l'engine scrive nuove righe nella CSV NUCLEARE
- **THEN** le colonne A–K mantengono posizione e semantica originali; la confidence va in R

#### Scenario: DR da snapshot
- **WHEN** il dominio è presente in `dr_lookup.json`
- **THEN** la colonna G è popolata col DR dello snapshot; altrimenti G resta vuota per fill
  manuale Ahrefs

### Requirement: One row per person
Per ogni giornalista l'engine SHALL emettere una sola riga, anche se freelancer su più
testate. Il publisher (E/F) SHALL essere la testata dell'articolo on-topic più rilevante; la
Note (J) SHALL segnalare lo status freelance e le altre testate.

#### Scenario: Freelancer multi-testata
- **WHEN** un giornalista ha email personale e ha scritto on-topic su 3 testate
- **THEN** una riga sola, publisher = testata dell'articolo on-topic top, Note = "freelance,
  scrive anche per X, Y"

### Requirement: Justification ("why in target")
Ogni riga SHALL includere in colonna J una giustificazione che cita le evidenze reali
(n. articoli, tema in titolo, recency, beat) che spiegano perché il giornalista è in target.

#### Scenario: Prosa con evidenze
- **WHEN** un candidato ha 3 articoli sul nucleare in 4 mesi, 2 col tema in titolo, beat energia
- **THEN** la Note riporta queste evidenze concrete, non frasi generiche

### Requirement: Deterministic QA gate
Un QA gate Python SHALL bloccare il rilascio (exit≠0) se: una email tier B/C non ha
`confirmed=false`; una riga non ha Example Article (D); un candidato è sotto `target_floor`
(40); le colonne A–K risultano spostate; un'email scritta non è presente nelle evidenze
raccolte (anti-hallucination).

#### Scenario: Email non nelle evidenze
- **WHEN** una riga contiene un'email assente dalle evidenze raccolte per quel giornalista
- **THEN** il QA gate fallisce con exit≠0 e il batch è bloccato
