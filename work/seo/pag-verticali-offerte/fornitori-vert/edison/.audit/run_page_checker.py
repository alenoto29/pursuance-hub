#!/usr/bin/env python3
"""Local page checker for Edison fornecedor-vert builds.

Checks the four publishable axes against the practical Page Checker gates:
- heading anti-spam / anti-AI signals
- Italian readability metrics (Gulpease + sentence distribution)
- generator QA verdict already stored in metadata
- Edison contact fact-check after source fixes
- ARERA source freshness for date-sensitive prices
"""
from __future__ import annotations

import json
import re
from collections import Counter
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TODAY = date(2026, 5, 13)
AXES = ["luce", "gas", "prezzo-fisso", "prezzo-variabile"]

H2_RE = re.compile(r"<h2[^>]*>(.*?)</h2>", re.S | re.I)
TAG_RE = re.compile(r"<[^>]+>")
P_RE = re.compile(r"<p[^>]*>(.*?)</p>", re.S | re.I)
WS_RE = re.compile(r"\s+")
SENT_RE = re.compile(r"(?<=[.!?])\s+")

AI_PHRASES = [
    "è importante sottolineare che",
    "nell'attuale panorama",
    "in questo contesto",
    "gioca un ruolo fondamentale",
    "è fondamentale tenere presente",
    "è essenziale considerare",
    "a 360 gradi",
    "al fine di",
    "gli esperti consigliano",
    "secondo recenti studi",
]

CONNECTORS = {
    "perché", "quindi", "infatti", "inoltre", "soprattutto", "comunque",
    "tuttavia", "secondo", "rispetto", "dunque", "anche", "cioè",
    "ossia", "piuttosto", "nonostante", "pertanto", "eppure",
    "per esempio", "infine", "ovvero", "in particolare",
}

CONTACT_SOURCES = {
    "clienti": "800 031 141",
    "nuovi": "800 14 14 14",
    "business": "800 031 121",
    "guasti_interventi": "800 441 999",
    "source_url": "https://www.edisonenergia.it/edison/assistenza/contatti",
}


def strip_tags(html: str) -> str:
    return WS_RE.sub(" ", TAG_RE.sub(" ", html)).strip()


def words(text: str) -> list[str]:
    return re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9]+", text)


def sentences(text: str) -> list[str]:
    out = []
    for chunk in SENT_RE.split(text):
        clean = chunk.strip()
        if len(words(clean)) >= 3:
            out.append(clean)
    return out


def gulpease(text: str) -> float | None:
    w = words(text)
    s = sentences(text)
    letters = len(re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ]", text))
    if not w or not s:
        return None
    return round(89 + ((300 * len(s)) - (10 * letters)) / len(w), 1)


def paragraph_metrics(html: str) -> dict:
    paras = [strip_tags(m.group(1)) for m in P_RE.finditer(html)]
    paras = [p for p in paras if len(words(p)) >= 12]
    joined = " ".join(paras)
    sents = sentences(joined)
    lengths = [len(words(s)) for s in sents]
    dist = Counter()
    for n in lengths:
        if 5 <= n <= 12:
            dist["short"] += 1
        elif 13 <= n <= 20:
            dist["medium"] += 1
        elif 21 <= n <= 30:
            dist["long"] += 1
        elif n >= 31:
            dist["very_long"] += 1
    total = max(1, len(lengths))
    text_lower = joined.lower()
    connector_count = sum(text_lower.count(c) for c in CONNECTORS)
    comma_density = round((joined.count(",") / max(1, len(words(joined)))) * 100, 1)
    starters = [words(s)[0].lower() for s in sents if words(s)]
    starter_repeat = None
    if starters:
        top, n = Counter(starters).most_common(1)[0]
        if n / len(starters) > 0.30:
            starter_repeat = {"starter": top, "share": round(n / len(starters), 2)}
    return {
        "paragraphs": len(paras),
        "sentences": len(sents),
        "avg_words_sentence": round(sum(lengths) / total, 1) if lengths else None,
        "sentence_distribution_pct": {k: round((dist[k] / total) * 100, 1) for k in ["short", "medium", "long", "very_long"]},
        "connectors_total": connector_count,
        "commas_per_100_words": comma_density,
        "repeated_sentence_starter": starter_repeat,
        "gulpease": gulpease(joined),
    }


