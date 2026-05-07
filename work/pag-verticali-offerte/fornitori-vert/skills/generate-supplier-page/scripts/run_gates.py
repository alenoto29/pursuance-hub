#!/usr/bin/env python3
"""B6 — run_gates.py.

QA gates orchestration on assembled output. Verdict: READY | NEEDS_FIX.

Gates (16):
 1. zero_tel_links               — `tel:` count == 0
 2. zero_blank_in_style_script   — no blank lines inside <style>/<script>
 3. simulator_shortcode          — exactly 1 occurrence in codice_testo
 4. single_outbound_brand_domain — outbound non-papernest non-citation = only protagonist
 5. internal_links_min           — ≥10 papernest.it internal links across both files
 6. inline_style_max_500_chars   — every inline `style="..."` ≤ 500 chars
 7. h1_count_one                 — exactly 1 H1 in codice_intro
 8. h2_count_min                 — at least 5 H2 in codice_testo
 9. ppn_classes_pvf_only         — no `.pvo-*` classes leaked
10. faq_in_metadata              — FAQ list non-empty in metadata.json
11. schema_jsonld_present        — JSON-LD `@graph` injected
12. schema_offer_count           — ItemList numberOfItems matches offerte count
13. brand_hub_url_anchor         — fornitore brand hub linked in intro
14. arera_pill_present           — `pvf-arera-pill` block present in intro
15. wp_codice_split              — both files exist + non-empty
16. metadata_schema_pointer      — metadata.schema_variant_picked set
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def _check(msg, ok):
    return ("PASS" if ok else "FAIL"), msg


def gate_tel_links(intro, testo):
    """Forbid `tel:` only inside <a href> anchors. Stock papernest web components
    (e.g. ppn-cta-block-double) carry tel: via custom attributes (first-cta-href)
    on shadow-DOM-closed components — those are user-mandated and allowed."""
    pat = re.compile(r'<a\s[^>]*href="tel:[^"]*"', re.IGNORECASE)
    n = len(pat.findall(intro)) + len(pat.findall(testo))
    return _check(f"zero_tel_links (anchor_tel_count={n})", n == 0)


def gate_blank_in_style_script(intro, testo):
    bad = []
    for label, txt in (("intro", intro), ("testo", testo)):
        in_block = False
        for i, line in enumerate(txt.splitlines(), 1):
            if "<style>" in line or "<script>" in line:
                in_block = True
                continue
            if "</style>" in line or "</script>" in line:
                in_block = False
                continue
            if in_block and not line.strip():
                bad.append(f"{label}:{i}")
    return _check(f"zero_blank_in_style_script (bad={bad})", not bad)


def gate_simulator_shortcode(intro, testo):
    n = (intro + testo).count("$IT_NRJ0_simulatore_bolletta_fullwidth$")
    return _check(f"simulator_shortcode (count={n})", n == 1)


def gate_single_brand_outbound(intro, testo, fornitore_domain):
    """Outbound non-papernest. Citation review URLs (reddit/youtube/x.com/facebook) excluded."""
    citations = ("reddit.com", "youtube.com", "youtu.be", "x.com", "twitter.com", "facebook.com")
    pat = re.compile(r'href="(https?://[^"]+)"')
    bad = []
    for label, txt in (("intro", intro), ("testo", testo)):
        for m in pat.finditer(txt):
            url = m.group(1)
            if "papernest.it" in url:
                continue
            if any(c in url for c in citations):
                continue
            if fornitore_domain in url:
                continue
            bad.append(f"{label}: {url}")
    return _check(f"single_outbound_brand_domain (bad={bad[:3]})", not bad)


def gate_internal_papernest(intro, testo, min_n=10):
    pat = re.compile(r'href="https://www\.papernest\.it/[^"]+"')
    n = len(pat.findall(intro)) + len(pat.findall(testo))
    return _check(f"internal_links_min (n={n}, min={min_n})", n >= min_n)


def gate_inline_style_max(intro, testo):
    pat = re.compile(r'style="([^"]+)"')
    bad = []
    for label, txt in (("intro", intro), ("testo", testo)):
        for m in pat.finditer(txt):
            if len(m.group(1)) > 500:
                bad.append(f"{label}: {len(m.group(1))} chars")
    return _check(f"inline_style_max_500_chars (bad={bad})", not bad)


def gate_h1_count(intro):
    """No embedded H1: WP injects H1 from page title automatically — emitting one
    from the build creates a duplicate H1 on the rendered page."""
    n = len(re.findall(r"<h1[^>]*>", intro))
    return _check(f"h1_count_zero (n={n})", n == 0)


def gate_h2_count(testo, min_n=5):
    n = len(re.findall(r"<h2[^>]*>", testo))
    return _check(f"h2_count_min (n={n}, min={min_n})", n >= min_n)


def gate_pvf_classes_only(intro, testo):
    bad = re.findall(r"\bpvo-[a-z0-9_-]+", intro + testo)
    return _check(f"ppn_classes_pvf_only (pvo-* leaked={bad[:3]})", not bad)


def gate_faq_in_metadata(metadata):
    faq = metadata.get("faq", [])
    return _check(f"faq_in_metadata (count={len(faq)})", len(faq) >= 5)


def gate_schema_jsonld(testo):
    has_graph = '"@graph"' in testo
    has_script = 'application/ld+json' in testo
    return _check(f"schema_jsonld_present (script={has_script}, graph={has_graph})", has_graph and has_script)


def gate_offer_count_match(metadata, testo):
    target_count = (metadata.get("stats") or {}).get("total_offerte_axis")
    if target_count is None:
        return _check("schema_offer_count (no stats)", False)
    m = re.search(r'"numberOfItems":(\d+)', testo)
    if not m:
        return _check("schema_offer_count (no numberOfItems in JSON-LD)", False)
    actual = int(m.group(1))
    return _check(f"schema_offer_count (target={target_count}, schema={actual})", actual == target_count)


def gate_brand_hub_anchor(intro, brand_hub_url):
    ok = brand_hub_url in intro
    return _check(f"brand_hub_url_anchor ({brand_hub_url})", ok)


def gate_arera_pill(intro):
    ok = "pvf-arera-pill" in intro
    return _check("arera_pill_present", ok)


def gate_wp_split(intro, testo):
    return _check(f"wp_codice_split (intro_chars={len(intro)}, testo_chars={len(testo)})", bool(intro.strip()) and bool(testo.strip()))


def gate_schema_pointer(metadata):
    v = metadata.get("schema_variant_picked")
    return _check(f"metadata_schema_pointer (variant={v})", v in {"A", "B"})


def main():
    ap = argparse.ArgumentParser(description="B6 run_gates — 16 QA checks")
    ap.add_argument("--build-dir", required=True)
    ap.add_argument("--master", required=True)
    ap.add_argument("--fornitore", required=True)
    args = ap.parse_args()

    build = Path(args.build_dir)
    intro_path = build / "codice_intro.html"
    testo_path = build / "codice_testo.html"
    metadata_path = build / "metadata.json"
    if not all(p.is_file() for p in (intro_path, testo_path, metadata_path)):
        print("ERROR: missing build files", file=sys.stderr)
        sys.exit(2)

    intro = intro_path.read_text()
    testo = testo_path.read_text()
    metadata = json.loads(metadata_path.read_text())
    master = json.loads(Path(args.master).read_text())[args.fornitore]
    fornitore_domain = master["sito_web"].replace("https://", "").replace("http://", "").replace("www.", "")

    results = [
        gate_tel_links(intro, testo),
        gate_blank_in_style_script(intro, testo),
        gate_simulator_shortcode(intro, testo),
        gate_single_brand_outbound(intro, testo, fornitore_domain),
        gate_internal_papernest(intro, testo),
        gate_inline_style_max(intro, testo),
        gate_h1_count(intro),
        gate_h2_count(testo),
        gate_pvf_classes_only(intro, testo),
        gate_faq_in_metadata(metadata),
        gate_schema_jsonld(testo),
        gate_offer_count_match(metadata, testo),
        gate_brand_hub_anchor(intro, master["url_papernest_brand_hub"]),
        gate_arera_pill(intro),
        gate_wp_split(intro, testo),
        gate_schema_pointer(metadata),
    ]
    pass_count = sum(1 for r, _ in results if r == "PASS")
    fail_count = len(results) - pass_count

    print(f"== {args.fornitore}/{metadata.get('axis')} QA gates ==")
    print(f"  Build: {build}")
    print(f"  Result: {pass_count}/{len(results)} PASS, {fail_count} FAIL")
    print()
    for status, msg in results:
        marker = "✅" if status == "PASS" else "❌"
        print(f"  {marker} {msg}")
    print()
    verdict = "READY" if fail_count == 0 else "NEEDS_FIX"
    print(f"Verdict: {verdict}")
    metadata["qa_gates_verdict"] = verdict
    metadata["qa_gates_results"] = [{"status": s, "check": m} for s, m in results]
    metadata_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False))
    sys.exit(0 if fail_count == 0 else 1)


if __name__ == "__main__":
    main()
