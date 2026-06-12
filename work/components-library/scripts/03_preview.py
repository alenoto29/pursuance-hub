#!/usr/bin/env python3
"""Generate preview.html: all extracted components on one page for visual check.

raw components render inline (styles travel with markup).
ppn components are theme-rendered -> shown as code + donor link (screenshot from live page).
"""
import html
import json
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
COMPONENTS = PROJECT / "components"
OUT = PROJECT / "preview.html"


def main() -> None:
    cards = []
    for meta_path in sorted(COMPONENTS.glob("*/meta.json")):
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        code = (meta_path.parent / "code.html").read_text(encoding="utf-8")
        photo = meta_path.parent / "photo.png"
        photo_badge = (
            '<span class="badge ok">photo ✓</span>'
            if photo.exists()
            else '<span class="badge miss">photo missing</span>'
        )
        if meta["type"] == "raw":
            body = f'<div class="render">{code}</div>'
        else:
            body = (
                '<p class="note">ppn — renders only on live page. '
                f'Screenshot from <a href="{meta["donor_url"]}" target="_blank">donor page</a>.</p>'
            )
        cards.append(f"""
<section class="card">
  <h2>{meta["id"]} <small>{html.escape(meta["name"])}</small> {photo_badge}</h2>
  <p><a href="{meta["donor_url"]}" target="_blank">{meta["donor_url"]}</a></p>
  {body}
  <details><summary>code ({len(code)} chars)</summary><pre>{html.escape(code)}</pre></details>
</section>""")

    OUT.write_text(f"""<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8">
<title>Components preview — verifica visiva</title>
<style>
body {{ font-family: -apple-system, sans-serif; max-width: 960px; margin: 2rem auto; padding: 0 1rem; }}
.card {{ border: 1px solid #ddd; border-radius: 10px; padding: 1.2rem; margin-bottom: 1.6rem; }}
.card h2 {{ margin-top: 0; font-size: 1.1rem; }}
.card h2 small {{ color: #666; font-weight: normal; }}
.render {{ border: 1px dashed #aaa; padding: 1rem; margin: .6rem 0; background: #fff; }}
.note {{ color: #8a6d00; background: #fff8e0; padding: .5rem .8rem; border-radius: 6px; }}
pre {{ background: #f6f6f6; padding: .8rem; overflow-x: auto; font-size: .78rem; border-radius: 6px; }}
.badge {{ font-size: .7rem; padding: .15rem .5rem; border-radius: 99px; vertical-align: middle; }}
.badge.ok {{ background: #d8f5d8; color: #1a6b1a; }}
.badge.miss {{ background: #fde2e2; color: #a11; }}
summary {{ cursor: pointer; color: #555; }}
</style></head><body>
<h1>Components preview — {len(cards)} estratti</h1>
<p>Raw = renderizzato qui sotto (screenshotta direttamente). ppn = screenshotta dalla donor page live.<br>
Salva ogni foto come <code>components/&lt;id&gt;/photo.png</code>.</p>
{"".join(cards)}
</body></html>""", encoding="utf-8")
    print(f"preview: {OUT}")


if __name__ == "__main__":
    main()
