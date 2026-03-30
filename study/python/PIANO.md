# Piano Basi Tecniche — 7 Settimane

> 45 min/giorno | Inizio: 24 marzo 2026 | Regola: zero Claude per scrivere codice

---

## Risorse principali

| Risorsa | Tipo | Quando usarla |
|---------|------|---------------|
| [Automate the Boring Stuff with Python](https://automatetheboringstuff.com) | Libro (gratis) | Sett. 1-3 — risorsa primaria Python |
| [Python Crash Course — Eric Matthes](https://nostarch.com/python-crash-course-3rd-edition) | Libro | Sett. 1-3 — complemento/alternativa se un concetto non è chiaro in ATBS |
| [Code — Charles Petzold](https://www.codehidden.com) | Libro | Sett. 2+ — leggi 1 capitolo ogni 2-3 giorni, parallelo al piano. Come funziona un computer da zero |
| [CS50 — Harvard](https://www.youtube.com/cs50) | Corso video (gratis) | Weekend — 1 lezione a weekend, prime 5 lezioni |
| [Real Python](https://realpython.com/tutorials/projects/) | Tutorial + progetti | Quando vuoi approfondire un argomento specifico |
| [W3Resource — 9475 esercizi](https://www.w3resource.com/python-exercises/) | Esercizi | Ogni volta che finisci un capitolo e vuoi praticare di più |
| [Codewars](https://www.codewars.com) | Sfide di codice | Giorni in cui non hai voglia di studiare ma vuoi fare qualcosa |
| [Project Euler](https://projecteuler.net) | Problemi algoritmici | Da settimana 2 in poi, 1-2 problemi a settimana |
| [The Pragmatic Programmer — Hunt & Thomas](https://pragprog.com/titles/tpp20/) | Libro | Dopo settimana 3 — mentalità e principi da developer |
| [APIs for Beginners — freeCodeCamp](https://www.youtube.com/watch?v=GZvSYJDk-us) | Corso video (gratis) | Sett. 4 — risorsa primaria API |
| [SQL in 100 Seconds — Fireship](https://www.youtube.com/watch?v=zsjvFFKOm3c) | Video | Sett. 5 giorno 1 — intro concettuale |
| [SQLBolt](https://sqlbolt.com) | Corso interattivo | Sett. 5 — fondamentali SQL, esercizi guidati |
| [Select Star SQL](https://selectstarsql.com) | Libro interattivo (gratis) | Sett. 5 — complemento a SQLBolt, approccio narrativo con dataset reale |
| [W3Resource — SQL Exercises](https://www.w3resource.com/sql-exercises/) | Esercizi | Sett. 5-6 — pratica extra dopo ogni argomento SQL |
| [SQLZoo](https://sqlzoo.net) | Tutorial interattivo | Sett. 5-6 — esercizi alternativi quando vuoi variare |
| [cs.fyi — How the Internet Works](https://cs.fyi/guide/how-does-internet-work) | Guida | Sett. 7 — come funziona il web |
| [Learn Git Branching](https://learngitbranching.js.org) | Interattivo | Sett. 7 — Git vero |
| [Teach Yourself CS](https://teachyourselfcs.com) | Guida curata | Riferimento continuo — roadmap per capire cosa sai e cosa no |
| [roadmap.sh/computer-science](https://roadmap.sh/computer-science) | Mappa visiva | Riferimento continuo — orientamento generale |

### YouTube (daily, mentre mangi o in pausa)

| Canale | Focus | Link |
|--------|-------|------|
| Fireship | Concetti tech in 100 secondi | [youtube.com/@Fireship](https://www.youtube.com/@Fireship) |
| 3Blue1Brown | Matematica e CS visualizzata | [youtube.com/@3blue1brown](https://www.youtube.com/@3blue1brown) |
| Computerphile | Approfondimenti CS | [youtube.com/@Computerphile](https://www.youtube.com/@Computerphile) |
| Tech With Tim | Python tutorial progressivi | [youtube.com/@TechWithTim](https://www.youtube.com/@TechWithTim) |
| NetworkChuck | Networking e infrastruttura | [youtube.com/@NetworkChuck](https://www.youtube.com/@NetworkChuck) |

---

## Settimana 1-3: Python

### Settimana 1

**Risorse attive**: ATBS Cap.1-4 | CS50 Lezione 0 (weekend) | Codewars (opzionale, kata 8kyu)

| Giorno | Data | Argomento | Risorse | Esercizio |
|--------|------|-----------|---------|-----------|
| 1 | Lun 24/3 | Setup + Cap.1: Python Basics | ATBS Cap.1 | Programma che chiede il tuo nome e ti saluta |
| 2 | Mar 25/3 | Flow Control (if/else, while, for) | ATBS Cap.2 + [W3R: Flow Control](https://www.w3resource.com/python-exercises/python-conditional-statements-and-loop-exercises.php) | Programma che dice se un numero è pari o dispari |
| 3 | Mer 26/3 | Flow Control continua | ATBS Cap.2 esercizi + 1 kata Codewars 8kyu | Gioco "indovina il numero" (random) |
| 4 | Gio 27/3 | Functions (parametri, return) | ATBS Cap.3 + [W3R: Functions](https://www.w3resource.com/python-exercises/python-functions-exercises.php) | Funzione che filtra keyword con volume > 100 |
| 5 | Ven 28/3 | Scope, variabili locali/globali | ATBS Cap.3 continua | Riscrivi il gioco del giorno 3 usando funzioni |
| 6 | Sab 29/3 | Lists (indici, slicing, metodi) | ATBS Cap.4 + [W3R: Lists](https://www.w3resource.com/python-exercises/list/) | Lista della spesa interattiva (aggiungi, rimuovi, mostra) |
| 7 | Dom 30/3 | **Ripasso + CS50** | CS50 Lezione 0 (Scratch) + rilettura script repo | Leggi `03_keyword_merger.py`, commenta riga per riga |

**Inizia "Code" di Petzold**: leggi i primi 2 capitoli questa settimana, con calma.

### Settimana 2

**Risorse attive**: ATBS Cap.5-6,9 | CS50 Lezione 1 (weekend) | Petzold Cap.3-5 | Project Euler (inizia)

| Giorno | Data | Argomento | Risorse | Esercizio |
|--------|------|-----------|---------|-----------|
| 8 | Lun 31/3 | Dictionaries (key-value, metodi) | ATBS Cap.5 + [W3R: Dictionaries](https://www.w3resource.com/python-exercises/dictionary/) | Dizionario keyword → volume di ricerca |
| 9 | Mar 1/4 | Dizionari annidati | ATBS Cap.5 + Python Crash Course Cap.6 come riferimento | Struttura dati con 3 offerte energia (nome, prezzo, fornitore) |
| 10 | Mer 2/4 | Strings (f-strings, metodi) | ATBS Cap.6 + [W3R: Strings](https://www.w3resource.com/python-exercises/string/) | Funzione che controlla se title tag > 60 char |
| 11 | Gio 3/4 | File I/O | ATBS Cap.9 + [Real Python: File I/O](https://realpython.com/read-write-files-python/) | Leggi file .txt con keyword, conta, salva risultato |
| 12 | Ven 4/4 | CSV con Python (modulo csv) | ATBS Cap.16 (CSV) + [Real Python: CSV](https://realpython.com/python-csv/) | Filtra keyword Ahrefs con volume > 50, salva nuovo CSV |
| 13 | Sab 5/4 | JSON con Python (modulo json) | [Real Python: JSON](https://realpython.com/python-json/) + Project Euler problema #1 | Leggi/modifica/risalva jsonld_schema_20260312.json |
| 14 | Dom 6/4 | **PROGETTO + CS50** | CS50 Lezione 1 (C/Python intro) | Script da zero: leggi CSV → filtra per volume → ordina → salva → riepilogo |

**Petzold**: Cap.3-5 durante la settimana. Ti spiegherà codice binario, logica booleana, circuiti — le fondamenta di tutto.

### Settimana 3

**Risorse attive**: ATBS Cap.7-8,10 | CS50 Lezione 2 (weekend) | Petzold Cap.6-8 | Pragmatic Programmer (inizia)

| Giorno | Data | Argomento | Risorse | Esercizio |
|--------|------|-----------|---------|-----------|
| 15 | Lun 7/4 | Regex | ATBS Cap.7 + [W3R: Regex](https://www.w3resource.com/python-exercises/re/) | Pattern matching base |
| 16 | Mar 8/4 | Regex avanzato | ATBS Cap.7 + [Real Python: Regex](https://realpython.com/regex-python/) | Estrarre URL e title da testo |
| 17 | Mer 9/4 | Web scraping (requests + BeautifulSoup) | ATBS Cap.12 + [Real Python: Web Scraping](https://realpython.com/beautiful-soup-web-scraper-python/) | Installare e fare prima request |
| 18 | Gio 10/4 | Web scraping pratico | [Real Python: Practical Web Scraping](https://realpython.com/python-web-scraping-practical-introduction/) | Scraper che prende il title tag da una URL |
| 19 | Ven 11/4 | **Rilettura script repo** | Pragmatic Programmer Cap.1-2 | Commenta `01_arera_extractor.py` e `02_competitor_scraper.py` |
| 20-21 | Sab-Dom 12-13/4 | **PROGETTO FINALE PYTHON + CS50** | CS50 Lezione 2 (Arrays) + Project Euler #2-3 | Script da zero: URL → scarica pagina → estrai title, meta, H1, conta H2 → mini report |

**Petzold**: Cap.6-8. Entri nella parte su porte logiche e come i computer calcolano. Dopo questi capitoli, "il computer esegue istruzioni" non sarà più una frase vuota.

---

## Settimana 4: API + HTTP

**Risorse attive**: freeCodeCamp API video | CS50 Lezione 3 (weekend) | Petzold Cap.9-11 | Pragmatic Programmer Cap.3-4

| Giorno | Data | Argomento | Risorse | Esercizio |
|--------|------|-----------|---------|-----------|
| 22 | Lun 14/4 | Teoria HTTP (GET, POST, status code, JSON, header) | [APIs for Beginners](https://www.youtube.com/watch?v=GZvSYJDk-us) primi 45 min + [MDN: HTTP Overview](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview) | Appunti su: come funziona una request |
| 23 | Mar 15/4 | Prima API call | [Real Python: API Integration](https://realpython.com/api-integration-in-python/) | Script Python: meteo di Barcellona via OpenWeatherMap |
| 24 | Mer 16/4 | Autenticazione (API key vs OAuth) | [Real Python: API Authentication](https://realpython.com/python-api/) | Chiama NewsAPI con la tua API key |
| 25 | Gio 17/4 | POST request | freeCodeCamp video continua | Usa JSONPlaceholder per creare un post via API |
| 26 | Ven 18/4 | GSC API | [Google Search Console API docs](https://developers.google.com/webmaster-tools/v1/api_reference_index) | Script che scarica top 10 query |
| 27-28 | Sab-Dom 19-20/4 | **PROGETTO + CS50** | CS50 Lezione 3 (Algorithms) + Project Euler #4-5 | Script: chiama 2 API → combina risultati → salva report JSON |

---

## Settimana 5: SQL Fondamentali

**Risorse attive**: SQLBolt | Select Star SQL | CS50 Lezione 4 (weekend) | Petzold Cap.12-14 | Pragmatic Programmer Cap.5-6

> Questa settimana è SQL puro — niente Python. L'obiettivo è pensare in termini di tabelle, relazioni e query prima di toccare sqlite3.

| Giorno | Data | Argomento | Risorse | Esercizio |
|--------|------|-----------|---------|-----------|
| 29 | Lun 21/4 | Cos'è un database relazionale (tabelle, righe, colonne, PK, FK) | [SQL in 100 Seconds](https://www.youtube.com/watch?v=zsjvFFKOm3c) + [Computerphile: SQL](https://www.youtube.com/watch?v=Ls_LzOZ7x0c) + SQLBolt Intro | Guarda i video, completa intro SQLBolt. Appunti: "cos'è una tabella, cos'è una query, cos'è una primary key" |
| 30 | Mar 22/4 | SELECT, WHERE, ORDER BY, LIMIT | [SQLBolt](https://sqlbolt.com) Lezioni 1-4 | Completa tutti gli esercizi SQLBolt 1-4 |
| 31 | Mer 23/4 | Filtering: DISTINCT, LIKE, BETWEEN, IN, AND/OR | [SQLBolt](https://sqlbolt.com) Lezioni 5-6 + [W3R: SQL WHERE](https://www.w3resource.com/sql-exercises/sql-boolean-operators.php) | Scrivi 5 query diverse sulla stessa tabella usando operatori diversi |
| 32 | Gio 24/4 | Aggregate: COUNT, SUM, AVG, MIN, MAX, GROUP BY, HAVING | [SQLBolt](https://sqlbolt.com) Lezioni 7-8 + [Select Star SQL](https://selectstarsql.com) Cap.1 | Esercizi: conta, somma, raggruppa. "Quante keyword hanno volume > 1000?" pensando SQL |
| 33 | Ven 25/4 | JOINs: INNER JOIN, LEFT JOIN, concetto di relazione tra tabelle | [SQLBolt](https://sqlbolt.com) Lezioni 9-12 + [Select Star SQL](https://selectstarsql.com) Cap.2 | Esercizi JOIN: unisci 2 tabelle, capisci la differenza tra INNER e LEFT |
| 34-35 | Sab-Dom 26-27/4 | **PROGETTO + CS50** | CS50 Lezione 4 (Memory) + Project Euler #6-7 | **Design su carta**: disegna lo schema di un DB SEO con 3 tabelle (keywords, pages, rankings). Per ogni tabella: colonne, tipi, PK, FK. Poi scrivi 10 query SQL su SQLBolt/SQLZoo che rispondono a domande reali ("top 10 keyword per volume", "pagine con più di 3 keyword", "volume medio per difficulty range") |

**Petzold**: Cap.12-14. Ora capisci come funziona la memoria — e un database è esattamente questo: dati strutturati in memoria persistente.

---

## Settimana 6: SQL + Python

**Risorse attive**: Real Python SQLite | W3R SQL Exercises | SQLZoo | CS50 Lezione 5 (weekend) | Petzold Cap.15+ | Pragmatic Programmer Cap.7-8

> Ora colleghi SQL a Python. Tutto quello che hai fatto a mano su SQLBolt, lo fai da codice con sqlite3.

| Giorno | Data | Argomento | Risorse | Esercizio |
|--------|------|-----------|---------|-----------|
| 36 | Lun 28/4 | Subqueries + CREATE TABLE, INSERT, UPDATE, DELETE | [SQLBolt](https://sqlbolt.com) Lezioni 13-18 + [W3R: SQL Subqueries](https://www.w3resource.com/sql-exercises/subqueries/index.php) | Completa SQLBolt 13-18. Scrivi una subquery: "keyword con volume sopra la media" |
| 37 | Mar 29/4 | Data modeling: normalizzazione (1NF, 2NF), chiavi primarie e foreign key | [Computerphile: Normalization](https://www.youtube.com/watch?v=GFQaEYEc8_8) + appunti | Prendi lo schema su carta della sett.5: normalizzalo. Elimina duplicazioni, aggiungi FK dove servono. Riscrivi lo schema pulito |
| 38 | Mer 30/4 | SQLite con Python: connect, cursor, execute, fetchall | [Real Python: SQLite](https://realpython.com/python-sql-libraries/) | Crea DB `seo.db` con tabella `keywords` (keyword TEXT, volume INT, difficulty INT, url TEXT). Inserisci 5 righe da Python |
| 39 | Gio 1/5 | CSV → SQLite pipeline | [Real Python: CSV](https://realpython.com/python-csv/) (ripasso) + sqlite3 docs | Script: leggi CSV Ahrefs → inserisci tutte le righe in SQLite → query da Python: top 10 per volume con difficulty < 30 |
| 40 | Ven 2/5 | Query da Python + output formattato | Real Python SQLite continua | Script: leggi dal DB → filtra → ordina → stampa report formattato a terminale con f-strings. Aggiungi parametri da command line (argparse o input) |
| 41-42 | Sab-Dom 3-4/5 | **PROGETTO + CS50** | CS50 Lezione 5 (Data Structures) + Project Euler #8-10 | **Mini DB SEO completo**: crea 3 tabelle (keywords, pages, rankings) con FK → importa dati da CSV → scrivi 5 query Python che rispondono a domande business: "keyword che hanno perso posizioni", "pagine con più keyword in top 10", "difficulty media per pagina", "keyword senza ranking", "confronto volume vs posizione" |

**Petzold**: ultimi capitoli. Hai completato il viaggio dal codice binario ai sistemi operativi.

---

## Settimana 7: Web + Git + Integrazione

**Risorse attive**: cs.fyi | Learn Git Branching | Pragmatic Programmer ultimi capitoli

> Settimana di chiusura: capisci come funziona il web sotto, impari Git vero, e costruisci un progetto finale che usa tutto — Python, SQL, API, Flask.

| Giorno | Data | Argomento | Risorse | Esercizio |
|--------|------|-----------|---------|-----------|
| 43 | Lun 5/5 | Come funziona il web (DNS, HTTP, client-server) | [cs.fyi](https://cs.fyi/guide/how-does-internet-work) + [Fireship: DNS in 100 Seconds](https://www.youtube.com/watch?v=UVR9lhUGAyU) | Appunti: dal browser al server e ritorno |
| 44 | Mar 6/5 | Come funziona WordPress sotto (PHP, MySQL) | [Fireship: PHP in 100 Seconds](https://www.youtube.com/watch?v=a7_WFUlFS94) + ricerca autonoma | Appunti: cosa succede quando carichi una pagina WordPress. Nota il collegamento: WordPress usa MySQL — lo stesso SQL che hai imparato |
| 45 | Mer 7/5 | Git vero (branch, merge, rebase) | [Learn Git Branching](https://learngitbranching.js.org) | Completa livelli "Main" |
| 46 | Gio 8/5 | Git pratico | [Atlassian Git Tutorials](https://www.atlassian.com/git/tutorials) | Repo di test: branch, merge, conflitto, risolvi |
| 47 | Ven 9/5 | Cos'è un MCP server sotto il cofano | [MCP Spec](https://spec.modelcontextprotocol.io) + appunti con le nuove conoscenze | Scrivi un documento: "come funziona un MCP server" con le tue parole |
| 48-49 | Sab-Dom 10-11/5 | **PROGETTO FINALE** | Project Euler #8-10 | Da zero: CSV → SQLite (3 tabelle con JOIN) → API locale con Flask → `GET /keywords?min_volume=100&max_difficulty=30` → risposta JSON. Bonus: aggiungi `POST /keywords` per inserire nuove keyword via API |

---

## Dopo le 7 settimane: paper e letture avanzate

Da leggere con calma, 1 paper ogni 1-2 settimane. Non serve capire ogni formula — serve capire l'IDEA.

| Paper | Anno | Perché leggerlo | Link |
|-------|------|-----------------|------|
| Attention Is All You Need | 2017 | Base dei Transformer (GPT, Claude). Il motore dell'AI moderna | [arxiv.org/abs/1706.03762](https://arxiv.org/abs/1706.03762) |
| ReAct: Synergizing Reasoning and Acting in LLMs | 2023 | Il pattern dietro gli AI agent. Claude Code funziona così | [arxiv.org/abs/2210.03629](https://arxiv.org/abs/2210.03629) |
| Retrieval-Augmented Generation (RAG) | 2020 | Come far accedere un LLM a dati esterni. Core della tua futura agenzia | [arxiv.org/abs/2005.11401](https://arxiv.org/abs/2005.11401) |
| Toolformer: LLMs Can Teach Themselves to Use Tools | 2023 | Perché funziona quello che fai con Claude Code | [arxiv.org/abs/2302.04761](https://arxiv.org/abs/2302.04761) |
| On the Criteria for Decomposing Systems into Modules | 1972 | Come dividere sistemi in pezzi. Applicabile a skill, workflow, agenti | [win.tue.nl/~wstomv/edu/2ip30/references/criteria_for_modularization.pdf](https://www.win.tue.nl/~wstomv/edu/2ip30/references/criteria_for_modularization.pdf) |
| MapReduce: Simplified Data Processing on Large Clusters | 2004 | Come Google processa dati su scala. Mentalità per pensare in grande | [research.google/pubs/pub62/](https://research.google/pubs/pub62/) |

**Libro avanzato**: [Designing Data-Intensive Applications — Martin Kleppmann](https://dataintensive.net) → dopo i paper, quando vuoi capire come si costruiscono sistemi reali su scala.

---

## Regole

1. **45 min/giorno** di studio attivo, non di più. Costanza > intensità
2. **NON usare Claude per scrivere codice.** Solo per spiegazioni
3. Quando ti blocchi: prima Google, poi Claude per capire. Mai per copiare
4. Se salti un giorno, riprendi dal punto esatto. Non ricominciare
5. Ogni domenica: riguarda cosa hai fatto, segna cosa non hai capito
6. **Petzold + CS50 + YouTube**: sono paralleli, non sostitutivi. Fanno da "background" culturale
7. **Project Euler + Codewars**: usali come warm-up o nei momenti morti. 1-2 problemi a settimana bastano

---

## Tracking

Segna con ✅ quando completi un giorno:

```
Sett.1: [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Sett.2: [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Sett.3: [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Sett.4: [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Sett.5: [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Sett.6: [ ] [ ] [ ] [ ] [ ] [ ] [ ]
Sett.7: [ ] [ ] [ ] [ ] [ ] [ ] [ ]
```

CS50 Lezioni:
```
[ ] Lezione 0 (Scratch)
[ ] Lezione 1 (C/Python)
[ ] Lezione 2 (Arrays)
[ ] Lezione 3 (Algorithms)
[ ] Lezione 4 (Memory)
[ ] Lezione 5 (Data Structures)
```

Petzold "Code":
```
[ ] Cap. 1-2   [ ] Cap. 3-5   [ ] Cap. 6-8
[ ] Cap. 9-11  [ ] Cap. 12-14 [ ] Cap. 15+
```

Pragmatic Programmer:
```
[ ] Cap. 1-2  [ ] Cap. 3-4  [ ] Cap. 5-6  [ ] Cap. 7-8
```

---

*Creato: 23 marzo 2026 | Aggiornato: 31 marzo 2026 — integrato SQL come secondo pilastro*
