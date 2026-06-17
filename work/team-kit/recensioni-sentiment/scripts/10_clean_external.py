"""
10_clean_external.py
Pulisce i CSV prodotti da scraper esterni (Kimi/DeepSeek) in external_scraping/.

Filtri applicati (in ordine, sullo schema CSV: supplier,text,author,platform,source_url,date,notes):
  1. Length 30-2000 chars (più stretto di 06_clean per gold standard)
  2. Niente link esterni / spam
  3. Lingua IT (langdetect > 0.9)
  4. Date cutoff (se date presente; se vuota, mantieni — LLM spesso non popola)
  5. Brand confusion: skip se testo matcha keywords_negative del fornitore
  6. Supplier mention: testo o notes deve contenere alias del fornitore
  7. No domande pure (?> .+!)
  8. No profanity hard / attack-rant
  9. Min relevance: ≥1 keyword energia
  10. Min unique words ratio (anti spam/copy-paste): >= 0.4
  11. Dedup intra-CSV (text_norm[:120], author)
  12. Dedup vs MAIN xlsx (sheet del fornitore)

Output:
  processed_data/{supplier}/external_cleaned.json   (schema MAIN-compatible)
  processed_data/SUMMARY_external.md                (report aggregato)

Usage:
  python3 scripts/10_clean_external.py
  python3 scripts/10_clean_external.py --supplier illumia
  python3 scripts/10_clean_external.py --skip-main-dedup    # se MAIN ancora vuoto per il fornitore
"""

import argparse
import csv
import json
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

from langdetect import detect_langs, DetectorFactory
import openpyxl

DetectorFactory.seed = 42

ROOT = Path(__file__).parent.parent

with open(ROOT / "config.json") as f:
    config = json.load(f)

parser = argparse.ArgumentParser()
parser.add_argument("--supplier", choices=list(config["suppliers"].keys()))
parser.add_argument("--skip-main-dedup", action="store_true")
parser.add_argument("--csv-dir", default="external_scraping")
args = parser.parse_args()

CUTOFF = datetime.fromisoformat(config["meta"]["cutoff_date"]).replace(tzinfo=timezone.utc)
MIN_CHARS = 30
MAX_CHARS = config["meta"]["max_comment_chars"]
LANG_CONF = config["meta"]["lang_confidence_threshold"]
MAIN_XLSX = ROOT / "MAIN SCRAPING RECENSIONI.xlsx"
CSV_DIR = ROOT / args.csv_dir
OUT_SUMMARY = ROOT / "processed_data" / "SUMMARY_external.md"

ENERGY_KEYWORDS = [
    "luce", "gas", "energia", "elettrica", "elettrico", "elettricità",
    "bolletta", "bollette", "fattura", "consumi", "consumo",
    "contratto", "offerta", "tariffa", "tariffe", "prezzo", "costo",
    "fisso", "variabile", "bioraria", "monoraria",
    "fornitore", "fornitura", "voltura", "cambio fornitore",
    "allaccio", "allacciamento", "mercato libero", "mercato tutelato",
    "assistenza", "customer", "servizio clienti", "call center",
    "reclamo", "rimborso", "disdetta", "cancellazione",
    "fatturazione", "addebito", "pagamento", "domiciliazione",
    "kwh", "pod", "pdr", "contatore", "lettura",
    "kw", "potenza impegnata",
    "truffa", "fregatura", "scam", "raggiro",
    "app", "area clienti", "portale",
    "attivazione", "disattivazione", "subentro", "rescissione",
    "penale", "caparra",
]

SPAM_PATTERNS = [
    re.compile(p, re.IGNORECASE)
    for p in config.get("spam_patterns", {}).get("link_patterns", [
        r"bit\.ly", r"t\.me", r"onlyfans", r"whatsapp\.com/channel",
    ])
]

PROFANITY_IT = {
    "cazzo", "minchia", "vaffanculo", "fanculo", "stronzo", "stronza",
    "coglione", "coglioni", "bastardo", "bastarda", "puttana", "troia",
    "vaffa", "affanculo", "fottuto", "fottuta", "fancul", "stronzi",
}

ATTACK_PATTERNS = [
    re.compile(r"\b(truffatori|truffatore|ladri|ladro|imbroglioni|imbroglione)\b", re.IGNORECASE),
    re.compile(r"\b(siete (tutti )?una merda|peggior (azienda|fornitore|servizio))\b", re.IGNORECASE),
    re.compile(r"\b(vigliacchi|schifosi|parassiti)\b", re.IGNORECASE),
]

