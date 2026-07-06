"""Step 02 — report markdown dei findings IA fornitori (v2).

Input:  data/fornitori_map_v2.json
Output: reports/fornitori_ia_report_v2.md
"""
import pathlib
import sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import load_json

ENTITY_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ENTITY_DIR / "data"
REPORTS_DIR = ENTITY_DIR / "reports"


def _flag_section(title, nodes, flag):
    rows = [n for n in nodes if flag in n["flags"]]
    lines = [f"## ⚠️ {title} ({len(rows)})", ""]
    if not rows:
        lines.append("_Nessuno._")
    else:
        lines.append("| URL | Fornitore | Hop | Tipo |")
        lines.append("|---|---|---|---|")
        for n in sorted(rows, key=lambda x: x["url"]):
            lines.append(f"| {n['url']} | {n['fornitore'] or '—'} | {n['hop']} "
                         f"| {n['tipo'] or '—'} |")
    lines.append("")
    return "\n".join(lines)


def render_report(fornitori_map):
    """Ritorna la stringa markdown del report."""
    meta = fornitori_map["meta"]
    nodes = fornitori_map["nodes"]
    fornitori = fornitori_map["fornitori"]

    lines = [
        "# Report IA Fornitori — papernest.it (v2)",
        "",
        f"> Run: {meta['run_date']} · Export: {meta['export_version']} · "
        f"Pipeline `work/seo/entity/scripts/`",
        "",
        "## Riepilogo",
        "",
        f"- Fornitori: **{meta['n_fornitori']}**",
        f"- Nodi nel cluster: **{meta['n_nodes']}** "
        f"({meta['n_madri']} madri, {meta['n_sottopagine']} sottopagine)",
        f"- Colori: verde **{meta['color_counts']['green']}** · "
        f"rosso **{meta['color_counts']['red']}**",
        f"- Flag: orphan **{meta['flag_counts']['orphan']}** · "
        f"deep **{meta['flag_counts']['deep']}** · "
        f"no-madre **{meta['flag_counts']['no_madre']}**",
        "",
        "### Distribuzione hop",
        "",
        "| Hop | Pagine |",
        "|---|---|",
    ]
    buckets = Counter(n["hop"] for n in nodes)
    for hop in sorted(buckets):
        lines.append(f"| {hop} | {buckets[hop]} |")
    lines.append("")

    red = [n for n in nodes if n["color"] == "red"]
    lines.append(f"## ⚠️ Sottopagine rosse — non linkate dalla madre ({len(red)})")
    lines.append("")
    if not red:
        lines.append("_Nessuna._")
    else:
        lines.append("| URL | Fornitore | Hop | Tipo |")
        lines.append("|---|---|---|---|")
        for n in sorted(red, key=lambda x: (x["fornitore"] or "", x["url"])):
            lines.append(f"| {n['url']} | {n['fornitore'] or '—'} | {n['hop']} "
                         f"| {n['tipo'] or '—'} |")
    lines.append("")

    lines.append(_flag_section("Orphan — 0 link in entrata", nodes, "orphan"))
    lines.append(_flag_section("Deep — hop > 3", nodes, "deep"))
    lines.append(_flag_section("No-madre — fornitore senza pagina madre", nodes, "no_madre"))

    lines.append("## Per fornitore")
    lines.append("")
    nodes_by_forn = {}
    for n in nodes:
        nodes_by_forn.setdefault(n["fornitore"] or "(cluster root)", []).append(n)
    health_by_forn = {f["fornitore"]: f for f in fornitori}
    for forn in sorted(nodes_by_forn):
        group = sorted(nodes_by_forn[forn], key=lambda x: (x["role"] != "madre", x["url"]))
        h = health_by_forn.get(forn)
        suffix = f" — salute sottoalbero: {h['n_red']}/{h['n_sottopagine']} rosse" if h else ""
        lines.append(f"### {forn}{suffix}")
        lines.append("")
        lines.append("| URL | Role | Hop | Tipo | Colore | Flag |")
        lines.append("|---|---|---|---|---|---|")
        for n in group:
            flags = ", ".join(n["flags"]) if n["flags"] else "—"
            lines.append(f"| {n['url']} | {n['role']} | {n['hop']} | {n['tipo'] or '—'} "
                         f"| {n['color']} | {flags} |")
        lines.append("")

    return "\n".join(lines)


def main():
    print("Step 02 — report")
    in_path = DATA_DIR / "fornitori_map_v2.json"
    if not in_path.exists():
        print("ERRORE: data/fornitori_map_v2.json mancante — riesegui lo step 01.",
              file=sys.stderr)
        sys.exit(1)
    fornitori_map = load_json(in_path)
    md = render_report(fornitori_map)
    REPORTS_DIR.mkdir(exist_ok=True)
    out = REPORTS_DIR / "fornitori_ia_report_v2.md"
    out.write_text(md, encoding="utf-8")
    print(f"  -> {out}")


if __name__ == "__main__":
    main()
