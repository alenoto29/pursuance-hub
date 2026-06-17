"""
06_clean.py
Pulisce e filtra i commenti raw per produrre cleaned.json per fornitore.

Filtri applicati (in ordine):
  1. Date cutoff (raw_date >= config.meta.cutoff_date)
  2. Length 20–2000 chars
  3. Niente link esterni (http/bit.ly/t.me)
  4. langdetect IT > 0.9
  5. Relevance: almeno 1 keyword energia/utility in italiano
  6. Dedup su (normalized_text, author)
  7. Flag profanity (non rimuove, flagga)

Output:
  processed_data/{supplier}/cleaned.json
  processed_data/SUMMARY.md

Usage:
  python3 scripts/06_clean.py
  python3 scripts/06_clean.py --supplier enel
  python3 scripts/06_clean.py --min-relevance 2   # almeno 2 keyword energia
"""

import argparse
import json
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from langdetect import detect_langs, DetectorFactory

DetectorFactory.seed = 42  # riproducibilità

ROOT = Path(__file__).parent.parent
load_dotenv(ROOT / ".env")

with open(ROOT / "config.json") as f:
    config = json.load(f)

parser = argparse.ArgumentParser()
parser.add_argument("--supplier", choices=list(config["suppliers"].keys()))
parser.add_argument("--min-relevance", type=int, default=1,
                    help="Minimo numero di keyword energia nel testo (default: 1)")
args = parser.parse_args()

CUTOFF = datetime.fromisoformat(config["meta"]["cutoff_date"]).replace(tzinfo=timezone.utc)
MIN_CHARS = config["meta"]["min_comment_chars"]
MAX_CHARS = config["meta"]["max_comment_chars"]
LANG_CONF = config["meta"]["lang_confidence_threshold"]
MIN_RELEVANCE = args.min_relevance

suppliers_to_run = (
    {args.supplier: config["suppliers"][args.supplier]}
    if args.supplier
    else config["suppliers"]
)

# Keywords energia/utility italiane — se nessuna presente, commento fuori tema
ENERGY_KEYWORDS = [
    # prodotto/servizio
    "luce", "gas", "energia", "elettrica", "elettrico", "elettricità",
    "bolletta", "bollette", "fattura", "consumi", "consumo",
    # contratto/offerta
    "contratto", "offerta", "tariffa", "tariffe", "prezzo", "costo",
    "fisso", "variabile", "bioraria", "monoraria",
    "fornitore", "fornitura", "voltura", "cambio fornitore",
    "allaccio", "allacciamento", "mercato libero", "mercato tutelato",
    # assistenza/esperienza
    "assistenza", "customer", "servizio clienti", "call center",
    "reclamo", "rimborso", "disdetta", "cancellazione",
    "fatturazione", "addebito", "pagamento", "domiciliazione",
    # tecnico
    "kwh", "kw/h", "pod", "pdr", "contatore", "lettura",
    "kw", "megawatt", "voltaggio", "potenza impegnata",
    # nomi fornitori (cattura menzioni esplicite in contesto)
    "enel energia", "enel mercato", "eni plenitude", "iren mercato",
    "iren luce", "iren gas",
    # esperienze comuni
    "truffa", "fregatura", "fregati", "scam", "raggiro",
    "app", "area clienti", "portale", "online",
    # operazioni
    "attivazione", "disattivazione", "subentro", "rescissione",
    "penale", "caparra",
]

SPAM_PATTERNS = [
    re.compile(p, re.IGNORECASE)
    for p in config.get("spam_patterns", {}).get("link_patterns", [
        r"bit\.ly", r"t\.me", r"onlyfans", r"whatsapp\.com/channel",
    ])
]