LOW_SUBSTANCE_PATTERNS = [
    re.compile(p, re.IGNORECASE)
    for p in [
        r"^(brutto|pessimo|terribile|orribile|schifo|fa schifo|una schifezza)$",
        r"^(non (funziona|va)|mai più|basta)$",
        r"^(evitatelo|scappate|non iscrivetevi)$",
    ]
]


def normalize_text(t: str) -> str:
    t = t.lower().strip()
    t = unicodedata.normalize("NFKD", t)
    t = re.sub(r"[^\w\s]", " ", t)
    t = re.sub(r"\s+", " ", t)
    return t


def is_italian(text: str) -> bool:
    try:
        langs = detect_langs(text)
        top = langs[0]
        return top.lang == "it" and top.prob >= LANG_CONF
    except Exception:
        return False


def has_external_link(text: str) -> bool:
    return bool(re.search(r"https?://", text)) or any(p.search(text) for p in SPAM_PATTERNS)


def energy_score(text: str) -> int:
    tl = text.lower()
    return sum(1 for kw in ENERGY_KEYWORDS if kw in tl)


def is_question(text: str) -> bool:
    t = text.strip()
    if not t.endswith("?"):
        return False
    return t.count("?") > t.count(".") + t.count("!")


def has_profanity(text: str) -> bool:
    words = set(normalize_text(text).split())
    return bool(words & PROFANITY_IT)


def is_attack_rant(text: str) -> bool:
    return any(p.search(text) for p in ATTACK_PATTERNS)


def is_low_substance(text: str) -> bool:
    s = text.strip().lower().rstrip("!.")
    return any(p.match(s) for p in LOW_SUBSTANCE_PATTERNS)


def unique_word_ratio(text: str) -> float:
    words = normalize_text(text).split()
    if not words:
        return 0.0
    return len(set(words)) / len(words)


def parse_date(raw):
    if not raw or not raw.strip():
        return None
    try:
        s = raw.strip().replace("Z", "+00:00")
        dt = datetime.fromisoformat(s) if "T" in s else datetime.fromisoformat(s + "T00:00:00+00:00")
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception:
        return None


def supplier_aliases(supplier_key: str, cfg: dict) -> list[str]:
    al = [kw.lower() for kw in cfg["keywords_positive"] if len(kw) >= 4]
    al.append(cfg["display_name"].lower())
    al.append(supplier_key.lower())
    return list(set(al))


def matches_negative(text: str, neg_keywords: list[str]) -> bool:
    tl = text.lower()
    for kw in neg_keywords:
        if re.search(r'\b' + re.escape(kw.lower()) + r'\b', tl):
            return True
    return False


def mentions_supplier(text: str, notes: str, aliases: list[str]) -> bool:
    blob = (text + " " + (notes or "")).lower()
    return any(a in blob for a in aliases)


def load_main_existing(supplier_key: str) -> set[tuple[str, str]]:
    """Carica (text_norm[:120], author) dal sheet MAIN del fornitore."""
    if not MAIN_XLSX.exists():
        return set()
    sheet_name = supplier_key.upper()
    wb = openpyxl.load_workbook(MAIN_XLSX, data_only=True, read_only=True)
    if sheet_name not in wb.sheetnames:
        return set()
    ws = wb[sheet_name]
    seen = set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        text, author = row[0], row[1] if len(row) > 1 else ""
        if isinstance(text, str) and text.strip():
            key = (normalize_text(text)[:120], (author or "").strip().lower())
            seen.add(key)
    return seen


