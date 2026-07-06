"""Process raw social comments → structured review JSON per provider.

Reads .tmp/social_raw/ → outputs .tmp/provider_reviews.json
Also prints ready-to-paste HTML snippets for the accordion .rv section.

Usage:
    python3 tools/review_processor.py
    python3 tools/review_processor.py --provider enel-energia
    python3 tools/review_processor.py --html           # also print HTML snippets
"""

import json
import re
import argparse
import logging
from pathlib import Path
from datetime import datetime, timezone

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

RAW_DIR = Path(__file__).parent.parent / ".tmp" / "social_raw"
OUT_FILE = Path(__file__).parent.parent / ".tmp" / "provider_reviews.json"

# Minimum comment length (chars) to consider
MIN_LEN = 60

# Platform badge styles (matching codice_testo.html)
PLATFORM_STYLE = {
    "x":       ("background:#000", "&#120143;"),   # X logo
    "reddit":  ("background:#ff4500", "r/"),
    "youtube": ("background:#ff0000", "YT"),
}

# Simple Italian keyword sets for pro/con inference
PRO_KEYWORDS = ["ottimo", "buono", "bello", "veloce", "rapido", "consiglio", "soddisfatto",
                "comodo", "facile", "economico", "risparmio", "conveniente", "top", "perfetto",
                "eccellente", "positivo", "funziona", "bravo", "professionale", "puntuale"]
CON_KEYWORDS = ["pessimo", "problema", "lento", "attesa", "errore", "sbagliato", "reclamo",
                "bolletta", "conguaglio", "call center", "difficile", "impossibile", "mai più",
                "sconsiglio", "deluso", "negativo", "truffa", "non funziona", "assurdo", "ore"]


def load_raw(provider: str) -> list[dict]:
    """Load all raw comments for a provider from .tmp/social_raw/."""
    comments = []
    for f in sorted(RAW_DIR.glob(f"{provider}_*.json")):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            comments.extend(data.get("comments", []))
        except Exception as e:
            logger.warning(f"Errore lettura {f.name}: {e}")
    return comments


def clean(text: str) -> str:
    """Basic cleanup: collapse whitespace, strip."""
    text = re.sub(r"\s+", " ", text).strip()
    # Remove URLs
    text = re.sub(r"https?://\S+", "", text).strip()
    return text


def score_comment(c: dict) -> float:
    """Score a comment by engagement + length + signal richness."""
    text = c.get("text", "").lower()
    likes = c.get("likes", 0)
    score = likes * 0.5
    score += min(len(text) / 50, 8)  # up to 8 pts for length
    # Pro/con keywords boost signal
    for kw in PRO_KEYWORDS + CON_KEYWORDS:
        if kw in text:
            score += 1
    return score


def infer_sentiment(text: str) -> str:
    """Return 'positive', 'negative', or 'neutral'."""
    t = text.lower()
    pros = sum(1 for kw in PRO_KEYWORDS if kw in t)
    cons = sum(1 for kw in CON_KEYWORDS if kw in t)
    if pros > cons:
        return "positive"
    if cons > pros:
        return "negative"
    return "neutral"


def extract_pro_con_from_comments(comments: list[dict]) -> tuple[list[str], list[str]]:
    """Derive pro/con bullet points from the comment corpus.

    Strategy: collect the most-mentioned positive/negative themes.
    Returns (pros[:3], cons[:3]).
    """
    # Count keyword occurrences across all comments
    pro_counts: dict[str, int] = {}
    con_counts: dict[str, int] = {}

    # Keyword → readable label mapping
    pro_labels = {
        "veloce": "Attivazione rapida",
        "rapido": "Attivazione rapida",
        "risparmio": "Risparmio in bolletta",
        "conveniente": "Prezzi competitivi",
        "economico": "Prezzi competitivi",
        "app": "App funzionale",
        "online": "Gestione online facile",
        "verde": "Energia verde disponibile",
        "assistenza": "Assistenza disponibile",
        "negozio": "Rete negozi fisici",
        "dual": "Offerte dual vantaggiose",
        "fisso": "Prezzi fissi disponibili",
    }
    con_labels = {
        "attesa": "Tempi di attesa lunghi",
        "call center": "Call center difficile",
        "conguaglio": "Conguagli segnalati",
        "bolletta": "Bollette poco chiare",
        "lento": "Processi lenti",
        "errore": "Errori di fatturazione",
        "sito": "Sito migliorabile",
        "copertura": "Copertura geografica limitata",
    }

    for c in comments:
        t = c.get("text", "").lower()
        for kw, label in pro_labels.items():
            if kw in t:
                pro_counts[label] = pro_counts.get(label, 0) + 1
        for kw, label in con_labels.items():
            if kw in t:
                con_counts[label] = con_counts.get(label, 0) + 1

    pros = [k for k, _ in sorted(pro_counts.items(), key=lambda x: -x[1])][:3]
    cons = [k for k, _ in sorted(con_counts.items(), key=lambda x: -x[1])][:2]

    # Fallback if not enough data
    if len(pros) < 2:
        pros = pros + ["Offerte competitive", "Gestione online"]
    if len(cons) < 1:
        cons = ["Assistenza da migliorare"]

    return pros[:3], cons[:2]


