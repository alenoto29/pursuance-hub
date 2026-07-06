# pursuance-hub

Hub di lavoro Alessandro (intern SEO & Digital Marketing @ Papernest). Glossario unico dominio energia retail italiano + SEO Papernest + pipeline skill-driven.

Fonte autorevole quando termini divergono tra CLAUDE.md di progetti diversi.

## Lingua — Dominio energia

**Fornitore**:
Operatore energetico che vende contratti luce e/o gas al cliente finale (Enel, Eni Plenitude, Iren, Edison, A2A, Sorgenia, Octopus, ...).
_Avoid_: operatore (ambiguo con "operatore di rete"), supplier, provider, compagnia.

**Distributore**:
Operatore di rete locale responsabile della distribuzione e del pronto intervento luce o gas in uno specifico Comune.
_Avoid_: Fornitore (vende il contratto), gestore (ambiguo), compagnia.

**Offerta**:
Singolo contratto commercializzato da un Fornitore, identificato da codice ARERA univoco. Caratterizzato da pricing fisso o variabile, durata, condizioni.
_Avoid_: tariffa (è una componente dell'offerta), piano, contratto (è ciò che firma il cliente).

**Pricing fisso**:
Prezzo della componente energia bloccato per durata contrattuale (tipicamente 12-24 mesi). Snapshot ARERA F0.
_Avoid_: fisso (senza qualificatore), bloccato, locked.

**Pricing variabile**:
Prezzo indicizzato a PUN (energia) o PSV (gas) + spread fisso + componenti CCV/PCV. Formula `F1 + PUN + CCV` per energia.
_Avoid_: indicizzato, variabile (senza qualificatore), mercato.

**Costanti**:
Snapshot bisettimanale prezzi ARERA in formato CSV per WordPress. Output skill `costanti-updater` consumando snapshot in `work/seo/arera/<date>/` (formato canonical `YYYY-MM-DD`; legacy `DD-M-YYYY` auto-normalizzato dalla pipeline).
_Avoid_: prezzi, tariffe, snapshot (è il sorgente, non l'output).

**Mercato libero / Mercato tutelato**:
Mercato libero = competizione tra fornitori, prezzi liberi. Mercato tutelato = regime ARERA, in dismissione (gas chiuso 2024, luce vulnerabili residui).
_Avoid_: free market, regulated (italiano è canonical).

## Lingua — SEO Papernest

**Scheda offerta**:
Pagina WordPress che descrive UNA singola Offerta di UN singolo Fornitore. Output skill `offer-page-generator`. URL pattern `/offerte-luce/<fornitore>/<slug-offerta>/`.
_Avoid_: pagina offerta (ambiguo con verticale), tariff page, deal page.

**Pagina offerte fornitore**:
Pagina WordPress aggregata dedicata alle Offerte di UN singolo Fornitore, con sezioni per pricing fisso/variabile, card delle Offerte e rimandi alle relative Schede offerta. Esempio: `/luce-gas/fornitori-energia-elettrica/octopus-energy/offerte/`.
_Avoid_: Scheda offerta (è una singola Offerta), Pagina verticale (raggruppa più Fornitori), Podio.

**Pagina verticale**:
Pagina aggregata che raggruppa N Fornitori per una verticale specifica (es. `/offerte-luce-prezzo-fisso/`, `/migliori-fornitori-gas/`). Template 10 blocchi (vedi `project_pag_verticali_offerte`).
_Avoid_: hub, landing, category page.

**Pagina x-or-y**:
Pagina di confronto 1-vs-1 tra due Fornitori (es. `enel-vs-iren-luce/`). Skill `xy-page-builder`. NON un Podio. Live sotto `/luce-gas/compara/<a>-o-<b>/` o `/luce-gas/compara/meglio-<a>-<b>/`.
_Avoid_: comparison page, versus, confronto (troppo generico).

**Pagina compara**:
Termine ombrello per qualsiasi pagina sotto `/luce-gas/compara/`. Tre sotto-tipi (`compara_type` nel cluster `entity`):
- `xy` — **Pagina x-or-y** (slug con `-o-` o prefisso `meglio-`)
- `verticale` — **Pagina verticale** sotto `/compara/` (slug `offerte-*`)
- `special` — classifiche, simulatori, comparativi tematici non riconducibili agli altri due (`classifica-recensioni-fornitori`, `simulatore-bolletta-luce-gas`, `migliori-servizi-clienti-fornitori`, ...)
_Avoid_: trattare le 51 madri di `/compara/` come entità uniformi.

**Podio**:
Top 3 Fornitori curati a mano dentro una Pagina verticale, con logo + nome + prezzo. Posizioni 1/2/3 sostituibili. Enel = caso speciale (no-logo per regole brand).
_Avoid_: cluster (è altro concetto), card cluster, top 3, ranking, classifica.

**Tipo di pagina** (canonical 2026-05-29):
Classificazione di una pagina per template + intento di ricerca, ortogonale al Cluster. Un Cluster contiene N Tipi; un Tipo attraversa N Cluster. È la chiave che determina quale pattern schema.org si applica alla pagina. I valori sono i nomi-pagina già nel glossario (Scheda offerta, Pagina offerte fornitore, Pagina verticale, Pagina x-or-y, Pagina compara) più i Tipi non-offerta (brand hub fornitore, recensioni, how-to/operazione, concetto informativo, blog/news, corporate) — tassonomia completa in `work/seo/entity/`.
_Avoid_: Cluster (è blocco di pagine per path), categoria, template (è solo la metà tecnica, manca l'intento), archetype, page type (italiano è canonical).

**Cluster**:
Blocco di pagine del sito sotto un path di secondo livello. In v2 era limitato a `/luce-gas/<X>/`; in v3 (current) scope esteso a tutto papernest.it, quindi anche `/blog/`, `/news/`, `/business-model/`, ecc. Unità di analisi del progetto `entity`. "Tutte le pagine del cluster compara" = tutte le pagine sotto `/luce-gas/compara/`.
_Avoid_: card cluster (è il blocco UI), sezione (generico), categoria.

**Pagina madre** (canonical, ridefinita 2026-05-27 v2 grilling) / **parent_url** (field JSON):
URL parent path immediato di una pagina = path con ultimo slug rimosso. Esempi:
- `/luce-gas/fornitori-energia-elettrica/enel/offerte/mov-luce/` → madre = `/luce-gas/fornitori-energia-elettrica/enel/offerte/`
- `/luce-gas/fornitori-energia-elettrica/enel/` → madre = `/luce-gas/fornitori-energia-elettrica/`
- `/luce-gas/` → madre = `/` (HP)
Modello strict per cohesion check: "le figlie immediate sono linkate dal parent diretto?". Sostituisce vecchio modello "Pagina madre cluster = hub_url path-based" (deprecato 2026-05-27 v2, vedi sotto).
_Avoid_: hub page, cluster hub, root cluster.

**Pagina hub cluster** (deprecato 2026-05-27 v2):
Vecchia definizione (decisione 2026-05-27 v1) "URL root del Cluster" path-based. Sostituita da Pagina madre = parent path immediato. Mantieni per audit storico, ma non usare in nuovo codice.

**Crawl reachability view** (V1 dashboard entity):
Vista del Grafo-sito che risponde alla domanda "il bot Google raggiunge tutto il sito entro un numero ragionevole di hop, dato il livello logico della pagina?". Metrica per pagina = `hop_from_hp` calcolata noi via BFS su `inlinks` SF da HP (decisione 2026-05-27, Q7.1=A — SF `crawl_depth` inaffidabile: seed multipli, HP risultava depth=3, madre `/enel/` depth=3 mentre figlie depth=1). Filter BFS: `follow=1` only, tutte le `link_position` incluse (Nav/Header/Footer/Content). URL irraggiungibili da HP via BFS → `hop_from_hp=null` = veri orphan crawl. Color = **gap-based + VIP cap** (decisione 2026-05-27, Q6.1=C):
- Default: `gap = crawl_depth - url_path_depth`. Verde gap ≤ 0, giallo gap = 1, rosso gap ≥ 2.
- VIP list (override): pagine top-brand (es. `/luce-gas/fornitori-energia-elettrica/{enel,iren,a2a,eni,...}/`) hanno cap esplicito = 2 hop. Eccede cap → rosso indipendentemente da gap. Lista definita in `cluster_taxonomy_v3.json`.
_Avoid_: depth view (ambiguo), crawl map (collide con Crawl map più ampio).

**Parent-child cohesion view** (V2 dashboard entity, ridefinita 2026-05-27 v2):
Vista del Grafo-sito che risponde alla domanda "ogni pagina è linkata dal suo parent immediato?". Metrica per pagina = `linked_from_parent: bool|null` calcolata via match `(parent_url, page.url) in body_outlinks[parent_url]` (body HTML CMS WP parsato con BeautifulSoup, accordion INCLUSI). SF inlinks usato come cross-check secondario. Aggregato per Cluster = % figlie con `linked_from_parent=false`. Color stesso threshold (0% verde, 1-15% giallo, 16-40% arancio, >40% rosso). Decisione 2026-05-27 v2 (post-grilling round 2).
_Avoid_: cohesion view (generico), cluster cohesion (vecchia versione hub-based, deprecato), interlinking view.

**Card cluster**:
Blocco UI di 6 card tematiche dentro una Pagina verticale (blocco 04 del template `offerte-vert`, classi `.pvo-cluster-card`). NON un Podio, NON un Cluster (sito).
_Avoid_: cluster (è il blocco di pagine), gruppo card, podio.

**Sibling**:
4 URL figli per ogni Fornitore in `fornitori-vert` (es. `/luce/`, `/gas/`, `/luce-e-gas/`, `/contatti/`). Pilot A2A 16/16 PASS.
_Avoid_: child page, subpagina.

**Off-page**:
Categoria SEO. Articoli giornalistici fuori-dominio con backlink a papernest.it (whale outreach).
_Avoid_: link building (ambiguo), backlinking.

**Outreach**:
Atto pratico di pitchare a giornalisti/publisher. Tre skill peer coprono i tipi di outreach (vedi **Suite outreach**), NON confondere:
- **outreach-planner** (`work/seo/new-off-page/outreach-publishers/`, dashboard Fly.io): opera sul DB esistente (2817 giornalisti già raccolti) → seleziona batch + email pitch. Parte da contatti noti.
- **journalist-finder / PR engine** (`work/seo/new-off-page/OFFPAGE-SKILLS/PR/`, standalone): parte da un Topic → SCOPRE giornalisti nuovi via web (discovery agentica) → trova email → popola CSV per topic.
- **outreach principles + daily-enrich** (skill 1, hub): documenta come si fa outreach + ri-lancia la discovery sui topic già fatti per arricchire il DB dashboard. Trigger frase `espandi il database di PR`.
_Avoid_: PR (è il progetto/engine specifico, non sinonimo di outreach), contatto (troppo generico).

**Suite outreach (3 skill)**:
Tassonomia decisa 2026-06-01: tre skill peer registrate in `personal/skills/ROUTING.md` (righe 13, 13a, 13b) coprono tutto l'outreach. (1) **outreach-hub** principi + daily-enrich (`work/seo/new-off-page/outreach-engine/skills/`), (2) **outreach-planner** = batch+pitch da DB noto, (3) **journalist-finder** = discovery topic-driven. **Output unificato**: sia (1) che (3) confluiscono nel DB dashboard LIVE (Fly.io SQLite) via `POST /api/journalists/enrich` con dedup pre-insert (match email O nome+cognome) + **skip** se presente, marcatura `enrichment_source='journalist-finder'` (zero migrazione: riusa `created_at`); la CSV per-topic resta artefatto intermedio. Tab dashboard "Auto-aggiunti". Whale è separata (genera DOCX, non fa contatti). ADR: `vault/decisions/2026-06-01_outreach-suite-unified-dashboard-db.md`.
_Avoid_: chiamarle "main + sub-skill" (sono peer); confondere la suite con la skill Whale.

**report-journalist-finder**:
Skill standalone (`work/seo/team-kit/skills/report-journalist-finder/`) per il team off-page, **cross-market** (IT/ES/FR). Input = un Report + topic + angolo → genera query, scopre giornalisti in-target via WebSearch, ne scrapa l'email **solo se reale** (tier A dal DOM, mai pattern). Output = CSV (no push dashboard). **NON fa parte della Suite outreach**: input diverso (report, non topic grezzo), output solo CSV, target cross-market, solo email reali. ADR: `vault/decisions/2026-06-08_report-journalist-finder-real-emails-only.md`.
_Avoid_: confonderla con **journalist-finder** (skill della Suite, solo IT, topic-driven, include tier B, push dashboard) — sono strumenti distinti.

**PR (progetto)**:
Progetto `work/seo/new-off-page/OFFPAGE-SKILLS/PR/`. Pipeline outreach topic-driven: dato il Topic di un report (es. Nucleare), scopre giornalisti IT in target, ne trova l'email, popola la CSV locked in `<TOPIC>/INPUT/`. Distinto da outreach-planner (vedi **Outreach**). Output organizzato per cartella-topic (`NUCLEARE/`, ...).
_Avoid_: PR come sinonimo generico di Off-page o Outreach.

**WHALE (progetto)**:
Progetto `work/seo/new-off-page/OFFPAGE-SKILLS/WHALE/` per monitorare il workflow Whale/off-page come CRM: campagne, report prodotti, destinatari, invii, placement/backlink, metriche e storico import. Distinto dalla skill Whale, che genera il DOCX.
_Avoid_: usare WHALE project e Whale skill come se fossero lo stesso oggetto.

**Giornalista in target / Target score**:
Quanto un giornalista è rilevante per un Topic, misurato da evidenze (n. articoli on-topic, tema in titolo, recency, author page, beat abituale) su scala 0–100. **"Target over DR"** = il ranking outreach premia il target_score, NON il DR; il DR (autorità dominio) è solo tie-breaker. Un verticale energia super-in-target batte un generalista alto-DR che ha toccato il tema una volta.
_Avoid_: rilevanza (generico), DR-first (il DR non è la chiave di ranking).

**Author page**:
Pagina dedicata di una testata che lista gli articoli firmati da un giornalista (pattern URL `/author/`, `/autore/`). Prova di copertura on-topic + fonte primaria per scraping email pubblicata (tier A).
_Avoid_: profilo (generico), bio page.

**Email tier (A/B/C)**:
Modello di confidence dell'email outreach, dato che la verifica gratis al 100% è impossibile sui domini big (catch-all / SMTP bloccato). **A** = email pubblicata dal giornalista stesso (author page, sito, LinkedIn/X bio) → 100% reale, `confirmed=true`. **B** = pattern dedotto `nome.cognome@dominio` + formato confermato → predetta, `confirmed=false`. **C** = solo email redazione generica → fallback, `confirmed=false`. Il flag `confirmed` va in colonna CSV dedicata (R), mai inline nell'email.
_Avoid_: verificata (riservato a tier A), email valida (ambiguo).

**Whale**:
Skill specifica `whale-offpage-seo` che genera articolo DOCX con introduzione fissa Teresa Monaco + delimitatori INIZIO/FINE. Sotto-categoria di Off-page.
_Avoid_: usare "whale" come sinonimo di off-page generico o confonderla con **WHALE (progetto)**.

**Report (off-page)**:
Deliverable data-driven dell'off-page papernest (stile `papernest.it/report/`): documento che parte da un Topic energia, presenta numeri proprietari (open data × metodo paper-grade) e viene pitchato ai giornalisti top-tier IT. Prodotto dal progetto `report-writer` attraverso una pipeline a 6 skill (grill-off → analyzer → writer → grapher → compose-and-review) + tool deterministico `validate_briefs.py`, con 2 gate umani. ADR: `vault/decisions/2026-06-05_report-writer-pipeline-redesign.md`. Distinto dal **Brief consultant** (input advisor, non il deliverable) e dall'**Articolo whale** (pezzo outreach breve ~500 parole, skill `whale-offpage-seo`).
_Avoid_: brief (è l'input advisor), articolo (è il whale), paper (non è accademico), "3 draft" (pipeline pre-ADR 2026-06-05).

**Brief consultant**:
Output della skill `report-consultant` (`papers-references/<TOPIC>/brief.md`): 2 angoli distinti + 10 analisi feasible (feed open × metodo paper-grade), scored per pickup. NON contiene numeri calcolati — suggerisce le analisi, non i risultati. Input obbligatorio = **`intent.md`** (topic + angle + framing prodotto da `grill-off intent`, non solo il topic grezzo). Alessandro picka 1 angolo + 3-4 analisi che poi entrano nell'analyzer.
_Avoid_: report (è il deliverable finale), analisi (è una riga del brief), paper digest (è il checkpoint harvest), confondere `brief.md` del consultant con `brief_write/graph/layout.md` (artefatti distinti prodotti da `grill-off structure`).

**report-writer (progetto)**:
Progetto `work/seo/new-off-page/OFFPAGE-SKILLS/PR/report-writer/`. HUB dell'intera pipeline report off-page (ADR `vault/decisions/2026-06-05_report-writer-pipeline-redesign.md`): 6 skill + tool deterministico + 2 gate umani. Flusso: `grill-off intent` → `papers-references` (advisor, sibling) → `grill-off structure` → `validate_briefs.py` → `writer` → `grapher` → `compose-and-review`. I numeri vengono esclusivamente da **tool Python deterministici** (`compute.py`, `build_xlsx.py`), MAI da ragionamento LLM. SSOT numeri = `report_keys` in `numbers.json`; i brief usano `{placeholder}` risolti a runtime. Skill: `skills/grill-off/`, `skills/analyzer/`, `skills/writer/`, `skills/grapher/`, `skills/compose-and-review/`.
_Avoid_: report-consultant (è l'advisor sibling, non parte delle 6 skill), "3 draft" (pipeline pre-ADR 2026-06-05), confondere con la skill/progetto whale.

**Modello AC (deliverable xlsx)**:
Output deterministico standalone dei tool di `report-writer`: motore termofisico (involucro + apporti ÷ SEER → €/stagione) → `.xlsx` multi-tab GSheet-importable, N combo × analisi, SENZA il layer Report `.docx`. Prima istanza: `report-writer/condizionatori-spagna/` (mercato ES, 6 combo = 3 case × A+++/G; analisi gradi/rating/modo/paradosso). Tutto sourced reale (Eurostat `nrg_pc_204`, SEER EU 626/2011 + unità reali, CTE) — zero invenzione.
_Avoid_: Report (è il docx pitchato), `modello_analisi.md` (è la doc-metodologia, non il deliverable), "modello termofisico" (è il motore interno, non il deliverable).

**intent.md**:
Artefatto prodotto da `grill-off intent` (`<TOPIC>/intent.md`): cattura topic, angolo preferito, pubblico target e hook editoriale. È l'input obbligatorio a `papers-references` (Brief consultant) — sostituisce il semplice topic grezzo come input al ciclo di analisi. Contiene: Topic, Angle grezzo, Pubblico target, Hook editoriale, Fonti preferite, Note aggiuntive.
_Avoid_: intent != brief.md (quello è l'output del consultant), intent != brief_write.md (quello è post-analisi, stage:structure).

**brief_write.md / brief_graph.md / brief_layout.md**:
Tre artefatti prodotti da `grill-off structure` dopo approvazione dell'analisi (gate 1 OK). Contengono `{placeholder}` risolti da `report_keys` in `numbers.json` — mai numeri letterali calcolati. `brief_write.md` specifica struttura testuale (H1, standfirst, bullets, H2s, Perché); `brief_graph.md` specifica i chart (tipo, assi, messaggi); `brief_layout.md` specifica l'ordine delle sezioni nel docx finale. Input rispettivamente a `writer`, `grapher`, `compose-and-review`. Validati da `validate_briefs.py` (gate hard: exit 1 su placeholder orfano).
_Avoid_: confondere con `brief.md` del Brief consultant (quello è l'output advisor stage 2, non usa placeholder).

**fix_analysis_brief.md**:
Artefatto prodotto da `grill-off issue` quando il gate 1 emette NOT-OK. Specifica il delta patch per `analyzer` (parametri da cambiare, analisi da aggiungere, metodi da correggere) — non ricostruisce l'analisi da zero ma patcha il modello esistente. Header obbligatorio: iterazione N/3. Loop guard: alla 3ª iterazione senza OK → STOP (max 3 iter totali).
_Avoid_: confondere con `brief_write.md` (quello è post-OK, stage:structure), usare fix_analysis_brief come sinonimo di "rifare l'analisi".

**report_keys**:
Dizionario PIATTO in `<TOPIC>/numbers.json` contenente tutti i valori numerici citabili nel report. SSOT per writer, grapher e compose-and-review. Naming convention: `{entity}_{qualifier}_{metric}` (es. `villa_appp_season_eur`, `savings_appp_vs_g_pct`). Chiave obbligatoria: `headline_number`. Tutti i valori provengono da tool Python deterministici (mai da LLM). `validate_briefs.py` verifica che ogni `{placeholder}` nei brief risolva a una chiave presente in report_keys.
_Avoid_: nesting (è un dict piatto), valori LLM, usare report_keys come sinonimo di "tutti i dati in numbers.json" (la struttura computazionale — constants, combos, ecc. — è separata).

**Internal linking database**:
File `work/seo/internal-linking-database.md` (787 pagine, agg. 2026-05-26) — fonte autorevole anchor + URL papernest.it per link interni in qualsiasi contenuto generato. Output di `entity/scripts/08_regen_linking_db.py`.
_Avoid_: link pool (è altro file, `work/seo/spec_offerte_ready/references/link_pool.md`, scope diverso).

**Lexicon**:
File markdown (`lexicon-common.md`, `lexicon-xy.md`, `lexicon-pvo.md`) dentro `content-dedup-cluster-kit` con sinonimi tematici energia per diversificare testo duplicato. Pattern strati = `common` (sinonimi base condivisi) + delta specializzato per sub-skill. Consumato da `lexicon_suggester.py` quando dedup rileva N-grammi ripetuti.
_Avoid_: dictionary, glossario (è CONTEXT.md), thesaurus.

**Openers**:
File markdown (`openers-common.md`, `openers-xy.md`, `openers-pvo.md`) con aperture H2 alternative per evitare pattern templated. Bootstrap iniziale da `work/seo/team-kit/skills/page-checker/references/italian-exemplars.md`.
_Avoid_: H2 templates, intro patterns.

**Page Checker text-only**:
Variante rate-limit conscious di `page-checker` per uso dentro `content-dedup-cluster-kit`. Solo controlli locali deterministici: heading quality + spam/AI detection + qualità italiano via LanguageTool. NO fetch HTTP, NO LLM call, NO ref MD caricata in contesto Claude.
_Avoid_: page-checker (è skill standalone diversa, con 3 pilastri inclusi fact-check via fetch).

## Lingua — Grafo-sito (entity)

**Grafo-sito**:
Termine ombrello per qualsiasi modello strutturale di papernest.it (pagine + link interni + entità). Due viste distinte coesistono: **Grafo-sito CMS** (descrittivo da export WordPress) e **Grafo-sito crawl** (descrittivo da crawl live). Disambiguare sempre con qualificatore.
_Avoid_: knowledge graph (ambiguo con KG-codice), grafo (generico), Grafo-sito senza qualificatore.

**Grafo-sito CMS**:
Vista del Grafo-sito derivata da export WordPress (post type `nrj-0` = `/luce-gas/`). Risponde a "cosa il CMS dichiara di linkare". Artefatti v2 (audit-only) in `entity/data/`: `graph_v2.json` (page→page), Cluster map per cluster, KG entità v2. Copre 688/694 pagine `/luce-gas/`. Sorgente = `nrj-0-export-*.csv`. **NOTA v3 (current, 2026-05-26)**: pipeline v3 è ibrida — LINK provengono dal Grafo-sito crawl (SF, ground truth), MENTION restano CMS body text (unica sorgente disponibile per text-match). Quindi v3 non è più "puro CMS": è CMS+crawl combinati.
_Avoid_: Grafo-sito (senza qualificatore), CMS graph, WP graph.

**Grafo-sito crawl**:
Vista del Grafo-sito derivata da crawl Screaming Frog di papernest.it. Risponde a "quali link `<a href>` Googlebot vede in produzione". Sorgente = 4 export SF (Internal All, All Inlinks, All Outlinks, External All). Copre l'intero dominio papernest.it (non solo `/luce-gas/`). Ground truth per link reali. Diverge da Grafo-sito CMS quando il rendering aggiunge/rimuove link rispetto al contenuto WP.
_Avoid_: live graph, SF graph, crawl (generico), Grafo-sito (senza qualificatore).

**Cluster map**:
Vista per-Cluster del **Grafo-sito CMS** (entity step `01`): gerarchia pagine hub→madri→sottopagine + salute link (verde/giallo/rosso, orphan, depth-violation). Un file `{cluster}_map_v2.json` per Cluster. Copre 688/694 pagine `/luce-gas/` su 13 Cluster.
_Avoid_: sitemap, site map, cluster graph.

**KG entità**:
Layer entità del Grafo-sito: nodi = Fornitori + Concetti energia, edge = LINK + MENTION. **v3 (current)** in `knowledge_graph_v3.json`: LINK derivati da SF crawl (ground truth `<a href>` reali), MENTION derivati da CMS body text (text-match con alias YAML). Ogni MENTION ha campo `confidence` (default 0.96 da validation FP rate 4% — vedi `reports/kg_validation_report_v3.md`). **v2 (audit-only)** in `knowledge_graph_v2.json`: LINK + MENTION entrambi da CMS body text.
_Avoid_: knowledge graph (senza qualificatore), KG-codice.

**KG-codice**:
Grafo dell'architettura del CODICE sorgente prodotto da `understand-anything` (`/understand`, `/understand-dashboard`). Nodi = file/moduli/funzioni, edge = import/call. Mappa il codice di un progetto, NON il sito papernest.it.
_Avoid_: knowledge graph (ambiguo con Grafo-sito), grafo del progetto.

**Orphan / Depth-violation / Gap interlinking**:
Tre problemi rilevati sul Grafo-sito. **Orphan** = pagina con 0 link interni in entrata. **Depth-violation** = sottopagina non linkata dal suo parent diretto nella gerarchia URL. **Gap interlinking** = MENTION senza LINK (una pagina cita un'entità ma non la linka → candidato link interno).
_Avoid_: broken link (è link in uscita verso URL inesistente, problema diverso).

## Lingua — Skill / Architettura

**Skill**:
Spec markdown eseguibile (Intent → Gotchas → Runtime Rules → Test Prompt → Input → Workflow → Output → QA Gates). Cartella con SKILL.md + opzionali scripts/references/examples.
_Avoid_: agent, prompt, tool (tool è altro: script Python deterministico).

**Tool**:
Script Python deterministico chiamato da una Skill. Esempio: `contract-checks/check_link_pool.py`.
_Avoid_: skill, script (generico).

**Pipeline**:
Catena di skill/tool sequenziali con `.tmp/` come checkpoint. Script prefisso numerico `00_*.py` → `09_*.py`.
_Avoid_: workflow (riservato a `vault/workflows/`), chain.

**Output Contract**:
Schema fissato dell'output di una skill consumato da skill downstream. Obbligatorio in pipeline L4.
_Avoid_: interface, schema (generico).

**Contract check — FAIL vs WARN** (canonical 2026-06-04):
Esito di un check in `work/seo/skills/contract-checks/`. **FAIL** = contratto rotto, bloccante: `run_all.py` esce `1`, il commit è negato (gate pre-commit `.githooks/`). **WARN** = avviso advisory non bloccante: esce `0`, il commit passa con nota (es. cannibalization H2 duplicate). Un gate che non può uscire ≠0 e fermare la pipeline non è un gate — è un commento.
_Avoid_: usare "fail" per warning, trattare WARN come bloccante.

**Vault**:
Directory `vault/` per output salvati. Sottocartelle: `prompts/`, `workflows/`, `outputs/`, `decisions/` (ADR). Naming `YYYY-MM-DD_<slug>.md`.
_Avoid_: archive, storage.

## Lingua — Model evals / routing

**Task family** (canonical):
Classe di workflow ricorrente usata per decidere il routing modello (es. SEO content generation, HTML surgical edit, report/data reasoning). Definite in `personal/evals/model-routing/TASK_FAMILIES.md` con pesi-qualità per famiglia. Una famiglia raggruppa N **Benchmark case**.
_Avoid_: task type (generico), categoria, skill (la famiglia attraversa più skill).

**Benchmark case**:
Singolo test riproducibile per una **Task family**: input congelato (fixture) + rubric di scoring + soglia. Vive in `personal/evals/model-routing/cases/<slug>.md`. Eseguito su tutto il **Model roster**.
_Avoid_: test (generico), prompt, case di unit test del codice.

**Model roster**:
Insieme dei modelli candidati messi in gara nei benchmark. **Backend per modello** = `openrouter` (default, accounting token/costo) o `ollama` (locale, gratis, Alessandro specifica quando usarlo). Definito in `config/roster.json`. Roster 2026-06-04 (9): Opus 4.8, Sonnet 4.6, Haiku 4.5, DeepSeek, Gemini Flash, Gemini 3.5, Kimi, Qwen, GPT 5.5.
_Avoid_: lista modelli (generico), tier (il tier è la fascia ROUTING, non il roster).

**Eval engine (hybrid)** (canonical 2026-06-04):
Architettura di esecuzione degli eval. **Auto backbone** = harness Python chiama ogni modello del roster col prompt del case single-shot, un **Judge** scora, scrive JSON per-run (ripetibile, cheap, cron-abile). **Manual lane** = 2-3 case agentici girati a mano in sessione Claude Code fresca (tool use reale) e scorati con `RESULT_TEMPLATE.md`. I due alimentano lo stesso `results/`.
_Avoid_: chiamarlo "automatico" tout court (la lane manuale resta), confondere col runner pipeline.

**Judge / LLM-judge**:
**Judge panel** = media dei punteggi di **Opus 4.8 + GPT 5.5**, ognuno scora l'output contro la rubric → Quality 0–100. Final = mean dei due punteggi capped. Critical-failure = unione (se uno dei due flagga → cap). Divergenza > 15 punti → flag per review manuale. Il panel (non un giudice solo) mitiga il bias self-judging.
_Avoid_: validator (è il check di contratto), reviewer, "judge singolo".

**Asse Quality / Cost / Speed** (canonical 2026-06-04):
Tre assi grezzi MAI collassati in un unico numero. **Quality** = 0–100 dal Judge vs rubric (capped da critical-failure). **Cost** = $/run (token OpenRouter × prezzo) + $/Mtok blended per il chart. **Speed** = tok/s + wall-time. In più **Value** = Quality per dollaro (asse scatter stile artificialanalysis).
_Avoid_: composite score pesato (scartato: opaco), "punteggio" senza qualificatore.

**Quality threshold (Q_family)**:
Soglia minima di Quality per considerare un modello idoneo a una **Task family**. Definita in `config/thresholds.json`.
_Avoid_: cutoff (generico), pass mark.

**Routing rule**:
Regola di scelta modello per una Task family = "il modello più cheap con Quality ≥ Q_family". Produce 1 raccomandazione secca per task (leggibile da chi entra nel team) mantenendo visibile il tradeoff.
_Avoid_: best model (ambiguo: best per cosa?), default tier.

**Model-evals dashboard**:
Pannello HTML single-file self-contained (`personal/evals/model-routing/model-evals.html`) che legge `results/index.json` e mostra chart stile artificialanalysis (scatter Quality-vs-Price, bar per famiglia, tabella reco per task). Embed-ready: progettato per essere incluso come tab nel futuro **SEO-team dashboard** senza riscrittura.
_Avoid_: entity dashboard (è il Grafo-sito, dominio diverso), confondere con seo-dashboard esistente.

## Lingua — PUN forecast (pun-forecast)

**PUN**:
Prezzo Unico Nazionale — prezzo orario all'ingrosso dell'elettricità italiana, esito dell'asta MGP (GME). Pubblicato ~12:42 del giorno prima per le 24 ore del giorno dopo. Prezzo wholesale, non quello in bolletta.
_Avoid_: prezzo energia (generico), prezzo bolletta (retail ≠ wholesale).

**Origine (forecast)**:
Data in cui una previsione viene emessa. Definisce l'**information set**: l'insieme dei dati noti a quel momento, gli unici ammessi come feature (PUN ≤ origine, gas ≤ origine, previsioni meteo/load emesse entro l'origine). Ogni feature dichiara il suo lag minimo rispetto all'origine.
_Avoid_: data previsione (ambiguo col giorno target), run date.

**Orizzonte**:
Distanza tra Origine e giorno target. Prodotto pun-forecast = orizzonte 1-7 giorni, daily con banda (report del lunedì + futura landing). Trend 30gg = secondo output, solo direzione + banda larga. Day-ahead orario = benchmark interno del motore, NON il prodotto (alle 12:42 il prezzo di domani è già pubblico).
_Avoid_: day-ahead come sinonimo del prodotto, forecast window.

**Banda (p10–p90)** / **Coverage**:
Banda = intervallo tra quantile 10 e 90 della previsione. Coverage = % di valori veri caduti dentro la banda, misurata sul walk-forward dopo calibrazione. È il numero pubblicabile ("le nostre previsioni cadono nella banda l'X% delle volte").
_Avoid_: confidence interval (generico), banda senza coverage misurata.

**Seasonal-naive**:
Baseline "stesso valore di 7 giorni prima, stessa ora". Una delle 3 baseline fisse (con persistence e rolling-mean 7gg) calcolate sulle stesse origini del modello. Gate di pubblicazione: il modello deve batterla, lo dice il backtest.
_Avoid_: naive (senza qualificatore), benchmark (ambiguo col day-ahead).

**Walk-forward**:
Unico backtest ammesso per serie temporali: ci si mette a un'origine passata, si allena solo su dati ≤ origine, si prevede in avanti, si confronta, si avanza. Mai random split (leakage temporale).
_Avoid_: cross-validation (implica split random), holdout (è un caso degenere).

**Track record**:
Archivio append-only delle previsioni emesse (`data/forecasts/`, una per origine, mai sovrascritte) + confronto a posteriori col PUN vero. È il contenuto della futura landing "previsione vs realtà".
_Avoid_: log (generico), storico previsioni rigenerabile (non lo è: il passato non si ri-prevede onestamente).

## Relazioni

- Un **Fornitore** ha 0..N **Offerte**
- Un'**Offerta** è descritta da 0..1 **Scheda offerta**
- Un **Fornitore** può avere 0..1 **Pagina offerte fornitore** che aggrega le sue Offerte principali
- Una **Pagina verticale** include 1 **Podio** + N **Card cluster** + N riferimenti a **Fornitori**
- Una **Pagina x-or-y** confronta esattamente 2 **Fornitori** (non è un Podio)
- Un **Fornitore** ha 4 **Sibling** in `fornitori-vert`
- Le **Costanti** alimentano sia **Scheda offerta** sia **Pagina verticale** (componente prezzo)
- Una **Skill** produce un **Output Contract** consumato da skill downstream
- **Off-page** ⊃ **Report** e **Articolo whale** (due deliverable distinti; whale = pezzo breve, report = documento data-driven)
- Pipeline report off-page: **Idea** (umana) → `grill-off intent` → `intent.md` → **Brief consultant** (`papers-references`, sibling) → `grill-off structure` → `brief_write/graph/layout.md` → **writer** → **grapher** → **compose-and-review** → outreach (`PR` / `outreach-*`). HUB = `report-writer` (6 skill, ADR 2026-06-05)
- Il **Grafo-sito** ha due viste: **Grafo-sito CMS** (export WP) + **Grafo-sito crawl** (SF); entrambe disgiunte dal **KG-codice**
- Il **Grafo-sito CMS** contiene 1 **Cluster map** (N Cluster) + 1 **KG entità**
- L'**Internal linking database** è prescrittivo (anchor consigliati); il **Grafo-sito CMS/crawl** sono descrittivi. Drift tra prescrittivo e descrittivo = candidato fix di internal linking
- Una **Cluster map** copre N **Cluster**; un **Cluster** raggruppa le pagine di una sezione `/luce-gas/<X>/`
- Un **Cluster** contiene pagine di N **Tipi di pagina**; un **Tipo di pagina** attraversa N **Cluster** (le due classificazioni sono ortogonali)
- Ogni **Tipo di pagina** mappa a 1 **Pattern schema.org**; più Tipi possono condividere lo stesso Pattern (relazione N:1 Tipo → Pattern). Es. Guida informativa e Concetto energia condividono `Article + FAQPage`
- Una **Task family** raggruppa N **Benchmark case**; ogni case è eseguito su tutto il **Model roster** via l'**Eval engine**
- Per ogni (Benchmark case, modello) il run produce **Quality / Cost / Speed**; la **Routing rule** sceglie per Task family il modello più cheap con Quality ≥ **Q_family**
- La **Model-evals dashboard** è descrittiva (mostra i risultati); la **Routing rule** + `personal/skills/ROUTING.md` sono prescrittive (dicono quale modello usare). Drift tra le due = re-run eval o aggiorna ROUTING
- Un **Contract check** FAIL blocca il commit (`.githooks/` pre-commit); WARN è advisory

## Example dialogue

> **Dev:** "Quando aggiungo una nuova **Offerta** al **Fornitore** A2A, devo aggiornare anche il **Podio** della **Pagina verticale** `/offerte-luce-prezzo-fisso/`?"
> **Domain expert:** "No — il **Podio** è curato editorialmente. Nuova **Offerta** entra solo se il team la promuove. La **Scheda offerta** invece deve esistere prima del **Podio**, perché il **Podio** linka alla **Scheda**."
>
> **Dev:** "E le **Costanti**? Quando entra una nuova **Offerta** a **Pricing variabile**, devo rigenerare il CSV?"
> **Domain expert:** "Le **Costanti** sono mensili da snapshot ARERA. La nuova **Offerta** eredita le **Costanti** del mese di lancio, non viceversa."

## Flagged ambiguities

- "pagina" usata per Scheda offerta, Pagina verticale, Pagina x-or-y — risolto: tre concetti distinti, mai abbreviare in "pagina" senza qualificatore.
- "fornitore" e "operatore" usati intercambiabilmente — risolto: **Fornitore** è canonical. "Operatore" riservato a "operatore di rete" (distribuzione).
- "fornitore" e "distributore" usati come sinonimi — risolto: il **Fornitore** vende il contratto; il **Distributore** gestisce la rete locale e il pronto intervento.
- "podio" e "cluster" confusi in passato — risolto: **Podio** = top 3 curati, **Cluster** = 6 card tematiche. Mai sinonimi.
- "off-page" usato come sinonimo di "whale" — risolto: **Whale** ⊂ **Off-page**, non equivalenti.
- "costanti" e "prezzi" — risolto: **Costanti** è output CSV WP, "prezzi" è il dato dentro snapshot ARERA.
- "knowledge graph" usato per due grafi diversi — risolto: **Grafo-sito** (pagine+link papernest.it, progetto entity) vs **KG-codice** (architettura sorgente, understand-anything). Mai "knowledge graph" da solo.
- "cluster" usato per blocco UI E blocco di pagine — risolto: **Cluster** = blocco di pagine di una sezione `/luce-gas/<X>/`; **Card cluster** = blocco UI 6 card in Pagina verticale.
- "tipo di pagina" vs "cluster" — risolto: **Tipo di pagina** = template+intento (chiave per schema.org), **Cluster** = blocco di pagine per path. Ortogonali: un Cluster contiene più Tipi. Mai usare Cluster come chiave per scegliere lo schema.
- "modello" sovraccarico in report-writer — risolto: 3 sensi distinti → **motore termofisico** (il codice che calcola il carico), **`modello_analisi.md`** (doc-metodologia: come si arriva a ogni numero), **Modello AC (deliverable xlsx)** (il foglio di calcolo standalone). Disambiguare sempre.
- "modello" in model-evals — risolto: lì **modello** = LLM del **Model roster** (Opus, Sonnet, DeepSeek...), distinto dai 3 sensi di report-writer. Disambiguare con "modello LLM" se il contesto è ambiguo.
- "dashboard" usata per entity E evals E seo-team — risolto: **Grafo-sito dashboard** (entity, dominio papernest.it), **Model-evals dashboard** (routing LLM, standalone), **SEO-team dashboard** (hub futuro che le aggrega come tab). Mai "dashboard" senza qualificatore.
- "score/punteggio" in evals — risolto: niente composite unico; sempre uno tra **Quality**, **Cost**, **Speed**, **Value** (qualificare quale).
- "day-ahead" in pun-forecast — risolto: il prodotto è la **previsione settimanale 1-7gg**; il day-ahead orario è solo benchmark interno del motore. Mai presentare il day-ahead come deliverable.
