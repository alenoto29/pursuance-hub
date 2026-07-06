#!/usr/bin/env python3
"""
Regenerate work/seo/internal-linking-database.md from SF crawl data.

Input:
  entity/export/sf/2026-05-26/sf.db
  work/seo/entity/data/sf/2026-05-26/linking_db_overrides.yaml

Output:
  work/seo/internal-linking-database.md (replaced; backup at .bak.2026-05-26)
  work/seo/entity/data/sf/2026-05-26/linking_db_diff.md
"""

import re
import sqlite3
import yaml
import shutil
from pathlib import Path

SNAPSHOT = "2026-05-26"
ROOT = Path(__file__).parent.parent.parent.parent  # pursuance-hub/
ENTITY_ROOT = ROOT / "work/seo/entity"
SF_DB = ENTITY_ROOT / f"export/sf/{SNAPSHOT}/sf.db"
OVERRIDES_YAML = ENTITY_ROOT / f"data/sf/{SNAPSHOT}/linking_db_overrides.yaml"
OUTPUT_MD = ROOT / "work/seo/internal-linking-database.md"
BAK_MD = ROOT / f"work/seo/internal-linking-database.md.bak.{SNAPSHOT}"
DIFF_MD = ENTITY_ROOT / f"data/sf/{SNAPSHOT}/linking_db_diff.md"

# (emoji, display_name, anchor_id) — first segment after /luce-gas/
CLUSTER_MAP = {
    "bolletta":                    ("💡", "Bolletta Luce & Gas",             "luce-gas-bolletta"),
    "business":                    ("🏢", "Business",                        "luce-gas-business"),
    "climatizzazione":             ("❄️",  "Climatizzazione",                 "luce-gas-climatizzazione"),
    "compara":                     ("🔍", "Comparazione Offerte",            "luce-gas-compara"),
    "condominio":                  ("🏠", "Condominio",                      "luce-gas-condominio"),
    "contatore":                   ("⚡", "Contatore",                       "luce-gas-contatore"),
    "cucina-induzione":            ("🍳", "Cucina a Induzione",              "luce-gas-cucina-induzione"),
    "distributori":                ("🏭", "Distributori",                    "luce-gas-distributori"),
    "elettrodomestici":            ("🔌", "Elettrodomestici",                "luce-gas-elettrodomestici"),
    "fornitori-energia-elettrica": ("🏪", "Fornitori Energia Elettrica",     "luce-gas-fornitori-energia-elettrica"),
    "gestori-luce-gas":            ("👥", "Gestori Luce & Gas",              "luce-gas-gestori-luce-gas"),
    "guida":                       ("📖", "Guide",                           "luce-gas-guida"),
    "mercato-energetico":          ("📊", "Mercato Energetico",              "luce-gas-mercato-energetico"),
    "operazioni":                  ("🔧", "Operazioni",                      "luce-gas-operazioni"),
    "riscaldamento":               ("🔥", "Riscaldamento",                   "luce-gas-riscaldamento"),
    "trasloco":                    ("📦", "Trasloco",                        "luce-gas-trasloco"),
}
HOMEPAGE_CLUSTER = ("🏠", "Homepage / Pagine generali", "homepage")

GENERIC_ANCHORS = {
    "clicca qui", "qui", "leggi di più", "scopri di più", "link",
    "papernest", "papernest.it", "papernest.it/",
}


def get_cluster(url: str) -> tuple:
    if "/luce-gas/" in url:
        path = url.split("papernest.it")[1]
        parts = [p for p in path.split("/") if p]
        # parts[0] = 'luce-gas', parts[1] = cluster segment
        if len(parts) >= 2:
            seg = parts[1]
            if seg in CLUSTER_MAP:
                return CLUSTER_MAP[seg]
            # New cluster not in map: generate dynamically
            name = seg.replace("-", " ").title()
            return ("📁", name, f"luce-gas-{seg}")
    return HOMEPAGE_CLUSTER


