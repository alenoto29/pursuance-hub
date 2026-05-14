"""Step 05 — genera la viz HTML statica del grafo fornitori (Cytoscape.js via CDN).

Input: data/fornitori_map.json
Output: viz/fornitori_graph.html
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import load_json

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
VIZ_DIR = ENTITY_DIR / "viz"

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<title>Grafo IA Fornitori — papernest.it</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/cytoscape/3.30.2/cytoscape.min.js"></script>
<style>
  body {{ margin:0; font-family:system-ui,sans-serif; display:flex; }}
  #cy {{ flex:1; height:100vh; }}
  #panel {{ width:340px; padding:16px; border-left:1px solid #ddd; overflow:auto; height:100vh; box-sizing:border-box; }}
  #panel h2 {{ font-size:15px; margin:0 0 8px; }}
  #panel .row {{ font-size:13px; margin:4px 0; }}
  #panel .k {{ color:#888; }}
  .legend {{ font-size:12px; margin-top:16px; }}
  .legend span {{ display:inline-block; width:12px; height:12px; border-radius:2px; margin-right:4px; vertical-align:middle; }}
</style>
</head>
<body>
<div id="cy"></div>
<div id="panel">
  <h2>Grafo IA Fornitori</h2>
  <div class="row"><span class="k">Run:</span> {run_date}</div>
  <div class="row"><span class="k">Fornitori:</span> {n_fornitori} · <span class="k">Nodi:</span> {n_nodes}</div>
  <div class="legend">
    <div><span style="background:#4caf50"></span>hop 1-3</div>
    <div><span style="background:#ffc107"></span>hop 4</div>
    <div><span style="background:#f44336"></span>hop 5+ / non raggiungibile</div>
  </div>
  <hr>
  <div id="detail"><em>Clicca un nodo per i dettagli.</em></div>
</div>
<script>
const DATA = {data_json};

function hopColor(hop) {{
  if (hop === null || hop === undefined) return '#f44336';
  if (hop >= 5) return '#f44336';
  if (hop === 4) return '#ffc107';
  return '#4caf50';
}}

const elements = [];
const ids = new Set(DATA.nodes.map(n => n.id));
for (const n of DATA.nodes) {{
  elements.push({{ data: {{
    id: n.id, label: n.url.replace(/.*fornitori-energia-elettrica\\//,'') || 'cluster root',
    color: hopColor(n.hop_depth), node: n
  }} }});
}}
const clusterRoot = DATA.nodes.find(x => x.role === 'cluster_root');
for (const n of DATA.nodes) {{
  let sourceId = null;
  if (n.role === 'madre' && clusterRoot) {{
    sourceId = clusterRoot.id;
  }} else if (n.role === 'sottopagina' && n.parent_madre) {{
    const parent = DATA.nodes.find(x => x.url === n.parent_madre);
    if (parent && ids.has(parent.id)) sourceId = parent.id;
  }}
  if (sourceId && sourceId !== n.id && ids.has(sourceId)) {{
    elements.push({{ data: {{ source: sourceId, target: n.id }} }});
  }}
}}

const cy = cytoscape({{
  container: document.getElementById('cy'),
  elements: elements,
  style: [
    {{ selector: 'node', style: {{
      'background-color': 'data(color)', 'label': 'data(label)',
      'font-size': '8px', 'width': 14, 'height': 14 }} }},
    {{ selector: 'edge', style: {{
      'width': 1, 'line-color': '#ccc', 'target-arrow-color': '#ccc',
      'target-arrow-shape': 'triangle', 'curve-style': 'bezier' }} }},
  ],
  layout: {{ name: 'breadthfirst', directed: true, spacingFactor: 1.2 }},
}});

cy.on('tap', 'node', evt => {{
  const n = evt.target.data('node');
  document.getElementById('detail').innerHTML =
    '<div class="row"><span class="k">URL:</span><br>' + n.url + '</div>' +
    '<div class="row"><span class="k">Fornitore:</span> ' + (n.fornitore || '—') + '</div>' +
    '<div class="row"><span class="k">Role:</span> ' + n.role + '</div>' +
    '<div class="row"><span class="k">Hop depth:</span> ' + (n.hop_depth === null ? 'null' : n.hop_depth) + '</div>' +
    '<div class="row"><span class="k">Link in/out:</span> ' + n.links_in + '/' + n.links_out + '</div>' +
    '<div class="row"><span class="k">Linked from madre:</span> ' + (n.linked_from_madre === null ? 'N/A' : n.linked_from_madre) + '</div>' +
    '<div class="row"><span class="k">Flag:</span> ' + (n.flags.length ? n.flags.join(', ') : '—') + '</div>';
}});
</script>
</body>
</html>
"""


def build_viz_html(fornitori_map):
    """Ritorna l'HTML completo (single file) della viz del grafo fornitori."""
    meta = fornitori_map["meta"]
    return HTML_TEMPLATE.format(
        run_date=meta.get("run_date", "—"),
        n_fornitori=meta.get("n_fornitori", "—"),
        n_nodes=meta.get("n_nodes", len(fornitori_map["nodes"])),
        data_json=json.dumps(fornitori_map, ensure_ascii=False).replace("</", "<\\/"),
    )


def main():
    print("Step 05 — viz HTML")
    in_path = DATA_DIR / "fornitori_map.json"
    if not in_path.exists():
        print("ERRORE: data/fornitori_map.json mancante — riesegui lo step 03.", file=sys.stderr)
        sys.exit(1)
    fornitori_map = load_json(in_path)
    html = build_viz_html(fornitori_map)
    VIZ_DIR.mkdir(exist_ok=True)
    out = VIZ_DIR / "fornitori_graph.html"
    out.write_text(html, encoding="utf-8")
    print(f"  -> {out}")


if __name__ == "__main__":
    main()
