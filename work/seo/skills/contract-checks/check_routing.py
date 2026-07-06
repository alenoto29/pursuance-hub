"""Contract check: personal/skills/ROUTING.md — skill routing table.

Parses the routing table and verifies every path referenced (first backtick
group in the Path column) exists on disk. Rows flagged with the warning
emoji are skipped (marked as not-yet-in-repo). Run before relying on the
routing table for skill dispatch.

Exit 0 = OK, exit 1 = FAIL.
"""
import os
import re
import sys

HERE = os.path.dirname(__file__)
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ROUTING_PATH = os.path.join(REPO_ROOT, "personal", "skills", "ROUTING.md")


def parse_routes(content: str):
    """Yield (route_id, primary_path, extra_paths) for each real row.

    primary_path is the first backtick-quoted path in the Path column.
    extra_paths are additional backtick-quoted references in the same cell.
    Returns ("__SKIP__", reason) for rows that should be skipped.
    """
    routes = []
    for line in content.split("\n"):
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.split("|")[1:-1]]
        if len(cells) < 4:
            continue
        # Header row
        if cells[0] == "#":
            continue
        # Separator row (|---|---|...)
        if re.match(r"^-+$", cells[0]):
            continue
        # Non-numeric route id (e.g. not a real row)
        if not re.match(r"^\d+[a-z]?$", cells[0]):
            continue

        route_id = cells[0]
        path_cell = cells[3]

        if "⚠️" in path_cell or "non ancora nel repo" in path_cell:
            routes.append((route_id, "__SKIP__", "not-yet-in-repo"))
            continue

        paths_in_cell = re.findall(r"`([^`]+)`", path_cell)
        if not paths_in_cell:
            routes.append((route_id, "__NO_PATH__", path_cell[:60]))
            continue

        primary = paths_in_cell[0]
        extras = paths_in_cell[1:]
        routes.append((route_id, primary, extras))

    return routes


def looks_like_path(tok: str) -> bool:
    """True if tok is plausibly a filesystem path, not a CLI name/command/placeholder.

    Rejects: placeholders (<TOPIC>/brief.md), npm packages (@fission-ai/openspec),
    slash-commands (/opsx:*), and bare words (xy, init, report-writer, draft1.docx).
    """
    if "<" in tok or ">" in tok:
        return False
    if tok.startswith("@"):
        return False
    if ":" in tok:
        return False
    if "/" not in tok:
        return False
    return True


def verify_path(path: str) -> str | None:
    """Return None if OK, error message otherwise."""
    expanded = os.path.expanduser(path)
    full = expanded if os.path.isabs(expanded) else os.path.join(REPO_ROOT, expanded)
    if not os.path.exists(full):
        return f"does not exist: {path}"
    if path.endswith(".md"):
        try:
            with open(full, encoding="utf-8") as f:
                head = f.read(200)
            if not head.strip():
                return f"empty file: {path}"
        except Exception as e:
            return f"unreadable: {path} ({e})"
    return None


def check():
    if not os.path.exists(ROUTING_PATH):
        print(f"FAIL — ROUTING.md not found at {ROUTING_PATH}")
        return False

    with open(ROUTING_PATH, encoding="utf-8") as f:
        content = f.read()

    routes = parse_routes(content)
    if not routes:
        print("FAIL — no routes parsed from ROUTING.md")
        return False

    errors = []
    skipped = []
    ok_count = 0

    for route_id, primary, extras in routes:
        if primary == "__SKIP__":
            skipped.append(f"  SKIP route {route_id} ({extras})")
            continue
        if primary == "__NO_PATH__":
            skipped.append(f"  SKIP route {route_id} (no concrete path in cell)")
            continue

        err = verify_path(primary)
        if err:
            errors.append(f"  FAIL route {route_id}: {err}")
            continue

        for extra in extras:
            if not looks_like_path(extra):
                continue  # CLI name / command / placeholder, not a real path
            err = verify_path(extra)
            if err:
                errors.append(f"  FAIL route {route_id} (secondary ref): {err}")

        ok_count += 1

    for s in skipped:
        print(s)

    if errors:
        for e in errors:
            print(e)
        print(f"\nFAIL — {len(errors)} broken reference(s), {ok_count} routes ok, {len(skipped)} skipped")
        return False

    print(f"OK — {ok_count} routes valid, {len(skipped)} skipped")
    return True


if __name__ == "__main__":
    sys.exit(0 if check() else 1)
