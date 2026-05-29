"""
Knowledge Graph builder — transforms journalist/publisher data into a NetworkX graph.

Nodes:
  - journalist  (name, email, market, campaigns, topics, enrichment)
  - publisher   (name, domain, DR, market)
  - topic       (name)
  - campaign    (name)
  - region      (name)

Edges:
  - journalist → WRITES_FOR → publisher
  - journalist → COVERS → topic
  - journalist → IN_CAMPAIGN → campaign
  - journalist → BASED_IN → region
  - journalist → KNOWS → journalist (same publisher or co-campaign)
  - publisher → IN_MARKET → market_node

Outputs:
  - dashboard/graph.json          (node-link JSON for d3/sigma)
  - dashboard/knowledge_graph.html (interactive pyvis visualization)

Run:
    python3 tools/build_knowledge_graph.py
    python3 tools/build_knowledge_graph.py --market IT
    python3 tools/build_knowledge_graph.py --min-dr 50
    python3 tools/build_knowledge_graph.py --query "find path from X to Y"
"""

import json
import argparse
import unicodedata
import re
from pathlib import Path
from datetime import datetime
from collections import defaultdict

import networkx as nx
from pyvis.network import Network

ROOT = Path(__file__).parent.parent
DATA_JSON = ROOT / "dashboard" / "data.json"
GRAPH_JSON = ROOT / "dashboard" / "graph.json"
GRAPH_JS = ROOT / "dashboard" / "graph.js"
GRAPH_HTML = ROOT / "dashboard" / "knowledge_graph.html"


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^\w\s-]", "", text.lower())
    return re.sub(r"[-\s]+", "_", text).strip("_")[:80]


# ── Graph construction ───────────────────────────────────────────────

