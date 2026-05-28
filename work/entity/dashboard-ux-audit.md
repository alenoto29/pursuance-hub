# Dashboard entity — Audit UX/UI

> **Data:** 2026-05-29 · **Auditor:** Opus (giudizio) · **Esecutore fix:** Sonnet (deterministico, creatività 0)
> **Target audit:** `viz/entity_graph_v3.html` (dashboard live corrente). Gli altri file in `viz/` (`fornitori_graph_v2.html`, `entity_graph_v2.html`, `giornata-*.html`, `sf-integration-explainer.html`) NON sono la dashboard — vedi F-23.
> **Metodo:** review statica di CSS + HTML + JS (blob dati righe 343-344 esclusi). Nessun render browser.
> **Come usare:** ogni finding ha `Location` (selettore/stringa unica grep-abile) + `Fix` mancanza-di-ambiguità. Sonnet applica il Fix alla lettera, niente decisioni di design.

---

## Verdetto sintetico

La dashboard è **tecnicamente solida ma costruita per un lettore graph-literate** (sviluppatore/SEO tecnico). Il target dichiarato (RECAP §1) è **tutto il team SEO, anche chi non sa cosa sia un grafo**. Il gap principale NON è estetico: è **linguaggio + lingua + accessibilità**. Tre blocchi:

1. **Lingua sbagliata** — UI in inglese; il team comunica in italiano (CLAUDE.md: "italiano per comunicazione, inglese per codice"). Una dashboard = comunicazione → italiano.
2. **Jargon di campo esposto** — `hop_from_hp`, `linked_from_parent`, `gap ≤ 0`, `VIP over-cap` mostrati raw all'utente. Incomprensibili a chi non ha fatto le sessioni grill.
3. **Accessibilità sotto-soglia** — focus keyboard rimosso, contrasto sotto WCAG AA, stato codificato solo dal colore (colorblind escluso).

Severità: **P0** = rotto/dato sbagliato · **P1** = blocca l'audience target · **P2** = polish/manutenibilità.

---

## P0 — Dati sbagliati / stale visibili

### F-01 · `#meta` hardcoded "luce-gas/" — scope obsoleto
- **Location:** `<span id="meta">luce-gas/<em id="meta-info">loading…</em></span>`
- **Problema:** scope v3 = tutto papernest.it (817 pagine, non solo `/luce-gas/`). Il prefisso "luce-gas/" è falso e fuorviante.
- **Fix:** sostituire l'intero contenuto dello span con solo `<em id="meta-info">loading…</em>` (rimuovere il testo `luce-gas/`).

### F-02 · `cluster-status-text` placeholder hardcoded "15 cluster · 706 URL"
- **Location:** `<span id="cluster-status-text">15 cluster · 706 URL</span>`
- **Problema:** numeri statici scritti a mano nel markup. Vengono sovrascritti da JS (`applyGraphState`) al boot, ma restano visibili in caso di errore JS e sono un anti-pattern (dato duplicato non-fonte).
- **Fix:** sostituire il testo `15 cluster · 706 URL` con `…` (placeholder neutro). Il JS lo popola.

### F-03 · Versione incoerente: title vs brand
- **Location:** `<title>papernest · Entity Graph v3 (V2)</title>` e `<span id="brand">papernest · Entity v2</span>`
- **Problema:** title dice "v3 (V2)" (doppia versione confusa), brand dice "v2". File è v3. Tre stringhe-versione diverse nello stesso file.
- **Fix:** title → `papernest · Entity v3`. brand (`#brand` text) → `papernest · Entity v3`. Una sola dicitura.

---

## P1 — Blocca l'audience target (team SEO non-tecnico)

