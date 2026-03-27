#!/usr/bin/env python3
"""
Full Figma Design System Extractor.
Fetches ALL key pages from the CAT design system and produces a comprehensive spec.
"""

import json
import os
import sys
import time
from pathlib import Path
from collections import defaultdict

try:
    import httpx
except ImportError:
    print("httpx non trovato. Installa con: pip3 install httpx")
    sys.exit(1)

# --- Config ---
FILE_ID = "3t2bjqWp5FPMk7IcOknP88"
BASE_URL = "https://api.figma.com/v1"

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

client = httpx.Client(headers=HEADERS, timeout=60.0)

# Pages to extract, grouped by category
PAGES = {
    # Foundations
    "Colors": "4:8569",
    "Typography": "0:1",
    "Button": "285:1442",
    "Button group": "285:1443",
    "Icon": "4:366",
    "Divider": "285:1445",
    "Layout & grids": "285:1446",
    "Skeleton": "615:2690",
    "Radius": "285:1447",
    "Spacing": "285:1448",
    "Shadows": "285:1449",
    "Cookies": "2224:2092",
    # Navigation
    "Header": "285:1451",
    "Tab": "285:1452",
    # Data display
    "Tag": "45:4806",
    # Feedback
    "Banner": "11:5106",
    # UI Components
    "Accordion": "288:1455",
    "Alert": "615:2595",
    "Alert dialog": "615:2596",
    "Arrow link": "615:2597",
    "Badge": "615:2598",
    "Backdrop": "902:91",
    "Card": "615:2599",
    "Checkbox": "615:2600",
    "Collapsible": "615:2601",
    "Combobox": "615:2602",
    "Content/Container": "920:447",
    "Dialog": "615:2604",
    "Drawer": "615:2605",
    "Dropdown": "615:2606",
    "Form-widget": "1719:1363",
    "Hover card": "615:2607",
    "Info text": "1205:3378",
    "Input": "615:2608",
    "Item list": "1231:79",
    "Input fields (Labels)": "615:2609",
    "Popover": "615:2610",
    "Progress": "615:2611",
    "Radio group": "615:2612",
    "Rating stars": "615:2613",
    "Select": "615:2615",
    "Slider": "615:2616",
    "Switch": "615:2617",
    "Table": "615:2618",
    "Tabs": "615:2619",
    "Tags": "1529:9584",
    "Text area": "615:2620",
    "Tooltip": "615:2621",
    # Storybook / ppn components
    "ppn-top-banner": "1354:1512",
    "ppn-block-double": "1205:1304",
    "ppn-callout": "1230:1251",
    "ppn-cta-block-single": "1600:7606",
    "ppn-cta-fullwidth": "1247:5103",
    "ppn-deal list": "1318:148",
    "ppn-form-wcb": "1318:149",
    "ppn-card": "1343:814",
    "ppn-trustpilot": "1354:1931",
    "ppn-poppin-deal": "1354:1977",
    "ppn-chart": "1355:7053",
    "ppn-tables-tool": "1419:2314",
    "ppn-footer": "1419:2316",
    "ppn-form-pdl": "1419:2317",
    "ppn-radio-input": "1450:634",
    "ppn-dialog": "1419:2318",
    # Homepage sections
    "Best deals": "757:220",
    "Social proof": "757:224",
    "Top banner": "757:225",
    "Value proposition 1": "757:226",
}


def api_get(endpoint: str, params: dict = None) -> dict:
    url = f"{BASE_URL}{endpoint}"
    resp = client.get(url, params=params)
    resp.raise_for_status()
    return resp.json()


def rgba_to_hex(color: dict) -> str:
    r = int(color.get("r", 0) * 255)
    g = int(color.get("g", 0) * 255)
    b = int(color.get("b", 0) * 255)
    a = color.get("a", 1)
    if a < 1:
        return f"rgba({r}, {g}, {b}, {a:.2f})"
    return f"#{r:02x}{g:02x}{b:02x}"


