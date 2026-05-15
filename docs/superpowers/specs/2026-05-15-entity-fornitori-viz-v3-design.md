# Design — viz v3 + pipeline bug fix (progetto `entity`, step 2b)

> Data: 2026-05-15
> Stato: design approvato, pronto per writing-plans
> Progetto: `work/entity/`
> Predecessore: `docs/superpowers/specs/2026-05-15-entity-fornitori-viz-v2-design.md` (step 2)

---

## 1. Contesto

Step 2 ha prodotto pipeline v2 + viz drill-down funzionante. Due problemi emersi:

1. **Bug colore**: alcune sottopagine vengono segnate rosse nonostante siano linkate dalla
   madre. Causa probabile: mismatch URL nella lookup `(parent_id, node_id) in edge_set`
   (normalizzazione trailing slash, www, varianti).
2. **Regola colore madri sbagliata**: il design v2 assegnava alle madri sempre verde. Corretto:
   madre è verde solo se l'hub (`/fornitori-energia-elettrica/`) la linka nel suo body.
   Fonte ground truth: lista completa link estratti dalla pagina hub (fornita manualmente,
   ~113 fornitori linkati su 112 madri nel cluster).

Step 2b fa tre cose:

1. **Fix pipeline** — corregge regola colore madri + bug edge lookup.
2. **Redesign viz** — albero gerarchico (dagre) bottom-up con "neuroni" hover, sostituisce
   layout concentrico.
3. **UX dashboard** — filtri sidebar destra cercabili, pannello pagina arricchito, zoom
   default corretto, localhost preview durante sviluppo.

---

## 2. Decisioni prese

| # | Tema | Decisione |
|---|------|-----------|
| V1 | Regola colore madri | Verde se hub `/fornitori-energia-elettrica/` la linka nel body; rosso altrimenti. NON più "sempre verde". |
| V2 | Regola colore sottopagine | Invariata: verde se madre del fornitore la linka nel body (`linked_from_madre`). |
| V3 | Bug fix linked_from_madre | Debug + fix normalizzazione URL nella lookup edge in `01_fornitori_subset.py`. |
| V4 | Layout viz | Dagre (cytoscape-dagre + dagre.js via CDN). Bottom-up. Sostituisce concentrico v2. |
| V5 | Struttura 2 livelli | L1 = HP (pseudo-root sintetico) → hub → 112 madri. L2 = sottoalbero fornitore (click madre → drill-down, "← torna" per risalire). |
| V6 | HP pseudo-root | Nodo sintetico "HP" aggiunto in `03_viz.py` (non in pipeline dati). Edge sintetico HP→hub. Preparatorio per espansione a mappa intera sito. |
| V7 | Neural hover | Hover/click su nodo → nodi collegati illuminati (glow), edge appaiono, resto dimmed. A riposo: nessun edge visibile. |
| V8 | Scope edge hover | Solo nodi presenti nel tree (intra-cluster). Nodi fuori cluster (es. `/compara/`) elencati nel pannello ma non animati. |
| V9 | Direzione edge | Frecce direzionate (chi linka → chi viene linkato). Colore edge: verde se target verde, rosso se rosso. |
| V10 | Filtri | Sidebar destra. Filtri: stato (verde/rosso toggle), fornitore (searchable checklist), tipo sottopagina (searchable checklist), hop (range o checklist). Attivi su entrambi i livelli. |
| V11 | Filtro fornitore | Dropdown switchable: selezionare un nuovo fornitore sostituisce la selezione precedente senza chiudere il dropdown. |
| V12 | Pannello pagina | Click nodo → pannello basso (o laterale). Mostra: URL, stato verde/rosso, role, hop, tipo, linked_from_madre, links_in/out count, lista link in entrata (intra-cluster separati da fuori cluster). |
| V13 | Default zoom | `cy.fit()` con padding 40px al caricamento di ogni livello. No zoom 3000% di default. |
| V14 | Localhost preview | Flag `--serve` su `03_viz.py` → lancia `http.server` porta 8787 + apre browser automaticamente. |
| V15 | CDN aggiuntivi | `dagre.js` + `cytoscape-dagre.js` aggiunti. Nessun'altra dipendenza. |
| V16 | Tema | Invariato: dark papernest palette v2. |

---

## 3. Architettura

Pipeline invariata (stessi 4 script). Solo modifiche a `01_fornitori_subset.py` e `03_viz.py`.

```
00_parse_export.py      → invariato
01_fornitori_subset.py  → FIX: regola colore madri + bug edge lookup
02_report.py            → invariato (i numeri cambieranno per il fix)
03_viz.py               → REDESIGN: dagre tree, neuroni, filtri sidebar, pannello, --serve
```

---

## 4. Componenti

