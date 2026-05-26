"""
G3: Anchor drift — compare real inlink anchors vs prescribed anchors from linking DB.

Usage: python3 scripts/07_sf_audit_g3_anchor_drift.py
Reads: entity/export/sf/2026-05-26/sf.db
       work/internal-linking-database.md
Writes: entity/data/sf/2026-05-26/g3_anchor_drift.json
        entity/data/sf/2026-05-26/g3_anchor_drift_report.md
"""
import json
import re
import sqlite3
from pathlib import Path

from _sf_lib import canonicalize

SNAPSHOT = "2026-05-26"
REPO_ROOT = Path(__file__).resolve().parents[3]
ENTITY_ROOT = REPO_ROOT / "work/entity"
DB_PATH = ENTITY_ROOT / "export/sf" / SNAPSHOT / "sf.db"
LINKING_DB_PATH = REPO_ROOT / "work/internal-linking-database.md"
OUT_DIR = ENTITY_ROOT / "data/sf" / SNAPSHOT
OUT_JSON = OUT_DIR / "g3_anchor_drift.json"
OUT_MD = OUT_DIR / "g3_anchor_drift_report.md"

GENERIC_ANCHORS = {
    "clicca qui", "qui", "leggi di più", "scopri di più",
    "link", "papernest", "papernest.it", "papernest.it/",
}

URL_RE = re.compile(r'^\*\*URL:\*\*\s*`(.+?)`')
ANCHOR_ITEM_RE = re.compile(r'^-\s*`?(.+?)`?\s*$')


def parse_linking_db(path):
    result = {}
    current_url = None
    in_anchors = False
    for line in path.read_text(encoding="utf-8").splitlines():
        m_url = URL_RE.match(line)
        if m_url:
            current_url = canonicalize(m_url.group(1).strip())
            in_anchors = False
            result[current_url] = []
            continue
        if line.strip() == "**Anchor text consigliati:**":
            in_anchors = True
            continue
        if in_anchors:
            m_a = ANCHOR_ITEM_RE.match(line)
            if m_a and current_url is not None:
                result[current_url].append(m_a.group(1).strip())
            elif line.strip() == "" or line.startswith("#") or line.startswith("**"):
                in_anchors = False
    return result


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    prescribed_map = parse_linking_db(LINKING_DB_PATH)
    print(f"Parsed {len(prescribed_map)} URLs from linking DB")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    high_drift = []
    analyzed = 0

    for target_url, prescribed in prescribed_map.items():
        rows = cur.execute(
            """
            SELECT anchor, COUNT(*) AS uses
            FROM inlinks
            WHERE target = ? AND follow = 1
              AND source LIKE 'https://www.papernest.it/%'
            GROUP BY anchor
            ORDER BY uses DESC
            """,
            (target_url,),
        ).fetchall()

        if not rows:
            continue
        analyzed += 1

        total_inlinks = sum(r[1] for r in rows)
        prescribed_set = {a.lower().strip() for a in prescribed}

        offending_uses = sum(
            uses for anchor, uses in rows
            if (anchor or "").lower().strip() not in prescribed_set
        )
        drift_score = offending_uses / total_inlinks if total_inlinks else 0.0

        # Top offending anchor (most used NOT in prescribed set)
        top_offending = None
        for anchor, _ in rows:
            norm = (anchor or "").lower().strip()
            if norm not in prescribed_set:
                top_offending = norm
                break

        is_generic = top_offending in GENERIC_ANCHORS if top_offending else False

        if drift_score >= 0.5 and total_inlinks >= 5:
            high_drift.append({
                "target": target_url,
                "total_inlinks": total_inlinks,
                "drift_score": round(drift_score, 4),
                "top_offending_anchor": top_offending,
                "is_generic": is_generic,
                "prescribed": prescribed,
                "actual_top5": [[r[0], r[1]] for r in rows[:5]],
            })

    conn.close()

    # Sort by volume × severity desc
    high_drift.sort(key=lambda x: x["total_inlinks"] * x["drift_score"], reverse=True)

    result = {
        "snapshot": SNAPSHOT,
        "analyzed_targets": analyzed,
        "high_drift": high_drift,
    }

    OUT_JSON.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    # Build report
    lines = [
        f"# G3: Anchor Drift Report — {SNAPSHOT}",
        "",
        f"**Analyzed targets**: {analyzed} (URL con almeno 1 inlink reale)",
        f"**High drift** (drift >= 0.5 AND inlinks >= 5): {len(high_drift)}",
        "",
        "## High Drift — sorted by volume × severity",
        "",
        "| Target | Total inlinks | Drift score | Top offending anchor | Generic? |",
        "|---|---|---|---|---|",
    ]

    for entry in high_drift[:20]:
        lines.append(
            f"| `{entry['target']}` | {entry['total_inlinks']} "
            f"| {entry['drift_score']:.2f} "
            f"| `{entry['top_offending_anchor']}` "
            f"| {'yes' if entry['is_generic'] else 'no'} |"
        )

    if len(high_drift) > 20:
        lines.append(f"| _... e altri {len(high_drift) - 20}_ | | | | |")

    lines += ["", "## Detail — top 10 high drift", ""]
    for entry in high_drift[:10]:
        lines += [
            f"### `{entry['target']}`",
            "",
            f"- **Total inlinks**: {entry['total_inlinks']}",
            f"- **Drift score**: {entry['drift_score']:.2%}",
            f"- **Top offending**: `{entry['top_offending_anchor']}` (generic: {entry['is_generic']})",
            f"- **Prescribed**: {', '.join(f'`{a}`' for a in entry['prescribed'][:3])}{'...' if len(entry['prescribed']) > 3 else ''}",
            f"- **Actual top 5**: {', '.join(f'`{a}` ({n})' for a, n in entry['actual_top5'])}",
            "",
        ]

    OUT_MD.write_text("\n".join(lines), encoding="utf-8")

    print(f"Analyzed: {analyzed}")
    print(f"High drift: {len(high_drift)}")
    print(f"JSON: {OUT_JSON}")
    print(f"MD:   {OUT_MD}")
    print("Done.")


if __name__ == "__main__":
    main()
