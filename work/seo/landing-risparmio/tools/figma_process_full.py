#!/usr/bin/env python3
"""
Process the full Figma file dump (figma_full_file.json) into a complete design system spec.
No API calls — works entirely on the local JSON.
"""

import json
import sys
from pathlib import Path
from collections import defaultdict, OrderedDict

INPUT_PATH = Path(__file__).parent.parent / "design-system" / "figma_full_file.json"
OUTPUT_DIR = Path(__file__).parent.parent / "design-system"

if not INPUT_PATH.exists():
    print(f"File not found: {INPUT_PATH}")
    sys.exit(1)


def rgba_to_hex(color: dict) -> str:
    r = int(color.get("r", 0) * 255)
    g = int(color.get("g", 0) * 255)
    b = int(color.get("b", 0) * 255)
    a = color.get("a", 1)
    if a < 1:
        return f"rgba({r}, {g}, {b}, {a:.2f})"
    return f"#{r:02x}{g:02x}{b:02x}"


def classify_color(hex_val: str) -> str:
    """Classify a hex color into a semantic group."""
    if hex_val.startswith("rgba"):
        return "transparent"
    r = int(hex_val[1:3], 16)
    g = int(hex_val[3:5], 16)
    b = int(hex_val[5:7], 16)
    brightness = (r * 299 + g * 587 + b * 114) / 1000

    if brightness < 30:
        return "dark"
    if brightness > 240:
        return "white"
    if brightness > 200:
        return "light-gray"

    # Hue-based
    max_c = max(r, g, b)
    min_c = min(r, g, b)
    if max_c == min_c:
        return "gray"

    if r == max_c:
        hue = 60 * ((g - b) / (max_c - min_c)) % 360
    elif g == max_c:
        hue = 60 * (2 + (b - r) / (max_c - min_c))
    else:
        hue = 60 * (4 + (r - g) / (max_c - min_c))
    if hue < 0:
        hue += 360

    if hue < 15 or hue >= 345:
        return "red"
    if hue < 45:
        return "orange"
    if hue < 70:
        return "yellow"
    if hue < 165:
        return "green"
    if hue < 195:
        return "teal"
    if hue < 260:
        return "blue"
    if hue < 290:
        return "purple"
    if hue < 345:
        return "pink"
    return "other"


