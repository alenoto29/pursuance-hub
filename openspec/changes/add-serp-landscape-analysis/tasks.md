## 1. Ripristino e scaffold

- [x] 1.1 Ripristinare le keyword IT: `git show HEAD:work/seo/serp-ranking/keywords.txt > work/seo/serp-ranking/keywords.txt`, verificare con `git diff --stat work/seo/serp-ranking/keywords.txt` che il diff sia vuoto
- [x] 1.2 Creare `work/seo/serp-landscape/` con sottocartelle `keywords/`, `data/volumes/`, `data/runs/`, `exports/`, `references/`
- [x] 1.3 Spostare le 76 keyword ES in `work/seo/serp-landscape/keywords/es-alarmas.txt` con header commentato (mercato, data, fonte)
- [x] 1.3b Copiare `~/Downloads/google_es_alarma-casa-alarma-casa-si_overview_2026-08-11_13-00-04.csv` in `data/volumes/es-alarmas__ahrefs-2026-08-11.csv` senza riconvertire l'encoding (resta UTF-16 LE)
- [x] 1.4 Creare `config.json` con `gl`, `hl`, `top_n`, `pages`, `brand_terms` (includere almeno `amazon`, `leroy merlin`, `tuya`)
- [x] 1.5 Creare `serper.env.example` e `serper.env` (stessa key di serp-ranking); verificare che `*.env` sia coperto da `.gitignore`
- [x] 1.6 Creare `references/actor-types.json` vuoto ma valido (`{}`), con schema documentato in commento nel CLAUDE.md locale

## 2. Raccolta SERP (run.py)

- [x] 2.1 Loader keyword: parsing file, skip commenti/vuote, nome set dal filename, fail-fast su file assente o vuoto
- [x] 2.2 Loader config + chiave API: fail-fast su `gl`/`hl` mancanti e su key assente/placeholder, **prima** di ogni chiamata
- [x] 2.3 Portare `fetch_page` da `serp-ranking/run.py`: retry 3× con backoff su 402/429/5xx, `gl`/`hl` da config
- [x] 2.4 Raccolta per keyword: 2 pagine fisse, posizione assoluta `(page-1)*10 + position`, persistere solo organici fino a pos 20
- [x] 2.5 Gestione errori per keyword: campo `error`, run prosegue, exit code 0 con conteggio errori a video
- [x] 2.6 Tagging `brand_bearing` da `config.brand_terms`, senza escludere alcuna keyword dalla raccolta
- [x] 2.7 Loader volumi Ahrefs: `encoding="utf-16"`, `delimiter="\t"`, estrarre `Volume`, `CPC`, `Difficulty`, `Parent Keyword`, `Traffic potential`, `Intents`, `SERP Features`
- [x] 2.8 Validazione join: differenza simmetrica fra keyword del file e del CSV → errore bloccante con lista orfane, **prima** di consumare crediti (oggi atteso 76/76)
- [x] 2.9 Stima crediti pre-run e crediti effettivi + costo stimato post-run
- [x] 2.10 Scrittura snapshot `data/runs/<YYYY-MM-DD>__<set>.json` con metriche Ahrefs per keyword, riferimento+data del file volumi, nessun campo dominio-specifico
- [x] 2.11 Verifica: dry-run su un file di 3 keyword, controllare posizioni assolute su pagina 2, accenti preservati (`alarma hogareña`) e forma dello snapshot

## 3. Analisi (analyze.py)

- [x] 3.1 Loader snapshot da path o ultimo per set; errore che elenca gli snapshot disponibili se non trovato; zero chiamate di rete
- [x] 3.2 Normalizzazione URL (lowercase schema/host, drop query e fragment, drop trailing slash tranne root) + estrazione dominio senza `www.`
- [x] 3.3 Curva CTR come costante nominata + tre metriche (`presence`, `traffic_share`, `value_share`), ciascuna normalizzata a 100 sul proprio leader; ordinamento default su `traffic_share`
- [x] 3.4 Esclusione keyword con `error` da tutte le metriche e dalla coverage; denominatore = keyword riuscite
- [x] 3.5 Aggregazione dominio: 3 metriche, kw count, coverage, quota volume presidiato, posizione mediana, n° #1, n° URL distinti
- [x] 3.6 Aggregazione URL: kw servite con posizione e volume, best/median position, volume presidiato, `traffic_share` di pagina
- [x] 3.6b Clustering per `parent_keyword`: volume aggregato, n° kw, domini presidianti; `traffic_potential` deduplicato per parent (mai sommato per riga)
- [x] 3.6c Avviso volumi datati se lo scarto fra data volumi e data snapshot supera 90 giorni
- [x] 3.7 Tipizzazione da `actor-types.json`, fallback `unclassified`, totali per tipo, nessuna euristica
- [x] 3.8 Rollup di gruppo quando il campo `group` è presente; omesso se nessun dominio lo dichiara
- [x] 3.9 Segmento "solo generiche": seconda leaderboard sulle keyword `brand_bearing: false`
- [x] 3.10 Vista per keyword: top-10 con posizione, dominio, URL, titolo
- [x] 3.11 Output di analisi con `volume_weighted: true`, volume totale del set, data volumi e metadati di provenienza (data, set, gl/hl, kw raccolte, kw in errore, crediti)
- [x] 3.12 Verifica su dati fittizi: due domini a parità di apparizioni ma posizioni diverse → ordinamento corretto; tre varianti dello stesso URL → una riga sola; dominio con 20 kw da 50 vs dominio con 1 kw da 7.900 → `presence` e `traffic_share` si invertono; cluster di 8 kw → traffic potential contato una volta

