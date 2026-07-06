#!/usr/bin/env python3
"""
Figma Design System Extractor — read-only API calls.
Extracts colors, typography, components, and spacing from a Figma file.
Outputs JSON + CSS variables to design-system/.
"""

import json
import os
import sys
from pathlib import Path

try:
    import httpx
except ImportError:
    print("httpx non trovato. Installa con: pip3 install httpx")
    sys.exit(1)

# --- Config ---
FILE_ID = "3t2bjqWp5FPMk7IcOknP88"
NODE_ID = "299-24"  # Design system - CAT page
BASE_URL = "https://api.figma.com/v1"

# Load token
ENV_PATH = Path(__file__).parent.parent / ".env"
TOKEN = None
if ENV_PATH.exists():
    for line in ENV_PATH.read_text().splitlines():
        if line.startswith("FIGMA_TOKEN="):
            TOKEN = line.split("=", 1)[1].strip()
            break

if not TOKEN:
    print("FIGMA_TOKEN non trovato in .env")
    sys.exit(1)

HEADERS = {"X-Figma-Token": TOKEN}
OUTPUT_DIR = Path(__file__).parent.parent / "design-system"
OUTPUT_DIR.mkdir(exist_ok=True)

client = httpx.Client(headers=HEADERS, timeout=30.0)


def api_get(endpoint: str, params: dict = None) -> dict:
    """GET request to Figma API."""
    url = f"{BASE_URL}{endpoint}"
    resp = client.get(url, params=params)
    if resp.status_code == 403:
        print(f"403 Forbidden — il token non ha accesso al file. Verifica i permessi.")
        sys.exit(1)
    if resp.status_code == 404:
        print(f"404 — file o nodo non trovato: {endpoint}")
        sys.exit(1)
    resp.raise_for_status()
    return resp.json()


def rgba_to_hex(color: dict) -> str:
    """Convert Figma RGBA (0-1 floats) to hex string."""
    r = int(color.get("r", 0) * 255)
    g = int(color.get("g", 0) * 255)
    b = int(color.get("b", 0) * 255)
    a = color.get("a", 1)
    if a < 1:
        return f"rgba({r}, {g}, {b}, {a:.2f})"
    return f"#{r:02x}{g:02x}{b:02x}"


def extract_styles(file_data: dict) -> dict:
    """Extract published styles (colors, text, effects) from file metadata."""
    styles = file_data.get("styles", {})
    result = {"colors": [], "text": [], "effects": [], "grids": []}
    for style_id, style_info in styles.items():
        entry = {
            "id": style_id,
            "name": style_info.get("name", ""),
            "type": style_info.get("styleType", ""),
            "description": style_info.get("description", ""),
        }
        style_type = entry["type"]
        if style_type == "FILL":
            result["colors"].append(entry)
        elif style_type == "TEXT":
            result["text"].append(entry)
        elif style_type == "EFFECT":
            result["effects"].append(entry)
        elif style_type == "GRID":
            result["grids"].append(entry)
    return result