def load_overrides(path: Path) -> tuple:
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    overrides = data.get("overrides") or {}
    exclusions = set(data.get("exclusions") or [])
    return overrides, exclusions


def build_entries(db_path: Path, overrides: dict, exclusions: set) -> list:
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.execute("""
        SELECT url, title, h1
        FROM pages
        WHERE is_papernest=1 AND status_code=200 AND indexability='Indexable'
        ORDER BY url
    """)
    pages = cur.fetchall()

    entries = []
    for url, title, h1 in pages:
        if url in exclusions:
            continue

        if url in overrides:
            anchors = list(overrides[url].get("preferred_anchors", []))
        else:
            cur.execute("""
                SELECT anchor, COUNT(*) AS uses
                FROM inlinks
                WHERE target=? AND follow=1
                GROUP BY anchor
                ORDER BY uses DESC
                LIMIT 20
            """, (url,))
            real_anchors = [
                row[0] for row in cur.fetchall()
                if row[0] and row[0].strip()
                and row[0].strip().lower() not in GENERIC_ANCHORS
            ]
            combined = []
            if title and title.strip():
                combined.append(title.strip())
            if h1 and h1.strip() and h1.strip().lower() != (title or "").strip().lower():
                combined.append(h1.strip())
            for a in real_anchors[:3]:
                if a.strip() not in combined:
                    combined.append(a.strip())
            seen_lower = set()
            deduped = []
            for a in combined:
                if a.lower() not in seen_lower:
                    seen_lower.add(a.lower())
                    deduped.append(a)
            anchors = deduped[:6]

        entries.append({
            "url": url,
            "title": title or "",
            "anchors": anchors,
            "cluster": get_cluster(url),
        })

    con.close()
    # Sort: cluster display_name, then URL; Homepage always last
    entries.sort(key=lambda e: (
        "zzz" if e["cluster"][2] == "homepage" else e["cluster"][1],
        e["url"],
    ))
    return entries


def render_md(entries: list, snapshot: str) -> str:
    clusters: dict = {}
    cluster_meta: dict = {}

    for e in entries:
        cid = e["cluster"][2]
        if cid not in clusters:
            clusters[cid] = []
            cluster_meta[cid] = e["cluster"]
        clusters[cid].append(e)

    total = len(entries)
    sorted_cids = sorted(
        cluster_meta.keys(),
        key=lambda cid: ("zzz" if cid == "homepage" else cluster_meta[cid][1]),
    )

    lines = [
        "# 🔗 Database Internal Linking — Papernest.it",
        "",
        f"> **Ultimo aggiornamento:** {snapshot} (auto-generato da SF crawl)  ",
        f"> **Totale pagine indicizzate:** {total}  ",
        ">",
        "> Usa questo file come riferimento per scegliere link e anchor text coerenti con il contenuto",
        "> della pagina di destinazione. Per ogni URL trovi fino a 6 anchor text suggeriti,",
        "> estratti da titolo, heading e parole chiave del contenuto reale della pagina.",
        "",
        "---",
        "",
        "## 📑 Indice per categoria",
        "",
    ]

    for cid in sorted_cids:
        emoji, name, anchor = cluster_meta[cid]
        count = len(clusters[cid])
        lines.append(f"- [{emoji} {name}](#{anchor}) — {count} pagine")

    lines += ["", "---"]

    for cid in sorted_cids:
        emoji, name, _ = cluster_meta[cid]
        lines += ["", f"## {emoji} {name}", ""]
        for e in clusters[cid]:
            title_display = e["title"] if e["title"] else e["url"]
            lines.append(f"### {title_display}")
            lines.append(f"**URL:** `{e['url']}`")
            lines.append("")
            lines.append("**Anchor text consigliati:**")
            for a in e["anchors"]:
                lines.append(f"- `{a}`")
            lines.append("")

    lines += [
        "---",
        "",
        f"*Generato da `entity/scripts/08_regen_linking_db.py`. "
        f"Override editoriali in `entity/data/sf/{snapshot}/linking_db_overrides.yaml`. "
        "NON editare a mano questo file.*",
        "",
    ]
    return "\n".join(lines)