class DesignSystemCollector:
    def __init__(self):
        self.colors = {}  # hex -> {names, pages, count}
        self.stroke_colors = {}
        self.text_styles = {}  # key -> style dict
        self.components = {}  # id -> comp dict
        self.component_sets = {}  # id -> set dict
        self.effects = {}  # key -> effect dict
        self.radii = set()
        self.spacing_gaps = set()
        self.spacing_paddings = set()
        self.spacing_details = []
        self.gradients = []
        self.page_stats = {}  # page_name -> stats

    def process_node(self, node: dict, page_name: str = "", depth: int = 0):
        node_type = node.get("type", "")
        name = node.get("name", "")

        # Colors from fills
        for fill in node.get("fills", []):
            if not fill.get("visible", True):
                continue
            if fill.get("type") == "SOLID":
                color = fill.get("color", {})
                hex_val = rgba_to_hex(color)
                if hex_val not in self.colors:
                    self.colors[hex_val] = {"names": set(), "pages": set(), "count": 0}
                self.colors[hex_val]["names"].add(name)
                self.colors[hex_val]["pages"].add(page_name)
                self.colors[hex_val]["count"] += 1
            elif fill.get("type") in ("GRADIENT_LINEAR", "GRADIENT_RADIAL", "GRADIENT_ANGULAR"):
                stops = fill.get("gradientStops", [])
                if stops:
                    gradient_colors = [rgba_to_hex(s.get("color", {})) for s in stops]
                    self.gradients.append({
                        "type": fill["type"],
                        "colors": gradient_colors,
                        "page": page_name,
                        "element": name,
                    })

        # Stroke colors
        for stroke in node.get("strokes", []):
            if stroke.get("type") == "SOLID" and stroke.get("visible", True):
                color = stroke.get("color", {})
                hex_val = rgba_to_hex(color)
                if hex_val not in self.stroke_colors:
                    self.stroke_colors[hex_val] = {"names": set(), "pages": set()}
                self.stroke_colors[hex_val]["names"].add(name)
                self.stroke_colors[hex_val]["pages"].add(page_name)

        # Text styles
        style = node.get("style", {})
        if node_type == "TEXT" and style:
            font = style.get("fontFamily", "")
            weight = style.get("fontWeight", "")
            size = style.get("fontSize", "")
            key = f"{font}|{weight}|{size}"
            if key not in self.text_styles:
                self.text_styles[key] = {
                    "fontFamily": font,
                    "fontWeight": weight,
                    "fontSize": size,
                    "lineHeightPx": style.get("lineHeightPx"),
                    "letterSpacing": style.get("letterSpacing", 0),
                    "textCase": style.get("textCase", "ORIGINAL"),
                    "pages": set(),
                    "samples": [],
                }
            self.text_styles[key]["pages"].add(page_name)
            sample = node.get("characters", "")[:60].replace("\n", " ")
            if sample and len(self.text_styles[key]["samples"]) < 3:
                self.text_styles[key]["samples"].append(sample)

        # Components
        if node_type == "COMPONENT":
            self.components[node.get("id", "")] = {
                "name": name,
                "description": node.get("description", ""),
                "page": page_name,
                "width": round(node.get("absoluteBoundingBox", {}).get("width", 0)),
                "height": round(node.get("absoluteBoundingBox", {}).get("height", 0)),
            }
        elif node_type == "COMPONENT_SET":
            children_count = len(node.get("children", []))
            self.component_sets[node.get("id", "")] = {
                "name": name,
                "description": node.get("description", ""),
                "page": page_name,
                "variants": children_count,
                "width": round(node.get("absoluteBoundingBox", {}).get("width", 0)),
                "height": round(node.get("absoluteBoundingBox", {}).get("height", 0)),
            }

        # Radii
        corner = node.get("cornerRadius")
        if corner and corner > 0:
            self.radii.add(round(corner))
        for key in ("topLeftRadius", "topRightRadius", "bottomLeftRadius", "bottomRightRadius"):
            val = node.get(key)
            if val and val > 0:
                self.radii.add(round(val))

        # Auto-layout / spacing
        layout_mode = node.get("layoutMode")
        if layout_mode:
            gap = node.get("itemSpacing", 0)
            pt = node.get("paddingTop", 0)
            pr = node.get("paddingRight", 0)
            pb = node.get("paddingBottom", 0)
            pl = node.get("paddingLeft", 0)
            if gap > 0:
                self.spacing_gaps.add(round(gap))
            for p in [pt, pr, pb, pl]:
                if p > 0:
                    self.spacing_paddings.add(round(p))
            self.spacing_details.append({
                "name": name,
                "page": page_name,
                "layoutMode": layout_mode,
                "gap": round(gap),
                "padding": f"{round(pt)}/{round(pr)}/{round(pb)}/{round(pl)}",
                "primaryAlign": node.get("primaryAxisAlignItems", ""),
                "counterAlign": node.get("counterAxisAlignItems", ""),
            })

        # Effects
        for effect in node.get("effects", []):
            if not effect.get("visible", True):
                continue
            etype = effect.get("type", "")
            ecolor = effect.get("color", {})
            offset = effect.get("offset", {})
            radius = round(effect.get("radius", 0))
            spread = round(effect.get("spread", 0))
            key = f"{etype}|{rgba_to_hex(ecolor) if ecolor else ''}|{offset.get('x',0):.0f}|{offset.get('y',0):.0f}|{radius}|{spread}"
            if key not in self.effects:
                self.effects[key] = {
                    "type": etype,
                    "color": rgba_to_hex(ecolor) if ecolor else "",
                    "offsetX": round(offset.get("x", 0)),
                    "offsetY": round(offset.get("y", 0)),
                    "blur": radius,
                    "spread": spread,
                    "pages": set(),
                    "element": name,
                }
            self.effects[key]["pages"].add(page_name)

        # Recurse
        for child in node.get("children", []):
            self.process_node(child, page_name, depth + 1)

    def process_page(self, page: dict):
        page_name = page.get("name", "?")
        self.process_node(page, page_name)


