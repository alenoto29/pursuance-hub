#!/usr/bin/env python3
"""Quick page-checker pillars 1+3 over all A2A builds.

Pillar 1: score_headings (H1 + H2s) → page_verdict + ai/spam aggregate
Pillar 3: compute_gulpease on body paragraphs

Output: markdown report to stdout + JSON to .audit/results.json
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Users/alessandro.noto/Desktop/pursuance-hub/work/seo/pag-verticali-offerte/fornitori-vert")
A2A = ROOT / "a2a"
SCRIPT_HEAD = "/Users/alessandro.noto/Desktop/pursuance-hub/work/seo/team-kit/skills/page-checker/scripts/score_headings.py"
SCRIPT_GULP = "/Users/alessandro.noto/Desktop/pursuance-hub/work/seo/team-kit/skills/page-checker/scripts/compute_gulpease.py"

AXES = ["luce", "gas", "prezzo-fisso", "prezzo-variabile"]

H2_RE = re.compile(r'<h2[^>]*>(.*?)</h2>', re.DOTALL)
TAG_RE = re.compile(r'<[^>]+>')
WS_RE = re.compile(r'\s+')
PARA_RE = re.compile(r'<p[^>]*>(.*?)</p>', re.DOTALL)


def strip_tags(s):
    return WS_RE.sub(' ', TAG_RE.sub(' ', s)).strip()


def extract_text_paragraphs(html):
    """Yield text-only content of each <p> tag."""
    for m in PARA_RE.finditer(html):
        t = strip_tags(m.group(1))
        if len(t) > 50:  # skip short/empty
            yield t


def score_headings(h1, h2s, primary_kw):
    payload = json.dumps({"h1": h1, "h2s": h2s, "primary_keyword": primary_kw})
    r = subprocess.run(["python3", SCRIPT_HEAD], input=payload, capture_output=True, text=True)
    if r.returncode != 0:
        return {"error": r.stderr}
    return json.loads(r.stdout)


def gulpease(text):
    r = subprocess.run(["python3", SCRIPT_GULP], input=text, capture_output=True, text=True)
    if r.returncode != 0:
        return None
    # script outputs just the score
    out = r.stdout.strip()
    try:
        # Could be plain number or "Gulpease: X"
        m = re.search(r'(\d+\.?\d*)', out)
        return float(m.group(1)) if m else None
    except Exception:
        return None


def audit_axis(axis):
    bdir = A2A / "builds" / axis
    intro = (bdir / "codice_intro.html").read_text(encoding="utf-8")
    testo = (bdir / "codice_testo.html").read_text(encoding="utf-8")
    meta = json.loads((bdir / "metadata.json").read_text())
    h1 = meta.get("h1", "")
    h2s = [strip_tags(m.group(1)) for m in H2_RE.finditer(testo)]
    primary = meta.get("primary_keyword", "")

    head = score_headings(h1, h2s, primary)
    # Zip back H2 text into results
    if "h2s" in head and isinstance(head["h2s"], list):
        for h2_res, h2_text in zip(head["h2s"], h2s):
            h2_res["text"] = h2_text
    if head.get("h1"):
        head["h1"]["text"] = h1

    paras = list(extract_text_paragraphs(intro + "\n" + testo))
    gulp_scores = []
    for p in paras[:10]:
        g = gulpease(p)
        if g is not None:
            gulp_scores.append(g)
    avg_gulp = sum(gulp_scores) / len(gulp_scores) if gulp_scores else None

    return {
        "axis": axis,
        "h1": h1,
        "n_h2": len(h2s),
        "primary_keyword": primary,
        "heading_score": head,
        "gulpease_n_paragraphs": len(gulp_scores),
        "gulpease_avg": round(avg_gulp, 1) if avg_gulp else None,
        "gulpease_min": round(min(gulp_scores), 1) if gulp_scores else None,
        "gulpease_max": round(max(gulp_scores), 1) if gulp_scores else None,
        "gulpease_in_range": (55 <= avg_gulp <= 70) if avg_gulp else None,
    }


def main():
    results = {}
    for axis in AXES:
        results[axis] = audit_axis(axis)

    # Markdown report
    print("# A2A Page-Checker Report (deterministic pillars 1+3)\n")
    print("| Axis | n_H2 | page_verdict | page_avg_ai | page_avg_spam | repeated_starter | Gulpease avg | range OK |")
    print("|---|---|---|---|---|---|---|---|")
    for axis, r in results.items():
        h = r.get("heading_score", {})
        verdict = h.get("page_verdict", "?")
        ai = h.get("page_avg_ai", "?")
        spam = h.get("page_avg_spam", "?")
        rep = "YES" if h.get("repeated_h2_starter") else "no"
        gulp = r.get("gulpease_avg") or "—"
        in_range = "✓" if r.get("gulpease_in_range") else ("✗" if r.get("gulpease_in_range") is False else "—")
        print(f"| {axis} | {r['n_h2']} | {verdict} | {ai} | {spam} | {rep} | {gulp} | {in_range} |")

    print("\n## Per-axis details\n")
    for axis, r in results.items():
        print(f"### {axis}\n")
        print(f"**H1**: {r['h1']}\n")
        h = r.get("heading_score", {})
        print(f"**Verdict**: {h.get('page_verdict')} | avg_ai={h.get('page_avg_ai')} | avg_spam={h.get('page_avg_spam')} | repeated_starter={h.get('repeated_h2_starter')}\n")
        if h.get("h1"):
            print(f"- H1: ai={h['h1']['ai_score']} spam={h['h1']['spam_score']} verdict={h['h1']['verdict']}")
            if h['h1'].get('flags'):
                print(f"    flags: {h['h1']['flags']}")
        for h2 in (h.get("h2s") or []):
            print(f"- H2: \"{h2.get('text','')[:80]}\" ai={h2['ai_score']} spam={h2['spam_score']} verdict={h2['verdict']}")
            if h2.get('flags'):
                print(f"    flags: {h2['flags']}")
        print(f"\n**Gulpease**: avg={r.get('gulpease_avg')} (min={r.get('gulpease_min')}, max={r.get('gulpease_max')}) — in range 55-70: {r.get('gulpease_in_range')}\n")
        print()

    # Save JSON
    out_json = A2A / ".audit" / "page_checker_results.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