### 4.1 `01_fornitori_subset.py` — fix regola colore madri

**Modifica 1 — regola colore madri.**

Attuale: `role == "madre"` → `color = "green"` sempre.

Nuovo: madre verde se esiste un edge `(hub_id, madre_id)` in `edge_set`, dove
`hub_id` = ID del nodo `/luce-gas/fornitori-energia-elettrica/` (cluster root).

```python
# dentro build_fornitori_map(), dopo aver costruito edge_set:
cluster_root_id = url_to_id.get(PREFIX)  # PREFIX già termina con /

# nella logica colore:
if role == "cluster_root":
    color = "purple"
elif role == "madre":
    color = "green" if (cluster_root_id, n["id"]) in edge_set else "red"
else:
    color = "green" if linked_from_madre else "red"
```

**Modifica 2 — bug fix edge lookup.**

Verificare che `url_to_id` usi URL normalizzati (trailing slash consistente, www incluso).
`_lib.normalize_url` già usato in `00_parse_export.py` — assicurarsi che le URL in
`graph_v2.edges` usino lo stesso formato delle URL in `url_to_id`.

Aggiungere assertion di debug: loggare su stderr tutte le madri con
`linked_from_madre == False` che hanno un edge che parte da hub → se presenti, indica
normalizzazione inconsistente.

**Modifica 3 — subtree_health aggiornato.**

`subtree_health` include ora anche la madre stessa:
`(n_red_madri + n_red_sottopagine) / (1 + n_sottopagine)` → più rappresentativo.
Oppure tenere invariato (solo sottopagine). Scelta: **invariato** per semplicità e
coerenza con v2.

**Modifica 3 — fallback per hub links mancanti.**

Rischio: la pagina hub ha contenuto lungo → CSV quoting bug potrebbe aver rotto il suo
body → `graph_v2.edges` non contiene edge `hub→madre` → `cluster_root_id` lookup
fallisce silenziosamente → tutte le madri appaiono rosse.

Guardia esplicita: dopo aver costruito `edge_set`, contare gli edge in uscita da
`cluster_root_id`. Se count == 0 → warning su stderr + fallback a lista hardcoded.

Lista hardcoded = 113 URL madri forniti manualmente (salvata in
`scripts/hub_links_fallback.py` come `HUB_LINKED_MADRI: set[str]`). Se fallback attivo,
verde se `n["url"] in HUB_LINKED_MADRI`.

**Output**: `fornitori_map_v2.json` (stesso schema, dati corretti).

### 4.2 `03_viz.py` — redesign completo

Input: `data/fornitori_map_v2.json`. Output: `viz/fornitori_graph_v2.html`.

`build_viz_html(fornitori_map)` — funzione pura, dict → stringa HTML. CDN:
- `cytoscape@3` (già presente)
- `dagre.js` (nuovo)
- `cytoscape-dagre.js` (nuovo)

#### L1 — Overview albero (HP → hub → madri)

Nodi:
- `hp-synthetic`: label "papernest.it", colore `#5a52ff`, shape `ellipse`, size grande
- `cluster-root`: hub fornitori, colore `#5a52ff`, shape `ellipse`
- Madri: colore dal campo `color` (`green`/`red`)

Edge:
- `hp-synthetic → cluster-root` (sintetico)
- `cluster-root → madre` per ogni madre

Layout: `dagre` con `rankDir: "BT"` (bottom-up), `nodeSep: 20`, `rankSep: 60`.

Default: `cy.fit(padding: 40)` dopo layout.