def build_graph(data: dict, market_filter: str = "", min_dr: int = 0,
                enriched_only: bool = False) -> nx.Graph:
    """Build a NetworkX graph from journalist data."""
    G = nx.Graph()
    journalists = data["journalists"]

    # Filter
    if market_filter:
        journalists = [j for j in journalists if j["market"] == market_filter]
    if min_dr > 0:
        journalists = [j for j in journalists if j["dr"] >= min_dr]
    if enriched_only:
        journalists = [j for j in journalists
                       if j.get("enrichment", {}).get("status") in ("complete", "partial")]

    # Only include journalists with name
    journalists = [j for j in journalists if j["first_name"] or j["last_name"]]

    print(f"Building graph from {len(journalists)} journalists...")

    # Track publisher→journalists for co-publisher edges
    pub_journalists = defaultdict(list)
    # Track campaign→journalists for co-campaign edges
    campaign_journalists = defaultdict(list)
    # Track topic→journalists for co-topic edges
    topic_journalists = defaultdict(list)

    for j in journalists:
        name = f"{j['first_name']} {j['last_name']}".strip()
        jid = f"j:{j['email'] or slugify(name)}"

        # Skip if no meaningful ID
        if jid == "j:":
            continue

        # Journalist node
        enrichment = j.get("enrichment", {})
        article_count = enrichment.get("article_count", 0)
        articles_preview = []
        for a in enrichment.get("recent_articles", [])[:5]:
            articles_preview.append(f"• {a['title'][:60]}")

        G.add_node(jid,
            type="journalist",
            label=name,
            market=j["market"],
            email=j.get("email", ""),
            publisher=j["publisher"],
            domain=j["domain"],
            dr=j["dr"],
            campaigns=j.get("campaigns", []),
            topics=j.get("topics", []),
            bio=enrichment.get("bio", ""),
            article_count=article_count,
            articles_preview="\n".join(articles_preview),
            enriched=enrichment.get("status") in ("complete", "partial"),
            author_page=j.get("author_page", "") or enrichment.get("author_page", ""),
            # Extra fields
            region=j.get("region", ""),
            contact_count=j.get("contact_count", 0),
            weeks_since_contact=j.get("weeks_since_contact", 0),
            authority=j.get("authority", ""),
            response_status=j.get("response_status", ""),
            reports_count=j.get("reports_count", 0),
            last_contacted=j.get("last_contacted", ""),
            has_linkedin_conversation=bool(j.get("linkedin_conversation", "")),
        )

        # Publisher node
        if j["publisher"]:
            pid = f"p:{slugify(j['publisher'])}_{j['market']}"
            if not G.has_node(pid):
                G.add_node(pid,
                    type="publisher",
                    label=j["publisher"],
                    domain=j["domain"],
                    dr=j["dr"],
                    market=j["market"],
                )
            G.add_edge(jid, pid, relation="WRITES_FOR", weight=3)
            pub_journalists[pid].append(jid)

        # Topic nodes
        for topic in j.get("topics", []):
            tid = f"t:{slugify(topic)}"
            if not G.has_node(tid):
                G.add_node(tid, type="topic", label=topic)
            G.add_edge(jid, tid, relation="COVERS", weight=1)
            topic_journalists[tid].append(jid)

        # Inferred topics from enrichment
        for topic in enrichment.get("inferred_topics", []):
            tid = f"t:{slugify(topic)}"
            if not G.has_node(tid):
                G.add_node(tid, type="topic", label=topic)
            if not G.has_edge(jid, tid):
                G.add_edge(jid, tid, relation="COVERS_INFERRED", weight=1)

        # Campaign nodes
        for camp in j.get("campaigns", []):
            cid = f"c:{slugify(camp)}"
            if not G.has_node(cid):
                G.add_node(cid, type="campaign", label=camp)
            G.add_edge(jid, cid, relation="IN_CAMPAIGN", weight=2)
            campaign_journalists[cid].append(jid)

        # Region node
        region = j.get("region", "")
        if region and len(region) > 1:
            rid = f"r:{slugify(region)}"
            if not G.has_node(rid):
                G.add_node(rid, type="region", label=region)
            G.add_edge(jid, rid, relation="BASED_IN", weight=1)

    # Add co-publisher edges (journalists at the same publisher)
    for pid, jids in pub_journalists.items():
        for i in range(len(jids)):
            for k in range(i + 1, len(jids)):
                if not G.has_edge(jids[i], jids[k]):
                    G.add_edge(jids[i], jids[k], relation="COLLEAGUE", weight=2)

    # Add co-campaign edges
    for cid, jids in campaign_journalists.items():
        for i in range(len(jids)):
            for k in range(i + 1, min(len(jids), i + 20)):  # cap to avoid O(n²) explosion
                if not G.has_edge(jids[i], jids[k]):
                    G.add_edge(jids[i], jids[k], relation="CO_CAMPAIGN", weight=1)

    # ── Publisher-Publisher edges ──
    # Shared topics: if two publishers have journalists covering the same topic
    pub_topics = defaultdict(set)
    for pid, jids in pub_journalists.items():
        for jid in jids:
            for neighbor in G.neighbors(jid):
                if G.nodes[neighbor].get("type") == "topic":
                    pub_topics[pid].add(neighbor)

    pub_list = list(pub_journalists.keys())
    for i in range(len(pub_list)):
        for k in range(i + 1, len(pub_list)):
            p1, p2 = pub_list[i], pub_list[k]
            shared = pub_topics.get(p1, set()) & pub_topics.get(p2, set())
            if len(shared) >= 2:  # at least 2 shared topics
                shared_labels = [G.nodes[t]["label"] for t in list(shared)[:5]]
                G.add_edge(p1, p2, relation="SHARED_TOPICS",
                           weight=min(len(shared), 5),
                           shared_topics=shared_labels)

    # Shared campaign: publishers whose journalists are in the same campaign
    pub_campaigns = defaultdict(set)
    for pid, jids in pub_journalists.items():
        for jid in jids:
            for neighbor in G.neighbors(jid):
                if G.nodes[neighbor].get("type") == "campaign":
                    pub_campaigns[pid].add(G.nodes[neighbor]["label"])

    for i in range(len(pub_list)):
        for k in range(i + 1, len(pub_list)):
            p1, p2 = pub_list[i], pub_list[k]
            shared = pub_campaigns.get(p1, set()) & pub_campaigns.get(p2, set())
            if shared and not G.has_edge(p1, p2):
                G.add_edge(p1, p2, relation="SHARED_CAMPAIGN",
                           weight=len(shared) + 1,
                           shared_campaigns=list(shared))

    print(f"Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

    # Node type counts
    type_counts = defaultdict(int)
    for _, d in G.nodes(data=True):
        type_counts[d.get("type", "unknown")] += 1
    for t, c in sorted(type_counts.items()):
        print(f"  {t}: {c}")

    return G


# ── Queries ──────────────────────────────────────────────────────────

def find_path(G: nx.Graph, source_name: str, target_name: str) -> list:
    """Find shortest path between two entities by label."""
    source = None
    target = None
    for nid, d in G.nodes(data=True):
        label = d.get("label", "").lower()
        if source_name.lower() in label and not source:
            source = nid
        if target_name.lower() in label and not target:
            target = nid

    if not source:
        print(f"Source '{source_name}' not found")
        return []
    if not target:
        print(f"Target '{target_name}' not found")
        return []

    try:
        path = nx.shortest_path(G, source, target)
        print(f"\nPath from {G.nodes[source]['label']} → {G.nodes[target]['label']}:")
        for i, nid in enumerate(path):
            d = G.nodes[nid]
            prefix = "  → " if i > 0 else "  "
            edge_info = ""
            if i > 0:
                edge_data = G.edges[path[i-1], nid]
                edge_info = f" [{edge_data.get('relation', '')}]"
            print(f"{prefix}{d.get('label', nid)} ({d.get('type', '?')}){edge_info}")
        return path
    except nx.NetworkXNoPath:
        print(f"No path between {source_name} and {target_name}")
        return []


def find_connections(G: nx.Graph, name: str, depth: int = 2) -> dict:
    """Find all connections within N hops of a journalist."""
    target = None
    for nid, d in G.nodes(data=True):
        if name.lower() in d.get("label", "").lower():
            target = nid
            break

    if not target:
        print(f"'{name}' not found")
        return {}

    d = G.nodes[target]
    print(f"\nConnections for {d['label']} ({d.get('type','?')}):")

    neighbors = nx.single_source_shortest_path_length(G, target, cutoff=depth)
    by_type = defaultdict(list)

    for nid, dist in neighbors.items():
        if nid == target:
            continue
        nd = G.nodes[nid]
        by_type[nd.get("type", "unknown")].append((nd.get("label", nid), dist))

    for ntype, items in sorted(by_type.items()):
        items.sort(key=lambda x: x[1])
        print(f"\n  {ntype.upper()} ({len(items)}):")
        for label, dist in items[:15]:
            print(f"    {'·' * dist} {label}")

    return dict(by_type)


def top_nodes(G: nx.Graph, node_type: str = "journalist", n: int = 20):
    """Show most connected nodes of a type."""
    nodes = [(nid, G.degree(nid), G.nodes[nid])
             for nid, d in G.nodes(data=True) if d.get("type") == node_type]
    nodes.sort(key=lambda x: -x[1])

    print(f"\nTop {n} {node_type}s by connections:")
    for nid, deg, d in nodes[:n]:
        label = d.get("label", nid)
        extra = ""
        if node_type == "journalist":
            extra = f" @ {d.get('publisher', '?')} (DR {d.get('dr', 0)})"
        elif node_type == "publisher":
            extra = f" (DR {d.get('dr', 0)}, {d.get('market', '?')})"
        print(f"  {deg:3d} connections — {label}{extra}")


# ── Visualization ────────────────────────────────────────────────────

NODE_COLORS = {
    "journalist": "#5a52ff",
    "publisher": "#02c5ae",
    "topic": "#fd9a00",
    "campaign": "#ff2056",
    "region": "#00bc7d",
}

NODE_SIZES = {
    "journalist": 8,
    "publisher": 18,
    "topic": 12,
    "campaign": 14,
    "region": 10,
}


def visualize(G: nx.Graph, output: Path = GRAPH_HTML, max_nodes: int = 500):
    """Generate interactive pyvis HTML visualization."""
    # If graph is too large, take subgraph of most connected nodes
    if G.number_of_nodes() > max_nodes:
        top = sorted(G.nodes(), key=lambda n: G.degree(n), reverse=True)[:max_nodes]
        G = G.subgraph(top).copy()
        print(f"Visualization limited to {max_nodes} most connected nodes")

    net = Network(
        height="900px", width="100%",
        bgcolor="#1a1a2e",
        font_color="white",
        directed=False,
        notebook=False,
        cdn_resources="remote",
    )

    net.barnes_hut(
        gravity=-3000,
        central_gravity=0.3,
        spring_length=120,
        spring_strength=0.02,
        damping=0.4,
    )

    for nid, d in G.nodes(data=True):
        ntype = d.get("type", "unknown")
        label = d.get("label", nid)
        color = NODE_COLORS.get(ntype, "#888")
        size = NODE_SIZES.get(ntype, 8)

        # Scale journalist size by article count
        if ntype == "journalist":
            ac = d.get("article_count", 0)
            if ac > 0:
                size = min(8 + ac, 20)

        # Scale publisher size by DR
        if ntype == "publisher":
            dr = d.get("dr", 0)
            size = max(10, min(dr / 4, 25))

        # Build tooltip
        title_parts = [f"<b>{label}</b>", f"Type: {ntype}"]
        if ntype == "journalist":
            title_parts.append(f"Publisher: {d.get('publisher', '?')}")
            title_parts.append(f"Market: {d.get('market', '?')}")
            if d.get("email"):
                title_parts.append(f"Email: {d['email']}")
            if d.get("bio"):
                title_parts.append(f"Bio: {d['bio'][:150]}...")
            if d.get("articles_preview"):
                title_parts.append(f"<br>Articles:<br>{d['articles_preview']}")
            if d.get("campaigns"):
                title_parts.append(f"Campaigns: {', '.join(d['campaigns'])}")
        elif ntype == "publisher":
            title_parts.append(f"Domain: {d.get('domain', '?')}")
            title_parts.append(f"DR: {d.get('dr', 0)}")
            title_parts.append(f"Market: {d.get('market', '?')}")

        title = "<br>".join(title_parts)

        net.add_node(nid, label=label[:25], color=color, size=size,
                     title=title, group=ntype)

    for u, v, d in G.edges(data=True):
        relation = d.get("relation", "")
        weight = d.get("weight", 1)
        color = "#444"
        if relation == "WRITES_FOR":
            color = "#02c5ae44"
        elif relation == "COVERS" or relation == "COVERS_INFERRED":
            color = "#fd9a0033"
        elif relation == "COLLEAGUE":
            color = "#5a52ff55"
        elif relation == "CO_CAMPAIGN":
            color = "#ff205644"

        net.add_edge(u, v, color=color, width=weight * 0.5, title=relation)

    # Add legend as HTML
    net.set_options("""
    {
        "interaction": {
            "hover": true,
            "tooltipDelay": 100,
            "zoomView": true,
            "dragView": true
        },
        "physics": {
            "barnesHut": {
                "gravitationalConstant": -3000,
                "centralGravity": 0.3,
                "springLength": 120,
                "springConstant": 0.02,
                "damping": 0.4
            }
        }
    }
    """)

    output.parent.mkdir(parents=True, exist_ok=True)
    net.save_graph(str(output))

    # Inject legend into the HTML
    legend_html = """
    <div style="position:fixed;top:10px;right:10px;background:rgba(26,26,46,0.9);
         padding:16px 20px;border-radius:12px;z-index:999;font-family:system-ui;
         border:1px solid #333;color:white;font-size:13px">
        <div style="font-weight:700;margin-bottom:8px;font-size:14px">Knowledge Graph</div>
        <div style="display:flex;flex-direction:column;gap:4px">
            <div><span style="color:#5a52ff">●</span> Journalist</div>
            <div><span style="color:#02c5ae">●</span> Publisher</div>
            <div><span style="color:#fd9a00">●</span> Topic</div>
            <div><span style="color:#ff2056">●</span> Campaign</div>
            <div><span style="color:#00bc7d">●</span> Region</div>
        </div>
    </div>
    """

    html = output.read_text(encoding="utf-8")
    html = html.replace("</body>", legend_html + "</body>")
    output.write_text(html, encoding="utf-8")

    print(f"\n✅ Visualization: {output}")
    print(f"   Open in browser to explore")


# ── Export ────────────────────────────────────────────────────────────

def export_json(G: nx.Graph, output: Path = GRAPH_JSON):
    """Export graph as node-link JSON + JS for dashboard."""
    from networkx.readwrite import json_graph
    data = json_graph.node_link_data(G)
    with open(output, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"✅ Graph JSON: {output} ({output.stat().st_size / 1024:.0f} KB)")

    # Also write JS for dashboard/standalone HTML
    js = "// Auto-generated by build_knowledge_graph.py — DO NOT EDIT\n"
    js += f"// Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
    js += "var GRAPH_DATA = "
    js += json.dumps(data, ensure_ascii=False, indent=None)
    js += ";\n"
    GRAPH_JS.write_text(js, encoding="utf-8")
    print(f"✅ Graph JS: {GRAPH_JS} ({GRAPH_JS.stat().st_size / 1024:.0f} KB)")


# ── CLI ──────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Build & query journalist knowledge graph")
    parser.add_argument("--market", choices=["IT", "ES", "FR"], default="")
    parser.add_argument("--min-dr", type=int, default=0)
    parser.add_argument("--enriched-only", action="store_true",
                        help="Only include enriched journalists (for demo)")
    parser.add_argument("--no-viz", action="store_true", help="Skip visualization")
    parser.add_argument("--max-viz-nodes", type=int, default=500)
    parser.add_argument("--path", nargs=2, metavar=("FROM", "TO"),
                        help="Find path between two entities")
    parser.add_argument("--connections", type=str, help="Show connections for an entity")
    parser.add_argument("--top", type=str, choices=["journalist", "publisher", "topic", "campaign"],
                        help="Show most connected nodes of a type")
    args = parser.parse_args()

    with open(DATA_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    G = build_graph(data, args.market, args.min_dr, args.enriched_only)

    # Queries
    if args.path:
        find_path(G, args.path[0], args.path[1])
    elif args.connections:
        find_connections(G, args.connections)
    elif args.top:
        top_nodes(G, args.top)

    # Export
    export_json(G)

    if not args.no_viz:
        visualize(G, max_nodes=args.max_viz_nodes)


if __name__ == "__main__":
    main()
