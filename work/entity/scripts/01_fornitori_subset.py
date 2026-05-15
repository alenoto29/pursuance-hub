"""Step 01 — subset fornitori + metriche per il viz.

Filtra il cluster /luce-gas/fornitori-energia-elettrica/ dal grafo completo e calcola
role, hop (path-based), tipo, colore, subtree_health, edge intra-cluster, flag.

Regola colore:
- cluster_root → purple
- madre → verde se l'hub (cluster_root) la linka nel body; rosso altrimenti.
  Fallback hardcoded (`hub_links_fallback.HUB_LINKED_MADRI`) se l'hub ha 0 edge
  in uscita nel grafo (CSV quoting bug che rompe il body).
- sottopagina hop=2 → verde se la madre la linka, rosso altrimenti.
- sottopagina hop>2 → verde se il parent diretto (pagina nel path) la linka;
  giallo se solo la madre la linka (skip intermedio); rosso altrimenti.

Input:  data/graph_v2.json
Output: data/fornitori_map_v2.json
"""
import datetime
import pathlib
import sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import load_json, normalize_url, save_json
from hub_links_fallback import HUB_LINKED_MADRI

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
PREFIX = "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/"
DEEP_THRESHOLD = 3  # sottopagina deep se hop > 3


def _segments_after_prefix(url):
    """Segmenti di path dopo PREFIX. [] per il cluster root.

    Precondition: url.startswith(PREFIX). Chiamata solo su nodi gia' filtrati.
    """
    assert url.startswith(PREFIX), f"URL fuori prefisso: {url!r}"
    return [s for s in url[len(PREFIX):].split("/") if s]


