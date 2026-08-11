#!/usr/bin/env python3
"""Turn a SERP landscape snapshot into a leaderboard, exports and an HTML report.

Reads one snapshot from data/runs/, aggregates it three ways (domain, URL,
parent-keyword cluster) and writes:
  exports/<date>__<set>/urls.txt      URLs ranked by traffic share, for Ahrefs
  exports/<date>__<set>/keywords.txt  the keyword set, one per line
  report-<date>__<set>.html           self-contained, opens over file://

Runs entirely offline: no API calls, no credits. Re-run it as often as you like
after editing references/actor-types.json.

Usage:  python3 analyze.py [--snapshot 2026-08-11__es-alarmas.json]
"""
import argparse
import datetime
import glob
import io
import json
import os
import statistics
import sys
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS_DIR = os.path.join(HERE, "data", "runs")
EXPORTS_DIR = os.path.join(HERE, "exports")
ACTOR_TYPES = os.path.join(HERE, "references", "actor-types.json")

# --- CTR model -------------------------------------------------------------
# Two separate assumptions, kept apart on purpose.
#
# SHAPE: how clicks decay by absolute position. Follows the shape of the
# published organic CTR curves; it is not measured on this SERP.
CTR_SHAPE = {1: 0.28, 2: 0.15, 3: 0.10, 4: 0.07, 5: 0.05,
             6: 0.04, 7: 0.03, 8: 0.025, 9: 0.02, 10: 0.018}
CTR_TAIL_START, CTR_TAIL_END = 0.01, 0.004   # linear across positions 11..20
#
# LEVEL: what share of searches ends in an organic click inside the top 20.
# The raw shape adds up to 0.85, i.e. it assumes almost every search reaches a
# blue link. That is far too generous here: across the es-alarmas set People
# Also Ask sits on 96% of the volume, Shopping on 70%, video on 79% -- those
# features eat the clicks before the organic list. 0.55 is a deliberate,
# documented assumption, not a measurement.
#
# It rescales every domain by the same factor, so it moves the absolute click
# and euro figures and leaves every comparison -- ordering, shares, the
# traffic_share/presence delta -- exactly where it was.
ORGANIC_CLICK_SHARE = 0.55
STALE_VOLUMES_DAYS = 90
BULK_CHUNK = 200                              # Ahrefs Batch Analysis paste limit
VALID_TYPES = ("vendor", "comparator", "marketplace", "media", "installer", "other")


def ctr_shape(pos):
    if pos in CTR_SHAPE:
        return CTR_SHAPE[pos]
    if 11 <= pos <= 20:
        step = (CTR_TAIL_START - CTR_TAIL_END) / 9
        return CTR_TAIL_START - step * (pos - 11)
    return 0.0


CTR_SCALE = ORGANIC_CLICK_SHARE / sum(ctr_shape(p) for p in range(1, 21))


def ctr(pos):
    return ctr_shape(pos) * CTR_SCALE


def normalize_url(url):
    """Strip query, fragment and trailing slash so one page is one row.
    Without this, /alarmas?utm=x and /alarmas/ split a page's keyword count."""
    try:
        p = urlparse(url)
    except Exception:
        return url
    host = p.netloc.lower()
    path = p.path.rstrip("/") or "/"
    return f"{p.scheme.lower()}://{host}{path}"


def domain_of_url(url):
    host = urlparse(url).netloc.lower()
    return host[4:] if host.startswith("www.") else host


def normalize(rows, key):
    """Scale a metric to 100 on its own leader."""
    top = max((r[key] for r in rows), default=0.0)
    out_key = key + "_n"
    for r in rows:
        r[out_key] = round(r[key] / top * 100, 1) if top else 0.0


def load_snapshot(name):
    if name:
        path = name if os.path.isabs(name) else os.path.join(RUNS_DIR, name)
        if not os.path.exists(path):
            available = sorted(os.path.basename(p) for p in glob.glob(os.path.join(RUNS_DIR, "*.json")))
            sys.exit(f"ERROR: snapshot not found: {path}\nAvailable: " +
                     (", ".join(available) if available else "none — run run.py first."))
    else:
        found = sorted(glob.glob(os.path.join(RUNS_DIR, "*.json")))
        if not found:
            sys.exit(f"ERROR: no snapshot in {RUNS_DIR}/. Run run.py first.")
        path = found[-1]
    with io.open(path, encoding="utf-8") as f:
        return json.load(f), path


