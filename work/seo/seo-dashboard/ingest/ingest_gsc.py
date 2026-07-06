#!/usr/bin/env python3
"""GSC "Performance on Search" export (zip) -> data/gsc.json

Uso:
    python3 ingest/ingest_gsc.py <cartella_con_zip>     # default: work/seo/entity/export
Legge tutti gli zip GSC nella cartella, riconosce il periodo da Filters.csv
(7 giorni / 28 giorni / 3 mesi / 16 mesi) ed estrae Queries, Pages, Devices.
Output multi-periodo per la dashboard. Riesegui quando scarichi nuovi export.
"""
import csv
import io
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "gsc.json"
DEFAULT_SRC = ROOT.parent / "entity" / "export"

PERIOD_MAP = {       # valore Filters.csv -> (key, label, ordine)
    "last 7 days":   ("7d",   "7 giorni",  0),
    "last 28 days":  ("28d",  "28 giorni", 1),
    "last 3 months": ("3mo",  "3 mesi",    2),
    "last 16 months":("16mo", "16 mesi",   3),
}


def num(v):
    """Parser US-format GSC: '50.52%' -> 50.52, '1,234' -> 1234, '1.67' -> 1.67"""
    if v is None:
        return 0.0
    s = str(v).strip().replace("%", "").replace(",", "")
    try:
        return float(s)
    except ValueError:
        return 0.0


def read_csv(zf, name):
    try:
        raw = zf.read(name).decode("utf-8-sig")
    except KeyError:
        return []
    return list(csv.reader(io.StringIO(raw)))


def col_index(header):
    """Mappa (quando, metrica) -> indice colonna, robusto all'ordine.
    Gestisce sia il formato base (Clicks/Impressions/CTR/Position) sia il
    confronto GSC (Last X … + Previous X …)."""
    idx = {}
    for i, h in enumerate(header):
        if i == 0:
            continue
        hl = h.lower()
        kind = ("clk" if "click" in hl else "imp" if "impression" in hl
                else "ctr" if "ctr" in hl else "pos" if "position" in hl else None)
        when = "prev" if "previous" in hl else "cur"
        if kind:
            idx[(when, kind)] = i
    return idx


def pct(cur, prev, lower_better=False):
    """Delta percentuale + flag 'good' (per Position lower=better)."""
    good = (cur <= prev) if lower_better else (cur >= prev)
    if not prev:
        return {"prev": prev, "pct": None, "good": good}
    return {"prev": prev, "pct": round((cur - prev) / prev * 100, 1), "good": good}


def delta_cell(cur, prev):
    """Cella tabella Δ Clic: oggetto {t, cls} colorato in dashboard."""
    if not prev:
        return {"t": "nuovo", "cls": "good"} if cur else {"t": "—", "cls": ""}
    p = round((cur - prev) / prev * 100)
    if p > 0:
        return {"t": f"▲ {p}%", "cls": "good"}
    if p < 0:
        return {"t": f"▼ {abs(p)}%", "cls": "bad"}
    return {"t": "—", "cls": ""}


