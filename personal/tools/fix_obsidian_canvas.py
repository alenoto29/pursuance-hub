#!/usr/bin/env python3
"""Make graphify's Obsidian canvas readable in the exported vault.

Graphify's canvas export is dense by default. This script rewrites the canvas
with vault-relative file paths, larger cards, wider community groups, and
unlabeled edges to reduce visual clutter in Obsidian.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


NODE_W = 360
NODE_H = 96
NODE_GAP_X = 90
NODE_GAP_Y = 62
GROUP_PAD_X = 70
GROUP_PAD_TOP = 145
GROUP_PAD_BOTTOM = 70
GROUP_GAP_X = 360
GROUP_GAP_Y = 300
GROUPS_PER_ROW = 3


def _center(node: dict) -> tuple[float, float]:
    return (
        float(node.get("x", 0)) + float(node.get("width", 0)) / 2,
        float(node.get("y", 0)) + float(node.get("height", 0)) / 2,
    )


def _contains(group: dict, node: dict) -> bool:
    cx, cy = _center(node)
    return (
        group["x"] <= cx <= group["x"] + group["width"]
        and group["y"] <= cy <= group["y"] + group["height"]
    )


def _group_for_node(groups: list[dict], node: dict) -> str | None:
    containing = [g for g in groups if _contains(g, node)]
    if containing:
        containing.sort(key=lambda g: g["width"] * g["height"])
        return containing[0]["id"]
    return None


def fix_canvas(path: Path) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    nodes = data.get("nodes", [])
    groups = [node for node in nodes if node.get("type") == "group"]
    files = [node for node in nodes if node.get("type") != "group"]

    by_group: dict[str, list[dict]] = {group["id"]: [] for group in groups}
    ungrouped: list[dict] = []

    for node in files:
        if node.get("type") == "file" and node.get("file"):
            node["file"] = Path(node["file"]).name

        group_id = _group_for_node(groups, node)
        if group_id:
            by_group[group_id].append(node)
        else:
            ungrouped.append(node)

    row_y = 0
    for row_start in range(0, len(groups), GROUPS_PER_ROW):
        row_groups = groups[row_start : row_start + GROUPS_PER_ROW]
        row_layout: list[tuple[dict, int, int, int, int]] = []

        for group in row_groups:
            members = by_group.get(group["id"], [])
            count = max(1, len(members))
            cols = 4 if count >= 18 else 3 if count >= 8 else 2
            rows = math.ceil(count / cols)
            width = GROUP_PAD_X * 2 + cols * NODE_W + (cols - 1) * NODE_GAP_X
            height = GROUP_PAD_TOP + rows * NODE_H + (rows - 1) * NODE_GAP_Y + GROUP_PAD_BOTTOM
            row_layout.append((group, cols, rows, width, height))

        row_height = max(layout[4] for layout in row_layout)
        x = 0

        for group, cols, _rows, width, height in row_layout:
            group["x"] = x
            group["y"] = row_y
            group["width"] = width
            group["height"] = max(height, row_height)

            members = by_group.get(group["id"], [])
            for index, node in enumerate(members):
                col = index % cols
                row = index // cols
                node["x"] = x + GROUP_PAD_X + col * (NODE_W + NODE_GAP_X)
                node["y"] = row_y + GROUP_PAD_TOP + row * (NODE_H + NODE_GAP_Y)
                node["width"] = NODE_W
                node["height"] = NODE_H

            x += width + GROUP_GAP_X

        row_y += row_height + GROUP_GAP_Y

    if ungrouped:
        x = 0
        for index, node in enumerate(ungrouped):
            col = index % 4
            row = index // 4
            node["x"] = x + col * (NODE_W + NODE_GAP_X)
            node["y"] = row_y + row * (NODE_H + NODE_GAP_Y)
            node["width"] = NODE_W
            node["height"] = NODE_H

    for edge in data.get("edges", []):
        edge.pop("label", None)

    path.write_text(json.dumps(data, ensure_ascii=False, indent="\t") + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Fix graphify Obsidian canvas readability.")
    parser.add_argument(
        "canvas",
        nargs="?",
        default="graphify-out/obsidian/graph.canvas",
        help="Path to graph.canvas",
    )
    args = parser.parse_args()
    fix_canvas(Path(args.canvas))


if __name__ == "__main__":
    main()
