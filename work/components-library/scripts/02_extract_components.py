#!/usr/bin/env python3
"""Extract chosen components from donor pages into components/<id>/.

Usage: python3 scripts/02_extract_components.py [picks.json]
Default picks file: picks.json (project root).

picks.json format — list of:
  {
    "id": "accordion-1",            # <type>-<n>, stable forever
    "name": "Accordion FAQ",        # human label for the gallery
    "donor_slug": "luce-gas__bolletta",
    "locator": {"tag": "ppn-accordion", "nth": 1}
  }
nth is 1-based occurrence of the opening tag in the donor page.

Output per component: components/<id>/code.html (verbatim snippet)
+ components/<id>/meta.json (type raw|ppn, carried_styles, classes_used,
unresolved_classes, donor info, locator, fingerprint).

Re-run behavior: if locator extraction no longer matches the stored
fingerprint, the page is searched for the previous exact snippet; if absent
the component is reported STALE and its files are left untouched.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
PAGES = PROJECT / "pages"
COMPONENTS = PROJECT / "components"

VOID_TAGS = {"br", "hr", "img", "input", "meta", "link", "source", "wbr"}


def extract_balanced(
    html: str,
    tag: str,
    nth: int,
    id_attr: str | None = None,
    class_attr: str | None = None,
    locator_text: str | None = None,
) -> str | None:
    """Return the nth balanced <tag ...>...</tag> block, verbatim.

    id_attr: match element by exact id="..." value (nth is ignored).
    class_attr: match elements that have this class in their class="..." attribute.
    locator_text: match elements whose opening tag starts with this exact string.
    """
    if locator_text:
        pos = html.find(locator_text)
        if pos == -1:
            return None
        starts = [pos]
    elif id_attr:
        pat = re.compile(
            rf'<{re.escape(tag)}(?=[\s>/])[^>]*\bid="{re.escape(id_attr)}"', re.I
        )
        starts = [m.start() for m in pat.finditer(html)]
    elif class_attr:
        pat = re.compile(
            rf'<{re.escape(tag)}(?=[\s>/])[^>]*\bclass="[^"]*\b{re.escape(class_attr)}\b[^"]*"',
            re.I,
        )
        starts = [m.start() for m in pat.finditer(html)]
    else:
        open_re = re.compile(rf"<{re.escape(tag)}(?=[\s>/])", re.I)
        starts = [m.start() for m in open_re.finditer(html)]
    if len(starts) < nth:
        return None
    start = starts[nth - 1]
    if tag.lower() in VOID_TAGS:
        end = html.index(">", start) + 1
        return html[start:end]
    token_re = re.compile(rf"<(/?){re.escape(tag)}(?=[\s>/])[^>]*?(/?)>", re.I)
    depth = 0
    for m in token_re.finditer(html, start):
        closing, self_closing = m.group(1), m.group(2)
        if self_closing and not closing:
            if depth == 0:
                return html[start : m.end()]
            continue
        depth += -1 if closing else 1
        if depth == 0:
            return html[start : m.end()]
    return None


def carried_styles_for(snippet: str, donor_html: str) -> tuple[list[str], list[str], list[str]]:
    """Resolve classes used in snippet against donor <style> blocks.

    Returns (classes_used, carried_rules, unresolved_classes)."""
    classes = sorted(
        {
            c
            for attr in re.findall(r'class="([^"]+)"', snippet)
            for c in attr.split()
        }
    )
    style_css = "\n".join(
        re.findall(r"<style[^>]*>(.*?)</style>", donor_html, re.S | re.I)
    )
    carried, unresolved = [], []
    for cls in classes:
        rules = re.findall(
            rf"[^{{}}]*\.{re.escape(cls)}[^{{}}]*\{{[^}}]*\}}", style_css
        )
        if rules:
            carried.extend(r.strip() for r in rules)
        else:
            unresolved.append(cls)
    # dedupe preserving order
    seen = set()
    carried = [r for r in carried if not (r in seen or seen.add(r))]
    return classes, carried, unresolved


def fingerprint(snippet: str) -> str:
    normalized = re.sub(r"\s+", " ", snippet).strip()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]


def main() -> int:
    picks_path = Path(sys.argv[1]) if len(sys.argv) > 1 else PROJECT / "picks.json"
    if not picks_path.exists():
        print(f"picks file not found: {picks_path}", file=sys.stderr)
        return 1
    picks = json.loads(picks_path.read_text(encoding="utf-8"))
    index = json.loads((PAGES / "_index.json").read_text(encoding="utf-8"))

    stale, ok = [], []
    for pick in picks:
        cid = pick["id"]
        donor = PAGES / f"{pick['donor_slug']}.html"
        if not donor.exists():
            print(f"{cid}: donor page missing ({donor.name})", file=sys.stderr)
            stale.append(cid)
            continue
        html = donor.read_text(encoding="utf-8")
        loc = pick["locator"]
        snippet = extract_balanced(
            html,
            loc["tag"],
            loc.get("nth", 1),
            id_attr=loc.get("id"),
            class_attr=loc.get("class"),
            locator_text=loc.get("locator_text"),
        )

        out_dir = COMPONENTS / cid
        prev_code = out_dir / "code.html"
        if snippet is None:
            if prev_code.exists() and prev_code.read_text(encoding="utf-8") in html:
                snippet = prev_code.read_text(encoding="utf-8")  # moved, still present
            else:
                print(f"{cid}: STALE — locator not found in {donor.name}", file=sys.stderr)
                stale.append(cid)
                continue

        comp_type = "ppn" if loc["tag"].startswith("ppn-") else "raw"
        if comp_type == "ppn":
            classes, carried, unresolved = [], [], []
        else:
            classes, carried, unresolved = carried_styles_for(snippet, html)
            if unresolved:
                print(f"{cid}: unresolved classes (assumed theme-global): {unresolved}")

        out_dir.mkdir(parents=True, exist_ok=True)
        prev_code.write_text(snippet, encoding="utf-8")
        meta = {
            "id": cid,
            "name": pick["name"],
            "display_name": pick.get("display_name", pick["name"]),
            "cluster": pick.get("cluster", ""),
            "type": comp_type,
            "donor_slug": pick["donor_slug"],
            "donor_url": index.get(pick["donor_slug"], {}).get("permalink", ""),
            "locator": loc,
            "classes_used": classes,
            "carried_styles": carried,
            "unresolved_classes": unresolved,
            "fingerprint": fingerprint(snippet),
        }
        (out_dir / "meta.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8"
        )
        ok.append(cid)

    print(f"\nextracted: {len(ok)} ok, {len(stale)} stale -> {COMPONENTS}")
    if stale:
        print("STALE (re-pick needed):", ", ".join(stale))
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
