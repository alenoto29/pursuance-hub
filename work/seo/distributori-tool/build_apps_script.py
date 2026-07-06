#!/usr/bin/env python3

from pathlib import Path


ROOT = Path(__file__).parent
TARGET = ROOT / "apps-script" / "Index.html"


def markup() -> str:
    source = (ROOT / "index.html").read_text(encoding="utf-8")
    start = source.index('<main class="dt-page dt-widget-root"')
    end = source.index("</main>", start) + len("</main>")
    value = source[start:end]
    value = value.replace(' data-source="data/distributors.json"', "")
    return value


def css() -> str:
    value = (ROOT / "styles.css").read_text(encoding="utf-8")
    value = value.replace("  min-height: 100dvh;\n", "")
    value = value.replace("  padding: 40px 16px;\n", "  padding: 8px;\n")
    return value


def main() -> None:
    client = (ROOT / "apps-script" / "Client.js").read_text(encoding="utf-8")
    output = f"""<!doctype html>
<html lang="it">
<head>
  <base target="_top">
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>{css()}</style>
</head>
<body>
{markup()}
<script>{client}</script>
</body>
</html>
"""
    TARGET.write_text(output, encoding="utf-8")
    print(f"Wrote {TARGET} ({TARGET.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
