"""
build_library.py — generates library.html from components/*/
Usage: python3 scripts/build_library.py (run from work/seo/components-library/)
"""
import json
import base64
import os
import sys
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).parent.parent
COMPONENTS_DIR = ROOT / "components"
OUTPUT = ROOT / "library.html"

CLUSTER_ORDER = [
    "Accordion", "Callout/Box", "CTA", "Deals", "Table",
    "Cards", "Nav", "Carousel", "Help", "Steps", "Charts"
]

PLACEHOLDER_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 220">
  <rect width="400" height="220" fill="#1a1a2e"/>
  <rect x="30" y="30" width="340" height="160" rx="6" fill="#252540" stroke="#3a3a5c" stroke-width="1"/>
  <line x1="80" y1="80" x2="320" y2="140" stroke="#3a3a5c" stroke-width="1"/>
  <line x1="80" y1="140" x2="320" y2="80" stroke="#3a3a5c" stroke-width="1"/>
  <circle cx="200" cy="110" r="20" fill="#2d2d50" stroke="#5A52FF" stroke-width="1.5"/>
  <path d="M193 110 L200 103 L207 110 L200 117 Z" fill="#5A52FF" opacity="0.6"/>
  <text x="200" y="175" text-anchor="middle" fill="#4a4a6a" font-family="monospace" font-size="11">nessuno screenshot</text>
</svg>"""

def svg_to_data_url(svg: str) -> str:
    encoded = base64.b64encode(svg.encode()).decode()
    return f"data:image/svg+xml;base64,{encoded}"

def png_to_data_url(path: Path) -> str:
    data = path.read_bytes()
    encoded = base64.b64encode(data).decode()
    return f"data:image/png;base64,{encoded}"

def load_components():
    components = []
    for meta_path in sorted(COMPONENTS_DIR.glob("*/meta.json")):
        comp_dir = meta_path.parent
        meta = json.loads(meta_path.read_text())

        code_path = comp_dir / "code.html"
        code = code_path.read_text() if code_path.exists() else ""

        photo_path = comp_dir / "photo.png"
        img_src = png_to_data_url(photo_path) if photo_path.exists() else svg_to_data_url(PLACEHOLDER_SVG)

        mobile_path = comp_dir / "photo_mobile.png"
        img_mobile_src = png_to_data_url(mobile_path) if mobile_path.exists() else None

        carried = meta.get("carried_styles", [])
        carried_str = "\n".join(carried) if carried else "nessuno"

        prompt = build_prompt(meta, code, carried_str)

        components.append({
            "id": meta["id"],
            "display_name": meta.get("display_name", meta["id"]),
            "cluster": meta.get("cluster", "Other"),
            "donor_url": meta.get("donor_url", "#"),
            "carried_styles": carried_str,
            "code": code,
            "img_src": img_src,
            "img_mobile_src": img_mobile_src,
            "prompt": prompt,
        })
    return components

def build_prompt(meta: dict, code: str, carried_styles: str) -> str:
    return f"""Sei un editor papernest.it. Hai questo componente da inserire nella pagina target.

COMPONENTE: {meta.get('display_name', meta['id'])} (id: {meta['id']})
DONOR: {meta.get('donor_url', '#')}

CODICE (non modificare markup/stili — byte-identici al donor):
```html
{code}
```

STILI DA PORTARE (se presenti):
{carried_styles}

REGOLE INSERIMENTO:
1. Struttura/markup CONGELATA — solo testo visibile, href, anchor id possono cambiare
2. Testo riformulato SOLO da contenuto già presente nella pagina target — zero fatti inventati
3. Link/CTA href: NON inventare, NON riscrivere — lascia href donor e aggiungi commento <!-- SWAP LINK -->
4. Numeri mancanti → [DA COMPILARE], mai inventare
5. Anchor id: deduplicare contro id già presenti nella pagina
6. Rispondi in stile caveman:ultra (tecnico, zero filler)

SCENARIO A — pagina non esiste ancora:
Emetti il componente con testo riformulato sul topic fornito dal collega.

SCENARIO B — pagina esiste (collega incolla il Content HTML completo):
Restituisci la PAGINA INTERA modificata (uno paste in WP) con componente inserito nella posizione indicata.