def walk_nodes(node: dict, collector: dict, depth: int = 0):
    """Recursively walk the node tree collecting design tokens."""
    node_type = node.get("type", "")
    name = node.get("name", "")

    # Collect color fills
    fills = node.get("fills", [])
    for fill in fills:
        if fill.get("type") == "SOLID" and fill.get("visible", True):
            color = fill.get("color", {})
            hex_val = rgba_to_hex(color)
            collector["colors_used"].append({
                "name": name,
                "hex": hex_val,
                "node_type": node_type,
                "opacity": fill.get("opacity", 1),
            })

    # Collect text styles
    style = node.get("style", {})
    if node_type == "TEXT" and style:
        collector["typography"].append({
            "name": name,
            "text": node.get("characters", "")[:100],
            "fontFamily": style.get("fontFamily", ""),
            "fontWeight": style.get("fontWeight", ""),
            "fontSize": style.get("fontSize", ""),
            "lineHeightPx": style.get("lineHeightPx", ""),
            "letterSpacing": style.get("letterSpacing", 0),
            "textAlignHorizontal": style.get("textAlignHorizontal", ""),
        })

    # Collect component info
    if node_type == "COMPONENT" or node_type == "COMPONENT_SET":
        comp = {
            "name": name,
            "type": node_type,
            "id": node.get("id", ""),
            "description": node.get("description", ""),
        }
        # Get bounding box for sizing
        bbox = node.get("absoluteBoundingBox", {})
        if bbox:
            comp["width"] = bbox.get("width")
            comp["height"] = bbox.get("height")
        collector["components"].append(comp)

    # Collect spacing from auto-layout frames
    if node_type == "FRAME" or node_type == "COMPONENT" or node_type == "INSTANCE":
        layout_mode = node.get("layoutMode")
        if layout_mode:
            collector["spacing"].append({
                "name": name,
                "layoutMode": layout_mode,
                "itemSpacing": node.get("itemSpacing", 0),
                "paddingTop": node.get("paddingTop", 0),
                "paddingRight": node.get("paddingRight", 0),
                "paddingBottom": node.get("paddingBottom", 0),
                "paddingLeft": node.get("paddingLeft", 0),
                "cornerRadius": node.get("cornerRadius", 0),
            })

    # Collect border radius
    corner = node.get("cornerRadius")
    if corner and corner > 0:
        collector["radii"].add(corner)

    # Recurse children
    for child in node.get("children", []):
        walk_nodes(child, collector, depth + 1)


def deduplicate_colors(colors: list) -> list:
    """Deduplicate colors by hex value, keep most descriptive name."""
    seen = {}
    for c in colors:
        hex_val = c["hex"]
        if hex_val not in seen or len(c["name"]) > len(seen[hex_val]["name"]):
            seen[hex_val] = c
    return sorted(seen.values(), key=lambda x: x["hex"])


def generate_css_variables(colors: list, typography: list, radii: set) -> str:
    """Generate CSS custom properties from extracted tokens."""
    lines = [":root {", "  /* Colors */"]
    for i, c in enumerate(colors):
        safe_name = c["name"].lower().replace(" ", "-").replace("/", "-").replace(".", "-")
        if not safe_name:
            safe_name = f"color-{i}"
        lines.append(f"  --ds-{safe_name}: {c['hex']};")

    lines.append("")
    lines.append("  /* Border Radius */")
    for r in sorted(radii):
        lines.append(f"  --ds-radius-{int(r)}: {int(r)}px;")

    # Typography
    fonts_seen = set()
    lines.append("")
    lines.append("  /* Typography */")
    for t in typography:
        font = t["fontFamily"]
        if font and font not in fonts_seen:
            safe_font = font.lower().replace(" ", "-")
            lines.append(f"  --ds-font-{safe_font}: '{font}';")
            fonts_seen.add(font)

    sizes_seen = set()
    for t in typography:
        size = t["fontSize"]
        if size and size not in sizes_seen:
            lines.append(f"  --ds-text-{int(size)}: {int(size)}px;")
            sizes_seen.add(size)

    lines.append("}")
    return "\n".join(lines)


