# Piano Basi Tecniche — 6 Settimane

> 45 min/giorno | Inizio: 24 marzo 2026 | Regola: zero Claude per scrivere codice

---

## Settimana 1-3: Python

Risorsa: [Automate the Boring Stuff with Python](https://automatetheboringstuff.com)

### Settimana 1

| Giorno | Data | Argomento | Esercizio |
|--------|------|-----------|-----------|
| 1 | Lun 24/3 | Setup + Cap.1: Python Basics | Programma che chiede il tuo nome e ti saluta |
| 2 | Mar 25/3 | Cap.2: Flow Control (if/else, while, for) | Programma che dice se un numero è pari o dispari |
| 3 | Mer 26/3 | Cap.2 continua + esercizi | Gioco "indovina il numero" (random) |
| 4 | Gio 27/3 | Cap.3: Functions (parametri, return) | Funzione che filtra keyword con volume > 100 |
| 5 | Ven 28/3 | Cap.3: Scope, variabili locali/globali | Riscrivi il gioco del giorno 3 usando funzioni |
| 6 | Sab 29/3 | Cap.4: Lists (indici, slicing, metodi) | Lista della spesa interattiva (aggiungi, rimuovi, mostra) |
| 7 | Dom 30/3 | **Ripasso** | Leggi `03_keyword_merger.py` dal repo, commenta riga per riga |

### Settimana 2

| Giorno | Data | Argomento | Esercizio |
|--------|------|-----------|-----------|
| 8 | Lun 31/3 | Cap.5: Dictionaries (key-value, metodi) | Dizionario keyword → volume di ricerca |
| 9 | Mar 1/4 | Cap.5: Dizionari annidati | Struttura dati con 3 offerte energia (nome, prezzo, fornitore) |
| 10 | Mer 2/4 | Cap.6: Strings (f-strings, metodi) | Funzione che controlla se title tag > 60 char |
| 11 | Gio 3/4 | Cap.9: File I/O | Leggi file .txt con keyword, conta, salva risultato |
| 12 | Ven 4/4 | CSV con Python (modulo csv) | Filtra keyword Ahrefs con volume > 50, salva nuovo CSV |
| 13 | Sab 5/4 | JSON con Python (modulo json) | Leggi/modifica/risalva jsonld_schema_20260312.json |
| 14 | Dom 6/4 | **PROGETTO** | Script da zero: leggi CSV → filtra per volume → ordina → salva → riepilogo |

### Settimana 3

| Giorno | Data | Argomento | Esercizio |
|--------|------|-----------|-----------|
| 15 | Lun 7/4 | Cap.7: Regex | Pattern matching base per SEO |
| 16 | Mar 8/4 | Cap.7: Regex avanzato | Estrarre URL e title da testo |
| 17 | Mer 9/4 | Cap.8+10: Web scraping (requests + BeautifulSoup) | Installare e fare prima request |
| 18 | Gio 10/4 | Web scraping pratico | Scraper che prende il title tag da una URL |
| 19 | Ven 11/4 | **Rilettura script repo** | Commenta `01_arera_extractor.py` e `02_competitor_scraper.py` |
| 20-21 | Sab-Dom 12-13/4 | **PROGETTO FINALE PYTHON** | Script da zero: URL → scarica pagina → estrai title, meta, H1, conta H2 → mini report SEO |

---

## Settimana 4: API + HTTP

Risorsa: [APIs for Beginners — freeCodeCamp](https://www.youtube.com/watch?v=GZvSYJDk-us)

| Giorno | Data | Argomento | Esercizio |
|--------|------|-----------|-----------|
| 22 | Lun 14/4 | Teoria HTTP (GET, POST, status code, JSON, header) | Guarda primi 45 min del video |
| 23 | Mar 15/4 | Prima API call | Script Python: meteo di Barcellona via OpenWeatherMap |
| 24 | Mer 16/4 | Autenticazione (API key vs OAuth) | Chiama NewsAPI con la tua API key |
| 25 | Gio 17/4 | POST request | Usa JSONPlaceholder per creare un post via API |
| 26 | Ven 18/4 | GSC API | Script che scarica top 10 query da Search Console |
| 27-28 | Sab-Dom 19-20/4 | **PROGETTO** | Script: chiama 2 API → combina risultati → salva report JSON |

---

## Settimana 5: Database + SQL

Risorse: [SQL in 100 Seconds](https://www.youtube.com/watch?v=zsjvFFKOm3c) | [SQLBolt](https://sqlbolt.com)

| Giorno | Data | Argomento | Esercizio |
|--------|------|-----------|-----------|
| 29 | Lun 21/4 | Cos'è un database (tabelle, righe, PK) | Guarda Fireship, leggi intro SQLBolt |
| 30 | Mar 22/4 | SQLBolt lezioni 1-4 (SELECT, WHERE, ORDER BY) | Esercizi interattivi |
| 31 | Mer 23/4 | SQLBolt lezioni 5-8 (JOIN, GROUP BY) | Esercizi interattivi |
| 32 | Gio 24/4 | SQLite con Python | Crea DB + tabella "keywords" (keyword, volume, difficulty, url) |
| 33 | Ven 25/4 | INSERT + Query | Importa dati da CSV Ahrefs → query top 10 e difficulty < 30 |
| 34-35 | Sab-Dom 26-27/4 | **PROGETTO** | Mini DB SEO: 3 tabelle (keywords, pages, rankings) → query "quali keyword hanno perso posizioni?" |

---

## Settimana 6: Web + Git + Integrazione

Risorse: [cs.fyi](https://cs.fyi/guide/how-does-internet-work) | [Learn Git Branching](https://learngitbranching.js.org)

| Giorno | Data | Argomento | Esercizio |
|--------|------|-----------|-----------|
| 36 | Lun 28/4 | Come funziona il web (DNS, HTTP, client-server) | Leggi cs.fyi |
| 37 | Mar 29/4 | Come funziona WordPress sotto (PHP, MySQL) | Ricerca + appunti |
| 38 | Mer 30/4 | Git vero (branch, merge, rebase) | learngitbranching.js.org — livelli "Main" |
| 39 | Gio 1/5 | Git pratico | Repo di test: branch, merge, conflitto, risolvi |
| 40 | Ven 2/5 | Cos'è un MCP server sotto il cofano | Rileggi architettura MCP con le nuove conoscenze |
| 41-42 | Sab-Dom 3-4/5 | **PROGETTO FINALE** | Da zero: CSV → SQLite → API locale con Flask → GET /keywords?min_volume=100 → JSON |

---

## Regole

1. **45 min/giorno**, non di più. Costanza > intensità
2. **NON usare Claude per scrivere codice.** Solo per spiegazioni
3. Quando ti blocchi: prima Google, poi Claude per capire. Mai per copiare
4. Se salti un giorno, riprendi dal punto esatto. Non ricominciare
5. Ogni domenica: riguarda cosa hai fatto, segna cosa non hai capito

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
```

---

*Creato: 23 marzo 2026*