def load_actor_types():
    if not os.path.exists(ACTOR_TYPES):
        return {}
    with io.open(ACTOR_TYPES, encoding="utf-8") as f:
        raw = json.load(f)
    out = {}
    for domain, val in raw.items():
        if isinstance(val, str):
            out[domain] = {"type": val, "group": None}
        else:
            out[domain] = {"type": val.get("type", "other"), "group": val.get("group")}
    return out


# --------------------------------------------------------------------- aggregation

def aggregate_domains(keywords, actors, total_volume):
    """One row per domain. A domain holding two slots on one keyword captures
    both, so CTR is summed over every appearance; the median position instead
    uses its best slot per keyword."""
    acc = {}
    for kw in keywords:
        vol, cpc = kw["volume"], kw["cpc"]
        best = {}
        for r in kw["results"]:
            d = r["domain"]
            if not d:
                continue
            a = acc.setdefault(d, {"domain": d, "presence": 0.0, "traffic_share": 0.0,
                                   "value_share": 0.0, "kw_count": 0, "volume": 0,
                                   "n_first": 0, "urls": set(), "positions": []})
            w = ctr(r["pos"])
            a["presence"] += w
            a["traffic_share"] += w * vol
            a["value_share"] += w * vol * cpc
            a["urls"].add(normalize_url(r["url"]))
            if r["pos"] == 1:
                a["n_first"] += 1
            best[d] = min(best.get(d, 999), r["pos"])
        for d, pos in best.items():
            acc[d]["kw_count"] += 1
            acc[d]["volume"] += vol
            acc[d]["positions"].append(pos)

    n_kw = len(keywords)
    rows = []
    for a in acc.values():
        meta = actors.get(a["domain"], {})
        rows.append({
            "domain": a["domain"],
            "type": meta.get("type") or "unclassified",
            "group": meta.get("group"),
            "presence": a["presence"],
            "traffic_share": a["traffic_share"],
            "value_share": a["value_share"],
            "kw_count": a["kw_count"],
            "coverage": round(a["kw_count"] / n_kw, 3) if n_kw else 0.0,
            "volume": a["volume"],
            "volume_share": round(a["volume"] / total_volume, 3) if total_volume else 0.0,
            "median_pos": round(statistics.median(a["positions"]), 1),
            "n_first": a["n_first"],
            "n_urls": len(a["urls"]),
        })
    for k in ("presence", "traffic_share", "value_share"):
        normalize(rows, k)
    for r in rows:
        # traffic_share is already a click estimate: CTR(pos) x monthly volume.
        # Rounded here so the report can show it as clicks/month and euro/month.
        r["clicks"] = int(round(r["traffic_share"]))
        r["value_eur"] = int(round(r["value_share"]))
        r["presence"] = round(r["presence"], 3)
        r["traffic_share"] = round(r["traffic_share"], 2)
        r["value_share"] = round(r["value_share"], 2)
    rows.sort(key=lambda r: -r["traffic_share"])
    return rows


def aggregate_urls(keywords):
    acc = {}
    for kw in keywords:
        vol = kw["volume"]
        for r in kw["results"]:
            u = normalize_url(r["url"])
            if not u:
                continue
            a = acc.setdefault(u, {"url": u, "domain": domain_of_url(u), "traffic_share": 0.0,
                                   "volume": 0, "keywords": [], "positions": []})
            a["traffic_share"] += ctr(r["pos"]) * vol
            a["volume"] += vol
            a["keywords"].append({"keyword": kw["keyword"], "pos": r["pos"], "volume": vol})
            a["positions"].append(r["pos"])
    rows = []
    for a in acc.values():
        a["keywords"].sort(key=lambda k: -k["volume"])
        rows.append({
            "url": a["url"], "domain": a["domain"],
            "traffic_share": a["traffic_share"],
            "volume": a["volume"],
            "kw_count": len(a["keywords"]),
            "best_pos": min(a["positions"]),
            "median_pos": round(statistics.median(a["positions"]), 1),
            "keywords": a["keywords"],
        })
    normalize(rows, "traffic_share")
    for r in rows:
        r["clicks"] = int(round(r["traffic_share"]))
        r["traffic_share"] = round(r["traffic_share"], 2)
    rows.sort(key=lambda r: -r["traffic_share"])
    return rows


