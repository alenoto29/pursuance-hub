# report-journalist-finder — Design Spec
**Date**: 2026-06-08
**Markets**: IT, ES, FR
**Type**: Standalone skill per team off-page PR

---

## Intent

Data un report + topic + angolo, scopre giornalisti in target che scrivono sul tema e ne recupera l'email **solo se realmente presente** su author page o pagina contatti. Output: CSV per outreach diretto. Cross-market: IT, ES, FR.

Ottimizza per: precision + email 100% reale (scraped dal DOM). Sacrifica recall: meglio 10 giornalisti con email reale che 40 senza.

**Aspettativa realistica sullo yield**: le testate big (corriere, lemonde, elpais) quasi mai pubblicano l'email dell'autore. Molte righe avranno `email = "not_found"` — è il comportamento atteso, non un bug. Il valore della skill è duplice: (1) la **lista curata di giornalisti in-target** (anche senza email = target validi per ricerca manuale via LinkedIn), (2) le **poche email reali** trovate. Le righe `not_found` restano nel CSV.

**Strumento separato**: NON fa parte della Suite outreach (le 3 skill peer decise 2026-06-01). Input diverso (report, non topic grezzo), output solo CSV (no push dashboard), target cross-market. Vedi CONTEXT.md → "report-journalist-finder".

**Solo email tier A (scraped reali)**: nessun pattern-prediction (`nome.cognome@dominio`). Diverge dal modello email tier A/B/C del PR engine. Motivo + ADR: `vault/decisions/2026-06-08_report-journalist-finder-real-emails-only.md`.

---

## Input

- `INPUT/report.md` (o `.txt`) — il report stesso
- `--topic` stringa (es. "Bollette energia")
- `--angle` stringa (es. "famiglie in difficoltà con caro bollette 2025")
- `--market` `IT | ES | FR`

---

## Architettura

**Punto chiave architetturale**: `WebSearch` è un tool **agent** (LLM), NON una libreria Python. Quindi la discovery (query → URL articoli) la esegue l'agent nel SKILL.md, non uno script. Python entra solo da newspaper4k in poi (estrazione deterministica da URL già scoperti).

```
INPUT: report + topic + angolo + market
  │
  ▼
[Agent — SKILL.md]  (LLM-territory)
  1. Legge report → genera query_plan.json (queries, topic_core, seed_publishers)
  2. Esegue WebSearch per ogni query → raccoglie URL articoli on-topic
  └→ .tmp/query_plan.json + .tmp/article_urls.json  [{article_url, publisher, title}]
  │
  ▼
[00_extract_authors.py]  (Python deterministico)
  newspaper4k su ogni article_url → author_name + date + author_page_url (best-effort)
  Fallback se newspaper4k fallisce: BS4 su <meta name="author"> / <a rel="author">
  └→ .tmp/articles.json
  │
  ▼
⛔ GATE UMANO
  Lista giornalisti unici (nome, publisher, articolo-prova)
  Utente approva subset
  │
  ▼
[01_crawl_emails.py]  (Python deterministico)
  Per ogni approvato: requests + BS4 su author_page_url + pagina /contatti
  regex email → SOLO se trovata nel DOM. Mai pattern-predicted.
  └→ .tmp/enriched.json
  │
  ▼
[02_write_csv.py + QA gates]
  └→ OUTPUT/journalists_[MARKET]_[TOPIC]_[DATE].csv
```

---

## File Structure

```
work/team-kit/skills/report-journalist-finder/
  SKILL.md
  tools/
    00_extract_authors.py
    01_crawl_emails.py
    02_write_csv.py
  references/
    email_rules.md
    seed_publishers.json   # default publishers per market (IT/ES/FR)
  runs/                    # GITIGNORED — output e checkpoint, mai committati
    [MARKET]_[TOPIC]_[DATE]/
      INPUT/
        report.md
      .tmp/
        query_plan.json
        article_urls.json
        articles.json
        enriched.json
      OUTPUT/
        journalists_[MARKET]_[TOPIC]_[DATE].csv
```

`runs/` vive dentro la skill folder ma è in `.gitignore` (`work/team-kit/skills/report-journalist-finder/runs/`): dati di run mai committati, zero config per il team.

---

## query_plan.json Schema

```json
{
  "topic": "Bollette energia",
  "angolo": "famiglie in difficoltà con caro bollette 2025",
  "market": "IT",
  "language": "it",
  "topic_core": ["bollette", "caro energia", "tariffe luce gas"],
  "topic_expansion": ["transizione energetica", "bonus sociale", "aiuti bollette"],
  "queries": [
    "bollette luce gas famiglie 2025 site:corriere.it",
    "caro energia difficoltà famiglie site:ilsole24ore.com",
    "(10-15 query totali: mix site-specific + open, generate dall'agent)"
  ],
  "seed_publishers": ["corriere.it", "ilsole24ore.com", "qualenergia.it"]
}
```

**No `dr_floor`**: nessun filtro DR (la skill è standalone, non ha `dr_lookup.json` per ES/FR). Il **gate umano** sostituisce il filtro — il team vede i publisher scoperti e decide. Decisione grilling 2026-06-08.