## 4. Export

- [x] 4.1 Scrivere `exports/<YYYY-MM-DD>__<set>/urls.txt`: URL normalizzati, uno per riga, ordinati per visibility, no duplicati, no righe vuote
- [x] 4.2 Scrivere `exports/<YYYY-MM-DD>__<set>/keywords.txt`: una keyword per riga, pulita
- [x] 4.3 Verifica: `wc -l` coerente con i conteggi del report, nessun URL con query string residua

## 5. Report HTML

- [x] 5.1 Template self-contained con dati inlined (rif. `serp-ranking/ranking-report-standalone.html` per la forma) — nessuna risorsa esterna
- [x] 5.2 Intestazione metodologica: pesato per volume, volume totale del set, data volumi, eventuale avviso volumi datati
- [x] 5.3 Header di provenienza: data run, set, gl/hl, kw raccolte, kw in errore, crediti
- [x] 5.4 Tabella leaderboard domini con `traffic_share` / `presence` / `value_share` affiancate + toggle "tutte / solo generiche" + filtro per tipo attore, ricalcolo client-side
- [x] 5.5 Tabella URL con riga espandibile (keyword servite + posizione + volume) e copia URL per riga
- [x] 5.5b Sezione cluster per topic: volume aggregato, n° kw, traffic potential deduplicato, domini presidianti
- [x] 5.6 Copia bulk chunkata a 200 URL, blocchi etichettati, rispetta i filtri attivi
- [x] 5.7 Helper copia: `navigator.clipboard` → fallback `execCommand` → textarea preselezionata; nessun fallimento silenzioso
- [x] 5.8 Sezione "domini da classificare" ordinata per visibility, con indicazione del file da editare
- [x] 5.9 Sezione per keyword (top-10), navigabile
- [ ] 5.10 Verifica manuale: aprire il report da `file://` in Chrome offline e provare copia singola e bulk

## 6. Primo run reale e classificazione

- [x] 6.1 Run completo su `es-alarmas` (~152 crediti); verificare crediti effettivi vs stima
- [x] 6.2 Classificare in `actor-types.json` i primi 15 domini per visibility (vendor / comparator / marketplace / media / installer), popolando `group` dove due domini sono dello stesso proprietario
- [x] 6.3 Rilanciare `analyze.py` (zero crediti) e verificare che la vista per tipo diventi leggibile
- [x] 6.4 Confrontare leaderboard "tutte" vs "solo generiche" e annotare quali attori sono gonfiati dalle query retailer
- [x] 6.5 Annotare i domini con `presence` alta e `traffic_share` bassa (strategia coda lunga) e viceversa (presidio delle teste) — è la lettura principale del report

## 7. Documentazione e chiusura

- [x] 7.1 `work/seo/serp-landscape/CLAUDE.md`: cosa è, come si lancia, modello dati, § Gotchas (fetch Serper duplicato da serp-ranking; clipboard su `file://`; export Ahrefs UTF-16 → con l'encoding sbagliato non fallisce, produce mojibake; `Traffic potential` è del parent, mai sommarlo per riga; traffic value Ahrefs somma kw fuori set → incrociare col n° kw del set servite dall'URL)
- [x] 7.2 Documentare il workflow Ahrefs: Keywords Explorer → export overview in `data/volumes/` **prima** del run; `urls.txt` → Batch Analysis / Site Explorer dopo, per traffico e traffic value per pagina
- [x] 7.3 Riga nuova in `work/seo/PROJECTS.md`
- [x] 7.4 Aggiungere al CLAUDE.md locale la sezione "Deferred — non costruire senza chiedere": traffico/traffic value per URL da Ahrefs, confronto multi-snapshot, clustering semantico, multi-set nello stesso run
- [x] 7.5 `python3 work/seo/skills/contract-checks/run_all.py` verde, poi commit `add: serp-landscape keyword-first competitor analysis` (verificare che il ripristino di `serp-ranking/keywords.txt` sia nello stesso commit)
