#!/usr/bin/env python3
"""Create a self-contained Gutenberg Custom HTML block."""

import argparse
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
    parser.add_argument("--data-url", default="INCOLLA_QUI_URL_FILE_DATI")
    parser.add_argument("--output", type=Path, default=ROOT / "gutenberg-block.html")
    args = parser.parse_args()

    index = (ROOT / "index.html").read_text(encoding="utf-8")
    css = scoped_css((ROOT / "styles.css").read_text(encoding="utf-8"))
    app = (ROOT / "app.js").read_text(encoding="utf-8").encode(
        "ascii", "backslashreplace"
    ).decode("ascii")
    widget = widget_markup(index).replace(
        'data-source="data/distributors.json"',
        f'data-source="{args.data_url}"',
    )
    widget = widget.encode("ascii", "xmlcharrefreplace").decode("ascii")
    output = (
        "<!-- Incolla tutto in un blocco Gutenberg: HTML personalizzato -->\n"
        f"<style>\n{css}\n</style>\n"
        f"{widget}\n"
        f"<script>\n{app}\n</script>\n"
    )
    target = args.output
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(output, encoding="utf-8")
    print(f"Wrote {target.name} ({target.stat().st_size:,} bytes)")

    data_target = ROOT / "distributori-data.js"
    compact_data = (ROOT / "data/distributors.compact.json").read_text(encoding="utf-8")
    data_target.write_text(
        f"window.__DT_DISTRIBUTORI_DATA__={compact_data};\n",
        encoding="utf-8",
    )
    print(f"Wrote {data_target.name} ({data_target.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