def collect_from_node(node: dict, result: dict, depth: int = 0):
    """Recursively extract tokens from a node tree."""
    node_type = node.get("type", "")
    name = node.get("name", "")

    # Colors from fills
    for fill in node.get("fills", []):
        if fill.get("type") == "SOLID" and fill.get("visible", True):
            color = fill.get("color", {})
            hex_val = rgba_to_hex(color)
            result["colors"][hex_val] = name

    # Colors from strokes
    for stroke in node.get("strokes", []):
        if stroke.get("type") == "SOLID" and stroke.get("visible", True):
            color = stroke.get("color", {})
            hex_val = rgba_to_hex(color)
            result["stroke_colors"][hex_val] = name

    # Text styles
    style = node.get("style", {})
    if node_type == "TEXT" and style:
        font_key = f"{style.get('fontFamily', '?')}|{style.get('fontWeight', '?')}|{style.get('fontSize', '?')}"
        result["text_styles"][font_key] = {
            "name": name,
            "text_sample": node.get("characters", "")[:80],
            "fontFamily": style.get("fontFamily", ""),
            "fontWeight": style.get("fontWeight", ""),
            "fontSize": style.get("fontSize", ""),
            "lineHeightPx": style.get("lineHeightPx", ""),
            "letterSpacing": style.get("letterSpacing", 0),
            "textCase": style.get("textCase", "ORIGINAL"),
            "textDecoration": style.get("textDecoration", "NONE"),
        }

    # Components
    if node_type in ("COMPONENT", "COMPONENT_SET"):
        comp = {
            "name": name,
            "type": node_type,
            "id": node.get("id", ""),
            "description": node.get("description", ""),
        }
        bbox = node.get("absoluteBoundingBox", {})
        if bbox:
            comp["width"] = round(bbox.get("width", 0))
            comp["height"] = round(bbox.get("height", 0))

        # Count variants
        if node_type == "COMPONENT_SET":
            comp["variants"] = len(node.get("children", []))

        result["components"].append(comp)

    # Instances (to understand usage patterns)
    if node_type == "INSTANCE":
        comp_id = node.get("componentId", "")
        if comp_id:
            result["instance_usage"][comp_id] = result["instance_usage"].get(comp_id, 0) + 1

    # Auto-layout / spacing
    layout_mode = node.get("layoutMode")
    if layout_mode:
        spacing_key = (
            node.get("itemSpacing", 0),
            node.get("paddingTop", 0),
            node.get("paddingRight", 0),
            node.get("paddingBottom", 0),
            node.get("paddingLeft", 0),
        )
        if spacing_key not in result["spacing_values"]:
            result["spacing_values"][spacing_key] = {
                "name": name,
                "layoutMode": layout_mode,
                "itemSpacing": node.get("itemSpacing", 0),
                "paddingTop": node.get("paddingTop", 0),
                "paddingRight": node.get("paddingRight", 0),
                "paddingBottom": node.get("paddingBottom", 0),
                "paddingLeft": node.get("paddingLeft", 0),
                "primaryAxisAlignItems": node.get("primaryAxisAlignItems", ""),
                "counterAxisAlignItems": node.get("counterAxisAlignItems", ""),
            }

    # Border radius
    corner = node.get("cornerRadius")
    if corner and corner > 0:
        result["radii"].add(round(corner))

    # Individual corner radii
    for key in ("topLeftRadius", "topRightRadius", "bottomLeftRadius", "bottomRightRadius"):
        val = node.get(key)
        if val and val > 0:
            result["radii"].add(round(val))

    # Effects (shadows, blurs)
    for effect in node.get("effects", []):
        if effect.get("visible", True):
            etype = effect.get("type", "")
            ecolor = effect.get("color", {})
            result["effects"].append({
                "name": name,
                "type": etype,
                "color": rgba_to_hex(ecolor) if ecolor else "",
                "offset": effect.get("offset", {}),
                "radius": effect.get("radius", 0),
                "spread": effect.get("spread", 0),
            })

    # Constraints
    constraints = node.get("constraints", {})
    if constraints:
        result["constraints_seen"].add(
            f"{constraints.get('horizontal', '?')}/{constraints.get('vertical', '?')}"
        )

    for child in node.get("children", []):
        collect_from_node(child, result, depth + 1)