Query mix: ~60% `site:<publisher>` sui seed (precision), ~40% open (recall). L'agent genera query nella lingua del market + 2-3 in inglese per testate che coprono in EN.

---

## Seed Publishers di Default (references/seed_publishers.json)

| Market | Publishers |
|---|---|
| IT | corriere.it, ilsole24ore.com, repubblica.it, qualenergia.it, money.it, wired.it, ilpost.it, lastampa.it, huffingtonpost.it |
| ES | elpais.com, elconfidencial.com, cincodias.elpais.com, eleconomista.es, energynews.es, energias-renovables.com |
| FR | lemonde.fr, lefigaro.fr, lesechos.fr, lexpansion.lexpress.fr, revolution-energetique.com, actu-environnement.com |

L'agent può aggiungere publisher specifici dal report se riconosce testate in-target non presenti nella lista default.

---

## articles.json Schema

```json
[
  {
    "article_url": "https://www.corriere.it/economia/...",
    "title": "Bollette: famiglie spendono il 20% in più",
    "date": "2025-11-03",
    "publisher": "corriere.it",
    "author_name": "Federico Fubini",
    "author_page_url": "https://www.corriere.it/autori/federico-fubini/"
  }
]
```

`author_page_url` è **best-effort**: newspaper4k dà i nomi autore in modo affidabile ma NON sempre l'URL della author page. Se null → `01_crawl_emails.py` cerca la author page sul sito publisher (WebFetch dell'articolo per estrarre il link autore, poi `/contatti` come fallback). Campo `null` ammesso.

---

## Email Rules

| Scenario | Comportamento |
|---|---|
| Email trovata nel DOM dell'author page | Salva + `email_source_url` = URL author page |
| Email trovata nella pagina `/contatti` del publisher | Salva + `email_source_url` = URL contatti |
| Email non trovata | `email = "not_found"`, `email_source_url = ""` |
| Più email trovate | Prende la più specifica (personale > redazione generica) |
| Email pattern-predetta (nome.cognome@dominio) | **MAI** — non è una email reale |

Ordine crawling per ogni giornalista:
1. `author_page_url` da newspaper4k
2. `/<market-slug>/autori/<name>` o equivalente per publisher noti
3. Pagina `/contatti` del publisher (fallback email redazione)

---

## CSV Output

Colonne: `giornalista` | `publisher` | `email` | `email_source_url` | `articolo_prova` | `topic` | `angolo` | `market` | `note`

- `email_source_url`: URL da cui l'email è stata scraped. Vuoto se `not_found`.
- `articolo_prova`: URL articolo on-topic (proof che il giornalista copre il tema).
- `note`: info utili (freelance, beat specifico, lingua articolo, etc.)

---

## Error Handling

- newspaper4k fallisce su articolo → skip + log URL, continua
- `author_page_url` 404 → prova URL alternativo `/autori/<slug>`, poi rinuncia
- Rate limiting → `time.sleep(1)` tra richieste
- Nessun articolo trovato per una query → log + skip, non bloccare pipeline
- Report non parsabile → l'agent segnala e chiede formato

---

## QA Gates (in 02_write_csv.py)

- `email_source_url` non vuoto ↔ `email != "not_found"` (consistenza)
- Nessuna email senza `email_source_url` (anti-pattern-prediction)
- `articolo_prova` presente per ogni riga
- Nessun duplicato `giornalista + publisher`
- `market` valido: `IT | ES | FR`
- Exit 1 su violazione — non scrivere CSV corrotto

---

## Gotchas (da popolare dopo i primi 3-5 usi)

- **MAI pattern-predict email**: `nome.cognome@dominio` non è una email reale. Se non trovata nel DOM → `not_found`. Il team preferisce 5 email vere a 20 inventate.
- **Rate limiting**: alcuni siti IT bloccano scraping aggressivo. `sleep(1)` obbligatorio tra richieste.
- **newspaper4k e siti JS-heavy**: siti con rendering client-side (es. alcuni verticali ES) → newspaper4k può fallire. Fallback: BeautifulSoup su `<meta name="author">` + `<a rel="author">`.
- **Freelance multi-testata**: se stesso giornalista trovato su 3 publisher → 1 riga sola, `publisher` = testata dell'articolo più on-topic, `note` = "freelance, scrive anche per X, Y".
- **query_plan.json riutilizzabile**: se la discovery torna vuota, l'utente può modificare le query manualmente e rieseguire WebSearch + `00_extract_authors.py` senza rigenerare il piano da capo.

---

## Dipendenze Python

```
newspaper4k
requests
beautifulsoup4
lxml
```

Nessuna API key. Tutto free.

---

## Modello Esecutivo

- **Agent (SKILL.md)**: genera `query_plan.json` + esegue `WebSearch` per scoprire gli URL articoli (step 1-2). LLM-territory: capire l'angle del report, scrivere query semanticamente corrette, e WebSearch (tool agent, non Python).
- **Python deterministico**: estrazione autori (newspaper4k), crawling email (requests+BS4), write CSV, QA gates. Nessun LLM, nessuna API key.
- **Gate umano**: obbligatorio prima del crawling email. Non sprecare richieste su giornalisti non approvati. Sostituisce anche il filtro DR (nessun scoring automatico — la selezione è umana).
