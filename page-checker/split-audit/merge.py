#!/usr/bin/env python3
"""Merge finale split-audit: unisce findings_A (Ollama, 4 pillar) e findings_B
(Opus/Sonnet, fact-check) in un report.md unico, ricalcolando i conteggi.

Uso: python3 merge.py --dir <model-outdir> [--url <url>] [--date <YYYY-MM-DD>]
findings_B.md va scritto a mano nello Stage B (stesso template **[SEVERITA]** ...).
"""
import argparse
import pathlib
import re


def count_sev(text):
    c = len(re.findall(r"\*\*\[CRITICO\]\*\*", text))
    m = len(re.findall(r"\*\*\[MEDIO\]\*\*", text))
    b = len(re.findall(r"\*\*\[BASSO\]\*\*", text))
    return c, m, b


def verdict(c, m):
    if c > 0:
        return "Da revisionare ✗"
    if m > 0:
        return "Fix necessari ⚠"
    return "Pubblicabile ✓"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--url", default="")
    ap.add_argument("--date", default="")
    args = ap.parse_args()

    d = pathlib.Path(args.dir)
    fa = (d / "findings_A.md")
    fb = (d / "findings_B.md")
    a = fa.read_text(encoding="utf-8").strip() if fa.exists() else "_(Stage A mancante)_"
    b = fb.read_text(encoding="utf-8").strip() if fb.exists() else "_(Stage B / fact-check non ancora eseguito)_"

    # rimuovi righe di riepilogo intermedie dai due blocchi
    def strip_summary(t):
        return re.sub(r"\n?-{3,}\n\d+\s+critic[\s\S]*?Verdetto:.*", "", t).strip()

    a_clean, b_clean = strip_summary(a), strip_summary(b)
    ca, ma, ba = count_sev(a_clean)
    cb, mb, bb = count_sev(b_clean)
    C, M, B = ca + cb, ma + mb, ba + bb

    out = []
    out.append(f"# Page Checker (split-audit) — report unito\n")
    if args.url:
        out.append(f"**URL:** {args.url}  ")
    if args.date:
        out.append(f"\n**Data:** {args.date}  ")
    out.append(f"\n**Pipeline:** Stage A (Ollama, 4 pillar text-only) + Stage B (Opus/Sonnet, fact-check web)\n")
    out.append("\n---\n")
    out.append("\n## Findings — Fact-check (Stage B · Opus/Sonnet)\n\n" + b_clean + "\n")
    out.append("\n## Findings — Italiano / AI-Spam / Internal-link / Mobile (Stage A · Ollama)\n\n" + a_clean + "\n")
    out.append("\n---\n")
    out.append(f"\n`{C} critici | {M} medi | {B} bassi — Verdetto: {verdict(C, M)}`\n")

    (d / "report.md").write_text("".join(out), encoding="utf-8")
    print(f"merged → {d/'report.md'}  ({C}C/{M}M/{B}B)")


if __name__ == "__main__":
    main()
