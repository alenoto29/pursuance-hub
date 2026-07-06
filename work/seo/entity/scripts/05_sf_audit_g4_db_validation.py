"""
G4: Validate internal-linking-database.md URLs against SF crawl.

Usage: python3 scripts/05_sf_audit_g4_db_validation.py
Reads: entity/export/sf/2026-05-26/sf.db
       work/seo/internal-linking-database.md
Writes: entity/data/sf/2026-05-26/g4_db_validation.json
        entity/data/sf/2026-05-26/g4_db_validation_report.md
"""
import json
import sqlite3
import sys
from pathlib import Path

from _sf_lib import canonicalize

SNAPSHOT = "2026-05-26"
REPO_ROOT = Path(__file__).resolve().parents[3]          # pursuance-hub/
ENTITY_ROOT = REPO_ROOT / "work/seo/entity"
DB_PATH = ENTITY_ROOT / "export/sf" / SNAPSHOT / "sf.db"
LINKING_DB_PATH = REPO_ROOT / "work/seo/internal-linking-database.md"
OUT_DIR = ENTITY_ROOT / "data/sf" / SNAPSHOT
OUT_JSON = OUT_DIR / "g4_db_validation.json"
OUT_MD = OUT_DIR / "g4_db_validation_report.md"

_IL_PATH = str(REPO_ROOT / "work/seo/skills/internal-linking")
if _IL_PATH not in sys.path:
    sys.path.insert(0, _IL_PATH)
from query import load as _il_load


def parse_linking_db(path):
    # Delegate to shared module; returns already-canonicalized URL keys.
    db = _il_load()
    return list(db.keys())


def classify(status_code, inlink_count_sf):
    if status_code is None:
        return "missing_from_sf"
    if status_code == 200:
        return "exists_and_200"
    if status_code in (301, 302, 307, 308):
        return "exists_but_redirect"
    if status_code == 404:
        return "exists_but_404"
    return "exists_and_200"  # treat other 2xx as 200


def main():
    if not DB_PATH.exists():
        print(f"ERROR: sf.db not found at {DB_PATH}", file=sys.stderr)
        sys.exit(1)
    if not LINKING_DB_PATH.exists():
        print(f"ERROR: linking DB not found at {LINKING_DB_PATH}", file=sys.stderr)
        sys.exit(1)

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    raw_urls = parse_linking_db(LINKING_DB_PATH)
    db_urls = [canonicalize(u) for u in raw_urls]
    db_total = len(db_urls)
    print(f"Parsed {db_total} URLs from linking DB")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    summary = {
        "exists_and_200": 0,
        "exists_but_redirect": 0,
        "exists_but_404": 0,
        "missing_from_sf": 0,
        "orphan_in_sf": 0,
    }
    issues = []

    for url in db_urls:
        row = cur.execute(
            "SELECT status_code FROM pages WHERE url = ? AND is_papernest = 1",
            (url,),
        ).fetchone()
        status_code = row[0] if row else None

        inlink_count = cur.execute(
            "SELECT COUNT(DISTINCT source) FROM inlinks WHERE target = ?",
            (url,),
        ).fetchone()[0]

        cat = classify(status_code, inlink_count)
        summary[cat] += 1

        issue_entry = None
        if cat == "missing_from_sf":
            issue_entry = {"url": url, "issue": "missing_from_sf"}
        elif cat == "exists_but_redirect":
            issue_entry = {"url": url, "issue": "redirect", "status_code": status_code}
        elif cat == "exists_but_404":
            issue_entry = {"url": url, "issue": "404"}

        if issue_entry:
            issues.append(issue_entry)

        # Orphan check (only for pages that exist in SF with 200)
        if cat == "exists_and_200" and inlink_count == 0:
            summary["orphan_in_sf"] += 1
            issues.append({"url": url, "issue": "orphan", "inlink_count_sf": 0})

    conn.close()

    result = {
        "snapshot": SNAPSHOT,
        "db_total": db_total,
        "summary": summary,
        "issues": issues,
    }

    OUT_JSON.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    # Build report MD
    lines = [
        f"# G4: DB Validation Report — {SNAPSHOT}",
        "",
        f"**Linking DB total**: {db_total} URL",
        "",
        "## Summary",
        "",
        "| Categoria | Count |",
        "|---|---|",
        f"| exists_and_200 | {summary['exists_and_200']} |",
        f"| exists_but_redirect | {summary['exists_but_redirect']} |",
        f"| exists_but_404 | {summary['exists_but_404']} |",
        f"| missing_from_sf | {summary['missing_from_sf']} |",
        f"| orphan_in_sf (subset di exists_and_200) | {summary['orphan_in_sf']} |",
        "",
        "**Check**: exists_and_200 + exists_but_redirect + exists_but_404 + missing_from_sf"
        f" = {summary['exists_and_200'] + summary['exists_but_redirect'] + summary['exists_but_404'] + summary['missing_from_sf']} / {db_total}",
        "",
    ]

    def issues_section(title, issue_type, top_n=20):
        filtered = [i for i in issues if i.get("issue") == issue_type]
        block = [f"## {title} ({len(filtered)} totali)", ""]
        if not filtered:
            block += ["_Nessuna_", ""]
            return block
        block += ["| URL | Dettaglio |", "|---|---|"]
        for i in filtered[:top_n]:
            detail = i.get("status_code", i.get("inlink_count_sf", ""))
            block.append(f"| `{i['url']}` | {detail} |")
        if len(filtered) > top_n:
            block.append(f"| _... e altri {len(filtered) - top_n}_ | |")
        block.append("")
        return block

    lines += issues_section("Missing from SF", "missing_from_sf")
    lines += issues_section("Redirect", "redirect")
    lines += issues_section("404", "404")
    lines += issues_section("Orphan (0 inlink interni)", "orphan")

    OUT_MD.write_text("\n".join(lines), encoding="utf-8")

    # Acceptance test
    total_check = (
        summary["exists_and_200"]
        + summary["exists_but_redirect"]
        + summary["exists_but_404"]
        + summary["missing_from_sf"]
    )
    assert total_check == db_total, f"Acceptance fail: {total_check} != {db_total}"

    print(f"JSON: {OUT_JSON}")
    print(f"MD:   {OUT_MD}")
    print(f"Summary: {summary}")
    print("Acceptance test passed.")


if __name__ == "__main__":
    main()