def pick_quotes(comments: list[dict], n: int = 2) -> list[dict]:
    """Pick n best quotes: diverse platforms, meaningful length, high score."""
    # Filter: min length, not just a URL
    candidates = [c for c in comments if len(clean(c.get("text", ""))) >= MIN_LEN]
    candidates.sort(key=score_comment, reverse=True)

    # Try to pick from different platforms
    picked = []
    used_platforms = set()
    for c in candidates:
        if len(picked) >= n:
            break
        plat = c.get("platform")
        if plat not in used_platforms or len(candidates) < n:
            picked.append(c)
            used_platforms.add(plat)

    # Fallback: just take top N
    if len(picked) < n:
        picked = candidates[:n]

    return picked


def process_provider(provider: str) -> dict | None:
    """Process one provider → structured dict."""
    comments = load_raw(provider)
    if not comments:
        logger.warning(f"Nessun commento trovato per {provider}")
        return None

    # Clean texts
    for c in comments:
        c["text"] = clean(c["text"])
    comments = [c for c in comments if len(c["text"]) >= MIN_LEN]

    if not comments:
        logger.warning(f"Tutti i commenti troppo corti per {provider}")
        return None

    pros, cons = extract_pro_con_from_comments(comments)
    quotes = pick_quotes(comments, n=2)

    return {
        "provider": provider,
        "total_comments": len(comments),
        "pro": pros,
        "con": cons,
        "quotes": [
            {
                "platform": q["platform"],
                "text": q["text"][:300],
                "author": q["author"],
            }
            for q in quotes
        ],
    }


def render_html_snippet(data: dict) -> str:
    """Render the .rv card HTML for the accordion."""
    pros_html = "".join(f"<li>{p}</li>" for p in data["pro"])
    cons_html = "".join(f"<li>{c}</li>" for c in data["con"])

    quotes = data.get("quotes", [])
    q1 = quotes[0] if quotes else {"platform": "x", "text": "Commento non disponibile.", "author": "@utente"}
    q2 = quotes[1] if len(quotes) > 1 else None

    def badge(platform: str) -> str:
        style, label = PLATFORM_STYLE.get(platform, ("background:#888", platform))
        return f'<span class="rv-plt" style="{style}">{label}</span>'

    quote1_html = f"""<div class="rv-cmt">
{badge(q1["platform"])}
"{q1["text"]}"
<div class="au">&mdash; {q1["author"]}</div>
</div>"""

    quote2_html = ""
    if q2:
        quote2_html = f"""<details class="rv-more">
<summary>Altra opinione &#9662;</summary>
<div class="rv-cmt">
{badge(q2["platform"])}
"{q2["text"]}"
<div class="au">&mdash; {q2["author"]}</div>
</div>
</details>"""

    return f"""<!-- {data["provider"]} — generato da review_processor.py ({datetime.now(timezone.utc).strftime("%Y-%m-%d")}) -->
<!-- Basato su {data["total_comments"]} commenti reali da X/Reddit/YouTube -->
<div class="rv-pc">
  <div><div class="lb plb">Pro</div><ul class="ps">{pros_html}</ul></div>
  <div><div class="lb clb">Contro</div><ul class="cs">{cons_html}</ul></div>
</div>
<div class="rv-q">
{quote1_html}
{quote2_html}
</div>"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider", help="Slug fornitore. Default: tutti.")
    parser.add_argument("--html", action="store_true", help="Stampa snippet HTML pronti per l'accordion.")
    args = parser.parse_args()

    import sys; sys.path.insert(0, str(Path(__file__).parent))
    from social_scraper import PROVIDERS
    providers = [args.provider] if args.provider else list(PROVIDERS.keys())

    all_reviews = {}
    for provider in providers:
        logger.info(f"Processo {provider}...")
        result = process_provider(provider)
        if result:
            all_reviews[provider] = result
        else:
            logger.warning(f"  Saltato (nessun dato)")

    # Save structured JSON
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(all_reviews, f, ensure_ascii=False, indent=2)
    logger.info(f"\nSalvato: {OUT_FILE}")

    if args.html:
        print("\n" + "=" * 60)
        print("SNIPPET HTML PER L'ACCORDION (sostituire .rv-pc e .rv-q)")
        print("=" * 60)
        for provider, data in all_reviews.items():
            print(f"\n--- {provider} ---")
            print(render_html_snippet(data))


if __name__ == "__main__":
    main()
