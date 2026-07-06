# Structured Data Generator — Design Record

> **Status: PAUSA (2026-05-29).** Alessandro fa analisi dati prima di riprendere.
> **Focus next chat: DASHBOARD** (non structured data). Vedi § Dashboard handoff in fondo.
> Output di una sessione grill-with-docs. Decisioni di design raggiunte, non ancora implementate.

## North star

Generatore di **structured data (schema.org JSON-LD)** per ogni **Tipo di pagina** di papernest.it.
Deterministico/no-API ora; layer LLM (Claude API o Ollama locale) in futuro. Parte di `entity`, alimenta la dashboard team.

## contentgraph — verdetto

Repo `danielkcheung/contentgraph` (Next.js + TS, 100% Claude API): analizza gap di concetti di UNA pagina.
**NON forkare** — è LLM-only e duplica viz/stack che entity ha già. **Rubare solo l'ontologia**:
`anchorType` (entity / process / comparison_or_decision_topic) + `explanatoryRole` + le 8 domande di copertura
(cos'è / come funziona / da cosa dipende / cosa produce / chi lo usa / vincoli / alternative / esempio).
L'ontologia è il ponte Tipo di pagina → schema.org. Le 8 domande = checklist content-completeness riusabile.

## Finding critico: Scenario X (confermato da Ale)

Il JSON-LD iniettato dal plugin SEO WP è **identico su ogni Tipo di pagina** — zero differenziazione per tipo.
→ Il sito non ha structured data per-tipo. **Questo è il gap che il generatore riempie.**
- Audit dello stato attuale = banale: serve **1 page source qualsiasi** (Ale lo incolla) → estraggo il template iniettato → "stato attuale = X generico". Fatto.
- Verificato: il body export WP ha schema solo in **3 pagine su 1335** (i blocchi Gutenberg che Ale tocca non contengono schema).

## Sorgente JSON-LD (DEFERRED — non serve finché SD in pausa)

Il JSON-LD attuale NON è in nessuna fonte dati esistente:
- WP export (`export/nrj-0-export-*.csv`) colonna `Content` = **solo body wysiwyg** (no head). Confermato in `scripts/11b_kg_entity_v3.py:96`.
- SF import (`scripts/04_sf_import.py`) tabella `pages` = url/title/h1/word_count/… **nessuna colonna structured data**.

Il JSON-LD vive nel `<head>` (Yoast/RankMath/theme). Per estrarlo (quando si riprende), opzioni no-API:
- **SF re-crawl con Structured Data extraction on** (valida anche vs Google) → fonte canonica ricorrente. Coerente con ADR `linking-db-derived-from-sf`.
- **Fetcher Python** (requests + estrai `<script type=application/ld+json>` dai ~817 URL) → sblocca subito, rispettare `export/robots.txt`.
- Dato Scenario X: per l'audit basta 1 sample, non serve crawl.

## Tassonomia — 14 Tipi di pagina

Termine canonico **"Tipo di pagina"** scritto in `CONTEXT.md` (2026-05-29): classificazione per template + intento,
**ortogonale al Cluster** (un Cluster contiene N Tipi; un Tipo attraversa N Cluster). Mai usare Cluster come chiave per lo schema.

| # | Tipo | Segnale URL | Anchor | Pattern schema |
|---|---|---|---|---|
| 1 | Brand hub fornitore | `/fornitori-energia-elettrica/{brand}/` | entity | P1 |
| 2 | Pagina offerte fornitore | `/{brand}/offerte/` | entity | P2 |
| 3 | Scheda offerta | `/offerte-luce/{forn}/{slug}/` | entity | P2 |
| 4 | Recensioni fornitore | `/{brand}/recensioni/` | entity | P3 |
| 5 | Contatti fornitore | `/{brand}/numero-verde.../` | entity | P1 |
| 6 | Distributore | `/distributori/{name}/` | entity | P1 |
| 7 | Operazione / How-to | `/operazioni/...`, `/{brand}/voltura\|subentro\|disdetta/`, `/trasloco/...` | process | P4 |
| 8 | Guida informativa | `/guida/...` | process | P5 |
| 9 | Concetto energia | `/bolletta/...`, `/contatore/...`, `/mercato-energetico/...` | entity/process | P5 |
| 10 | Pagina x-or-y | `/compara/{a}-o-{b}/`, `meglio-...` | comparison | P5 |
| 11 | Pagina verticale | `/compara/offerte-*`, `/offerte-luce-prezzo-fisso/` | comparison | P6 |
| 12 | Compara special | classifiche, simulatori | comparison | P6 |
| 13 | Blog / News | `/blog/...`, `/news/...` | editorial | P7 |
| 14 | Corporate / utility | chi-siamo, redazione, termini | editorial | P8 |

## N:1 — 14 Tipi → 8 Pattern schema.org

Relazione **N:1** (più Tipi condividono un Pattern). È ciò che il generatore emette.

| Pattern | Tipi | Schema |
|---|---|---|
| P1 Organization | 1,5,6 | Organization + ContactPoint |
| P2 Offer | 2,3 | Product + Offer / ItemList |
| P3 Review | 4 | Review + AggregateRating |
| P4 HowTo | 7 | HowTo + FAQPage |
| P5 Article+FAQ | 8,9,10 | Article + FAQPage |
| P6 ItemList | 11,12 | ItemList + FAQPage |
| P7 Editorial | 13 | BlogPosting / NewsArticle + Person |
| P8 Corporate | 14 | AboutPage / Person / WebPage |

## Success criterion — 50/50 rich-result + GEO/AEO (deciso da Ale)

Operativo: **GEO/AEO è il superset** (schema completo e corretto su tutto, perché LLM/SGE leggono il JSON-LD),
**rich-result = gate di eligibilità più severo su un sottoinsieme** (tenere Breadcrumb/Organization/Product/Article allo standard Google → passano Rich Results Test).

Reality check Google 2023-2024 (vincola le aspettative, non il lavoro):
- **FAQPage**: rich result solo per gov/health → su papernest commerciale nessuno snippet (ma LLM lo legge → fallo).
- **HowTo**: rich result deprecato/rimosso 2023 (markup valido, nessuna feature SERP).
- **Review/AggregateRating**: self-serving vietato dal 2019. **Mai inventare rating** (= penalità manuale). P3 solo se Ale ha dati di rating reali.
- **Vivi per commerciale**: BreadcrumbList, Organization (sitelink/knowledge panel), Product/Offer (dove eleggibile), Article (Top Stories news).

## Classificatore (PENDING conferma Ale — non ancora deciso)

Proposta: **regole deterministiche su URL** (tabella pattern → Tipo) sull'inventory esistente, **+ bucket `unclassified`** per ambigui → review umana. Zero LLM. Output = campo `tipo` su ogni pagina.
Riusa pezzi esistenti: `compara_type` (xy/verticale/special) + `cluster_l1/l2/l3`.
Domanda aperta lasciata a Ale: bastano i segnali URL o serve segnale dal contenuto (es. "ha sezione FAQ?") già da subito? Target: bucket unclassified <5%.

## Homework di Alessandro (prima di riprendere SD)

Analisi dati che decide la fattibilità dei pattern:
- **P3 Review**: esistono dati di rating/recensioni reali per i fornitori? (no dati reali → P3 si ridimensiona, niente AggregateRating)
- **P2 Offer**: dati offerta/prezzo disponibili e strutturati? (collegamento a Costanti/ARERA)
- **FAQ**: quante/quali pagine hanno davvero sezioni Q&A da marcare FAQPage?

## Questioni SD da riprendere (dopo la pausa)

1. Confermare classificatore URL + bucket.
2. Per ogni Pattern: definire il template JSON-LD (campi obbligatori/opzionali) e da dove viene ogni valore (entity ha già: title, h1, breadcrumb, entità, body; mancano: rating, prezzi).
3. Strategia `@id` + `sameAs`: collegare le entità tra pagine via JSON-LD → il KG entità diventa structured data navigabile (forte per GEO/AEO).
4. Audit attuale: Ale incolla 1 page source → documentare il template X generico.

---

## Dashboard handoff (FOCUS PROSSIMA CHAT)

Ale vuole spostare il focus sulla **dashboard** (rendere entity usabile da tutto il team SEO).
Materiale già esistente da NON re-inventare:
- **RECAP.md § 6** — domande aperte dashboard (libreria grafo, n° tab, deploy, annotazioni team, HTML viewer).
- **RECAP.md § 1-2** — visione dashboard (stile `work/seo/outreach-publishers`, tab Export + tab Mappatura) + decisioni provvisorie (Q4 stack = statico JSON+HTML+JS no backend; deploy free Cloudflare/Netlify).
- **CONTEXT.md** — due viste dashboard già DEFINITE: **Crawl reachability view (V1)** e **Parent-child cohesion view (V2)** con metriche, color threshold, decisioni 2026-05-27.
- **viz/** — prototipi HTML funzionanti: `entity_graph_v3.html`, `fornitori_graph_v2.html`, `giornata-2026-05-26-wrap.html`.
- **ADR** `vault/decisions/2026-05-26_grafo-sito-three-layer-split.md`.

Tensione da grigliare: RECAP Q4 dice stack **statico** (no backend), ma "annotazioni team (status schema fatto, owner, note)" vuole scrittura condivisa → statico + JSON su Git regge? o serve backend leggero (come outreach-publishers Fly+SQLite)? Questo è probabilmente il primo nodo dashboard.