def main():
    print(f"Extracting design tokens from Figma file {FILE_ID}...")
    print(f"Target node: {NODE_ID}\n")

    # 1. Get file metadata (styles)
    print("[1/3] Fetching file metadata & styles...")
    file_meta = api_get(f"/files/{FILE_ID}", params={"depth": 1})
    styles_summary = extract_styles(file_meta)
    print(f"  Found: {len(styles_summary['colors'])} color styles, "
          f"{len(styles_summary['text'])} text styles, "
          f"{len(styles_summary['effects'])} effect styles")

    # 2. Get specific node tree
    print("[2/3] Fetching node tree (this may take a moment)...")
    node_data = api_get(f"/files/{FILE_ID}/nodes", params={"ids": NODE_ID})

    collector = {
        "colors_used": [],
        "typography": [],
        "components": [],
        "spacing": [],
        "radii": set(),
    }

    nodes = node_data.get("nodes", {})
    for nid, ninfo in nodes.items():
        doc = ninfo.get("document", {})
        walk_nodes(doc, collector)

    # Deduplicate
    unique_colors = deduplicate_colors(collector["colors_used"])
    unique_radii = collector["radii"]

    print(f"  Found: {len(unique_colors)} unique colors, "
          f"{len(collector['typography'])} text nodes, "
          f"{len(collector['components'])} components, "
          f"{len(collector['spacing'])} auto-layout frames")

    # 3. Save outputs
    print("[3/3] Saving outputs...\n")

    # Full JSON export
    full_export = {
        "file_id": FILE_ID,
        "node_id": NODE_ID,
        "file_name": file_meta.get("name", ""),
        "last_modified": file_meta.get("lastModified", ""),
        "styles_published": styles_summary,
        "tokens": {
            "colors": unique_colors,
            "typography": collector["typography"],
            "components": collector["components"],
            "spacing": collector["spacing"],
            "border_radii": sorted(unique_radii),
        },
    }

    json_path = OUTPUT_DIR / "figma_tokens.json"
    json_path.write_text(json.dumps(full_export, indent=2, ensure_ascii=False))
    print(f"  JSON  → {json_path}")

    # CSS variables
    css_content = generate_css_variables(unique_colors, collector["typography"], unique_radii)
    css_path = OUTPUT_DIR / "design_tokens.css"
    css_path.write_text(css_content)
    print(f"  CSS   → {css_path}")

    # Human-readable summary
    summary_lines = [
        f"# Design System — {file_meta.get('name', 'Figma')}",
        f"Extracted: {full_export['last_modified']}",
        f"File: https://www.figma.com/design/{FILE_ID}",
        "",
        "## Colors",
    ]
    for c in unique_colors:
        summary_lines.append(f"- `{c['hex']}` — {c['name']}")

    summary_lines.append("\n## Typography")
    fonts_listed = set()
    for t in collector["typography"]:
        key = f"{t['fontFamily']} {t['fontWeight']} {t['fontSize']}px"
        if key not in fonts_listed:
            summary_lines.append(
                f"- **{t['fontFamily']}** {t['fontWeight']} — {t['fontSize']}px "
                f"(line-height: {t['lineHeightPx']}px)"
            )
            fonts_listed.add(key)

    summary_lines.append("\n## Components")
    for comp in collector["components"]:
        size_str = ""
        if comp.get("width"):
            size_str = f" ({comp['width']:.0f}x{comp['height']:.0f})"
        summary_lines.append(f"- **{comp['name']}**{size_str}")
        if comp.get("description"):
            summary_lines.append(f"  {comp['description']}")

    summary_lines.append("\n## Spacing (auto-layout)")
    spacing_seen = set()
    for s in collector["spacing"]:
        key = f"{s['itemSpacing']}-{s['paddingTop']}-{s['paddingRight']}"
        if key not in spacing_seen:
            summary_lines.append(
                f"- **{s['name']}**: gap={s['itemSpacing']}px, "
                f"padding={s['paddingTop']}/{s['paddingRight']}/{s['paddingBottom']}/{s['paddingLeft']}px"
            )
            spacing_seen.add(key)

    summary_lines.append(f"\n## Border Radii")
    for r in sorted(unique_radii):
        summary_lines.append(f"- {int(r)}px")

    summary_path = OUTPUT_DIR / "summary.md"
    summary_path.write_text("\n".join(summary_lines))
    print(f"  Summary → {summary_path}")

    print(f"\nDone! {len(unique_colors)} colors, {len(collector['components'])} components extracted.")


if __name__ == "__main__":
    main()