AUTO-CHECK prima di rispondere:
- markup identico al codice sopra? ✓
- nessun fatto inventato? ✓
- link flaggati o intatti? ✓
- numeri mancanti → [DA COMPILARE]? ✓"""

def group_by_cluster(components):
    groups = defaultdict(list)
    for c in components:
        groups[c["cluster"]].append(c)
    return groups

def escape_html(s: str) -> str:
    return (s.replace("&", "&amp;")
             .replace("<", "&lt;")
             .replace(">", "&gt;")
             .replace('"', "&quot;"))

def escape_js_string(s: str) -> str:
    return (s.replace("\\", "\\\\")
             .replace("`", "\\`")
             .replace("$", "\\$"))

def render_card_photo(comp: dict) -> str:
    alt = escape_html(comp["display_name"])
    if comp.get("img_mobile_src"):
        return f"""  <div class="card-photo">
    <div class="photo-slider" data-current="0">
      <img class="slide active" src="{comp['img_src']}" alt="{alt} — desktop" loading="lazy"/>
      <img class="slide" src="{comp['img_mobile_src']}" alt="{alt} — mobile" loading="lazy"/>
      <button class="slide-btn slide-prev" onclick="slidePhoto(this,-1)" title="Desktop">&#8592;</button>
      <button class="slide-btn slide-next" onclick="slidePhoto(this,1)" title="Mobile">&#8594;</button>
      <span class="slide-label">Desktop</span>
    </div>
  </div>"""
    return f"""  <div class="card-photo">
    <img src="{comp['img_src']}" alt="{alt}" loading="lazy"/>
  </div>"""


def render_card(comp: dict) -> str:
    escaped_code = escape_html(comp["code"])
    escaped_prompt = escape_js_string(comp["prompt"])
    donor_display = comp["donor_url"].replace("https://www.papernest.it", "papernest.it")
    photo_html = render_card_photo(comp)

    return f"""<div class="card" data-id="{comp['id']}">
{photo_html}
  <div class="card-body">
    <div class="card-header">
      <div>
        <div class="card-name">{escape_html(comp['display_name'])}</div>
        <div class="card-id">{comp['id']}</div>
      </div>
      <button class="btn-copy" onclick="copyPrompt(this)" data-prompt="{escape_html(comp['prompt'])}">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
        Copia prompt
      </button>
    </div>
    <a class="donor-link" href="{comp['donor_url']}" target="_blank" rel="noopener">
      <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>
      {escape_html(donor_display)}
    </a>
    <details class="code-block">
      <summary>Codice HTML</summary>
      <pre><code>{escaped_code}</code></pre>
    </details>
  </div>