def aggregate_clusters(keywords):
    """Group by Ahrefs Parent Keyword. traffic_potential is a property of the
    parent repeated on every child row -- take it once, never sum it."""
    acc = {}
    for kw in keywords:
        parent = kw.get("parent_keyword") or kw["keyword"]
        c = acc.setdefault(parent, {"parent": parent, "volume": 0, "kw_count": 0,
                                    "traffic_potential": 0, "keywords": [], "domains": {}})
        c["volume"] += kw["volume"]
        c["kw_count"] += 1
        c["traffic_potential"] = max(c["traffic_potential"], kw.get("traffic_potential", 0))
        c["keywords"].append(kw["keyword"])
        for r in kw["results"]:
            if r["domain"]:
                c["domains"][r["domain"]] = c["domains"].get(r["domain"], 0.0) + ctr(r["pos"]) * kw["volume"]
    rows = []
    for c in acc.values():
        top = sorted(c["domains"].items(), key=lambda kv: -kv[1])[:5]
        rows.append({
            "parent": c["parent"], "volume": c["volume"], "kw_count": c["kw_count"],
            "traffic_potential": c["traffic_potential"],
            "keywords": sorted(c["keywords"]),
            "top_domains": [{"domain": d, "traffic_share": round(v, 1)} for d, v in top],
        })
    rows.sort(key=lambda r: -r["volume"])
    return rows


def aggregate_types(domains):
    acc = {}
    for d in domains:
        acc[d["type"]] = acc.get(d["type"], 0.0) + d["traffic_share"]
    total = sum(acc.values())
    rows = [{"type": t, "traffic_share": round(v, 2), "clicks": int(round(v)),
             "share": round(v / total, 3) if total else 0.0} for t, v in acc.items()]
    normalize(rows, "traffic_share")
    rows.sort(key=lambda r: -r["traffic_share"])
    return rows


def aggregate_groups(domains):
    acc = {}
    for d in domains:
        if not d.get("group"):
            continue
        g = acc.setdefault(d["group"], {"group": d["group"], "traffic_share": 0.0,
                                        "clicks": 0, "value_eur": 0, "domains": []})
        g["traffic_share"] += d["traffic_share"]
        g["clicks"] += d["clicks"]
        g["value_eur"] += d["value_eur"]
        g["domains"].append(d["domain"])
    rows = list(acc.values())
    if not rows:
        return []
    normalize(rows, "traffic_share")
    rows.sort(key=lambda r: -r["traffic_share"])
    return rows


def days_between(a, b):
    if not a or not b:
        return None
    try:
        return abs((datetime.date.fromisoformat(a) - datetime.date.fromisoformat(b)).days)
    except ValueError:
        return None


def analyze(snap, actors):
    ok = [k for k in snap["keywords"] if not k.get("error")]
    failed = [k["keyword"] for k in snap["keywords"] if k.get("error")]
    if not ok:
        sys.exit("ERROR: every keyword in this snapshot has an error. Nothing to analyze.")
    total_volume = sum(k["volume"] for k in ok)
    generic = [k for k in ok if not k.get("brand_bearing")]

    domains = aggregate_domains(ok, actors, total_volume)
    age = days_between(snap.get("volumes_date"), snap.get("date"))

    return {
        "meta": {
            "set": snap["set"], "date": snap["date"],
            "gl": snap["gl"], "hl": snap["hl"],
            "kw_collected": len(ok), "kw_failed": len(failed), "failed_keywords": failed,
            "credits": snap.get("credits", 0),
            "volumes_file": snap.get("volumes_file"), "volumes_date": snap.get("volumes_date"),
            "volumes_age_days": age,
            "stale_volumes": bool(age is not None and age > STALE_VOLUMES_DAYS),
            "total_volume": total_volume,
            "volume_weighted": True,
            "organic_click_share": ORGANIC_CLICK_SHARE,
            "ctr_pos1": round(ctr(1), 4),
            "bulk_chunk": BULK_CHUNK,
        },
        "captured_clicks": sum(d["clicks"] for d in domains),
        "domains": domains,
        "domains_generic": aggregate_domains(generic, actors, sum(k["volume"] for k in generic)),
        "urls": aggregate_urls(ok),
        "clusters": aggregate_clusters(ok),
        "types": aggregate_types(domains),
        "groups": aggregate_groups(domains),
        "unclassified": [d for d in domains if d["type"] == "unclassified"],
        "keywords": [{
            "keyword": k["keyword"], "volume": k["volume"], "cpc": k["cpc"],
            "difficulty": k.get("difficulty", 0), "parent_keyword": k.get("parent_keyword"),
            "traffic_potential": k.get("traffic_potential", 0),
            "brand_bearing": k.get("brand_bearing", False),
            "results": k["results"][:10],
        } for k in sorted(ok, key=lambda k: -k["volume"])],
    }