# Profanità IT — scartare commenti con queste parole (non postabili su landing)
PROFANITY_IT = {
    "cazzo", "minchia", "vaffanculo", "fanculo", "stronzo", "stronza",
    "coglione", "coglioni", "idiota", "deficiente", "imbecille",
    "bastardo", "bastarda", "puttana", "troia", "merda",
    "vaffa", "affanculo", "fottuto", "fottuta", "fancul",
    "merdoso", "merdosa", "stronzi", "cogliona",
}
profanity_path = ROOT / config.get("profanity_list_path", "references/profanity_it.txt")
if profanity_path.exists():
    extra = {w.strip().lower() for w in profanity_path.read_text().splitlines() if w.strip()}
    PROFANITY_IT |= extra

# Attack/rant patterns — commenti aggressivi senza contenuto costruttivo
ATTACK_PATTERNS = [
    re.compile(p, re.IGNORECASE)
    for p in [
        r"\b(truffatori|truffatore|ladri|ladro|imbroglioni|imbroglione)\b",
        r"\b(vi (fregate|fregano|hanno fregato|prendono per il culo))\b",
        r"\b(siete (tutti )?una merda|peggior (azienda|fornitore|servizio))\b",
        r"\b(vigliacchi|schifosi|parassiti)\b",
        r"\b(vi (denuncio|denuncio|segnalo|denuncerò))\b",
    ]
]

# Low-substance patterns — opinioni senza dettaglio utile per landing
LOW_SUBSTANCE_PATTERNS = [
    re.compile(p, re.IGNORECASE)
    for p in [
        r"^(brutto|pessimo|terribile|orribile|schifo|fa schifo|una schifezza|pessima|brutta)$",
        r"^(non (funziona|va|si può|si può fare)|mai più|basta)$",
        r"^(evitatelo|scappate|non iscrivetevi|fatevi i fatti vostri)$",
    ]
]


def normalize_text(text: str) -> str:
    t = text.lower().strip()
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
    return bool(re.search(r"https?://", text, re.IGNORECASE)) or any(
        p.search(text) for p in SPAM_PATTERNS
    )


def energy_score(text: str) -> int:
    """Conta quante keyword energia compaiono nel testo (case-insensitive)."""
    text_lower = text.lower()
    return sum(1 for kw in ENERGY_KEYWORDS if kw in text_lower)


def is_question(text: str) -> bool:
    """True se il commento è prevalentemente domanda (più ? che . e !)."""
    t = text.strip()
    if not t.endswith("?"):
        return False
    return t.count("?") > t.count(".") + t.count("!")


def has_profanity(text: str) -> bool:
    norm = normalize_text(text)
    words = set(norm.split())
    return bool(words & PROFANITY_IT)


def is_attack_rant(text: str) -> bool:
    """True se commento è aggressivo/rant senza contenuto costruttivo."""
    return any(p.search(text) for p in ATTACK_PATTERNS)


def is_low_substance(text: str) -> bool:
    """True se commento è opinione breve senza dettaglio utile per landing."""
    stripped = text.strip().lower().rstrip("!.")
    return any(p.match(stripped) for p in LOW_SUBSTANCE_PATTERNS)


def parse_date(raw_date):
    if not raw_date:
        return None
    try:
        return datetime.fromisoformat(str(raw_date).replace("Z", "+00:00"))
    except Exception:
        return None


# Stats per SUMMARY
stats = {}