def process_supplier(supplier_key: str, supplier_cfg: dict) -> dict:
    csv_path = CSV_DIR / f"{supplier_key}.csv"
    out_dir = ROOT / "processed_data" / supplier_key
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "external_cleaned.json"

    if not csv_path.exists():
        return {"missing": True, "supplier": supplier_key}

    aliases = supplier_aliases(supplier_key, supplier_cfg)
    neg_keywords = supplier_cfg.get("keywords_negative", [])

    main_seen = set() if args.skip_main_dedup else load_main_existing(supplier_key)
    intra_seen = set()

    cnt = {k: 0 for k in [
        "raw", "skip_length", "skip_link", "skip_lang", "skip_date",
        "skip_negative", "skip_supplier", "skip_question", "skip_profanity",
        "skip_attack", "skip_low_substance", "skip_relevance", "skip_unique_ratio",
        "skip_dedup_intra", "skip_dedup_main", "kept",
    ]}
    cnt["per_platform"] = {}

    cleaned = []
    with csv_path.open(encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            cnt["raw"] += 1
            text = (row.get("text") or "").strip()
            author = (row.get("author") or "").strip()
            platform = (row.get("platform") or "").strip().lower()
            url = (row.get("source_url") or "").strip()
            date_raw = (row.get("date") or "").strip()
            notes = (row.get("notes") or "").strip()

            if not (MIN_CHARS <= len(text) <= MAX_CHARS):
                cnt["skip_length"] += 1
                continue
            if has_external_link(text):
                cnt["skip_link"] += 1
                continue
            if not is_italian(text):
                cnt["skip_lang"] += 1
                continue

            pub_date = parse_date(date_raw)
            if pub_date is not None and pub_date < CUTOFF:
                cnt["skip_date"] += 1
                continue

            if neg_keywords and matches_negative(text, neg_keywords):
                cnt["skip_negative"] += 1
                continue

            if not mentions_supplier(text, notes, aliases):
                cnt["skip_supplier"] += 1
                continue

            if is_question(text):
                cnt["skip_question"] += 1
                continue
            if has_profanity(text):
                cnt["skip_profanity"] += 1
                continue
            if is_attack_rant(text):
                cnt["skip_attack"] += 1
                continue
            if is_low_substance(text):
                cnt["skip_low_substance"] += 1
                continue
            if energy_score(text) < 1:
                cnt["skip_relevance"] += 1
                continue
            if unique_word_ratio(text) < 0.4:
                cnt["skip_unique_ratio"] += 1
                continue

            key = (normalize_text(text)[:120], author.lower())
            if key in intra_seen:
                cnt["skip_dedup_intra"] += 1
                continue
            if key in main_seen:
                cnt["skip_dedup_main"] += 1
                continue
            intra_seen.add(key)

            cleaned.append({
                "supplier": supplier_key,
                "text": text,
                "author": author,
                "platform": platform,
                "source_url": url,
                "date": pub_date.isoformat() if pub_date else "",
                "notes": notes,
            })
            cnt["kept"] += 1
            cnt["per_platform"][platform] = cnt["per_platform"].get(platform, 0) + 1

    out_file.write_text(json.dumps(cleaned, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"supplier": supplier_key, "stats": cnt, "out_file": str(out_file)}


def main():
    targets = (
        {args.supplier: config["suppliers"][args.supplier]}
        if args.supplier
        else config["suppliers"]
    )
    # Skip Fase 1 done — già in MAIN sheet
    skip = set(config["meta"].get("phase1_done", []))

    results = []
    for k, cfg in targets.items():
        if k in skip and not args.supplier:
            continue
        print(f"\n[{k}] {cfg['display_name']}")
        r = process_supplier(k, cfg)
        if r.get("missing"):
            print(f"  CSV mancante: external_scraping/{k}.csv")
        else:
            s = r["stats"]
            skipped_total = s["raw"] - s["kept"]
            print(f"  raw={s['raw']} kept={s['kept']} skipped={skipped_total}")
            print(f"  per platform: {s['per_platform']}")
        results.append(r)

    # SUMMARY
    lines = [f"# External cleaning summary — {datetime.now(timezone.utc).isoformat()}", ""]
    lines.append("| Fornitore | Raw | Kept | Lang | Supp | Neg | Link | Len | Question | Relev | Dedup | ≥20? |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in results:
        if r.get("missing"):
            lines.append(f"| {r['supplier']} | — | — | — | — | — | — | — | — | — | — | ❌ no CSV |")
            continue
        s = r["stats"]
        ok = "✅" if s["kept"] >= 20 else ("⚠️" if s["kept"] >= 10 else "❌")
        lines.append(
            f"| {r['supplier']} | {s['raw']} | {s['kept']} | {s['skip_lang']} | "
            f"{s['skip_supplier']} | {s['skip_negative']} | {s['skip_link']} | "
            f"{s['skip_length']} | {s['skip_question']} | {s['skip_relevance']} | "
            f"{s['skip_dedup_intra']+s['skip_dedup_main']} | {ok} |"
        )
    OUT_SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    OUT_SUMMARY.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n→ Summary: {OUT_SUMMARY}")


if __name__ == "__main__":
    main()
