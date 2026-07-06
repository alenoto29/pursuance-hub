#!/usr/bin/env python3
"""Create a provider review-summary draft from the bundled HTML template."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


def js_guard_from_slug(slug: str) -> str:
    parts = [part for part in re.split(r"[^A-Za-z0-9]+", slug) if part]
    guard = "".join(part[:1].upper() + part[1:] for part in parts) or "Provider"
    if guard[0].isdigit():
        guard = "Provider" + guard
    return guard


def normalized_review_url(url: str) -> str:
    return url.rstrip("/") + "/"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider-slug", required=True)
    parser.add_argument("--provider-name", required=True)
    parser.add_argument("--review-url", required=True)
    parser.add_argument("--score", default="{{score}}")
    parser.add_argument("--comments", default="{{comment_count_label}}")
    parser.add_argument("--rank", default="{{rank_number}}")
    parser.add_argument("--rank-total", default="{{rank_total_label}}")
    parser.add_argument("--cluster-url")
    parser.add_argument("--out")
    args = parser.parse_args()

    skill_dir = Path(__file__).resolve().parents[1]
    template = skill_dir / "references" / "provider-review-summary-template.html"
    html = template.read_text(encoding="utf-8")

    review_url = normalized_review_url(args.review_url)
    cluster_url = args.cluster_url or (review_url + "#cluster-tariffe-risparmio")
    ns = f"ppn-{args.provider_slug}-review-brief"
    summary_copy = (
        "TODO: scrivi una frase breve con <strong>aspetti apprezzati</strong> "
        "e <strong>aspetti da valutare</strong> basata sui commenti social."
    )

    replacements = {
        "{{ns}}": ns,
        "{{provider_slug}}": args.provider_slug,
        "{{js_guard}}": js_guard_from_slug(args.provider_slug),
        "{{provider_name}}": args.provider_name,
        "{{score}}": args.score,
        "{{comment_count_label}}": args.comments,
        "{{rank_number}}": args.rank.lstrip("#"),
        "{{rank_total_label}}": args.rank_total,
        "{{review_url}}": review_url,
        "{{cluster_url}}": cluster_url,
        "{{summary_copy}}": summary_copy,
        "{{comment_card_1}}": "<!-- TODO: inserisci la prima card commento reale -->",
        "{{comment_card_2}}": "<!-- TODO: inserisci la seconda card commento reale -->",
        "{{comment_card_3_mobile_hidden}}": "<!-- TODO: inserisci la terza card reale con class is-mobile-hidden -->",
        "{{blurred_platform_class}}": "youtube",
        "{{blurred_platform_label}}": "TODO platform",
        "{{blurred_author}}": "TODO author",
        "{{blurred_quote_preview}}": "TODO quote preview",
        "{{blurred_link_label}}": "TODO link label",
    }

    for old, new in replacements.items():
        html = html.replace(old, new)

    out = Path(args.out) if args.out else Path.cwd() / f"{args.provider_slug}-review-summary-draft.html"
    out.write_text(html, encoding="utf-8")
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