for supplier_key, supplier_cfg in suppliers_to_run.items():
    display = supplier_cfg["display_name"]
    print(f"\n{'='*55}")
    print(f"[{display}]")

    raw_dir = ROOT / "raw_data" / supplier_key
    out_dir = ROOT / "processed_data" / supplier_key
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "cleaned.json"

    # Merge tutte le piattaforme disponibili
    raw_comments = []
    platform_counts_raw = {}
    for platform_file in sorted(raw_dir.glob("*.json")):
        platform = platform_file.stem
        items = json.loads(platform_file.read_text(encoding="utf-8"))
        platform_counts_raw[platform] = len(items)
        raw_comments.extend(items)
        print(f"  Caricato {platform}: {len(items)} raw")

    print(f"  Totale raw: {len(raw_comments)}")

    # Nomi del fornitore da cercare in testo + contesto sorgente
    supplier_aliases = [kw.lower() for kw in supplier_cfg["keywords_positive"]
                        if len(kw) >= 4 and kw not in supplier_cfg.get("keywords_negative", [])]
    # Aggiungi il nome display pulito
    supplier_aliases.append(supplier_cfg["display_name"].lower())
    # Aggiungi il key stesso (es. "enel", "iren", "plenitude")
    supplier_aliases.append(supplier_key.lower())

    def mentions_supplier(text: str, context: str) -> bool:
        """Check supplier mention in text OR source context (e.g. video title)."""
        text_lower = text.lower()
        if any(alias in text_lower for alias in supplier_aliases):
            return True
        # Also accept source context (video/thread title contains supplier)
        context_lower = context.lower()
        return any(alias in context_lower for alias in supplier_aliases)

    # Counters
    cnt = {
        "raw": len(raw_comments),
        "skip_date": 0,
        "skip_length": 0,
        "skip_link": 0,
        "skip_lang": 0,
        "skip_relevance": 0,
        "skip_question": 0,
        "skip_supplier": 0,
        "skip_profanity": 0,
        "skip_attack": 0,
        "skip_low_substance": 0,
        "skip_dedup": 0,
        "per_platform": {},
    }

    cleaned = []
    seen = set()  # (normalized_text, author)

    for item in raw_comments:
        text = (item.get("raw_text") or "").strip()
        author = (item.get("raw_author") or "").strip()
        platform = item.get("platform", "unknown")

        ctx = item.get("raw_context") or {}
        source_ctx = (
            ctx.get("video_title") or ctx.get("title") or ctx.get("query") or ""
        )

        # 1. Date cutoff
        pub_date = parse_date(item.get("raw_date"))
        if pub_date is None or pub_date < CUTOFF:
            cnt["skip_date"] += 1
            continue

        # 2. Length
        if not (MIN_CHARS <= len(text) <= MAX_CHARS):
            cnt["skip_length"] += 1
            continue

        # 3. Link esterni
        if has_external_link(text):
            cnt["skip_link"] += 1
            continue

        # 4. Lingua IT
        if not is_italian(text):
            cnt["skip_lang"] += 1
            continue

        # 5. Rilevanza energia
        score = energy_score(text)
        if score < MIN_RELEVANCE:
            cnt["skip_relevance"] += 1
            continue

        # 6. Domande: rimuove commenti che sono prevalentemente domande
        if is_question(text):
            cnt["skip_question"] += 1
            continue

        # 7. Fornitore menzionato nel testo O nel contesto sorgente
        if not mentions_supplier(text, source_ctx):
            cnt["skip_supplier"] += 1
            continue

        # 8. Profanity: scartare (non postabile su landing)
        if has_profanity(text):
            cnt["skip_profanity"] += 1
            continue

        # 9. Attack/rant senza contenuto costruttivo
        if is_attack_rant(text):
            cnt["skip_attack"] += 1
            continue

        # 10. Low substance — opinione breve senza dettaglio
        if is_low_substance(text):
            cnt["skip_low_substance"] += 1
            continue

        # 11. Dedup
        key = (normalize_text(text)[:120], author.lower())
        if key in seen:
            cnt["skip_dedup"] += 1
            continue
        seen.add(key)

        cleaned.append({
            "id": item.get("raw_id", ""),
            "supplier": supplier_key,
            "platform": platform,
            "text": text,
            "author": author,
            "date": pub_date.isoformat(),
            "url": item.get("raw_url", ""),
            "lang": "it",
            "length_chars": len(text),
            "has_external_link": False,
            "profanity_flag": False,
            "spam_flag": False,
            "source_context": source_ctx,
            "energy_score": score,
        })

        cnt["per_platform"][platform] = cnt["per_platform"].get(platform, 0) + 1

    print(f"\n  Filtri applicati:")
    print(f"    date fuori cutoff:  {cnt['skip_date']}")
    print(f"    lunghezza errata:   {cnt['skip_length']}")
    print(f"    link esterni:       {cnt['skip_link']}")
    print(f"    non-IT:             {cnt['skip_lang']}")
    print(f"    non-rilevanti:      {cnt['skip_relevance']}")
    print(f"    domande:            {cnt['skip_question']}")
    print(f"    no mention fornitore: {cnt['skip_supplier']}")
    print(f"    profanity (scartati): {cnt['skip_profanity']}")
    print(f"    attack/rant:        {cnt['skip_attack']}")
    print(f"    low substance:      {cnt['skip_low_substance']}")
    print(f"    duplicati:          {cnt['skip_dedup']}")
    print(f"\n  ✅ Kept: {len(cleaned)}")

    # Ordina: energy_score desc, poi date desc
    cleaned.sort(key=lambda x: (-x["energy_score"], x["date"]), reverse=False)
    cleaned.sort(key=lambda x: (-x["energy_score"]))

    out_file.write_text(json.dumps(cleaned, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  [OK] → {out_file}")

    stats[supplier_key] = {
        "display": display,
        "counts": cnt,
        "kept": len(cleaned),
        "per_platform_raw": platform_counts_raw,
        "min_ok": len(cleaned) >= config["meta"]["min_comments_per_supplier"],
    }

# SUMMARY.md
now = datetime.now().strftime("%Y-%m-%d %H:%M")
lines = [
    f"# Pipeline summary — {now}",
    "",
    "## Per fornitore",
    "",
    "| Fornitore | Reddit raw | YouTube raw | Reddit kept | YouTube kept | Totale kept | Min 20? |",
    "|---|---|---|---|---|---|---|",
]
for sk, s in stats.items():
    rr = s["per_platform_raw"].get("reddit", 0)
    yr = s["per_platform_raw"].get("youtube", 0)
    rk = s["counts"]["per_platform"].get("reddit", 0)
    yk = s["counts"]["per_platform"].get("youtube", 0)
    ok = "✅" if s["min_ok"] else "❌"
    lines.append(f"| {s['display']} | {rr} | {yr} | {rk} | {yk} | {s['kept']} | {ok} |")

lines += ["", "## Filtri applicati (totali)", ""]
total_raw = sum(s["counts"]["raw"] for s in stats.values())
lines.append(f"- **Raw totale**: {total_raw}")
for field, label in [
    ("skip_date", "Fuori cutoff date"),
    ("skip_length", "Lunghezza errata"),
    ("skip_link", "Link esterni"),
    ("skip_lang", "Non-IT (langdetect)"),
    ("skip_relevance", "Non-rilevanti (no energy keyword)"),
    ("skip_question", "Domande rimosse"),
    ("skip_supplier", "No mention fornitore"),
    ("skip_profanity", "Profanity (scartati)"),
    ("skip_attack", "Attack/rant (scartati)"),
    ("skip_low_substance", "Low substance (scartati)"),
    ("skip_dedup", "Duplicati"),
]:
    tot = sum(s["counts"][field] for s in stats.values())
    lines.append(f"- **{label}**: {tot}")

total_kept = sum(s["kept"] for s in stats.values())
lines.append(f"- **✅ Totale kept**: {total_kept}")

lines += ["", "## Gap", ""]
for sk, s in stats.items():
    if not s["min_ok"]:
        gap = config["meta"]["min_comments_per_supplier"] - s["kept"]
        lines.append(f"- **{s['display']}**: {s['kept']}/20 — mancano {gap}. Azione: retry con keyword estese.")
if all(s["min_ok"] for s in stats.values()):
    lines.append("Nessun gap — tutti i fornitori sopra soglia minima.")

summary_path = ROOT / "processed_data" / "SUMMARY.md"
summary_path.parent.mkdir(parents=True, exist_ok=True)
summary_path.write_text("\n".join(lines), encoding="utf-8")
print(f"\n[OK] SUMMARY → {summary_path}")
print("\n[DONE] Cleaning completato.")