def score_heading_text(text: str, primary_keyword: str, is_h1: bool = False) -> dict:
    clean = strip_tags(text)
    lower = clean.lower()
    flags = []
    ai = 0
    spam = 0
    if is_h1:
        if len(clean) > 70:
            flags.append("h1_too_long")
            spam += 20
        if len(clean) < 20:
            flags.append("h1_too_short")
            spam += 10
        if re.search(r"\b(migliori|top|best|più convenienti)\b", lower):
            flags.append("superlative_h1")
            spam += 15
    if ":" in clean:
        flags.append("colon_pattern")
        ai += 5
    tokens = [t for t in re.findall(r"[a-zà-ÿ]+", lower) if len(t) > 3]
    repeated = [t for t, n in Counter(tokens).items() if n >= 3]
    if repeated:
        flags.append("keyword_repetition:" + ",".join(repeated[:3]))
        spam += 20
    if primary_keyword and lower.count(primary_keyword.lower()) > 1:
        flags.append("primary_keyword_repeated")
        spam += 20
    return {
        "text": clean,
        "ai_score": ai,
        "spam_score": spam,
        "flags": flags,
        "verdict": "GREEN" if ai < 20 and spam < 20 else ("YELLOW" if ai < 40 and spam < 40 else "RED"),
    }


def heading_metrics(meta: dict, testo: str) -> dict:
    h1 = meta.get("h1", "")
    h2s = [strip_tags(m.group(1)) for m in H2_RE.finditer(testo)]
    primary = meta.get("primary_keyword", "")
    scored_h1 = score_heading_text(h1, primary, True)
    scored_h2s = [score_heading_text(h, primary, False) for h in h2s]
    starters = [words(h)[0].lower() for h in h2s if words(h)]
    repeated_starter = None
    if starters:
        top, n = Counter(starters).most_common(1)[0]
        if n >= 3:
            repeated_starter = {"starter": top, "count": n}
    avg_ai = round((scored_h1["ai_score"] + sum(h["ai_score"] for h in scored_h2s)) / max(1, len(scored_h2s) + 1), 1)
    avg_spam = round((scored_h1["spam_score"] + sum(h["spam_score"] for h in scored_h2s)) / max(1, len(scored_h2s) + 1), 1)
    verdict = "GREEN"
    if repeated_starter or avg_ai >= 20 or avg_spam >= 20:
        verdict = "YELLOW"
    if avg_ai >= 40 or avg_spam >= 40:
        verdict = "RED"
    return {
        "h1": scored_h1,
        "h2s": scored_h2s,
        "n_h2": len(h2s),
        "repeated_h2_starter": repeated_starter,
        "page_avg_ai": avg_ai,
        "page_avg_spam": avg_spam,
        "page_verdict": verdict,
    }


def ai_phrase_scan(html: str) -> dict:
    text = strip_tags(html).lower()
    found = {p: text.count(p) for p in AI_PHRASES if text.count(p)}
    return {"found": found, "total": sum(found.values())}


def axis_filter(o: dict, axis: str) -> bool:
    if "PLACET" in (o.get("categoria") or ""):
        return False
    if o.get("F1") in (None, "", "—"):
        return False
    if axis in {"luce", "gas"}:
        return (o.get("commodity") or "").lower() == axis
    wanted = "fisso" if axis == "prezzo-fisso" else "variabile"
    return (o.get("tipo") or "").lower() == wanted


def price_freshness(axis: str) -> dict:
    data = json.loads((ROOT / "input" / "offerte_extracted.json").read_text(encoding="utf-8"))
    filtered = [o for o in data.get("offerte", []) if axis_filter(o, axis)]
    expired = []
    expires_today = []
    missing = []
    for o in filtered:
        raw = o.get("scadenza")
        try:
            d = datetime.strptime(raw, "%d/%m/%Y").date()
        except Exception:
            missing.append(o.get("nome"))
            continue
        rec = {"nome": o.get("nome"), "scadenza": raw}
        if d < TODAY:
            expired.append(rec)
        elif d == TODAY:
            expires_today.append(rec)
    status = "OK"
    if missing or expired:
        status = "WARN"
    elif expires_today:
        status = "WARN_TODAY"
    return {
        "status": status,
        "snapshot": data.get("snap_date"),
        "checked_today": TODAY.isoformat(),
        "total_axis_offers": len(filtered),
        "expired_count": len(expired),
        "expires_today_count": len(expires_today),
        "missing_validity_count": len(missing),
        "expired_examples": expired[:8],
        "expires_today_examples": expires_today[:8],
    }


def contact_check(html: str) -> dict:
    obsolete = ["800 130 335", "800 991 015"]
    expected = [CONTACT_SOURCES["clienti"], CONTACT_SOURCES["nuovi"], CONTACT_SOURCES["business"]]
    return {
        "source_url": CONTACT_SOURCES["source_url"],
        "obsolete_numbers_present": [n for n in obsolete if n in html],
        "expected_numbers_present": {n: (n in html) for n in expected},
        "status": "PASS" if all(n in html for n in expected) and not any(n in html for n in obsolete) else "FAIL",
    }


