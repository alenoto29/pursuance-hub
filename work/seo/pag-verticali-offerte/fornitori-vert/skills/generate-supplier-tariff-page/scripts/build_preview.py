#!/usr/bin/env python3
"""Generate preview.html by stitching codice_intro + codice_testo into a
single page with WP placeholders stripped (visual check only)."""
from __future__ import annotations

import argparse
import re
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build-dir", required=True)
    args = ap.parse_args()

    bd = Path(args.build_dir)
    intro = (bd / "codice_intro.html").read_text(encoding="utf-8")
    testo = (bd / "codice_testo.html").read_text(encoding="utf-8")

    # Strip WP placeholders for clean preview
    placeholders = [
        r"\$IT_today_date\$", r"\$IT_NRJ0_no_foto_menu_mobile\$",
        r"\$IT_NRJ0_simulatore_bolletta_fullwidth\$", r"\$IT_NRJ_CTA_fullwidth_general_nrj0\$",
        r"\$IT_AI_disclaimer\$", r"\$IT_NRJ_BOX_Orari_Apertura\$",
        r"\$IT_CTA_Stars\$", r"\$IT_CTA_Info_Hover_Text\$", r"\$IT_CTA_Testo\$",
    ]
    body = intro + "\n<hr>\n" + testo
    for p in placeholders:
        body = re.sub(p, '<!-- WP placeholder -->', body)
    # Mock ppn-cta-block-double rendering (just label)
    body = re.sub(r'<ppn-cta-block-double[^>]*>.*?</ppn-cta-block-double>',
                  '<div style="padding:14px;background:#5a52ff;color:#fff;border-radius:8px;text-align:center;margin:14px 0">[ppn-cta-block-double Papernest CTA]</div>',
                  body, flags=re.DOTALL)

    html = f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Preview — {bd.parent.name}/{bd.name}</title>
<style>
body{{font-family:-apple-system,sans-serif;max-width:900px;margin:24px auto;padding:0 16px;color:#212430}}
hr{{margin:32px 0;border:0;border-top:2px dashed #cbd5e1}}
</style>
</head>
<body>
{body}
</body>
</html>
"""
    out = bd / "preview.html"
    out.write_text(html, encoding="utf-8")
    print(f"Preview: {out}")


if __name__ == "__main__":
    main()