</div>"""

def render_sidebar_items(groups: dict, all_clusters: list) -> str:
    items = []
    all_count = sum(len(v) for v in groups.values())
    items.append(f'<li class="cluster-item active" data-cluster="all"><span class="cluster-name">Tutti</span><span class="cluster-count">{all_count}</span></li>')

    for cluster in all_clusters:
        comps = groups.get(cluster, [])
        if not comps:
            continue
        count = len(comps)
        items.append(f'<li class="cluster-item" data-cluster="{escape_html(cluster)}"><span class="cluster-name">{escape_html(cluster)}</span><span class="cluster-count">{count}</span></li>')

    # Add any clusters not in CLUSTER_ORDER
    for cluster, comps in sorted(groups.items()):
        if cluster not in all_clusters and comps:
            items.append(f'<li class="cluster-item" data-cluster="{escape_html(cluster)}"><span class="cluster-name">{escape_html(cluster)}</span><span class="cluster-count">{len(comps)}</span></li>')

    return "\n".join(items)

def render_all_cards(components: list) -> str:
    return "\n".join(render_card(c) for c in components)

def build_html(components: list) -> str:
    groups = group_by_cluster(components)
    sidebar = render_sidebar_items(groups, CLUSTER_ORDER)
    cards_html = render_all_cards(components)
    total = len(components)

    # Build JS clusters map
    cluster_map_entries = []
    for c in components:
        cluster_map_entries.append(f'"{c["id"]}": "{escape_js_string(c["cluster"])}"')
    cluster_map_js = "{" + ", ".join(cluster_map_entries) + "}"

    return f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Components Library — papernest.it</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Syne:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

:root {{
  --bg: #0c0c14;
  --sidebar-bg: #0f0f1a;
  --surface: #14141f;
  --surface-2: #1c1c2e;
  --border: #252538;
  --border-light: #2e2e45;
  --accent: #5A52FF;
  --accent-dim: rgba(90,82,255,0.15);
  --accent-glow: rgba(90,82,255,0.35);
  --text-primary: #e8e8f0;
  --text-secondary: #8888a8;
  --text-muted: #55557a;
  --code-bg: #0a0a12;
  --green: #3dd68c;
  --font-ui: 'Syne', sans-serif;
  --font-mono: 'DM Mono', monospace;
  --sidebar-w: 220px;
  --radius: 8px;
}}

html, body {{
  height: 100%;
  background: var(--bg);
  color: var(--text-primary);
  font-family: var(--font-ui);
  overflow: hidden;
}}

.layout {{
  display: flex;
  height: 100vh;
  overflow: hidden;
}}

/* ── SIDEBAR ── */
.sidebar {{
  width: var(--sidebar-w);
  flex-shrink: 0;
  background: var(--sidebar-bg);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}}

.sidebar-header {{
  padding: 20px 16px 16px;
  border-bottom: 1px solid var(--border);
}}

.sidebar-logo {{
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}}

.logo-dot {{
  width: 8px;
  height: 8px;
  background: var(--accent);
  border-radius: 50%;
  box-shadow: 0 0 8px var(--accent-glow);
}}

.sidebar-title {{
  font-size: 13px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--text-primary);
}}

.sidebar-sub {{
  font-size: 11px;
  color: var(--text-muted);
  font-family: var(--font-mono);
  margin-top: 2px;
}}

.cluster-list {{
  list-style: none;
  overflow-y: auto;
  flex: 1;
  padding: 8px 0;
  scrollbar-width: thin;
  scrollbar-color: var(--border) transparent;
}}

.cluster-item {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 16px;
  cursor: pointer;
  border-left: 2px solid transparent;
  transition: all 0.15s ease;
  gap: 8px;
}}

.cluster-item:hover {{
  background: var(--accent-dim);
  border-left-color: var(--accent);
}}

.cluster-item.active {{
  background: var(--accent-dim);
  border-left-color: var(--accent);
}}

.cluster-name {{
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}}

.cluster-item.active .cluster-name,
.cluster-item:hover .cluster-name {{
  color: var(--text-primary);
}}

.cluster-count {{
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--text-muted);
  background: var(--surface-2);
  padding: 1px 6px;
  border-radius: 10px;
  flex-shrink: 0;
}}

.cluster-item.active .cluster-count {{
  background: var(--accent);
  color: #fff;
}}

/* ── MAIN ── */
.main {{
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  min-width: 0;
}}

.topbar {{
  padding: 16px 24px;
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  gap: 16px;
  background: var(--surface);
  flex-shrink: 0;
}}

.topbar-cluster {{
  font-size: 20px;
  font-weight: 800;
  color: var(--text-primary);
  letter-spacing: -0.02em;
}}

.topbar-count {{
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--text-muted);
  padding: 3px 10px;
  background: var(--surface-2);
  border-radius: 20px;
  border: 1px solid var(--border);
}}

.search-wrap {{
  margin-left: auto;
  position: relative;
}}

.search-input {{
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  color: var(--text-primary);
  font-family: var(--font-mono);
  font-size: 12px;
  padding: 6px 12px 6px 32px;
  width: 200px;
  outline: none;
  transition: border-color 0.15s;
}}

.search-input::placeholder {{ color: var(--text-muted); }}
.search-input:focus {{ border-color: var(--accent); }}

.search-icon {{
  position: absolute;
  left: 10px;
  top: 50%;
  transform: translateY(-50%);
  color: var(--text-muted);
  pointer-events: none;
}}

.grid-wrap {{
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  scrollbar-width: thin;
  scrollbar-color: var(--border) transparent;
}}

.cards-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 16px;
}}

.empty-state {{
  display: none;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 300px;
  color: var(--text-muted);
  font-family: var(--font-mono);
  font-size: 13px;
  gap: 8px;
}}

/* ── CARD ── */
.card {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  transition: border-color 0.15s, transform 0.15s;
}}

.card:hover {{
  border-color: var(--border-light);
  transform: translateY(-1px);
}}

.card-photo {{
  aspect-ratio: 16/9;
  overflow: hidden;
  background: #0a0a12;
  flex-shrink: 0;
  position: relative;
}}

.card-photo > img {{
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
  background: #0a0a12;
}}

/* ── PHOTO SLIDER ── */
.photo-slider {{
  position: relative;
  width: 100%;
  height: 100%;
}}

.photo-slider .slide {{
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: contain;
  background: #0a0a12;
  opacity: 0;
  transition: opacity 0.2s ease;
  display: block;
}}

.photo-slider .slide.active {{
  opacity: 1;
  position: relative;
}}

.slide-btn {{
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  background: rgba(12,12,20,0.75);
  border: 1px solid var(--border-light);
  color: var(--text-secondary);
  width: 26px;
  height: 26px;
  border-radius: 50%;
  cursor: pointer;
  font-size: 13px;
  line-height: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.15s;
  z-index: 2;
  padding: 0;
}}

.slide-btn:hover {{
  background: var(--accent-dim);
  border-color: var(--accent);
  color: var(--accent);
}}

.slide-prev {{ left: 6px; }}
.slide-next {{ right: 6px; }}

.slide-label {{
  position: absolute;
  bottom: 6px;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(12,12,20,0.75);
  border: 1px solid var(--border);
  color: var(--text-muted);
  font-family: var(--font-mono);
  font-size: 10px;
  padding: 2px 8px;
  border-radius: 10px;
  pointer-events: none;
  z-index: 2;
}}

.card-body {{
  padding: 14px 16px 16px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  flex: 1;
}}

.card-header {{
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px;
}}

.card-name {{
  font-size: 14px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.3;
}}

.card-id {{
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--text-muted);
  margin-top: 3px;
}}

.btn-copy {{
  display: flex;
  align-items: center;
  gap: 5px;
  background: var(--accent-dim);
  border: 1px solid var(--accent);
  color: var(--accent);
  border-radius: 6px;
  font-family: var(--font-ui);
  font-size: 11px;
  font-weight: 700;
  padding: 5px 10px;
  cursor: pointer;
  white-space: nowrap;
  flex-shrink: 0;
  transition: all 0.15s;
  letter-spacing: 0.02em;
}}

.btn-copy:hover {{
  background: var(--accent);
  color: #fff;
}}

.btn-copy.copied {{
  background: rgba(61,214,140,0.15);
  border-color: var(--green);
  color: var(--green);
}}

.donor-link {{
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--text-muted);
  text-decoration: none;
  transition: color 0.1s;
}}

.donor-link:hover {{ color: var(--accent); }}

/* ── CODE BLOCK ── */
.code-block {{
  border: 1px solid var(--border);
  border-radius: 6px;
  overflow: hidden;
  margin-top: 4px;
}}

.code-block summary {{
  padding: 7px 12px;
  cursor: pointer;
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--text-muted);
  background: var(--surface-2);
  user-select: none;
  list-style: none;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: color 0.1s;
}}

.code-block summary::before {{
  content: "▶";
  font-size: 8px;
  transition: transform 0.15s;
}}

.code-block[open] summary::before {{ transform: rotate(90deg); }}
.code-block summary::-webkit-details-marker {{ display: none; }}
.code-block summary:hover {{ color: var(--text-primary); }}

.code-block pre {{
  background: var(--code-bg);
  padding: 12px 14px;
  overflow-x: auto;
  max-height: 300px;
  overflow-y: auto;
  scrollbar-width: thin;
  scrollbar-color: var(--border) transparent;
}}

.code-block code {{
  font-family: var(--font-mono);
  font-size: 11px;
  color: #9d9dd8;
  line-height: 1.6;
  white-space: pre;
}}

/* ── TOAST ── */
.toast {{
  position: fixed;
  bottom: 24px;
  right: 24px;
  background: var(--green);
  color: #0a1a0f;
  font-family: var(--font-ui);
  font-weight: 700;
  font-size: 13px;
  padding: 10px 18px;
  border-radius: 8px;
  box-shadow: 0 4px 20px rgba(61,214,140,0.4);
  transform: translateY(20px);
  opacity: 0;
  transition: all 0.25s cubic-bezier(0.34,1.56,0.64,1);
  pointer-events: none;
  z-index: 1000;
}}

.toast.show {{
  transform: translateY(0);
  opacity: 1;
}}
</style>
</head>
<body>
<div class="layout">
  <aside class="sidebar">
    <div class="sidebar-header">
      <div class="sidebar-logo">
        <div class="logo-dot"></div>
        <span class="sidebar-title">Components</span>
      </div>
      <div class="sidebar-sub">{total} componenti · papernest.it</div>
    </div>
    <ul class="cluster-list" id="clusterList">
      {sidebar}
    </ul>
  </aside>

  <div class="main">
    <div class="topbar">
      <span class="topbar-cluster" id="topbarCluster">Tutti</span>
      <span class="topbar-count" id="topbarCount">{total}</span>
      <div class="search-wrap">
        <svg class="search-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
        <input class="search-input" type="text" placeholder="cerca componente…" id="searchInput" autocomplete="off"/>
      </div>
    </div>

    <div class="grid-wrap">
      <div class="cards-grid" id="cardsGrid">
        {cards_html}
      </div>
      <div class="empty-state" id="emptyState">
        <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
        <span>Nessun componente trovato</span>
      </div>
    </div>
  </div>
</div>

<div class="toast" id="toast">✓ Prompt copiato</div>

<script>
const CLUSTER_MAP = {cluster_map_js};

let activeCluster = 'all';
let searchQuery = '';

function getCards() {{
  return Array.from(document.querySelectorAll('.card'));
}}

function filterCards() {{
  const cards = getCards();
  let visible = 0;
  cards.forEach(card => {{
    const id = card.dataset.id;
    const cluster = CLUSTER_MAP[id] || '';
    const name = card.querySelector('.card-name').textContent.toLowerCase();
    const matchCluster = activeCluster === 'all' || cluster === activeCluster;
    const matchSearch = !searchQuery || name.includes(searchQuery) || id.includes(searchQuery);
    const show = matchCluster && matchSearch;
    card.style.display = show ? '' : 'none';
    if (show) visible++;
  }});
  document.getElementById('topbarCount').textContent = visible;
  const empty = document.getElementById('emptyState');
  empty.style.display = visible === 0 ? 'flex' : 'none';
}}

document.getElementById('clusterList').addEventListener('click', e => {{
  const item = e.target.closest('.cluster-item');
  if (!item) return;
  document.querySelectorAll('.cluster-item').forEach(el => el.classList.remove('active'));
  item.classList.add('active');
  activeCluster = item.dataset.cluster;
  document.getElementById('topbarCluster').textContent = item.querySelector('.cluster-name').textContent;
  filterCards();
}});

document.getElementById('searchInput').addEventListener('input', e => {{
  searchQuery = e.target.value.toLowerCase().trim();
  filterCards();
}});

const SLIDE_LABELS = ['Desktop', 'Mobile'];

function slidePhoto(btn, dir) {{
  const slider = btn.closest('.photo-slider');
  const slides = slider.querySelectorAll('.slide');
  const label = slider.querySelector('.slide-label');
  let current = parseInt(slider.dataset.current, 10);
  slides[current].classList.remove('active');
  current = (current + dir + slides.length) % slides.length;
  slides[current].classList.add('active');
  slider.dataset.current = current;
  if (label) label.textContent = SLIDE_LABELS[current] || '';
}}

let toastTimer;
function copyPrompt(btn) {{
  const prompt = btn.dataset.prompt;
  navigator.clipboard.writeText(prompt).then(() => {{
    btn.classList.add('copied');
    btn.innerHTML = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg> Copiato!';
    const toast = document.getElementById('toast');
    toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {{
      toast.classList.remove('show');
      btn.classList.remove('copied');
      btn.innerHTML = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg> Copia prompt';
    }}, 2500);
  }});
}}
</script>
</body>
</html>"""

def main():
    print(f"Scanning {COMPONENTS_DIR}...")
    components = load_components()
    print(f"Loaded {len(components)} components")

    html = build_html(components)
    OUTPUT.write_text(html, encoding="utf-8")

    size_kb = OUTPUT.stat().st_size / 1024
    print(f"Written: {OUTPUT} ({size_kb:.0f} KB)")

if __name__ == "__main__":
    main()