### F-10 · Lingua: tradurre tutta la UI in italiano
- **Location:** tutte le label/bottoni/stringhe statiche di UI (NON i field name nei dati, NON il codice).
- **Problema:** UI in inglese per un team italofono. Vedi verdetto.
- **Fix:** applicare questa mappa stringa→stringa (sostituzione 1:1 esatta, niente reinterpretazione):

  | Stringa attuale (EN) | Sostituire con (IT) |
  |---|---|
  | `Clusters` (tab) | `Cluster` |
  | `URL table` (tab + bottone) | `Tabella URL` |
  | `Knowledge Graph` (tab) | `Grafo entità` |
  | `Crawl reachability` (vtab + legend title) | `Raggiungibilità crawl` |
  | `Parent-child cohesion` (vtab + legend title) | `Coesione padre-figlio` |
  | `Filters` (panel-title) | `Filtri` |
  | `URL search` (label) | `Cerca URL` |
  | `Fornitori` | *(già IT, invariato)* |
  | `Selection` (#sb-head) | `Selezione` |
  | `No node selected` (#sb-empty) | `Nessun nodo selezionato` |
  | `Cluster overview` | `Panoramica cluster` |
  | `← Clusters` (btn-back) | `← Cluster` |
  | `URL inventory` (table-title) | `Inventario URL` |
  | `All clusters` (option) | `Tutti i cluster` |
  | `All URLs` (option) | `Tutti gli URL` |
  | `Only fornitori` | `Solo fornitori` |
  | `No fornitore` | `Senza fornitore` |
  | `No URL match current filters.` | `Nessun URL corrisponde ai filtri.` |
  | `X URL match current filters` (#filter-count) | `X URL corrispondono ai filtri` |
  | `X URL visible` | `X URL visibili` |
  | th `URL` | `URL` |
  | th `Cluster` | `Cluster` |
  | th `Parent URL` | `URL padre` |
  | th `Crawl` | `Crawl` → `Raggiungibilità` |
  | th `Cohesion` | `Coesione` |
  | th `Hop` | `Hop` → `Distanza HP` |
  | th `Inlinks` | `Link entranti` |
  | `Mark linked from parent` (bottone) | `Segna come linkato dal padre` |
  | `Reset crawl value` | `Ripristina valore originale` |
  | `Manual dashboard override saved locally.` | `Modifica manuale salvata solo su questo browser.` |
  | `Open URL table` | `Apri tabella URL` |
  | `Pages` (sidebar label) | `Pagine` |
  | `Legenda` | *(già IT)* |
  | `grouped by parent_url` (cluster status) | `raggruppato per URL padre` |
  | KG panel `Tipo:` / `Degree:` / `Pagine` | `Tipo:` / `Grado:` / `Pagine` |
  | legend `HP (hop=0)` | `Home page` |
  | legend `gap ≤ 0 (OK)` | `OK` |
  | legend `gap = 1 (warn)` | `Attenzione (+1 click)` |
  | legend `gap ≥ 2 / VIP over-cap` | `A rischio (≥2 click di troppo)` |
  | legend `unreachable (null)` | `Non raggiungibile` |
  | legend `Cluster 0% unlinked / page linked ✓` | `Tutto linkato dal padre` |
  | legend `Cluster 1–15% unlinked` | `1–15% non linkato` |
  | legend `Cluster 16–40% unlinked` | `16–40% non linkato` |
  | legend `Cluster >40% unlinked / page not linked` | `>40% non linkato / pagina non linkata` |
  | legend `No data (null)` | `Nessun dato` |
  | filter `OK`/`Gap +1`/`Risk`/`Null`/`HP` | `OK` / `+1 click` / `A rischio` / `Nessun dato` / `Home` |
  | filter `Linked`/`Missing`/`Null` | `Linkato` / `Mancante` / `Nessun dato` |

- **Nota:** `lang="it"` è già corretto sull'`<html>`. I field name interni ai dati (`hop_from_hp` come key JS) NON si toccano — solo le label visibili.

### F-11 · Jargon raw nelle label della sidebar di dettaglio
- **Location:** in `showSidebar()`, le `sb-label`: `hop_from_hp`, `linked_from_parent`, `Cohesion V2 (linked_from_parent)`, `Cohesion V1 (linked_from_madre)`, `Internal inlinks`.
- **Problema:** nomi di campo del dataset mostrati come etichette utente. Un SEO non-tecnico non sa cosa sia "hop_from_hp".
- **Fix:** rinominare le `sb-label` (testo visibile, non le key):
  - `hop_from_hp` → `Distanza dalla home (click)`
  - `linked_from_parent` → `Linkato dalla pagina padre`
  - `Cohesion V2 (linked_from_parent)` → `Coesione padre-figlio`
  - `Cohesion V1 (linked_from_madre)` → `Coesione (modello storico)`
  - `Internal inlinks` → `Link interni entranti`
  - sotto `hop_from_hp`: il testo `${hop} (path depth ${pathd})` → `${hop} click (profondità URL ${pathd})`

### F-12 · Tooltip esplicativi sulle metriche (discoverability)
- **Location:** legend title, vtab buttons, th della tabella.
- **Problema:** anche tradotte, "Raggiungibilità crawl" e "Coesione padre-figlio" sono concetti. Servono spiegazioni inline senza aprire doc.
- **Fix:** aggiungere attributo `title="..."` (tooltip nativo, zero JS) a:
  - `#btn-v1` → `title="Quanti click servono dalla home per raggiungere ogni pagina. Verde = vicina, rosso = troppo profonda."`
  - `#btn-v2` → `title="Ogni pagina è linkata dalla sua pagina padre? Rosso = link mancante nel menu/corpo del padre."`
  - th "Distanza HP" → `title="Numero minimo di click dalla home page"`
  - th "Coesione" → `title="La pagina padre linka questa pagina?"`

### F-13 · Stato codificato SOLO dal colore (esclude colorblind) — nodi grafo
- **Location:** `colorCrawl()` / `colorCohesion()` — i nodi pagina nel grafo si distinguono solo per `background-color`.
- **Problema:** ~8% maschi ha deficit rosso-verde. Verde-OK vs rosso-rischio indistinguibili. WCAG 1.4.1 (Use of Color).
- **Fix (deterministico):** aggiungere una forma/bordo ridondante per stato `danger` nei nodi pagina. In `initCy()` style, aggiungere un selettore basato su classe assegnata via JS: dopo `recolor()`, per ogni nodo pagina con `crawlStatus(d)==='danger'` o `cohesionStatus(d)==='not-linked'` aggiungere `n.addClass('node-alert')`, e style `node.node-alert { 'border-width': 3, 'border-color': '#fff', 'border-style': 'double' }`. Ricalcolare dentro `recolor()`. (La tabella ha già badge con testo — OK lì.)

### F-14 · Focus keyboard rimosso — accessibilità rotta
- **Location:** CSS `.field input, .field select { ... outline: none; ... }` e `.table-select { ... outline: none; ... }`
- **Problema:** `outline: none` senza sostituto → utenti da tastiera non vedono dove sono. WCAG 2.4.7 (Focus Visible). Bloccante a11y.
- **Fix:** aggiungere regola globale:
  ```css
  :focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
  button:focus-visible, .main-tab:focus-visible, .vtab:focus-visible,
  input:focus-visible, select:focus-visible, [tabindex]:focus-visible {
    outline: 2px solid var(--accent); outline-offset: 2px;
  }
  ```
  Lasciare `outline: none` solo come default :focus (mouse), il :focus-visible lo sovrascrive per tastiera.

### F-15 · Righe tabella cliccabili ma non raggiungibili da tastiera
- **Location:** `renderUrlTable()` → `<tr onclick="selectPageFromTable(...)">`
- **Problema:** click handler su `<tr>` senza `tabindex`/`role`/keydown → invisibile a tastiera e screen reader. WCAG 2.1.1.
- **Fix:** sulla `<tr>` dati aggiungere `tabindex="0" role="button"` e un handler `onkeydown="if(event.key==='Enter'||event.key===' '){event.preventDefault();selectPageFromTable('${encodeURIComponent(d.url)}')}"`.

### F-16 · Tab senza semantica ARIA
- **Location:** `.main-tabs` / `.metric-tabs` e relativi bottoni.
- **Problema:** sono `<button>` (ok focusabili) ma senza ruoli tab → screen reader non annuncia "tab 1 di 3, selezionato".
- **Fix:** sul container `.main-tabs` aggiungere `role="tablist" aria-label="Viste dashboard"`; su ogni `.main-tab` aggiungere `role="tab"` e `aria-selected="true|false"` mantenuto in sync dentro `setTab()` (settare `aria-selected` = stessa logica di `.active`). Idem `.metric-tabs` + `setView()`.

### F-17 · Le metric-tab (V1/V2) restano visibili e attive anche in tab "Grafo entità" dove non fanno nulla
- **Location:** `.metric-tabs` sempre nel DOM; in tab KG le viste V1/V2 non hanno effetto.
- **Problema:** controllo che non fa niente nel contesto → confonde. Affordance falsa.
- **Fix:** in `setTab()`, `document.querySelector('.metric-tabs').style.display = (tab === 'kg') ? 'none' : 'flex';`

### F-18 · Override link è per-browser, ma non comunicato come limite di team
- **Location:** `linkOverrideControls()` nota `Manual dashboard override saved locally` + `localStorage`.
- **Problema:** un utente del team segna "linkato", crede sia condiviso, il collega non lo vede. Falsa aspettativa di collaborazione. (Questo è il nodo architetturale statico-vs-backend del handoff — qui solo la parte UI/onesta-comunicazione.)
- **Fix UI (deterministico):** rendere il limite esplicito. La nota tradotta (F-10) già dice "salvata solo su questo browser". In aggiunta: nel `panel-block` Filtri aggiungere, quando `Object.keys(linkOverrides).length > 0`, una riga `<div class="manual-note">N modifiche manuali (solo questo browser) · <a onclick="clearAllOverrides()">azzera</a></div>` e definire `clearAllOverrides()` che svuota `linkOverrides`, salva e ridisegna. (La condivisione team = decisione architetturale, fuori da questo audit — vedi `structured-data-design.md` §Dashboard handoff.)

### F-19 · Contrasto testo sotto WCAG AA
- **Location:** `--muted: #5a5f7a` usato per `sb-label`, `panel-title`, `leg-title`, th, `#filter-count`, `#meta`.
- **Problema:** `#5a5f7a` su `--bg #07080b` ≈ **3.2:1**, sotto la soglia AA 4.5:1 per testo normale (e queste label sono spesso 9-10px).
- **Fix:** alzare `--muted` a `#868cab` (≈6:1 su bg, verificato). Non toccare `--muted2 #7c82a0` (≈5.3:1, già conforme).

### F-20 · Testo troppo piccolo per uso quotidiano del team
- **Location:** node label `font-size: 8`, varie label `9px`/`10px`, base `font-size: 13px`.
- **Problema:** 8-10px su sfondo scuro affatica; dashboard d'uso ricorrente. Sotto la soglia di leggibilità comoda.
- **Fix (minimi, deterministico):**
  - base `html, body { font-size: 13px }` → `14px`.
  - node page label cytoscape `'font-size': 8` → `10`.
  - tutte le occorrenze `font-size: 9px` → `10px`; `font-size: 10px` invariato. (Le `9px` sono: `.leg-title`, `.sb-label`, `.sb-head`, `.panel-title`, `.kg-label`, th, `.manual-note`, `.kg-anchor`. Portarle a 10px.)

---

## P2 — Polish & manutenibilità (anche per /review codice)

### F-21 · CSS duplicato / override sparsi (debito di manutenzione)
- **Location:** blocco `/* ── v3 dashboard shell */` ridefinisce `#topbar` (height 48→52), `.vtab` padding, `#legend` position, `#kg-canvas`, `#kg-panel`, `.badge`.
- **Problema:** stessa regola in due punti → modifica fragile, va cambiata in due posti.
- **Fix:** consolidare: spostare i valori finali nelle definizioni originali e rimuovere il blocco override duplicato. (Cambio puramente di organizzazione, zero effetto visivo se i valori finali sono preservati.)

### F-22 · CSS morto
- **Location:** `#hint-bar` (nessun elemento `id="hint-bar"` nell'HTML), `.leg-sq` (classe mai usata), `.sep`/`.vtab.active` versione vecchia.
- **Problema:** regole inutilizzate.
- **Fix:** rimuovere le regole `#hint-bar` e `.leg-sq`. Verificare `.sep` (usata, tenere).

### F-23 · File `viz/` multipli senza fonte unica di verità
- **Location:** `viz/` contiene `entity_graph_v3.html`, `entity_graph_v2.html`, `entity_graph_v3.html.bak.*`, `fornitori_graph_v2.html`, `fornitori_graph.html`, `giornata-*.html`, `sf-integration-explainer.html`.
- **Problema:** chi apre la cartella non sa quale sia "la dashboard". 7 HTML, di cui 1 sola live.
- **Fix:** spostare i non-dashboard in `viz/archive/` (i `_v2`, `.bak`, `giornata-*`, `sf-integration-explainer`, `fornitori_*`). Lasciare in `viz/` solo `entity_graph_v3.html`. Aggiungere `viz/README.md` con 1 riga: "Dashboard live = entity_graph_v3.html. Resto = archivio." *(Conferma di Ale prima di spostare — non è un'azione UI.)*

### F-24 · Reset selezione incoerente tra viste
- **Location:** tap su sfondo in grafo (`cy.on('tap', ...)`) resetta la sidebar; in KG (`initKG`) il click su sfondo NON nasconde `#kg-info-box`.
- **Problema:** comportamento incoerente tra le due viste.
- **Fix:** in `initKG()`, aggiungere `svg.on('click', (e) => { if (e.target === svg.node()) document.getElementById('kg-info-box').style.display='none'; })`.

### F-25 · Nessuno stato di caricamento reale
- **Location:** `#meta-info` testo iniziale "loading…", ma `initCy()` è sincrono.
- **Problema:** se il blob dati cresce (più pagine), il thread blocca senza feedback; "loading…" non riflette nulla.
- **Fix:** basso impatto ora (dati inline sincroni). Nessuna azione obbligatoria; se in futuro i dati passano a fetch async, mostrare/nascondere un overlay. Documentato, non da implementare adesso.

---

## Ordine di esecuzione consigliato per Sonnet

1. **P0** (F-01, F-02, F-03) — fix dato sbagliato, 3 stringhe. Veloce, alto valore.
2. **F-19, F-14, F-15, F-13** — accessibilità (contrasto, focus, tastiera, colore). Regole CSS/attributi precisi.
3. **F-10, F-11, F-12** — italianizzazione + de-jargon + tooltip. Il blocco più grande ma 100% meccanico (mappa stringhe).
4. **F-16, F-17, F-18, F-20** — ARIA, metric-tab contestuali, override team, dimensioni testo.
5. **F-21, F-22, F-24** — pulizia CSS + coerenza interazione.
6. **F-23, F-25** — richiedono conferma Ale / nessuna azione ora.

**Fuori scope (architettura, non UI):** condivisione annotazioni team statico-vs-backend = nodo handoff in `structured-data-design.md` §Dashboard. Responsive/mobile: layout fixed-width desktop-only — riprogettazione, non fix deterministico.
