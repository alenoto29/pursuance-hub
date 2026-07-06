#!/usr/bin/env python3
"""Create a Gutenberg Custom HTML block."""

import argparse
import base64
from html import escape
from pathlib import Path


ROOT = Path(__file__).parent


def scoped_css(css: str) -> str:
    replacements = {
        ":root {": ".dt-widget-root {",
        "* {\n  box-sizing: border-box;\n}": (
            ".dt-widget-root,\n.dt-widget-root * {\n  box-sizing: border-box;\n}"
        ),
        "body {": ".dt-widget-root {",
        "button,\ninput {": ".dt-widget-root button,\n.dt-widget-root input {",
        "button,\na {": ".dt-widget-root button,\n.dt-widget-root a {",
        "[hidden] {": ".dt-widget-root [hidden] {",
        "  min-height: 100dvh;\n": "",
        "  padding: 40px 16px;\n": "  padding: 0;\n",
        "  *,\n  *::before,\n  *::after {": (
            "  .dt-widget-root,\n"
            "  .dt-widget-root *,\n"
            "  .dt-widget-root *::before,\n"
            "  .dt-widget-root *::after {"
        ),
    }
    for source, target in replacements.items():
        css = css.replace(source, target)
    return css


def widget_markup(index: str) -> str:
    start = index.index('<main class="dt-page dt-widget-root"')
    end = index.index("</main>", start) + len("</main>")
    return index[start:end]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-url")
    parser.add_argument(
        "--inline-data",
        type=Path,
        default=ROOT / "data/distributors.compact.json",
        help="Compact JSON dataset embedded in the block when --data-url is omitted.",
    )
    parser.add_argument(
        "--write-data-script",
        action="store_true",
        help="Also refresh distributori-data.js for externally hosted deployments.",
    )
    parser.add_argument("--output", type=Path, default=ROOT / "gutenberg-block.html")
    parser.add_argument(
        "--iframe-output",
        type=Path,
        default=ROOT / "gutenberg-block-iframe.html",
        help="WordPress-friendly iframe wrapper for fields that strip inline scripts.",
    )
    parser.add_argument(
        "--hosted-output",
        type=Path,
        default=ROOT / "hosted-widget.html",
        help="Standalone widget page intended to be loaded through an iframe src.",
    )
    parser.add_argument(
        "--wp-embed-output",
        type=Path,
        default=ROOT / "wordpress-iframe-embed.html",
        help="Small WordPress snippet that embeds the hosted widget.",
    )
    parser.add_argument(
        "--wp-data-iframe-output",
        type=Path,
        default=ROOT / "wordpress-data-iframe-embed.html",
        help="Copy-paste iframe using a data URL, for WordPress fields that block scripts/srcdoc.",
    )
    parser.add_argument(
        "--hosted-url",
        default=(
            "https://cdn.jsdelivr.net/gh/alenoto29/pursuance-hub@main/"
            "work/seo/distributori-tool/hosted-widget.html"
        ),
        help="Public URL used by wordpress-iframe-embed.html.",
    )
    args = parser.parse_args()

    index = (ROOT / "index.html").read_text(encoding="utf-8")
    css = scoped_css((ROOT / "styles.css").read_text(encoding="utf-8"))
    app = (ROOT / "app.js").read_text(encoding="utf-8").encode(
        "ascii", "backslashreplace"
    ).decode("ascii")
    widget = widget_markup(index)
    data_script = ""
    if args.data_url:
        widget = widget.replace(
            'data-source="data/distributors.json"',
            f'data-source="{args.data_url}"',
        )
    else:
        widget = widget.replace(' data-source="data/distributors.json"', "")
        inline_data = args.inline_data.read_text(encoding="utf-8").replace("</", "<\\/")
        data_script = (
            "<script>\n"
            f"window.__DT_DISTRIBUTORI_DATA__={inline_data};\n"
            "</script>\n"
        )
    output = (
        "<!-- Incolla tutto in un blocco Gutenberg: HTML personalizzato -->\n"
        f"<style>\n{css}\n</style>\n"
        f"{widget}\n"
        f"{data_script}"
        f"<script>\n{app}\n</script>\n"
    )
    target = args.output
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(output, encoding="utf-8")
    print(f"Wrote {target.name} ({target.stat().st_size:,} bytes)")

    iframe_doc = (
        "<!doctype html>\n"
        '<html lang="it">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<style>\n{css}\n</style>\n"
        "</head>\n"
        "<body>\n"
        f"{widget}\n"
        f"{data_script}"
        f"<script>\n{app}\n</script>\n"
        "</body>\n"
        "</html>\n"
    )
    iframe_output = (
        "<!-- Incolla tutto in WordPress se il blocco normale non esegue gli script -->\n"
        '<div class="dt-widget-iframe-wrap" style="width:100%;max-width:760px;margin:0 auto;">\n'
        '<iframe title="Trova il tuo distributore luce e gas" loading="lazy" '
        'style="width:100%;height:560px;border:0;display:block;overflow:hidden;" '
        f'srcdoc="{escape(iframe_doc, quote=True)}"></iframe>\n'
        "</div>\n"
    )
    iframe_target = args.iframe_output
    iframe_target.parent.mkdir(parents=True, exist_ok=True)
    iframe_target.write_text(iframe_output, encoding="utf-8")
    print(f"Wrote {iframe_target.name} ({iframe_target.stat().st_size:,} bytes)")

    hosted_target = args.hosted_output
    hosted_target.parent.mkdir(parents=True, exist_ok=True)
    hosted_target.write_text(iframe_doc, encoding="utf-8")
    print(f"Wrote {hosted_target.name} ({hosted_target.stat().st_size:,} bytes)")

    wp_embed = (
        "<!-- Incolla questo in WordPress: iframe lazy, nessuno script inline -->\n"
        '<div style="width:100%;max-width:760px;margin:0 auto;">\n'
        '<iframe title="Trova il tuo distributore luce e gas" '
        f'src="{args.hosted_url}" '
        'loading="lazy" '
        'style="width:100%;height:560px;border:0;display:block;overflow:hidden;" '
        'referrerpolicy="no-referrer-when-downgrade"></iframe>\n'
        "</div>\n"
    )
    wp_embed_target = args.wp_embed_output
    wp_embed_target.parent.mkdir(parents=True, exist_ok=True)
    wp_embed_target.write_text(wp_embed, encoding="utf-8")
    print(f"Wrote {wp_embed_target.name} ({wp_embed_target.stat().st_size:,} bytes)")

    data_url = "data:text/html;base64," + base64.b64encode(
        iframe_doc.encode("utf-8")
    ).decode("ascii")
    wp_data_embed = (
        "<!-- Incolla questo in WordPress se script inline e srcdoc sono bloccati -->\n"
        '<div style="width:100%;max-width:760px;margin:0 auto;">\n'
        '<iframe title="Trova il tuo distributore luce e gas" '
        f'src="{data_url}" '
        'loading="lazy" '
        'style="width:100%;height:560px;border:0;display:block;overflow:hidden;" '
        'referrerpolicy="no-referrer"></iframe>\n'
        "</div>\n"
    )
    wp_data_embed_target = args.wp_data_iframe_output
    wp_data_embed_target.parent.mkdir(parents=True, exist_ok=True)
    wp_data_embed_target.write_text(wp_data_embed, encoding="utf-8")
    print(f"Wrote {wp_data_embed_target.name} ({wp_data_embed_target.stat().st_size:,} bytes)")

    if args.write_data_script:
        data_target = ROOT / "distributori-data.js"
        compact_data = (ROOT / "data/distributors.compact.json").read_text(encoding="utf-8")
        data_target.write_text(
            f"window.__DT_DISTRIBUTORI_DATA__={compact_data};\n",
            encoding="utf-8",
        )
        print(f"Wrote {data_target.name} ({data_target.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