def build_spec(c: DesignSystemCollector) -> str:
    lines = []
    lines.append("# Design System Spec — Papernest CAT")
    lines.append("")
    lines.append("Source: Figma file `3t2bjqWp5FPMk7IcOknP88` (Design system - CAT)")
    lines.append("Auto-generated from full file export. Covers all 94 pages.")
    lines.append("")
    lines.append("---")
    lines.append("")

    # ===== TABLE OF CONTENTS =====
    lines.append("## Table of Contents")
    lines.append("")
    lines.append("1. [Colors](#1-colors)")
    lines.append("2. [Typography](#2-typography)")
    lines.append("3. [Spacing & Layout](#3-spacing--layout)")
    lines.append("4. [Border Radius](#4-border-radius)")
    lines.append("5. [Shadows & Effects](#5-shadows--effects)")
    lines.append("6. [Gradients](#6-gradients)")
    lines.append("7. [UI Components](#7-ui-components)")
    lines.append("8. [PPN Components (Storybook)](#8-ppn-components-storybook)")
    lines.append("9. [CSS Variables](#9-css-variables)")
    lines.append("")

    # ===== 1. COLORS =====
    lines.append("## 1. Colors")
    lines.append("")

    # Filter out unnamed gradient fills and very rare colors
    meaningful = {}
    for hex_val, info in c.colors.items():
        # Skip generic "Fill N", "Vector", "Rectangle" only names
        names = info["names"]
        generic_only = all(
            n.startswith("Fill ") or n == "Vector" or n.startswith("Rectangle")
            for n in names
        )
        # Keep if used across multiple pages or has a meaningful name
        if info["count"] >= 3 or not generic_only or len(info["pages"]) >= 2:
            best_name = max(names, key=lambda n: (not n.startswith("Fill"), not n.startswith("Rectangle"), len(n)))
            meaningful[hex_val] = {
                "name": best_name,
                "pages": info["pages"],
                "count": info["count"],
            }

    # Group by hue
    color_groups = defaultdict(list)
    for hex_val, info in meaningful.items():
        group = classify_color(hex_val)
        color_groups[group].append((hex_val, info))

    group_order = ["dark", "gray", "blue", "purple", "teal", "green", "yellow", "orange", "red", "pink", "light-gray", "white", "transparent"]
    for group in group_order:
        if group not in color_groups:
            continue
        items = sorted(color_groups[group], key=lambda x: x[0])
        lines.append(f"### {group.title()}")
        lines.append("")
        lines.append("| Color | Hex | Used in | Frequency |")
        lines.append("|-------|-----|---------|-----------|")
        for hex_val, info in items:
            pages_str = ", ".join(sorted(info["pages"])[:5])
            if len(info["pages"]) > 5:
                pages_str += f" +{len(info['pages'])-5}"
            lines.append(f"| {hex_val} | `{hex_val}` | {pages_str} | {info['count']}x |")
        lines.append("")

    # Stroke colors
    if c.stroke_colors:
        lines.append("### Stroke / Border Colors")
        lines.append("")
        lines.append("| Hex | Used in |")
        lines.append("|-----|---------|")
        for hex_val, info in sorted(c.stroke_colors.items()):
            pages = ", ".join(sorted(info["pages"])[:5])
            lines.append(f"| `{hex_val}` | {pages} |")
        lines.append("")

    # ===== 2. TYPOGRAPHY =====
    lines.append("## 2. Typography")
    lines.append("")

    # Font families
    families = sorted(set(t["fontFamily"] for t in c.text_styles.values() if t["fontFamily"]))
    lines.append(f"**Font families:** {', '.join(families)}")
    lines.append("")

    # Group by font family
    for family in families:
        styles_in_family = [
            t for t in c.text_styles.values() if t["fontFamily"] == family
        ]
        styles_in_family.sort(key=lambda t: (-t.get("fontSize", 0), -t.get("fontWeight", 0)))

        lines.append(f"### {family}")
        lines.append("")
        lines.append("| Weight | Size | Line Height | Letter Spacing | Case | Sample |")
        lines.append("|--------|------|-------------|----------------|------|--------|")

        for t in styles_in_family:
            lh = f"{t['lineHeightPx']:.1f}px" if isinstance(t['lineHeightPx'], (int, float)) and t['lineHeightPx'] else "auto"
            ls = f"{t['letterSpacing']:.1f}" if t['letterSpacing'] else "0"
            case = t.get("textCase", "ORIGINAL")
            sample = (t["samples"][0] if t["samples"] else "").replace("|", " ")[:35]
            lines.append(f"| {t['fontWeight']} | {t['fontSize']}px | {lh} | {ls} | {case} | {sample} |")
        lines.append("")

    # ===== 3. SPACING =====
    lines.append("## 3. Spacing & Layout")
    lines.append("")

    gaps = sorted(c.spacing_gaps)
    pads = sorted(c.spacing_paddings)
    lines.append(f"**Gap scale (itemSpacing):** {', '.join(str(g) + 'px' for g in gaps)}")
    lines.append("")
    lines.append(f"**Padding values:** {', '.join(str(p) + 'px' for p in pads)}")
    lines.append("")

    # Common spacing patterns
    spacing_count = defaultdict(int)
    for s in c.spacing_details:
        key = f"gap:{s['gap']}px pad:{s['padding']}"
        spacing_count[key] += 1

    common_spacing = sorted(spacing_count.items(), key=lambda x: -x[1])[:20]
    if common_spacing:
        lines.append("### Most Used Spacing Patterns")
        lines.append("")
        lines.append("| Pattern | Frequency |")
        lines.append("|---------|-----------|")
        for pattern, count in common_spacing:
            lines.append(f"| {pattern} | {count}x |")
        lines.append("")

    # ===== 4. BORDER RADIUS =====
    lines.append("## 4. Border Radius")
    lines.append("")
    radii = sorted(c.radii)
    lines.append(f"**Scale:** {', '.join(str(r) + 'px' for r in radii)}")
    lines.append("")

    # ===== 5. SHADOWS =====
    lines.append("## 5. Shadows & Effects")
    lines.append("")

    if c.effects:
        # Group by type
        effect_types = defaultdict(list)
        for eff in c.effects.values():
            effect_types[eff["type"]].append(eff)

        for etype, effects in effect_types.items():
            lines.append(f"### {etype.replace('_', ' ').title()}")
            lines.append("")
            lines.append("| Color | Offset (x, y) | Blur | Spread | Used in |")
            lines.append("|-------|---------------|------|--------|---------|")
            for eff in effects:
                pages = ", ".join(sorted(eff["pages"])[:3])
                lines.append(
                    f"| `{eff['color']}` | {eff['offsetX']}, {eff['offsetY']} | "
                    f"{eff['blur']}px | {eff['spread']}px | {pages} |"
                )
            lines.append("")
    else:
        lines.append("No effect tokens found.")
        lines.append("")

    # ===== 6. GRADIENTS =====
    lines.append("## 6. Gradients")
    lines.append("")

    if c.gradients:
        # Deduplicate by color stops
        seen = set()
        unique_gradients = []
        for g in c.gradients:
            key = f"{g['type']}|{'|'.join(g['colors'])}"
            if key not in seen:
                seen.add(key)
                unique_gradients.append(g)

        lines.append(f"**{len(unique_gradients)} unique gradients found**")
        lines.append("")
        lines.append("| Type | Colors | Used in |")
        lines.append("|------|--------|---------|")
        for g in unique_gradients[:30]:
            colors_str = " → ".join(g["colors"][:4])
            lines.append(f"| {g['type'].replace('GRADIENT_', '')} | {colors_str} | {g['page']} |")
        lines.append("")
    else:
        lines.append("No gradients found.")
        lines.append("")

    # ===== 7. UI COMPONENTS =====
    lines.append("## 7. UI Components")
    lines.append("")

    # Group component sets by page
    page_components = defaultdict(list)
    for comp_id, comp in c.component_sets.items():
        page_components[comp["page"]].append(comp)

    # Also standalone components not in sets
    set_child_ids = set()
    for comp_id, comp in c.component_sets.items():
        pass  # We track by page

    # Sort pages into categories
    foundation_pages = ["↳ Button", "↳ Icon", "↳ Colors", "↳ Typography",
                        "↳ Divider", "↳ Radius", "↳ Spacing", "↳ Shadows",
                        "↳ Layout & grids", "↳ Skeleton"]
    nav_pages = ["↳ Header", "↳ Tab"]
    ui_pages = ["Accordion", "Alert", "Alert dialog", "Arrow link", "Badge",
                "Backdrop", "Card", "Checkbox", "Collapsible", "Combobox",
                "Command", "Content/Container", "Dialog", "Drawer", "Dropdown",
                "Form-widget", "Hover card", "Info text", "Input",
                "Input fields ( Labels )", "Item list", "Popover", "Progress ",
                "Radio group", "Rating stars", "Select", "Slider", "Switch",
                "Table", "Tabs", "Tags", "Text area", "Tooltip", "Cookies",
                "↳ tag", "↳ banner"]

    categories = [
        ("Foundations", foundation_pages),
        ("Navigation", nav_pages),
        ("UI Components", ui_pages),
    ]

    for cat_name, cat_pages in categories:
        lines.append(f"### {cat_name}")
        lines.append("")
        for page_name in cat_pages:
            comps = page_components.get(page_name, [])
            if comps:
                lines.append(f"**{page_name}**")
                lines.append("")
                for comp in sorted(comps, key=lambda x: x["name"]):
                    variants = f" ({comp['variants']} variants)" if comp.get("variants") else ""
                    desc = f" — {comp['description']}" if comp.get("description") else ""
                    size = f" [{comp['width']}x{comp['height']}]" if comp.get("width") else ""
                    lines.append(f"- **{comp['name']}**{variants}{size}{desc}")
                lines.append("")

    # ===== 8. PPN COMPONENTS =====
    lines.append("## 8. PPN Components (Storybook)")
    lines.append("")
    lines.append("WordPress/Storybook components used in papernest pages.")
    lines.append("")

    ppn_pages = [p for p in page_components.keys() if p.startswith("ppn-")]
    for page_name in sorted(ppn_pages):
        comps = page_components[page_name]
        lines.append(f"### {page_name}")
        lines.append("")
        for comp in sorted(comps, key=lambda x: x["name"]):
            variants = f" ({comp['variants']} variants)" if comp.get("variants") else ""
            desc = f" — {comp['description']}" if comp.get("description") else ""
            size = f" [{comp['width']}x{comp['height']}]" if comp.get("width") else ""
            lines.append(f"- **{comp['name']}**{variants}{size}{desc}")
        lines.append("")

    # Also list non-categorized pages with components
    all_listed = set(foundation_pages + nav_pages + ui_pages + ppn_pages)
    other_pages = {p: comps for p, comps in page_components.items()
                   if p not in all_listed and comps}
    if other_pages:
        lines.append("### Other Pages with Components")
        lines.append("")
        for page_name, comps in sorted(other_pages.items()):
            lines.append(f"**{page_name}** — {len(comps)} component set(s)")
            for comp in sorted(comps, key=lambda x: x["name"])[:10]:
                variants = f" ({comp['variants']} variants)" if comp.get("variants") else ""
                lines.append(f"- {comp['name']}{variants}")
            if len(comps) > 10:
                lines.append(f"- ... +{len(comps)-10} more")
            lines.append("")

    # ===== 9. CSS VARIABLES =====
    lines.append("## 9. CSS Variables")
    lines.append("")
    lines.append("Ready-to-use CSS custom properties extracted from the design system.")
    lines.append("")
    lines.append("```css")
    lines.append(":root {")

    # Core colors (most used, skip gradients/fills)
    lines.append("  /* Core Colors */")
    core_colors = sorted(meaningful.items(), key=lambda x: -x[1]["count"])[:30]
    for hex_val, info in core_colors:
        safe_name = info["name"].lower().replace(" ", "-").replace("/", "-").replace(".", "-").replace("(", "").replace(")", "")[:30]
        lines.append(f"  --cat-{safe_name}: {hex_val};")

    lines.append("")
    lines.append("  /* Border Radius */")
    for r in radii:
        lines.append(f"  --cat-radius-{r}: {r}px;")

    lines.append("")
    lines.append("  /* Spacing */")
    for g in gaps:
        lines.append(f"  --cat-space-{g}: {g}px;")

    lines.append("")
    lines.append("  /* Typography */")
    for family in families:
        safe = family.lower().replace(" ", "-")
        lines.append(f"  --cat-font-{safe}: '{family}', sans-serif;")

    # Font sizes from text styles
    sizes = sorted(set(int(t["fontSize"]) for t in c.text_styles.values() if t.get("fontSize")))
    for size in sizes:
        lines.append(f"  --cat-text-{size}: {size}px;")

    lines.append("}")
    lines.append("```")
    lines.append("")

    # ===== STATS =====
    lines.append("---")
    lines.append("")
    lines.append("## Stats")
    lines.append("")
    lines.append(f"- **Colors:** {len(meaningful)} meaningful (from {len(c.colors)} total)")
    lines.append(f"- **Stroke colors:** {len(c.stroke_colors)}")
    lines.append(f"- **Text styles:** {len(c.text_styles)}")
    lines.append(f"- **Font families:** {len(families)}")
    lines.append(f"- **Component sets:** {len(c.component_sets)}")
    lines.append(f"- **Components:** {len(c.components)}")
    lines.append(f"- **Effects:** {len(c.effects)}")
    lines.append(f"- **Gradients:** {len(c.gradients)}")
    lines.append(f"- **Border radii:** {len(c.radii)} values")
    lines.append(f"- **Gap values:** {len(c.spacing_gaps)}")
    lines.append(f"- **Padding values:** {len(c.spacing_paddings)}")

    return "\n".join(lines)


