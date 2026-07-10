#!/usr/bin/env python3
"""Genera l'array SCENARIOS di attribution-flows.html dai 6 Markdown (source of truth).

Uso:
    python3 generate_flows_html.py            # rigenera attribution-flows.html in place
    python3 generate_flows_html.py --check    # sync check: exit 1 se HTML != f(MD)

I 6 MD sono la source of truth (decisione 2026-07-10, vedi ADR
vault/decisions/2026-07-10_appsflyer-warehouse-4-object-model.md).
Il template HTML (CSS + render JS) resta manuale; solo il blocco
`const SCENARIOS = [...];` è generato. Contenuto verbatim dai MD:
niente condensazione manuale, altrimenti il sync check non ha senso.
"""

import json
import re
import sys
from pathlib import Path

FLOWS_DIR = Path(__file__).parent
HTML_PATH = FLOWS_DIR / "attribution-flows.html"

# Metadati di presentazione non derivabili dai MD (stabili per scenario)
META = [
    {"id": "01", "file": "01-gads-android.md", "short": "Google × Android", "os": "android",
     "type": {"label": "deterministico pieno", "cls": "yes"}},
    {"id": "02", "file": "02-meta-android.md", "short": "Meta × Android", "os": "android",
     "type": {"label": "deterministico pieno", "cls": "yes"}},
    {"id": "03", "file": "03-asa-ios.md", "short": "ASA × iOS", "os": "ios",
     "type": {"label": "deterministico quasi pieno", "cls": "yes"}},
    {"id": "04", "file": "04-gads-ios.md", "short": "Google × iOS", "os": "ios",
     "type": {"label": "misto determ+SKAN", "cls": "mix"}},
    {"id": "05", "file": "05-meta-ios.md", "short": "Meta × iOS", "os": "ios",
     "type": {"label": "misto determ+SKAN", "cls": "mix"}},
    {"id": "06", "file": "06-organic.md", "short": "Organic", "os": "both",
     "type": {"label": "residuale — bucket di default", "cls": "res"}},
]

DV_RE = re.compile(r"\[DA VERIFICARE:?\s*([^\]]+)\]")
PIPE_PLACEHOLDER = "\x00PIPE\x00"


def md_inline_to_html(text):
    """Converte inline markdown (bold, code, link) in HTML, con escaping."""
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    return text.strip()


def extract_dv(text):
    """Estrae i marker [DA VERIFICARE ...] dal testo. Ritorna (testo pulito, [marker])."""
    markers = [m.strip() for m in DV_RE.findall(text)]
    cleaned = DV_RE.sub("", text)
    cleaned = re.sub(r"\(\s*\)", "", cleaned)          # parentesi rimaste vuote
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
    cleaned = re.sub(r"\s+([.,;])", r"\1", cleaned)
    return cleaned, markers


def sections(md_text):
    """Divide il MD in sezioni {titolo_h2: testo}."""
    out = {}
    current, buf = None, []
    for line in md_text.splitlines():
        if line.startswith("## "):
            if current is not None:
                out[current] = "\n".join(buf).strip()
            current, buf = line[3:].strip(), []
        elif current is not None:
            buf.append(line)
    if current is not None:
        out[current] = "\n".join(buf).strip()
    return out


def find_section(secs, prefix):
    for title, body in secs.items():
        if title.startswith(prefix):
            return title, body
    return None, None


def bullets(body):
    items, cur = [], None
    for line in body.splitlines():
        if line.startswith("- "):
            if cur is not None:
                items.append(cur)
            cur = line[2:].strip()
        elif cur is not None and line.strip():
            cur += " " + line.strip()
    if cur is not None:
        items.append(cur)
    return items


def parse_steps(body):
    steps = []
    for line in body.splitlines():
        if not line.startswith("|"):
            continue
        raw = line.replace("\\|", PIPE_PLACEHOLDER)
        cells = [c.replace(PIPE_PLACEHOLDER, "|").strip() for c in raw.strip("|").split("|")]
        if len(cells) < 6 or cells[0] in ("#", "---") or set(cells[0]) <= {"-"}:
            continue
        n, name, what, ids, seen, cfg = cells[:6]
        what, dv_what = extract_dv(what)
        seen, dv_seen = extract_dv(seen)
        cfg, dv_cfg = extract_dv(cfg)
        dvs = dv_what + dv_seen + dv_cfg
        id_list = [re.sub(r"[`*]", "", i).strip() for i in ids.split(",")]
        id_list = [i for i in id_list if i and i != "—"]
        step = {"n": n, "name": md_inline_to_html(name), "what": md_inline_to_html(what),
                "ids": id_list,
                "seen": md_inline_to_html(seen) if seen not in ("—", "") else "—",
                "cfg": md_inline_to_html(cfg) if cfg not in ("—", "") else "—"}
        if dvs:
            step["dv"] = md_inline_to_html(dvs[0])
        if len(dvs) > 1:
            step["dv2"] = md_inline_to_html("; ".join(dvs[1:]))
        steps.append(step)
    return steps