# ------------------------------------------------------------------------- outputs

def write_exports(data):
    m = data["meta"]
    out_dir = os.path.join(EXPORTS_DIR, f"{m['date']}__{m['set']}")
    os.makedirs(out_dir, exist_ok=True)
    urls_path = os.path.join(out_dir, "urls.txt")
    kw_path = os.path.join(out_dir, "keywords.txt")
    with io.open(urls_path, "w", encoding="utf-8") as f:
        f.write("\n".join(u["url"] for u in data["urls"]) + "\n")
    with io.open(kw_path, "w", encoding="utf-8") as f:
        f.write("\n".join(k["keyword"] for k in data["keywords"]) + "\n")
    return urls_path, kw_path


def write_report(data, template_path, out_path):
    with io.open(template_path, encoding="utf-8") as f:
        tpl = f.read()
    payload = json.dumps(data, ensure_ascii=False)
    html = tpl.replace("/*__DATA__*/null", payload)
    with io.open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    return out_path


def main():
    ap = argparse.ArgumentParser(description="Analyze a SERP landscape snapshot (offline).")
    ap.add_argument("--snapshot", help="file in data/runs/ (default: newest)")
    args = ap.parse_args()

    snap, snap_path = load_snapshot(args.snapshot)
    actors = load_actor_types()
    data = analyze(snap, actors)
    m = data["meta"]

    urls_path, kw_path = write_exports(data)
    report = write_report(data, os.path.join(HERE, "report_template.html"),
                          os.path.join(HERE, f"report-{m['date']}__{m['set']}.html"))

    print(f"snapshot : {os.path.basename(snap_path)}")
    print(f"keywords : {m['kw_collected']} ok, {m['kw_failed']} failed — {m['total_volume']:,} searches/month")
    print(f"volumes  : {m['volumes_file']} ({m['volumes_date']})")
    if m["stale_volumes"]:
        print(f"  WARNING: volumes are {m['volumes_age_days']} days off the SERP snapshot")
    print(f"domains  : {len(data['domains'])} ({len(data['unclassified'])} unclassified)")
    print(f"urls     : {len(data['urls'])}")
    print(f"clusters : {len(data['clusters'])}")
    print(f"\nexports  : {os.path.relpath(urls_path, HERE)}, {os.path.relpath(kw_path, HERE)}")
    print(f"report   : {os.path.relpath(report, HERE)}")
    print(f"\nCTR model: pos 1 = {m['ctr_pos1']*100:.1f}%, top 20 = "
          f"{ORGANIC_CLICK_SHARE*100:.0f}% of searches (assumption, not measured)")
    print(f"top 20 captures {data['captured_clicks']:,} of the set's "
          f"{m['total_volume']:,} monthly searches")
    print("\ntop 5 by estimated clicks:")
    for d in data["domains"][:5]:
        print(f"  {d['clicks']:7,} clicks/mo  {d['value_eur']:7,} EUR/mo  {d['domain']:32} "
              f"share {d['traffic_share_n']:5.1f}  presence {d['presence_n']:5.1f}  {d['kw_count']:3} kw")


if __name__ == "__main__":
    main()