def build_fornitori_map(graph_v2, run_date=None):
    """Ritorna {"meta", "fornitori", "nodes", "edges"} per il cluster fornitori."""
    forn_nodes = [n for n in graph_v2["nodes"] if n["url"].startswith(PREFIX)]
    forn_ids = {n["id"] for n in forn_nodes}
    url_to_id = {normalize_url(n["url"]): n["id"] for n in forn_nodes}
    cluster_root_id = url_to_id.get(normalize_url(PREFIX))

    intra_edges = [
        {"from_id": e["from_id"], "to_id": e["to_id"]}
        for e in graph_v2["edges"]
        if e["from_id"] in forn_ids and e["to_id"] in forn_ids
    ]
    edge_set = {(e["from_id"], e["to_id"]) for e in intra_edges}

    hub_out_madri = (
        {to_id for (from_id, to_id) in edge_set if from_id == cluster_root_id}
        if cluster_root_id else set()
    )
    use_fallback = len(hub_out_madri) == 0
    if use_fallback:
        print(
            "  WARNING: hub cluster_root ha 0 edge in uscita → fallback "
            f"HUB_LINKED_MADRI ({len(HUB_LINKED_MADRI)} URL).",
            file=sys.stderr,
        )
        if not HUB_LINKED_MADRI:
            print(
                "  WARNING: HUB_LINKED_MADRI vuoto → tutte le madri appariranno rosse.",
                file=sys.stderr,
            )

    madri = set()
    for n in forn_nodes:
        segs = _segments_after_prefix(n["url"])
        if len(segs) == 1:
            madri.add(segs[0])

    # Pre-compute subtree_size: per ogni nodo, conta i discendenti nel cluster
    # (pagine con URL che inizia con node.url + più segmenti).
    subtree_size = {}
    norm_urls = [normalize_url(n["url"]) for n in forn_nodes]
    for n, u in zip(forn_nodes, norm_urls):
        prefix_with_slash = u  # già normalizzato con trailing slash
        count = 0
        for other in norm_urls:
            if other != u and other.startswith(prefix_with_slash):
                count += 1
        subtree_size[n["id"]] = count

    out_nodes = []
    for n in forn_nodes:
        segs = _segments_after_prefix(n["url"])
        hop = len(segs)
        if hop == 0:
            role, fornitore, tipo = "cluster_root", None, None
        elif hop == 1:
            role, fornitore, tipo = "madre", segs[0], None
        else:
            role, fornitore, tipo = "sottopagina", segs[0], segs[1]

        parent_madre = (PREFIX + fornitore + "/") if fornitore else None
        madre_id = (
            url_to_id.get(normalize_url(parent_madre)) if parent_madre else None
        )
        # Parent diretto nel path (madre per hop=2, intermedio per hop>2).
        if hop > 1:
            direct_parent_url = PREFIX + "/".join(segs[:-1]) + "/"
            direct_parent_id = url_to_id.get(normalize_url(direct_parent_url))
        else:
            direct_parent_url = None
            direct_parent_id = None

        if role == "sottopagina":
            linked_from_madre = (
                madre_id is not None and (madre_id, n["id"]) in edge_set
            )
            linked_from_parent = (
                direct_parent_id is not None
                and (direct_parent_id, n["id"]) in edge_set
            )
        else:
            linked_from_madre = None
            linked_from_parent = None

        if role == "cluster_root":
            color = "purple"
            linked_from_hub = None
        elif role == "madre":
            if use_fallback:
                linked_from_hub = normalize_url(n["url"]) in HUB_LINKED_MADRI
            else:
                linked_from_hub = n["id"] in hub_out_madri
            color = "green" if linked_from_hub else "red"
        else:
            linked_from_hub = None
            if hop == 2:
                color = "green" if linked_from_madre else "red"
            else:
                if linked_from_parent:
                    color = "green"
                elif linked_from_madre:
                    color = "yellow"
                else:
                    color = "red"

        links_in = n.get("links_in", 0)
        flags = []
        if links_in == 0 and role != "cluster_root":
            flags.append("orphan")
        if hop > DEEP_THRESHOLD:
            flags.append("deep")
        if fornitore is not None and fornitore not in madri:
            flags.append("no_madre")

        out_nodes.append({
            "id": n["id"],
            "url": n["url"],
            "fornitore": fornitore,
            "role": role,
            "hop": hop,
            "tipo": tipo,
            "color": color,
            "links_in": links_in,
            "links_out": n.get("links_out", 0),
            "subtree_size": subtree_size[n["id"]],
            "parent_madre": parent_madre,
            "direct_parent_url": direct_parent_url,
            "linked_from_madre": linked_from_madre,
            "linked_from_parent": linked_from_parent,
            "linked_from_hub": linked_from_hub,
            "flags": flags,
        })

    fornitori = []
    by_forn = {}
    for n in out_nodes:
        if n["fornitore"]:
            by_forn.setdefault(n["fornitore"], []).append(n)
    for forn, group in sorted(by_forn.items()):
        sotto = [g for g in group if g["role"] == "sottopagina"]
        n_red = sum(1 for g in sotto if g["color"] == "red")
        n_yellow = sum(1 for g in sotto if g["color"] == "yellow")
        madre = next((g for g in group if g["role"] == "madre"), None)
        # subtree_health: rosso pesa 1.0, giallo 0.5, verde 0.0
        health_raw = n_red + 0.5 * n_yellow
        fornitori.append({
            "fornitore": forn,
            "madre_id": madre["id"] if madre else None,
            "madre_color": madre["color"] if madre else None,
            "n_sottopagine": len(sotto),
            "n_red": n_red,
            "n_yellow": n_yellow,
            "subtree_health": (health_raw / len(sotto)) if sotto else 0.0,
        })

    color_counts = Counter(n["color"] for n in out_nodes)
    flag_counts = Counter()
    for n in out_nodes:
        for f in n["flags"]:
            flag_counts[f] += 1

    n_madri_red = sum(
        1 for n in out_nodes if n["role"] == "madre" and n["color"] == "red"
    )
    n_madri_green = sum(
        1 for n in out_nodes if n["role"] == "madre" and n["color"] == "green"
    )

    meta = {
        "run_date": (run_date or datetime.date.today()).isoformat(),
        "export_version": "v2",
        "n_fornitori": len(fornitori),
        "n_nodes": len(out_nodes),
        "n_madri": sum(1 for n in out_nodes if n["role"] == "madre"),
        "n_madri_green": n_madri_green,
        "n_madri_red": n_madri_red,
        "n_sottopagine": sum(1 for n in out_nodes if n["role"] == "sottopagina"),
        "color_counts": {"green": color_counts["green"], "yellow": color_counts["yellow"],
                         "red": color_counts["red"], "purple": color_counts["purple"]},
        "flag_counts": {"orphan": flag_counts["orphan"], "deep": flag_counts["deep"],
                        "no_madre": flag_counts["no_madre"]},
        "hub_fallback_used": use_fallback,
    }
    return {"meta": meta, "fornitori": fornitori, "nodes": out_nodes, "edges": intra_edges}


def main():
    print("Step 01 — fornitori subset")
    in_path = DATA_DIR / "graph_v2.json"
    if not in_path.exists():
        print("ERRORE: data/graph_v2.json mancante — riesegui lo step 00.", file=sys.stderr)
        sys.exit(1)
    graph_v2 = load_json(in_path)
    result = build_fornitori_map(graph_v2)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    save_json(DATA_DIR / "fornitori_map_v2.json", result)
    m = result["meta"]
    print(f"  {m['n_nodes']} nodi ({m['n_fornitori']} fornitori, {m['n_madri']} madri "
          f"[{m['n_madri_green']}G/{m['n_madri_red']}R], "
          f"{m['n_sottopagine']} sottopagine)")
    print(f"  colori: {m['color_counts']} · flag: {m['flag_counts']}")
    print(f"  hub fallback used: {m['hub_fallback_used']}")
    print("  -> data/fornitori_map_v2.json")


if __name__ == "__main__":
    main()
