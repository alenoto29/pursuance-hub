"""Step 01 — subset cluster + metriche per il viz.

Filtra un cluster (prefix-based) dal grafo completo e calcola role, hop (path-based),
tipo, colore, subtree_health, edge intra-cluster, flag, depth_violations.

Cluster supportati: tutti gli L2 di /luce-gas/ con struttura hub+madri.
- fornitori: /luce-gas/fornitori-energia-elettrica/ (madre = Fornitore)
- operazioni: /luce-gas/operazioni/                 (madre = Operazione)
- compara:   /luce-gas/compara/                     (madre = Pagina compara, 3 sotto-tipi)
- trasloco, mercato-energetico, distributori, bolletta, contatore, business,
  guida, riscaldamento, climatizzazione, condominio (madre = L1 del prefix)

Regola colore:
- cluster_root → purple
- madre → verde se l'hub (cluster_root) la linka nel body; rosso altrimenti.
  Fallback hardcoded (solo fornitori) se l'hub ha 0 edge in uscita nel grafo.
- sottopagina hop=2 → verde se la madre la linka, rosso altrimenti.
- sottopagina hop>2 → verde se il parent diretto (pagina nel path) la linka;
  giallo se solo la madre la linka (skip intermedio); rosso altrimenti.

Input:  data/graph_v2.json
Output: data/fornitori_map_v2.json, data/operazioni_map_v2.json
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

def classify_compara_type(slug):
    """Sotto-tipo per madri /compara/ (vedi CONTEXT.md § Pagina compara).

    - xy:        confronto 1-vs-1 (`<a>-o-<b>` o prefix `meglio-`)
    - verticale: pagina aggregata `offerte-*`
    - special:   classifiche, simulatori, comparativi tematici
    """
    if "-o-" in slug or slug.startswith("meglio-"):
        return "xy"
    if slug.startswith("offerte-"):
        return "verticale"
    return "special"


_LG = "https://www.papernest.it/luce-gas/"

CLUSTERS = {
    "fornitori":  {"prefix": _LG + "fornitori-energia-elettrica/",
                    "entity_label": "fornitore",
                    "fallback": HUB_LINKED_MADRI,
                    "madre_classifier": None},
    "operazioni": {"prefix": _LG + "operazioni/",
                    "entity_label": "operazione",
                    "fallback": set(),
                    "madre_classifier": None},
    "compara":    {"prefix": _LG + "compara/",
                    "entity_label": "compara",
                    "fallback": set(),
                    "madre_classifier": classify_compara_type},
    "trasloco":   {"prefix": _LG + "trasloco/",
                    "entity_label": "trasloco", "fallback": set(), "madre_classifier": None},
    "mercato-energetico": {"prefix": _LG + "mercato-energetico/",
                    "entity_label": "mercato", "fallback": set(), "madre_classifier": None},
    "distributori": {"prefix": _LG + "distributori/",
                    "entity_label": "distributore", "fallback": set(), "madre_classifier": None},
    "bolletta":   {"prefix": _LG + "bolletta/",
                    "entity_label": "bolletta", "fallback": set(), "madre_classifier": None},
    "contatore":  {"prefix": _LG + "contatore/",
                    "entity_label": "contatore", "fallback": set(), "madre_classifier": None},
    "business":   {"prefix": _LG + "business/",
                    "entity_label": "business", "fallback": set(), "madre_classifier": None},
    "guida":      {"prefix": _LG + "guida/",
                    "entity_label": "guida", "fallback": set(), "madre_classifier": None},
    "riscaldamento": {"prefix": _LG + "riscaldamento/",
                    "entity_label": "riscaldamento", "fallback": set(), "madre_classifier": None},
    "climatizzazione": {"prefix": _LG + "climatizzazione/",
                    "entity_label": "climatizzazione", "fallback": set(), "madre_classifier": None},
    "condominio": {"prefix": _LG + "condominio/",
                    "entity_label": "condominio", "fallback": set(), "madre_classifier": None},
}


def _segments_after_prefix(url, prefix):
    """Segmenti di path dopo prefix. [] per il cluster root.

    Precondition: url.startswith(prefix). Chiamata solo su nodi gia' filtrati.
    """
    assert url.startswith(prefix), f"URL fuori prefisso: {url!r}"
    return [s for s in url[len(prefix):].split("/") if s]


def build_cluster_map(graph_v2, prefix, fallback_madri=None, run_date=None, madre_classifier=None):
    """Ritorna {"meta", "fornitori", "nodes", "edges"} per il cluster a `prefix`.

    `fornitori` nel return = lista madri del cluster (storicamente "fornitori",
    mantenuto come chiave per compat con viz; per /operazioni/ sono operazioni).
    """
    if fallback_madri is None:
        fallback_madri = set()
    forn_nodes = [n for n in graph_v2["nodes"] if n["url"].startswith(prefix)]
    forn_ids = {n["id"] for n in forn_nodes}
    url_to_id = {normalize_url(n["url"]): n["id"] for n in forn_nodes}
    cluster_root_id = url_to_id.get(normalize_url(prefix))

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
    # `fallback_madri` è ground truth manualmente verificata (link-grabber live).
    # Viene unita agli edge body del grafo per coprire link persi dal parser.
    fallback_used = bool(fallback_madri)
    if len(hub_out_madri) == 0 and not fallback_madri:
        print(
            "  WARNING: hub cluster_root ha 0 edge in uscita e fallback vuoto → "
            "tutte le madri appariranno rosse.",
            file=sys.stderr,
        )

    madri = set()
    for n in forn_nodes:
        segs = _segments_after_prefix(n["url"], prefix)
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
        segs = _segments_after_prefix(n["url"], prefix)
        hop = len(segs)
        if hop == 0:
            role, fornitore, tipo = "cluster_root", None, None
        elif hop == 1:
            role, fornitore, tipo = "madre", segs[0], None
        else:
            role, fornitore, tipo = "sottopagina", segs[0], segs[1]

        parent_madre = (prefix + fornitore + "/") if fornitore else None
        madre_id = (
            url_to_id.get(normalize_url(parent_madre)) if parent_madre else None
        )
        # Parent diretto nel path (madre per hop=2, intermedio per hop>2).
        if hop > 1:
            direct_parent_url = prefix + "/".join(segs[:-1]) + "/"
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
            # Union: edge body OR ground-truth fallback. Catch link dentro
            # attributi custom element non parsati dal regex pass + missing
            # links rilevati a mano da Alessandro.
            linked_via_edge = n["id"] in hub_out_madri
            linked_via_fallback = normalize_url(n["url"]) in fallback_madri
            linked_from_hub = linked_via_edge or linked_via_fallback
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

        madre_type = (
            madre_classifier(fornitore) if (role == "madre" and madre_classifier and fornitore)
            else None
        )

        out_nodes.append({
            "id": n["id"],
            "url": n["url"],
            "fornitore": fornitore,
            "role": role,
            "hop": hop,
            "tipo": tipo,
            "madre_type": madre_type,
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

        # Depth-schema violations: sottopagine che non seguono URL hierarchy.
        # - hop == 2: violazione se la madre NON la linka
        # - hop  > 2: violazione se il parent diretto (URL-based) NON la linka
        depth_violations = []
        for g in sotto:
            if g["hop"] == 2 and g["linked_from_madre"] is False:
                depth_violations.append({
                    "id": g["id"], "url": g["url"], "tipo": g["tipo"],
                    "hop": g["hop"], "reason": "madre non linka",
                })
            elif g["hop"] > 2 and g["linked_from_parent"] is False:
                reason = ("solo madre linka (skip intermedio)"
                          if g["linked_from_madre"] else "nessun parent linka")
                depth_violations.append({
                    "id": g["id"], "url": g["url"], "tipo": g["tipo"],
                    "hop": g["hop"], "reason": reason,
                })

        # Pct figlie correttamente linkate (segue schema depth).
        n_sotto = len(sotto)
        n_violations = len(depth_violations)
        n_linked_ok = n_sotto - n_violations
        pct_linked_ok = (100.0 * n_linked_ok / n_sotto) if n_sotto else 100.0

        # L1 stato madre (per viz):
        # - red:    madre NON linkata dal hub /luce-gas/fornitori-energia-elettrica/
        # - green:  hub-linkata + 100% figlie linkate (no depth violations)
        # - yellow: hub-linkata + >50% figlie linkate (<100%)
        # - orange: hub-linkata + ≤50% figlie linkate
        if madre is None or madre["color"] == "red":
            madre_l1_state = "red"
        elif n_sotto == 0 or n_violations == 0:
            madre_l1_state = "green"
        elif pct_linked_ok > 50.0:
            madre_l1_state = "yellow"
        else:
            madre_l1_state = "orange"

        fornitori.append({
            "fornitore": forn,
            "madre_id": madre["id"] if madre else None,
            "madre_color": madre["color"] if madre else None,
            "madre_type": madre["madre_type"] if madre else None,
            "madre_l1_state": madre_l1_state,
            "n_sottopagine": n_sotto,
            "n_red": n_red,
            "n_yellow": n_yellow,
            "n_violations": n_violations,
            "n_linked_ok": n_linked_ok,
            "pct_linked_ok": round(pct_linked_ok, 1),
            "depth_violations": depth_violations,
            "subtree_health": (health_raw / n_sotto) if sotto else 0.0,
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
        "hub_fallback_used": fallback_used,
    }
    return {"meta": meta, "fornitori": fornitori, "nodes": out_nodes, "edges": intra_edges}


def build_fornitori_map(graph_v2, run_date=None):
    """Wrapper back-compat per il cluster fornitori-energia-elettrica."""
    return build_cluster_map(
        graph_v2, CLUSTERS["fornitori"]["prefix"],
        fallback_madri=CLUSTERS["fornitori"]["fallback"], run_date=run_date,
        madre_classifier=CLUSTERS["fornitori"]["madre_classifier"])


def main():
    print("Step 01 — cluster subset")
    in_path = DATA_DIR / "graph_v2.json"
    if not in_path.exists():
        print("ERRORE: data/graph_v2.json mancante — riesegui lo step 00.", file=sys.stderr)
        sys.exit(1)
    graph_v2 = load_json(in_path)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for name, cfg in CLUSTERS.items():
        print(f"  cluster: {name}  ({cfg['prefix']})")
        result = build_cluster_map(
            graph_v2, cfg["prefix"], fallback_madri=cfg["fallback"],
            madre_classifier=cfg.get("madre_classifier"))
        # Aggiunge cluster_name in meta per la viz
        result["meta"]["cluster_name"] = name
        result["meta"]["entity_label"] = cfg["entity_label"]
        result["meta"]["prefix"] = cfg["prefix"]
        save_json(DATA_DIR / f"{name}_map_v2.json", result)
        m = result["meta"]
        print(f"    {m['n_nodes']} nodi ({m['n_fornitori']} madri-cluster, "
              f"{m['n_madri']} madri [{m['n_madri_green']}G/{m['n_madri_red']}R], "
              f"{m['n_sottopagine']} sottopagine)")
        print(f"    colori: {m['color_counts']} · flag: {m['flag_counts']}")
        print(f"    hub fallback used: {m['hub_fallback_used']}")
        print(f"    -> data/{name}_map_v2.json")


if __name__ == "__main__":
    main()
