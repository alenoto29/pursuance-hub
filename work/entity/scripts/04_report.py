"""Step 04 — genera il report markdown dei findings IA fornitori.

Input: data/fornitori_map.json
Output: reports/fornitori_ia_report.md
"""
import pathlib
import sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import load_json

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
REPORTS_DIR = ENTITY_DIR / "reports"


def _hop_bucket(hop):
    if hop is None:
        return "null"
    if hop >= 5:
        return "5+"
    return str(hop)


def _fmt_hop(hop):
    """Formatta hop_depth per le tabelle: 'null' se None, altrimenti il numero."""
    return "null" if hop is None else hop


def _flag_section(title, nodes, flag):
    rows = [n for n in nodes if flag in n["flags"]]
    lines = [f"## ⚠️ {title} ({len(rows)})", ""]
    if not rows:
        lines.append("_Nessuno._")
    else:
        lines.append("| URL | Fornitore | Role | Hop | Link in |")
        lines.append("|---|---|---|---|---|")
        for n in sorted(rows, key=lambda x: x["url"]):
            hop = _fmt_hop(n["hop_depth"])
            lines.append(f"| {n['url']} | {n['fornitore'] or '—'} | {n['role']} "
                         f"| {hop} | {n['links_in']} |")
    lines.append("")
    return "\n".join(lines)


def render_report(fornitori_map):
    """Ritorna la stringa markdown del report."""
    meta = fornitori_map["meta"]
    nodes = fornitori_map["nodes"]

    lines = [
        "# Report IA Fornitori — papernest.it",
        "",
        f"> Run: {meta['run_date']} · Export: {meta['export_version']} · "
        f"Generato dalla pipeline `work/entity/scripts/`",
        "",
        "## Riepilogo",
        "",
        f"- Fornitori: **{meta['n_fornitori']}**",
        f"- Nodi totali nel cluster: **{meta['n_nodes']}** "
        f"({meta['n_madri']} madri, {meta['n_sottopagine']} sottopagine)",
        f"- Orphan: **{meta['flag_counts']['orphan']}** · "
        f"Deep (>4 hop): **{meta['flag_counts']['deep']}** · "
        f"Detached: **{meta['flag_counts']['detached_from_madre']}** · "
        f"Unreachable: **{meta['flag_counts']['unreachable']}** · "
        f"No-madre: **{meta['flag_counts']['no_madre']}**",
        "",
        "### Distribuzione hop",
        "",
        "| Hop | Pagine |",
        "|---|---|",
    ]
    buckets = Counter(_hop_bucket(n["hop_depth"]) for n in nodes)
    for key in ["0", "1", "2", "3", "4", "5+", "null"]:
        if buckets.get(key):
            lines.append(f"| {key} | {buckets[key]} |")
    lines.append("")

    lines.append(_flag_section("Orphan — 0 link in entrata dal body", nodes, "orphan"))
    lines.append(_flag_section("Deep — hop_depth > 4 (viola target 3-4)", nodes, "deep"))
    lines.append(_flag_section("Detached — sottopagina non linkata dalla madre",
                               nodes, "detached_from_madre"))
    lines.append(_flag_section("Unreachable — il crawler non ci arriva via body",
                               nodes, "unreachable"))
    lines.append(_flag_section("No-madre — fornitore senza pagina madre", nodes, "no_madre"))

    lines.append("## Per fornitore")
    lines.append("")
    by_forn = {}
    for n in nodes:
        # fornitore=None → label "(cluster root)"; il `(` precede le lettere, quindi appare in cima all'ordinamento per fornitore.
        by_forn.setdefault(n["fornitore"] or "(cluster root)", []).append(n)
    for forn in sorted(by_forn):
        group = sorted(by_forn[forn], key=lambda x: (x["role"] != "madre", x["url"]))
        lines.append(f"### {forn}")
        lines.append("")
        lines.append("| URL | Role | Hop | Link in/out | Flag |")
        lines.append("|---|---|---|---|---|")
        for n in group:
            hop = _fmt_hop(n["hop_depth"])
            flags = ", ".join(n["flags"]) if n["flags"] else "—"
            lines.append(f"| {n['url']} | {n['role']} | {hop} "
                         f"| {n['links_in']}/{n['links_out']} | {flags} |")
        lines.append("")

    return "\n".join(lines)


def main():
    print("Step 04 — report")
    in_path = DATA_DIR / "fornitori_map.json"
    if not in_path.exists():
        print("ERRORE: data/fornitori_map.json mancante — riesegui lo step 03.", file=sys.stderr)
        sys.exit(1)
    fornitori_map = load_json(in_path)
    md = render_report(fornitori_map)
    REPORTS_DIR.mkdir(exist_ok=True)
    out = REPORTS_DIR / "fornitori_ia_report.md"
    out.write_text(md, encoding="utf-8")
    print(f"  -> {out}")


if __name__ == "__main__":
    main()