def main():
    print("Loading Figma file dump...")
    data = json.loads(INPUT_PATH.read_text())
    print(f"File: {data.get('name', '?')}")

    collector = DesignSystemCollector()

    pages = data.get("document", {}).get("children", [])
    print(f"Processing {len(pages)} pages...")

    for i, page in enumerate(pages):
        page_name = page.get("name", f"page_{i}")
        # Skip separator pages and cover
        if page_name.startswith("-----") or page_name == "🖼️ COVER":
            continue
        collector.process_page(page)
        comp_count = len([cs for cs in collector.component_sets.values() if cs["page"] == page_name])
        if comp_count > 0:
            print(f"  [{i+1}/{len(pages)}] {page_name}: {comp_count} component sets")

    print("\nGenerating spec...")
    spec_content = build_spec(collector)

    spec_path = OUTPUT_DIR / "DESIGN_SYSTEM_SPEC.md"
    spec_path.write_text(spec_content)
    print(f"Saved: {spec_path}")
    print(f"Size: {len(spec_content)} chars, {spec_content.count(chr(10))} lines")

    # Also save a compact CSS file
    css_lines = [":root {"]
    # Top colors by usage
    color_by_count = sorted(collector.colors.items(), key=lambda x: -x[1]["count"])
    seen_hex = set()
    css_lines.append("  /* Colors (by usage frequency) */")
    for hex_val, info in color_by_count[:40]:
        if hex_val in seen_hex:
            continue
        seen_hex.add(hex_val)
        best_name = max(info["names"], key=lambda n: (not n.startswith("Fill"), len(n)))
        safe = best_name.lower().replace(" ", "-").replace("/", "-")[:25]
        css_lines.append(f"  --cat-{safe}: {hex_val};")

    css_lines.append("\n  /* Radius */")
    for r in sorted(collector.radii):
        css_lines.append(f"  --cat-radius-{r}: {r}px;")

    css_lines.append("\n  /* Spacing gaps */")
    for g in sorted(collector.spacing_gaps):
        css_lines.append(f"  --cat-gap-{g}: {g}px;")

    families = sorted(set(t["fontFamily"] for t in collector.text_styles.values() if t["fontFamily"]))
    css_lines.append("\n  /* Fonts */")
    for f in families:
        safe = f.lower().replace(" ", "-")
        css_lines.append(f"  --cat-font-{safe}: '{f}', sans-serif;")

    css_lines.append("}")
    css_path = OUTPUT_DIR / "design_tokens.css"
    css_path.write_text("\n".join(css_lines))
    print(f"CSS saved: {css_path}")


if __name__ == "__main__":
    main()