def build_dim(rows, dim_label):
    """rows con header in [0]. Riconosce il confronto GSC dal header e, se
    presente, emette block['delta'] (KPI) + colonna 'Δ Clic' nella tabella."""
    if not rows or len(rows) < 2:
        return None
    idx = col_index(rows[0])
    has_prev = any(w == "prev" for (w, _) in idx)

    def get(r, when, kind):
        i = idx.get((when, kind))
        return num(r[i]) if i is not None and i < len(r) else 0.0

    items = []
    for r in rows[1:]:
        if len(r) < 2:
            continue
        it = {"k": r[0], "clk": int(get(r, "cur", "clk")), "imp": int(get(r, "cur", "imp")),
              "ctr": get(r, "cur", "ctr"), "pos": get(r, "cur", "pos")}
        if has_prev:
            it.update(clk_p=int(get(r, "prev", "clk")), imp_p=int(get(r, "prev", "imp")),
                      ctr_p=get(r, "prev", "ctr"), pos_p=get(r, "prev", "pos"))
        items.append(it)
    if not items:
        return None

    items.sort(key=lambda x: -x["clk"])
    tot_clk = sum(x["clk"] for x in items)
    tot_imp = sum(x["imp"] for x in items)
    avg_pos = round(sum(x["pos"] for x in items) / len(items), 1)
    ctr = round(tot_clk / tot_imp * 100, 2) if tot_imp else 0

    block = {
        "kpi": {f"{dim_label.lower()}": len(items), "clic": tot_clk,
                "impressioni": tot_imp, "ctr_%": ctr, "pos_media": avg_pos},
        "chart": {
            "title": f"Top {dim_label} per clic",
            "rows": [{"label": x["k"][:50], "value": x["clk"]} for x in items[:15]],
        },
    }

    if has_prev:
        tot_clk_p = sum(x["clk_p"] for x in items)
        tot_imp_p = sum(x["imp_p"] for x in items)
        avg_pos_p = round(sum(x["pos_p"] for x in items) / len(items), 1)
        ctr_p = round(tot_clk_p / tot_imp_p * 100, 2) if tot_imp_p else 0
        block["delta"] = {
            "clic": pct(tot_clk, tot_clk_p),
            "impressioni": pct(tot_imp, tot_imp_p),
            "ctr_%": pct(ctr, ctr_p),
            "pos_media": pct(avg_pos, avg_pos_p, lower_better=True),
        }
        block["table"] = {
            "title": f"{dim_label} ({len(items)}) — confronto periodo precedente",
            "columns": [dim_label, "Clic", "Δ Clic", "Impressioni", "CTR", "Pos"],
            "rows": [[x["k"], x["clk"], delta_cell(x["clk"], x["clk_p"]),
                      x["imp"], f'{x["ctr"]:.1f}%', f'{x["pos"]:.1f}'] for x in items],
        }
    else:
        block["table"] = {
            "title": f"{dim_label} ({len(items)})",
            "columns": [dim_label, "Clic", "Impressioni", "CTR", "Pos"],
            "rows": [[x["k"], x["clk"], x["imp"], f'{x["ctr"]:.1f}%', f'{x["pos"]:.1f}']
                     for x in items],
        }
    return block


def period_of(zf):
    for row in read_csv(zf, "Filters.csv"):
        if row and row[0].strip().lower() == "date":
            return PERIOD_MAP.get(row[1].strip().lower())
    return None


def main(src):
    src = Path(src)
    zips = sorted(src.glob("*.zip"))
    if not zips:
        print(f"[err] nessuno zip in {src}", file=sys.stderr)
        return 1

    periods = {}
    order = {}
    for z in zips:
        with zipfile.ZipFile(z) as zf:
            pm = period_of(zf)
            if not pm:
                print(f"[skip] periodo non riconosciuto: {z.name}", file=sys.stderr)
                continue
            key, label, idx = pm
            order[key] = idx
            periods[key] = {
                "label": label,
                "queries": build_dim(read_csv(zf, "Queries.csv"), "Query"),
                "pages":   build_dim(read_csv(zf, "Pages.csv"), "Pagina"),
                "devices": build_dim(read_csv(zf, "Devices.csv"), "Device"),
            }
            print(f"[ok] {label}: "
                  f"{len(read_csv(zf, 'Queries.csv'))-1} query, "
                  f"{len(read_csv(zf, 'Pages.csv'))-1} pagine")

    if not periods:
        print("[err] nessun periodo valido", file=sys.stderr)
        return 1

    ordered_keys = sorted(periods, key=lambda k: order[k])

    # Split lazy (pattern plausible: carico on-demand, non tutto upfront).
    # Indice leggero in gsc.json; un file per blocco periodo_dim in data/gsc/.
    # La dashboard fetcha solo il blocco selezionato (~150KB) invece dell'intero
    # dataset (~1.4MB, 4 periodi x 3 dim x 1000 righe).
    gsc_dir = OUT.parent / "gsc"
    gsc_dir.mkdir(exist_ok=True)
    for stale in gsc_dir.glob("*.json"):   # pulizia blocchi vecchi
        stale.unlink()

    index_periods = {}
    nblocks = 0
    for key in ordered_keys:
        p = periods[key]
        dims = []
        for dim in ("queries", "pages", "devices"):
            block = p[dim]
            if not block:
                continue
            (gsc_dir / f"{key}_{dim}.json").write_text(
                json.dumps(block, ensure_ascii=False, indent=2), encoding="utf-8")
            dims.append(dim)
            nblocks += 1
        index_periods[key] = {"label": p["label"], "dims": dims}

    OUT.write_text(json.dumps({
        "meta": {"source": src.name, "periods": ordered_keys},
        "period_order": ordered_keys,
        "split": True,
        "periods": index_periods,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[ok] {len(periods)} periodi, {nblocks} blocchi -> "
          f"{OUT.relative_to(ROOT)} + {gsc_dir.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_SRC))