def audit_axis(axis: str) -> dict:
    bdir = ROOT / "builds" / axis
    intro = (bdir / "codice_intro.html").read_text(encoding="utf-8")
    testo = (bdir / "codice_testo.html").read_text(encoding="utf-8")
    meta = json.loads((bdir / "metadata.json").read_text(encoding="utf-8"))
    html = intro + "\n" + testo
    return {
        "axis": axis,
        "url": meta.get("url"),
        "qa_gates_verdict": meta.get("qa_gates_verdict"),
        "heading_quality": heading_metrics(meta, testo),
        "italian_quality": paragraph_metrics(html),
        "ai_phrase_scan": ai_phrase_scan(html),
        "contact_check": contact_check(html),
        "price_freshness": price_freshness(axis),
    }


def markdown(results: dict) -> str:
    lines = []
    lines.append("# Edison Page-Checker Report\n")
    lines.append(f"**Data analisi**: {TODAY.isoformat()}")
    lines.append("**Pagine**: luce, gas, prezzo-fisso, prezzo-variabile\n")
    lines.append("## Riepilogo\n")
    lines.append("| Axis | Gate tecnici | Heading | AI avg | Spam avg | Gulpease | Contatti | Dati prezzo |")
    lines.append("|---|---:|---|---:|---:|---:|---|---|")
    for axis, r in results.items():
        h = r["heading_quality"]
        iq = r["italian_quality"]
        cf = r["contact_check"]
        pf = r["price_freshness"]
        lines.append(
            f"| {axis} | {r['qa_gates_verdict']} | {h['page_verdict']} | {h['page_avg_ai']} | {h['page_avg_spam']} | {iq['gulpease']} | {cf['status']} | {pf['status']} |"
        )
    lines.append("\n## Dettaglio\n")
    for axis, r in results.items():
        h = r["heading_quality"]
        iq = r["italian_quality"]
        cf = r["contact_check"]
        pf = r["price_freshness"]
        lines.append(f"### {axis}\n")
        lines.append(f"- URL attesa: {r['url']}")
        lines.append(f"- Gate tecnici generator: {r['qa_gates_verdict']}")
        lines.append(f"- H1: {h['h1']['text']} ({h['h1']['verdict']}, flags={h['h1']['flags']})")
        lines.append(f"- H2: {h['n_h2']} totali, repeated starter={h['repeated_h2_starter']}")
        lines.append(f"- AI/spam: avg_ai={h['page_avg_ai']}, avg_spam={h['page_avg_spam']}, phrase_hits={r['ai_phrase_scan']['total']}")
        lines.append(f"- Italiano: Gulpease {iq['gulpease']}, media parole/frase {iq['avg_words_sentence']}, virgole/100 parole {iq['commas_per_100_words']}")
        lines.append(f"- Contatti Edison: {cf['status']} (fonte: {cf['source_url']})")
        lines.append(f"- Dati prezzo: {pf['status']} — snapshot ARERA {pf['snapshot']}, offerte={pf['total_axis_offers']}, scadute={pf['expired_count']}, scadono oggi={pf['expires_today_count']}")
        if pf["expired_examples"]:
            sample = "; ".join(f"{x['nome']} ({x['scadenza']})" for x in pf["expired_examples"][:4])
            lines.append(f"  - Esempi scaduti in input: {sample}")
        if pf["expires_today_examples"]:
            sample = "; ".join(f"{x['nome']} ({x['scadenza']})" for x in pf["expires_today_examples"][:4])
            lines.append(f"  - Esempi in scadenza oggi: {sample}")
        lines.append("")
    lines.append("## Fix Prioritari\n")
    lines.append("1. Contatti Edison: corretto nel master e nei build (`800 14 14 14` nuovi clienti, `800 031 121` business).")
    lines.append("2. H1 luce/gas: corretto da `Migliori offerte...` a `Offerte...` per allineamento al nuovo template.")
    lines.append("3. Dati prezzo: prima di pubblicare oltre il 13/05/2026 serve refresh ARERA o verifica ufficiale Edison, perché lo snapshot locale è del 04/05/2026 e diverse offerte hanno validità 06/05 o 13/05.")
    return "\n".join(lines) + "\n"


def main() -> None:
    results = {axis: audit_axis(axis) for axis in AXES}
    out_json = ROOT / ".audit" / "page_checker_results.json"
    out_report = ROOT / ".audit" / "REPORT.md"
    out_json.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    out_report.write_text(markdown(results), encoding="utf-8")
    print(out_report.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
