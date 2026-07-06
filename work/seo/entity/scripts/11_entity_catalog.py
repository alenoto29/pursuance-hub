"""
Step 2.1 — Entity Catalog v3
Input:  entity/data/fornitori_aliases_overrides.yaml
        entity/data/concetti_aliases.yaml
        entity/export/sf/2026-05-26/sf.db
Output: entity/data/entity_catalog_v3.json
"""
import json
import sqlite3
import yaml
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
SF_DB = BASE / "export/sf/2026-05-26/sf.db"
DATA = BASE / "data"
FORNITORI_YAML = DATA / "fornitori_aliases_overrides.yaml"
CONCETTI_YAML  = DATA / "concetti_aliases.yaml"
OUT = DATA / "entity_catalog_v3.json"
SNAPSHOT = "2026-05-26"
FORNITORE_BASE = "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/"


def title_case_slug(slug: str) -> str:
    return " ".join(w.capitalize() for w in slug.replace("-", " ").split())


def build_fornitori(yaml_data: dict, cur: sqlite3.Cursor) -> tuple[list, list]:
    """Returns (fornitori_list, warnings)."""
    fornitori = []
    warnings = []
    for slug, aliases in yaml_data.items():
        if not aliases:
            aliases = [title_case_slug(slug)]
        canonical_name = aliases[0]
        prefix = f"{FORNITORE_BASE}{slug}/"
        cur.execute(
            "SELECT url FROM pages WHERE url LIKE ? AND is_papernest=1 AND status_code=200 ORDER BY url",
            (prefix + "%",),
        )
        anchor_pages = [r[0] for r in cur.fetchall()]
        if not anchor_pages:
            warnings.append(f"FORNITORE no anchor_pages: {slug}")
        fornitori.append({
            "id": slug,
            "canonical_name": canonical_name,
            "aliases": aliases,
            "anchor_pages": anchor_pages,
        })
    return fornitori, warnings


def build_concetti(yaml_data: dict, cur: sqlite3.Cursor) -> tuple[list, list]:
    """Returns (concetti_list, warnings)."""
    concetti = []
    warnings = []
    for slug, aliases in yaml_data.items():
        if not aliases:
            aliases = [title_case_slug(slug)]
        canonical_name = title_case_slug(slug)
        # Try to find hub page: URL containing slug under papernest.it
        pattern = f"%/{slug}/%"
        cur.execute(
            "SELECT url FROM pages WHERE url LIKE ? AND is_papernest=1 AND status_code=200 ORDER BY LENGTH(url) ASC LIMIT 5",
            (pattern,),
        )
        anchor_pages = [r[0] for r in cur.fetchall()]
        # Fallback: exact /luce-gas/{slug}/
        if not anchor_pages:
            exact = f"https://www.papernest.it/luce-gas/{slug}/"
            cur.execute(
                "SELECT url FROM pages WHERE url=? AND is_papernest=1 AND status_code=200",
                (exact,),
            )
            row = cur.fetchone()
            if row:
                anchor_pages = [row[0]]
        if not anchor_pages:
            warnings.append(f"CONCETTO no anchor_pages: {slug}")
        concetti.append({
            "id": slug,
            "canonical_name": canonical_name,
            "aliases": aliases,
            "anchor_pages": anchor_pages,
        })
    return concetti, warnings


def main():
    fornitori_yaml = yaml.safe_load(FORNITORI_YAML.read_text(encoding="utf-8"))
    concetti_yaml  = yaml.safe_load(CONCETTI_YAML.read_text(encoding="utf-8"))

    conn = sqlite3.connect(SF_DB)
    cur = conn.cursor()

    fornitori, w_forn = build_fornitori(fornitori_yaml, cur)
    concetti, w_conc  = build_concetti(concetti_yaml, cur)
    conn.close()

    warnings = w_forn + w_conc
    if warnings:
        print(f"[WARN] {len(warnings)} entities without anchor_pages:")
        for w in warnings:
            print(f"  {w}")

    catalog = {
        "snapshot": SNAPSHOT,
        "fornitori": fornitori,
        "concetti": concetti,
        "meta": {
            "fornitori_count": len(fornitori),
            "concetti_count": len(concetti),
            "fornitori_no_anchor": len(w_forn),
            "concetti_no_anchor": len(w_conc),
        },
    }
    OUT.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Written: {OUT}")
    print(f"  fornitori_count:  {len(fornitori)}")
    print(f"  concetti_count:   {len(concetti)}")
    if w_forn:
        print(f"  WARN fornitori_no_anchor_pages: {len(w_forn)}")
    if w_conc:
        print(f"  WARN concetti_no_anchor_pages: {len(w_conc)}")


if __name__ == "__main__":
    main()