Colore madri in L1: `subtree_health` come gradiente verde→rosso (come v2). **In
aggiunta**: bordo rosso se madre stessa è rossa (non linkata dall'hub).

#### L2 — Sottoalbero fornitore (click su madre)

Click su nodo madre → `cy.destroy()` + ricostruzione con nodi/edge del sottoalbero.

Nodi: madre + tutte le sue sottopagine. Colore dal campo `color`.
Edge: solo intra-cluster del fornitore (da `edges` filtrati per `fornitore`).
Layout: `dagre` con `rankDir: "BT"`.

Breadcrumb: `← fornitori` (torna a L1).

#### Neural hover

Su `mouseover` / `tap` di un nodo:
1. Tutti i nodi non connessi → `opacity: 0.15`
2. Nodi connessi (links_in + links_out nel tree) → `opacity: 1.0`, bordo glow `#5a52ff`
3. Edge del nodo → `opacity: 1.0`, `width: 2`, colore per target
4. Nodo focus → bordo bianco, size +20%

Su `mouseout` / tap su canvas vuoto → reset a stato riposo (tutti opachi, edge nascosti).

Implementazione: Cytoscape `neighborhood()` + batch style update.

#### Filtri sidebar destra

Sidebar fissa a destra, larghezza 260px. Sempre visibile. Sezioni:

**Ricerca globale** (top): input text → cerca in URL e slug di tutti i nodi visibili →
highlight + focus. Enter → drill-down se sottopagina.

**Stato** (toggle chips): Verde / Rosso. Click toggl → nascondi nodi non-match.
Entrambi attivi = mostra tutto.

**Fornitore** (searchable checklist): input filter + lista con checkbox. Seleziona uno o
più fornitori → mostra solo quei sottoalberi in L1 (o cambia fornitore in L2).
In L2: dropdown per switchare fornitore senza tornare a L1.

**Tipo sottopagina** (searchable checklist): lista tipi unici (`offerte`,
`numero-verde-contatti-assistenza`, `voltura`, ...). Mostra/nasconde nodi per tipo.

**Hop** (checklist numerica): 1, 2, 3, 3+. Mostra/nasconde per profondità.

Tutti i filtri combinabili (AND). Reset button in fondo sidebar.

#### Pannello pagina (bottom panel, altezza ~200px)

Si apre su click nodo. Chiusura: click X o click canvas vuoto.

Contenuto:
```
[●] /iren/offerte/tariffa-easy/                          VERDE
─────────────────────────────────────────────────────────
Role: sottopagina  |  Hop: 3  |  Tipo: offerte
Linked dalla madre /iren/: ✓   |  Links in: 14  |  Links out: 8

LINK IN ENTRATA (hover → edge glow nel tree)
  • /iren/                         [intra-cluster]
  • /iren/offerte/                 [intra-cluster]
  • /compara/iren-vs-enel/         [fuori cluster]
  • /fornitori-energia-elettrica/  [hub]
  + 10 altri fuori cluster
```

Link in entrata cliccabili: click → hover-highlight quel nodo nel tree (se intra-cluster).

#### Flag `--serve`

```python
if "--serve" in sys.argv:
    import threading, webbrowser, http.server, os
    os.chdir(VIZ_DIR)
    port = 8787
    handler = http.server.SimpleHTTPRequestHandler
    httpd = threading.Thread(target=lambda: http.server.HTTPServer(("", port), handler).serve_forever(), daemon=True)
    httpd.start()
    webbrowser.open(f"http://localhost:{port}/fornitori_graph_v2.html")
    print(f"  -> http://localhost:{port}/fornitori_graph_v2.html")
    input("  Premi ENTER per uscire...")
```

---

## 5. Error handling

Invariato rispetto v2. Aggiunte:
- `01_fornitori_subset.py`: se `cluster_root_id` è None (hub non trovato in inventory)
  → warning su stderr, madri tutte rosse.
- `03_viz.py --serve`: porta 8787 già in uso → incrementa a 8788, avvisa su stderr.

---

## 6. Testing

Aggiornare `test_fornitori_subset.py`:
- Test: madre linkata dall'hub → verde. Madre non linkata → rossa.
- Test: sottopagina linkata dalla madre → verde. (invariato)
- Test: URL con/senza trailing slash → stesso risultato (normalizzazione).

`test_viz.py`: aggiungere check presenza `dagre` nei CDN e marcatori L1/L2/neuroni.

QA manuale post-run:
- `enel` madre: dovrebbe essere verde (linkata dall'hub). Verificare.
- `agsm-aim-energia`: era mancante dall'inventory per CSV quoting — verificare se il fix
  lo recupera o richiede fix manuale separato.
- Spot-check 5 madri rosse: verificare che siano davvero assenti dalla lista hub.
- Neural hover: hover su `/iren/` → `/iren/offerte/` si illumina. Verificare.
- Filtro Verde in L1: nasconde madri rosse. Verificare.
- Filtro fornitore "iren" → mostra solo iren in L1. Switch a "enel" → cambia. Verificare.

---

## 7. Fuori scope

- Fix CSV quoting (618 record frammentati): step separato. Il fix pipeline qui riguarda
  solo la regola colore + edge lookup, non il parser CSV.
- `agsm-aim-energia` fix manuale (se CSV quoting non risolto in questo step).
- Operatori e altri cluster.
- Deploy dashboard live.
- Integrazione GSC.

---

## 8. Note di implementazione

- `fornitori_map_v2.json` schema invariato: no bump versione file dati.
- `viz/fornitori_graph_v2.html` viene sovrascritto (stesso path v2).
- CDN dagre: `https://unpkg.com/dagre@0.8.5/dist/dagre.min.js` +
  `https://unpkg.com/cytoscape-dagre@2.5.0/cytoscape-dagre.js`.
- `03_viz.py` serializza tutto `fornitori_map` in `<script>const DATA = {...}</script>`,
  poi JS gestisce L1/L2/filtri/pannello senza ulteriori fetch.