def fetch_nodes_batch(node_ids: list) -> dict:
    """Fetch multiple nodes in one API call."""
    ids_str = ",".join(node_ids)
    return api_get(f"/files/{FILE_ID}/nodes", params={"ids": ids_str})


def main():
    print("=" * 60)
    print("FULL DESIGN SYSTEM EXTRACTION — Design system CAT")
    print("=" * 60)

    # Collect everything
    all_data = {
        "colors": {},
        "stroke_colors": {},
        "text_styles": {},
        "components": [],
        "instance_usage": {},
        "spacing_values": {},
        "radii": set(),
        "effects": [],
        "constraints_seen": set(),
    }

    page_summaries = {}

    # Batch fetch in groups of 8 to avoid API limits
    page_names = list(PAGES.keys())
    page_ids = list(PAGES.values())
    batch_size = 8
    total = len(page_ids)

    for i in range(0, total, batch_size):
        batch_names = page_names[i:i + batch_size]
        batch_ids = page_ids[i:i + batch_size]
        batch_num = (i // batch_size) + 1
        total_batches = (total + batch_size - 1) // batch_size

        print(f"\n[Batch {batch_num}/{total_batches}] Fetching: {', '.join(batch_names)}")

        try:
            data = fetch_nodes_batch(batch_ids)
            nodes = data.get("nodes", {})

            for name, nid in zip(batch_names, batch_ids):
                ninfo = nodes.get(nid, {})
                doc = ninfo.get("document")
                if not doc:
                    print(f"  ⚠ {name}: no document found")
                    continue

                # Per-page collection for summaries
                page_result = {
                    "colors": {},
                    "stroke_colors": {},
                    "text_styles": {},
                    "components": [],
                    "instance_usage": {},
                    "spacing_values": {},
                    "radii": set(),
                    "effects": [],
                    "constraints_seen": set(),
                }

                collect_from_node(doc, page_result)
                collect_from_node(doc, all_data)

                page_summaries[name] = {
                    "colors": len(page_result["colors"]),
                    "text_styles": len(page_result["text_styles"]),
                    "components": len(page_result["components"]),
                    "effects": len(page_result["effects"]),
                    "component_names": [c["name"] for c in page_result["components"]],
                }

                print(f"  ✓ {name}: {len(page_result['colors'])} colors, "
                      f"{len(page_result['text_styles'])} text, "
                      f"{len(page_result['components'])} components")

        except httpx.HTTPStatusError as e:
            print(f"  ✗ API error: {e.response.status_code}")
        except Exception as e:
            print(f"  ✗ Error: {e}")

        # Rate limit courtesy
        if i + batch_size < total:
            time.sleep(1)

    # --- Post-processing ---
    print("\n" + "=" * 60)
    print("POST-PROCESSING")
    print("=" * 60)

    # Deduplicate effects
    unique_effects = {}
    for eff in all_data["effects"]:
        key = f"{eff['type']}|{eff['color']}|{eff['radius']}|{eff.get('spread', 0)}|{eff.get('offset', {}).get('x', 0)}|{eff.get('offset', {}).get('y', 0)}"
        if key not in unique_effects:
            unique_effects[key] = eff

    # Filter meaningful colors (skip near-white gradients and pure black/white unless named)
    meaningful_colors = {}
    for hex_val, name in all_data["colors"].items():
        # Skip unnamed gradient fills (Fill N pattern)
        if name.startswith("Fill ") and name[5:].isdigit():
            continue
        meaningful_colors[hex_val] = name

    # Add back pure values that are important
    if "#ffffff" in all_data["colors"]:
        meaningful_colors["#ffffff"] = all_data["colors"]["#ffffff"]
    if "#000000" in all_data["colors"]:
        meaningful_colors["#000000"] = all_data["colors"]["#000000"]

    # Sort text styles by font size
    sorted_text = sorted(all_data["text_styles"].values(), key=lambda x: (x["fontFamily"], -x.get("fontSize", 0)))

    # Sort spacing by item spacing
    sorted_spacing = sorted(all_data["spacing_values"].values(), key=lambda x: x["itemSpacing"])

    # Unique item spacings
    item_spacings = sorted(set(s["itemSpacing"] for s in all_data["spacing_values"].values()))
    paddings = sorted(set(
        v for s in all_data["spacing_values"].values()
        for v in [s["paddingTop"], s["paddingRight"], s["paddingBottom"], s["paddingLeft"]]
        if v > 0
    ))

    # --- Save full JSON ---
    full_json = {
        "file": "Design system - CAT",
        "file_id": FILE_ID,
        "extracted_pages": list(PAGES.keys()),
        "colors": meaningful_colors,
        "all_colors_raw": all_data["colors"],
        "stroke_colors": all_data["stroke_colors"],
        "text_styles": sorted_text,
        "components": all_data["components"],
        "effects": list(unique_effects.values()),
        "spacing_item_values": item_spacings,
        "spacing_padding_values": paddings,
        "spacing_details": sorted_spacing,
        "border_radii": sorted(all_data["radii"]),
        "page_summaries": page_summaries,
    }

    json_path = OUTPUT_DIR / "figma_full_tokens.json"
    json_path.write_text(json.dumps(full_json, indent=2, ensure_ascii=False, default=str))
    print(f"\nJSON saved → {json_path}")

    # --- Generate SPEC.md ---
    spec = []
    spec.append("# Design System — Papernest CAT")
    spec.append(f"Source: Figma file `{FILE_ID}` — last modified 2026-03-16")
    spec.append(f"Extracted from {len(PAGES)} pages. Auto-generated, do not edit manually.")
    spec.append("")

    # Colors
    spec.append("## 1. Colors")
    spec.append("")

    # Group colors by hue range for readability
    color_groups = defaultdict(list)
    for hex_val, name in sorted(meaningful_colors.items()):
        # Simple grouping by first hex character
        if hex_val.startswith("rgba"):
            color_groups["transparent"].append((hex_val, name))
        elif hex_val in ("#000000", "#111111", "#1a1a1a", "#212431", "#333333"):
            color_groups["dark"].append((hex_val, name))
        elif hex_val in ("#ffffff", "#f5f5f5", "#fafafa", "#f0f0f0"):
            color_groups["white/light"].append((hex_val, name))
        else:
            # Simple hue detection from hex
            r = int(hex_val[1:3], 16)
            g = int(hex_val[3:5], 16)
            b = int(hex_val[5:7], 16)
            if b > r and b > g:
                color_groups["blue/purple"].append((hex_val, name))
            elif r > g and r > b:
                color_groups["red/orange"].append((hex_val, name))
            elif g > r and g > b:
                color_groups["green/teal"].append((hex_val, name))
            else:
                color_groups["neutral/gray"].append((hex_val, name))

    for group_name in ["dark", "blue/purple", "green/teal", "red/orange", "neutral/gray", "white/light", "transparent"]:
        if group_name not in color_groups:
            continue
        spec.append(f"### {group_name.title()}")
        spec.append("| Hex | Used in |")
        spec.append("|-----|---------|")
        for hex_val, name in color_groups[group_name]:
            spec.append(f"| `{hex_val}` | {name} |")
        spec.append("")

    # Stroke colors
    if all_data["stroke_colors"]:
        spec.append("### Stroke / Border Colors")
        spec.append("| Hex | Used in |")
        spec.append("|-----|---------|")
        for hex_val, name in sorted(all_data["stroke_colors"].items()):
            spec.append(f"| `{hex_val}` | {name} |")
        spec.append("")

    # Typography
    spec.append("## 2. Typography")
    spec.append("")
    spec.append("| Font | Weight | Size | Line Height | Sample |")
    spec.append("|------|--------|------|-------------|--------|")

    seen_fonts = set()
    for t in sorted_text:
        key = f"{t['fontFamily']}|{t['fontWeight']}|{t['fontSize']}"
        if key in seen_fonts:
            continue
        seen_fonts.add(key)
        lh = f"{t['lineHeightPx']:.1f}px" if isinstance(t['lineHeightPx'], (int, float)) and t['lineHeightPx'] else "auto"
        sample = t.get("text_sample", "").replace("|", "\\|").replace("\n", " ")[:40]
        spec.append(f"| {t['fontFamily']} | {t['fontWeight']} | {t['fontSize']}px | {lh} | {sample} |")
    spec.append("")

    # Font families summary
    families = sorted(set(t["fontFamily"] for t in sorted_text if t["fontFamily"]))
    spec.append(f"**Font families in use:** {', '.join(families)}")
    spec.append("")

    # Spacing
    spec.append("## 3. Spacing")
    spec.append("")
    spec.append(f"**Item spacing scale:** {', '.join(str(int(s)) + 'px' for s in item_spacings if s > 0)}")
    spec.append("")
    spec.append(f"**Padding values used:** {', '.join(str(int(p)) + 'px' for p in paddings if p > 0)}")
    spec.append("")

    if sorted_spacing:
        spec.append("### Auto-layout details")
        spec.append("| Element | Direction | Gap | Padding (T/R/B/L) | Align |")
        spec.append("|---------|-----------|-----|-------------------|-------|")
        seen_spacing = set()
        for s in sorted_spacing:
            key = f"{s['itemSpacing']}|{s['paddingTop']}|{s['paddingRight']}|{s['paddingBottom']}|{s['paddingLeft']}"
            if key in seen_spacing:
                continue
            seen_spacing.add(key)
            pad = f"{int(s['paddingTop'])}/{int(s['paddingRight'])}/{int(s['paddingBottom'])}/{int(s['paddingLeft'])}"
            align = f"{s.get('primaryAxisAlignItems', '')} / {s.get('counterAxisAlignItems', '')}"
            spec.append(f"| {s['name'][:30]} | {s['layoutMode']} | {int(s['itemSpacing'])}px | {pad} | {align} |")
        spec.append("")

    # Border Radius
    spec.append("## 4. Border Radius")
    spec.append("")
    radii_list = sorted(all_data["radii"])
    spec.append(f"**Scale:** {', '.join(str(int(r)) + 'px' for r in radii_list)}")
    spec.append("")

    # Shadows / Effects
    spec.append("## 5. Shadows & Effects")
    spec.append("")
    if unique_effects:
        spec.append("| Type | Color | Offset (x,y) | Blur | Spread |")
        spec.append("|------|-------|---------------|------|--------|")
        for eff in unique_effects.values():
            offset = eff.get("offset", {})
            ox = offset.get("x", 0)
            oy = offset.get("y", 0)
            spec.append(f"| {eff['type']} | `{eff['color']}` | {ox:.0f}, {oy:.0f} | {eff['radius']:.0f}px | {eff.get('spread', 0):.0f}px |")
        spec.append("")
    else:
        spec.append("No shadow/effect tokens found.\n")

    # Components
    spec.append("## 6. Components")
    spec.append("")

    # Group components by category (based on page source)
    comp_categories = {
        "Foundations": ["Button", "Button group", "Icon", "Tag", "Badge", "Tags"],
        "Navigation": ["Header", "Tab", "Tabs", "Arrow link"],
        "Forms": ["Input", "Checkbox", "Radio group", "Select", "Slider", "Switch",
                   "Text area", "Combobox", "Input fields (Labels)", "Form-widget"],
        "Feedback": ["Banner", "Alert", "Alert dialog", "Progress", "Tooltip", "Info text"],
        "Layout": ["Accordion", "Card", "Collapsible", "Dialog", "Drawer", "Dropdown",
                    "Popover", "Hover card", "Table", "Backdrop", "Content/Container", "Item list"],
        "PPN Components": ["ppn-top-banner", "ppn-block-double", "ppn-callout",
                           "ppn-cta-block-single", "ppn-cta-fullwidth", "ppn-deal list",
                           "ppn-form-wcb", "ppn-card", "ppn-trustpilot", "ppn-poppin-deal",
                           "ppn-chart", "ppn-tables-tool", "ppn-footer", "ppn-form-pdl",
                           "ppn-radio-input", "ppn-dialog"],
        "Homepage": ["Best deals", "Social proof", "Top banner", "Value proposition 1"],
    }

    for cat_name, cat_pages in comp_categories.items():
        spec.append(f"### {cat_name}")
        spec.append("")
        for page_name in cat_pages:
            if page_name not in page_summaries:
                continue
            ps = page_summaries[page_name]
            comp_names = ps.get("component_names", [])
            if comp_names:
                spec.append(f"**{page_name}** — {len(comp_names)} component(s)")
                for cn in comp_names[:15]:  # Limit to avoid huge lists
                    spec.append(f"- {cn}")
                if len(comp_names) > 15:
                    spec.append(f"- ... +{len(comp_names) - 15} more")
            else:
                spec.append(f"**{page_name}** — layout/spec only (no exported components)")
            spec.append("")

    # Full component inventory
    spec.append("### Full Component Inventory")
    spec.append("")
    spec.append(f"**Total:** {len(all_data['components'])} components")
    spec.append("")
    spec.append("| Name | Type | Size | Variants | Description |")
    spec.append("|------|------|------|----------|-------------|")
    for comp in sorted(all_data["components"], key=lambda c: c["name"]):
        size = f"{comp.get('width', '?')}x{comp.get('height', '?')}" if comp.get("width") else "-"
        variants = comp.get("variants", "-")
        desc = comp.get("description", "")[:50].replace("|", "\\|") or "-"
        spec.append(f"| {comp['name'][:40]} | {comp['type'].replace('COMPONENT_', '')} | {size} | {variants} | {desc} |")
    spec.append("")

    # Page map
    spec.append("## 7. Page Map")
    spec.append("")
    spec.append("Reference of all design system pages and their Figma node IDs.")
    spec.append("")
    spec.append("| Page | Node ID | Colors | Text | Components |")
    spec.append("|------|---------|--------|------|------------|")
    for page_name, ps in sorted(page_summaries.items()):
        nid = PAGES.get(page_name, "?")
        spec.append(f"| {page_name} | `{nid}` | {ps['colors']} | {ps['text_styles']} | {ps['components']} |")
    spec.append("")

    # Write spec
    spec_path = OUTPUT_DIR / "DESIGN_SYSTEM_SPEC.md"
    spec_path.write_text("\n".join(spec))
    print(f"SPEC saved → {spec_path}")

    # Summary
    print(f"\n{'=' * 60}")
    print(f"EXTRACTION COMPLETE")
    print(f"{'=' * 60}")
    print(f"Colors:     {len(meaningful_colors)} (filtered from {len(all_data['colors'])} raw)")
    print(f"Typography: {len(seen_fonts)} unique styles")
    print(f"Components: {len(all_data['components'])}")
    print(f"Effects:    {len(unique_effects)}")
    print(f"Radii:      {len(all_data['radii'])} values")
    print(f"Spacing:    {len(item_spacings)} gap values, {len(paddings)} padding values")
    print(f"\nFiles:")
    print(f"  {json_path}")
    print(f"  {spec_path}")


if __name__ == "__main__":
    main()
