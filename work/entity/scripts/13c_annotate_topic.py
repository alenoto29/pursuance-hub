#!/usr/bin/env python3
"""Step 13c — annotate map_v3.json files in-place with topic_id + topic_keywords."""

import json
from pathlib import Path

TMP_DIR = Path(__file__).parent.parent / ".tmp"
DATA_DIR = Path(__file__).parent.parent / "data"


def main():
    clusters = json.loads((TMP_DIR / "topic_clusters.json").read_text())
    url_to_topic = {
        entry["url"]: (entry["topic_id"], entry["topic_keywords"])
        for entry in clusters
    }

    updated_files = 0
    updated_pages = 0

    for path in sorted(DATA_DIR.glob("*_map_v3.json")):
        d = json.loads(path.read_text())
        changed = False
        for page in d.get("pages", []):
            url = page["url"]
            if url in url_to_topic:
                topic_id, topic_keywords = url_to_topic[url]
                page["topic_id"] = topic_id
                page["topic_keywords"] = topic_keywords
                updated_pages += 1
                changed = True
        if changed:
            path.write_text(json.dumps(d, ensure_ascii=False, indent=2))
            updated_files += 1

    print(f"Updated {updated_pages} pages across {updated_files} files.")


if __name__ == "__main__":
    main()