def parse_old_md(path: Path) -> dict:
    """Returns {url: [anchors]}."""
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    url_re = re.compile(r"\*\*URL:\*\*\s*`(.+?)`")
    anchor_re = re.compile(r"^- `(.+?)`")
    result = {}
    current_url = None
    in_anchors = False
    for line in text.splitlines():
        m = url_re.search(line)
        if m:
            current_url = m.group(1).strip()
            result[current_url] = []
            in_anchors = False
        elif "**Anchor text consigliati:**" in line:
            in_anchors = True
        elif in_anchors and current_url:
            m2 = anchor_re.match(line.strip())
            if m2:
                result[current_url].append(m2.group(1))
            elif line.strip() == "" or line.startswith("#") or line.startswith("**"):
                in_anchors = False
    return result


def build_diff(old: dict, new: dict, snapshot: str) -> str:
    old_urls = set(old.keys())
    new_urls = set(new.keys())
    added = sorted(new_urls - old_urls)
    removed = sorted(old_urls - new_urls)
    changed = [
        (url, old[url], new[url])
        for url in sorted(old_urls & new_urls)
        if old[url] != new[url]
    ]

    lines = [
        f"# Linking DB Diff — {snapshot}",
        "",
        f"**+{len(added)} aggiunti  −{len(removed)} rimossi  ~{len(changed)} anchor cambiati**",
        "",
        "---",
        "",
        "## ➕ URL aggiunti",
        "",
    ]
    lines += [f"- `{u}`" for u in added] if added else ["_nessuno_"]
    lines += ["", "## ➖ URL rimossi", ""]
    lines += [f"- `{u}`" for u in removed] if removed else ["_nessuno_"]
    lines += ["", "## ~ Anchor cambiati", ""]
    if changed:
        for url, old_a, new_a in changed[:100]:
            lines.append(f"### `{url}`")
            lines.append("**Prima:**")
            lines += [f"- `{a}`" for a in old_a]
            lines.append("**Dopo:**")
            lines += [f"- `{a}`" for a in new_a]
            lines.append("")
    else:
        lines.append("_nessuno_")
    return "\n".join(lines)


def main():
    print(f"[08_regen] overrides: {OVERRIDES_YAML}")
    overrides, exclusions = load_overrides(OVERRIDES_YAML)
    print(f"[08_regen] overrides={len(overrides)}, exclusions={len(exclusions)}")

    print("[08_regen] parsing old MD...")
    old_data = parse_old_md(OUTPUT_MD)
    print(f"[08_regen] old entries: {len(old_data)}")

    print(f"[08_regen] building entries from {SF_DB}")
    entries = build_entries(SF_DB, overrides, exclusions)
    print(f"[08_regen] new entries: {len(entries)}")

    if OUTPUT_MD.exists():
        shutil.copy2(OUTPUT_MD, BAK_MD)
        print(f"[08_regen] backup: {BAK_MD}")

    new_md = render_md(entries, SNAPSHOT)
    OUTPUT_MD.write_text(new_md, encoding="utf-8")
    print(f"[08_regen] written: {OUTPUT_MD}")

    new_data = {e["url"]: e["anchors"] for e in entries}
    diff_text = build_diff(old_data, new_data, SNAPSHOT)
    DIFF_MD.parent.mkdir(parents=True, exist_ok=True)
    DIFF_MD.write_text(diff_text, encoding="utf-8")
    print(f"[08_regen] diff: {DIFF_MD}")

    # Acceptance checks
    assert BAK_MD.exists(), f"backup missing: {BAK_MD}"
    new_text = OUTPUT_MD.read_text(encoding="utf-8")
    assert SNAPSHOT in new_text, "header date missing"
    assert "auto-generato" in new_text, "auto-generated marker missing"
    assert DIFF_MD.exists(), f"diff missing: {DIFF_MD}"
    print(f"[08_regen] ✓ acceptance passed. new entries: {len(entries)}")


if __name__ == "__main__":
    main()