def parse_failures(body):
    fails = []
    for para in body.split("\n\n"):
        para = " ".join(l.lstrip("> ").strip() for l in para.splitlines() if l.strip())
        m = re.match(r"⚠️?\s*\*\*(.+?)\*\*\s*—\s*(.+)", para)
        if m:
            fails.append({"t": md_inline_to_html(m.group(1)), "d": md_inline_to_html(m.group(2))})
    return fails


def tcls_for(tipo):
    return "null" if "SKAN" in tipo and "slice" in tipo else "g"


def parse_bq(body):
    """Righe `af-x | user | ms | camp | os | € | tipo` + nota di riconoscimento."""
    rows, note = [], ""
    for line in body.splitlines():
        m = re.match(r"^`([^`]+)`\s*(.*)$", line.strip())
        if m and m.group(1).count("|") == 6:
            f = [c.strip() for c in m.group(1).split("|")]
            row = {"af": f[0], "u": f[1], "ms": f[2], "camp": f[3], "os": f[4],
                   "v": f[5], "t": f[6], "tcls": tcls_for(f[6])}
            extra = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", m.group(2)).strip(" ()")
            if extra:
                row["note"] = md_inline_to_html(extra)
            rows.append(row)
    m = re.search(r"^(?:La riconosci|Le riconosci|Riconoscibile)[^\n]*(?:\n(?!`)[^\n]+)*",
                  body, re.MULTILINE)
    if m:
        note = md_inline_to_html(" ".join(m.group(0).splitlines()))
    return rows, note


def parse_scenario(meta):
    md = (FLOWS_DIR / meta["file"]).read_text(encoding="utf-8")
    secs = sections(md)

    scn = {"id": meta["id"], "short": meta["short"], "os": meta["os"],
           "type": meta["type"], "src": f"flows/{meta['file']}"}

    _, tldr_body = find_section(secs, "TL;DR")
    scn["tldr"] = [md_inline_to_html(extract_dv(b)[0]) for b in bullets(tldr_body)]

    _, viaggio = find_section(secs, "Viaggio dati")
    scn["steps"] = parse_steps(viaggio)

    _, fail_body = find_section(secs, "Failure modes")
    scn["failures"] = parse_failures(fail_body)

    _, bq_body = find_section(secs, "Riga BigQuery finale")
    scn["bqRows"], scn["bqNote"] = parse_bq(bq_body)

    _, differ_body = find_section(secs, "Differenze vs")
    scn["differ"] = [md_inline_to_html(b) for b in bullets(differ_body)]

    _, slice_body = find_section(secs, "[SOLO scenari iOS misti] Slice")
    if slice_body:
        scn["slice"] = md_inline_to_html(" ".join(bullets(slice_body)) or slice_body)

    _, vt_body = find_section(secs, "[SOLO scenari iOS paid] Appendice view-through")
    vt_text = None
    if vt_body:
        vt_text = " ".join(bullets(vt_body)) or vt_body
    else:  # 01/02: view-through vive come bullet nei Rimandi
        _, rimandi = find_section(secs, "Rimandi")
        for b in bullets(rimandi or ""):
            if b.startswith("View-through:"):
                vt_text = b[len("View-through:"):].strip()
    if vt_text:
        vt_text, vt_dvs = extract_dv(vt_text)
        scn["viewthrough"] = md_inline_to_html(vt_text)
        if vt_dvs:
            scn["viewthroughDV"] = md_inline_to_html("; ".join(vt_dvs))
    return scn


def build_block():
    scenarios = [parse_scenario(m) for m in META]
    dump = json.dumps(scenarios, ensure_ascii=False, indent=2)
    return ("const SCENARIOS = /* GENERATO da generate_flows_html.py — NON editare a mano, "
            "modifica i 6 MD */\n" + dump + ";")


BLOCK_RE = re.compile(r"const SCENARIOS = .*?\n\];?", re.DOTALL)


def main():
    check = "--check" in sys.argv
    html = HTML_PATH.read_text(encoding="utf-8")
    if not BLOCK_RE.search(html):
        print("FAIL: blocco `const SCENARIOS = [...]` non trovato in attribution-flows.html")
        return 1
    new_block = build_block()
    new_html = BLOCK_RE.sub(lambda _: new_block, html, count=1)
    if check:
        if new_html != html:
            print("FAIL sync check: attribution-flows.html non allineato ai MD. "
                  "Rigenera con: python3 generate_flows_html.py")
            return 1
        print("OK: HTML allineato ai 6 MD")
        return 0
    HTML_PATH.write_text(new_html, encoding="utf-8")
    n = sum(len(parse_scenario(m)["steps"]) for m in META)
    print(f"Rigenerato {HTML_PATH.name}: 6 scenari, {n} step totali")
    return 0


if __name__ == "__main__":
    sys.exit(main())
