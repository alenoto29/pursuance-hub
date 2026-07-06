# SEO Team Dashboard — papernest.it

Dashboard locale (HTML, zero backend). Mix:
- **Grafana-like** → KPI tiles, bar chart, tabelle virtualizzate, viz.
- **Strapi-like** → script `ingest/` trasformano gli export in JSON strutturato (`data/`). Ogni fonte = un "content model".

I dati **non** sono inline nell'HTML → caricamento lazy per tab → niente lentezza anche con export grossi.

## Avvio

```bash
./serve.sh            # -> http://localhost:8080/work/seo/seo-dashboard/
```

## Distribuzione al team (senza repo né server)

```bash
python3 build_bundle.py                 # entrambe le build in dist/ (gitignored)
python3 build_bundle.py --single-file   # solo il file unico
```

| Build | Cosa | Limiti |
|-------|------|--------|
| `dist/seo-dashboard.zip` (~1.4MB) | unzip → doppio click `index.html` | iframe (KG/Transcript/IL graph) caricano lib da CDN: serve rete |
| `dist/seo-dashboard.html` (~2MB) | file unico, via Slack | tab iframe sostituiti da avviso |

Su `file://` il `fetch()` è bloccato → `build_bundle.py` converte i JSON in `.js`
(`window.__DATA`) e `getJSON()` fa fallback automatico. Un solo codebase, due modi.
Verificato su Chrome; su Safari testare il primo invio.

Funziona tutto il resto: Content, GSC, page profile, ⌘K, alert, temi.

Serve un server (non `file://`) perché i tab Knowledge Graph e Transcript sono iframe verso altri file del repo.
`serve.sh` lancia `serve.py`, un server con **compressione gzip** (pattern plausible: i file viaggiano al 7-13% del peso raw — es. grafo pyvis 1.4MB → ~110KB sul filo). `python -m http.server` non comprime.

## Tab

| Tab | Fonte | Come aggiornare |
|-----|-------|-----------------|
| Overview | `data/overview.json` (alert + KPI cross-dataset) | `python3 ingest/build_index.py` |
| Content | export WP `work/seo/nrj0export-*.csv` | `python3 ingest/ingest_content.py ../nrj0export-09-06.csv` |
| Internal Linking | `internal-linking-database.md` | `python3 ingest/ingest_internal_linking.py` |
| Screaming Frog | export CSV | `python3 ingest/ingest_sf.py <export.csv>` |
| GSC | export CSV | `python3 ingest/ingest_gsc.py <export.csv>` |
| Knowledge Graph | `graphify-out/graph.html` | rigenera con /graphify |
| Transcript | `new-transcript/output/dashboard.html` | pipeline transcript |

Dopo ogni ingest rilanciare **`python3 ingest/build_index.py`**: rigenera il join per-URL
(`data/pages-index.json`, usato da page profile e cmd+K) e gli alert (`data/overview.json`).
Stampa il match-rate content↔GSC/linking, exit 1 sotto il 50% (bug di normalizzazione URL —
contratto in `ingest/lib_urls.py`).

Nota export WP: il CSV ha quoting rotto (pagine spezzate su più righe) — `ingest_content.py`
ricuce i record (record = riga che termina con permalink papernest). Draft (`?post_type=…`)
esclusi. Gli shortcode papernest sono custom tag HTML (`<ppn-intro>`, `<ppn-cta-*>`…), non `[ppn-*]`.

## Aggiornare i dati (workflow tipo)

1. Esporta da Screaming Frog / GSC in CSV.
2. Lancia lo script ingest → scrive `data/*.json`.
3. Ricarica la pagina. Fatto.

Niente CSV nel browser, niente parsing client: tutto pre-digerito in JSON.

## Performance

- **Compressione gzip** sul server (`serve.py`) → 7-13% del peso raw su tutto (JSON + iframe pyvis). Vittoria singola più grande.
- Fetch lazy per tab (solo quando lo apri), cache dopo il primo load.
- **GSC split lazy**: `ingest_gsc.py` scrive un indice leggero (`data/gsc.json`, ~0.7KB) + un file per blocco periodo×dimensione (`data/gsc/<periodo>_<dim>.json`). La dashboard fetcha solo il blocco selezionato (~15KB gzip) invece dell'intero dataset (1.4MB). Pattern plausible: carico on-demand, non tutto upfront.
- Tabelle dati (GSC, Screaming Frog) **virtualizzate**: il DOM rende solo le righe nel viewport (window scroll) → 1000+ righe scorrono lisce, nessun troncamento. Search live filtra l'intero dataset (non solo le righe visibili).
- KPI/grafici pre-calcolati negli script ingest, non a runtime.
- Stato GSC (periodo + dimensione) codificato nell'URL (`#gsc?p=28d&d=pages`) → link condivisibili.

## Comparazione periodo-su-periodo (Δ%)

KPI e tabella mostrano Δ% verde/rosso vs periodo precedente (stile plausible), **se** l'export GSC
ha il confronto attivo. Per aggiornarli:

1. GSC → Rendimento → tab **Confronto** → "Confronta con periodo precedente"
2. Imposta il range (7 giorni / 28 giorni / 3 mesi) → **Esporta › CSV** (ZIP)
3. Metti gli ZIP in `work/seo/entity/export/` → `python3 ingest/ingest_gsc.py`

`ingest_gsc.py` rileva da solo le colonne appaiate (`Last … Clicks` + `Previous … Clicks` …,
`col_index()`): se ci sono → emette `block.delta` (KPI) + colonna `Δ Clic`; se no → tabella base.
Per Position vale lower-is-better (calo posizione = verde). **16 mesi non è confrontabile**
(servirebbero 32 mesi, GSC ne tiene 16) → resta senza Δ. **Non** fabbricare Δ tra periodi di
lunghezza diversa.

> ⚠️ I grafi pyvis "leggeri" in `entity/viz/` (`entity_graph_v3_1.html` 126 nodi, `fornitori_graph.html`
> 381 nodi) sono **subset vecchi**, non versioni alleggerite del contenuto attuale (v3 = 775 nodi,
> fornitori_graph_v2 = 952 nodi). Non puntarci il manifest: è regressione dati. Alleggerimento vero
> del grafo = rigenerare pyvis con `cdn_resources='remote'` (lib vis.js su CDN, -600KB/file).

## Andare live (un domani)

Gli script `ingest/` diventano i seed/import del backend. Lo schema JSON
(`kpi` / `charts` / `table`) mappa 1:1 su modelli Strapi o tabelle SQL → la UI
non cambia, cambia solo da dove fa `fetch`.
