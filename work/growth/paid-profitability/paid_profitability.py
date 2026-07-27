"""Small, dependency-light local pipeline for aggregate paid-profitability decisions."""
from __future__ import annotations

import csv
import hashlib
import html
import json
import re
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).parent
TMP = ROOT / ".tmp"
OUT = ROOT / "outputs"
FORBIDDEN = ("appsflyer id", "customer user id", "advertising id", "idfa", "idfv", "imei", "android id", "ip address")
CHANNELS = ("Apple Ads", "Google App Campaigns", "Meta")

class InputError(ValueError): pass

def load_config(path):
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    for key in ("timezone", "currency", "analysis_date", "reliable_tracking_start", "catalogue", "sources"):
        if key not in config: raise InputError(f"config missing required field: {key}")
    if config["currency"] != "EUR": raise InputError("config currency must be EUR")
    return config

def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")

def read_csv(path):
    path = Path(path)
    if not path.exists(): raise InputError(f"source does not exist: {path}")
    for encoding in ("utf-8-sig", "utf-16", "latin-1"):
        try:
            with path.open(encoding=encoding, newline="") as f:
                return list(csv.DictReader(f)), encoding
        except UnicodeError: continue
    raise InputError(f"cannot decode CSV: {path}")

def fingerprint(path):
    p = Path(path); return {"file": p.name, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "modified": datetime.fromtimestamp(p.stat().st_mtime).isoformat()}

def parse_date(value):
    if not value: return None
    value = str(value).strip().replace("T", " ")
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%Y-%m-%d %H:%M", "%d/%m/%Y"):
        try: return datetime.strptime(value[:19], fmt).date()
        except ValueError: pass
    raise InputError(f"invalid date/time: {value!r}")

def num(value):
    if value in (None, ""): return 0.0
    try: return float(str(value).replace(",", ""))
    except ValueError: raise InputError(f"invalid numeric value: {value!r}")

def channel(media):
    m = (media or "").lower()
    if "apple" in m or "search ads" in m: return "Apple Ads"
    if "google" in m: return "Google App Campaigns"
    if "meta" in m or "facebook" in m or "instagram" in m: return "Meta"
    return None

def catalogue_credits(revenue, catalogue):
    for price, credits in catalogue.items():
        if abs(float(price) - revenue) < 0.01: return int(credits), False
    return None, True

def apple_rows(path):
    try: from openpyxl import load_workbook
    except ImportError as error: raise InputError("Apple workbook requires openpyxl") from error
    wb = load_workbook(path, read_only=True, data_only=True)
    if "Export report - Manual" not in wb.sheetnames: raise InputError("Apple workbook missing sheet: Export report - Manual")
    ws = wb["Export report - Manual"]
    rows = list(ws.iter_rows(values_only=True)); header_index = next((i for i, row in enumerate(rows) if row and row[0] == "Date"), None)
    if header_index is None: raise InputError("Apple workbook missing Date header")
    header = list(rows[header_index]); required = ("Date", "Spend", "Impressions", "Taps", "Installs (Total)")
    missing = [x for x in required if x not in header]
    if missing: raise InputError("Apple workbook missing columns: " + ", ".join(missing))
    records=[]
    for raw in rows[header_index + 1:]:
        if not raw or raw[0] is None: continue
        d = raw[header.index("Date")]
        records.append({"date": d.date().isoformat() if hasattr(d, "date") else parse_date(d).isoformat(), "spend_eur": num(raw[header.index("Spend")]), "impressions": num(raw[header.index("Impressions")]), "taps": num(raw[header.index("Taps")]), "platform_installs_total": num(raw[header.index("Installs (Total)")])})
    return records

def check_required(rows, fields, label):
    if not rows: return "no_rows"
    missing = [x for x in fields if x not in rows[0]]
    if missing: raise InputError(f"{label} missing columns: {', '.join(missing)}")
    return "ready"

def stage_ingest(config_path):
    c=load_config(config_path); sources=c["sources"]; manifest={"analysis_date":c["analysis_date"],"sources":{},"warnings":[]}
    if sources.get("apple_workbook"):
        records=apple_rows(sources["apple_workbook"]); manifest["sources"]["apple"]={**fingerprint(sources["apple_workbook"]),"status":"ready" if records else "no_rows","rows":len(records),"records":records}
    else: manifest["sources"]["apple"]={"status":"not_available"}
    for kind in ("appsflyer_paid_installs", "appsflyer_paid_events"):
        gathered=[]; seen=set(); duplicates=0
        for source in sources.get(kind,[]):
            fp=fingerprint(source)
            if fp["sha256"] in seen: duplicates += 1; continue
            seen.add(fp["sha256"]); rows, encoding=read_csv(source); gathered.extend(rows)
        required=("Install Time","Media Source","AppsFlyer ID","Country Code","Platform") if kind.endswith("installs") else ("Install Time","Event Time","Event Name","AppsFlyer ID","Media Source")
        manifest["sources"][kind]={"status":check_required(gathered, required, kind),"rows":len(gathered),"duplicates_by_hash":duplicates,"records":gathered}
    for kind in ("google_costs", "meta_costs", "product_outcomes"):
        source=sources.get(kind)
        if not source: manifest["sources"][kind]={"status":"not_available"}; continue
        rows, encoding=read_csv(source); manifest["sources"][kind]={**fingerprint(source),"status":"no_rows" if not rows else "ready","rows":len(rows),"records":rows}
    write_json(TMP / "00_ingest.json", manifest)

def stage_normalize(config_path):
    c=load_config(config_path); data=json.loads((TMP / "00_ingest.json").read_text()); q=Counter(); delivery=[]; installs=[]; events=[]
    apple=data["sources"]["apple"]
    for r in apple.get("records",[]): delivery.append({**r,"channel":"Apple Ads","source":"Apple native","eligible_profitability":parse_date(r["date"]) >= parse_date(c["reliable_tracking_start"])})
    stable=set()
    for r in data["sources"]["appsflyer_paid_installs"].get("records",[]):
        ch=channel(r.get("Media Source")); key=r.get("AppsFlyer ID", "")
        if not ch or r.get("Country Code") != "FR" or (r.get("Platform") or "").lower() != "ios": continue
        signature=(key, r.get("Install Time"), r.get("Media Source"))
        if signature in stable: q["duplicate_installs"]+=1; continue
        stable.add(signature); installs.append({"user_id":key,"channel":ch,"cohort":parse_date(r["Install Time"]).isoformat(),"touch_type":r.get("Attributed Touch Type") or "unknown","campaign":r.get("Campaign") or ""})
    for r in data["sources"]["appsflyer_paid_events"].get("records",[]):
        ch=channel(r.get("Media Source")); name=r.get("Event Name")
        if not ch or name not in ("af_complete_registration","af_purchase"): continue
        key=(r.get("AppsFlyer ID"),r.get("Event Time"),name,r.get("Event Revenue EUR"))
        if key in stable: q["duplicate_events"]+=1; continue
        stable.add(key); revenue=num(r.get("Event Revenue EUR")); credits, mismatch=catalogue_credits(revenue, c["catalogue"]) if name == "af_purchase" else (None, False)
        events.append({"user_id":r.get("AppsFlyer ID"),"channel":ch,"event":name,"event_date":parse_date(r["Event Time"]).isoformat(),"revenue_eur":revenue,"purchased_credits":credits,"catalogue_mismatch":mismatch,"role":"unknown"})
    product=data["sources"]["product_outcomes"]
    credit=[]; outcomes=[]
    if product["status"] == "ready":
        for r in product["records"]:
            role=r.get("role") if r.get("role") in ("agency","landlord","b2c") else "unknown"
            if r.get("event_type") == "credit_used": credit.append({"user_id":r.get("user_id"),"event_date":parse_date(r.get("event_time")).isoformat(),"edl_id":r.get("edl_id"),"origin":r.get("credit_origin"),"role":role})
            else: outcomes.append({"user_id":r.get("user_id"),"event_type":r.get("event_type"),"role":role})
    normalized={"delivery":delivery,"installs":installs,"events":events,"credit_used":credit,"outcomes":outcomes,"quality":dict(q),"source_status":{k:v["status"] for k,v in data["sources"].items()},"lineage":{k:{x:v[x] for x in ("file","sha256","modified","rows","status") if x in v} for k,v in data["sources"].items()}}
    write_json(TMP / "01_normalize.json", normalized)

def safe_div(a,b): return round(a/b, 4) if b else None

def maturity(cohort, analysis):
    age=(analysis-parse_date(cohort)).days
    return {"d7_mature":age>=7,"d30_mature":age>=30,"d90_mature":age>=90}

def verdict(row, thresholds):
    if row["availability"] == "not_available": return "not_available", ["No native cost export supplied."]
    blockers=[]
    if not row["credit_tracking_available"]: blockers.append("Missing Product/BI credit_used contract.")
    if not row["d30_mature"]: blockers.append("D30 cohort is immature.")
    if not thresholds.get("min_installs") or not thresholds.get("min_spend_eur"): blockers.append("Scale/stop evidence thresholds are unset.")
    if blockers: return "measurement_blocked" if not row["credit_tracking_available"] else "hold", blockers
    if row["gross_roas"] is not None and row["gross_roas"] >= 1 and row["activated_users"]: return "scale", []
    return "test", ["Evidence is below scale requirements."]

def stage_analyze(config_path):
    c=load_config(config_path); n=json.loads((TMP / "01_normalize.json").read_text()); analysis=parse_date(c["analysis_date"]); start=parse_date(c["reliable_tracking_start"])
    by_channel=defaultdict(list)
    for i in n["installs"]: by_channel[i["channel"]].append(i)
    delivery=defaultdict(list)
    for r in n["delivery"]: delivery[r["channel"]].append(r)
    events=defaultdict(list)
    for e in n["events"]: events[e["user_id"]].append(e)
    credit_users={x["user_id"] for x in n["credit_used"]}; rows=[]
    for ch in CHANNELS:
        cohort_installs=[i for i in by_channel[ch] if parse_date(i["cohort"])>=start]
        cohort_dates=[i["cohort"] for i in cohort_installs]; latest=max(cohort_dates) if cohort_dates else c["analysis_date"]
        m=maturity(latest,analysis); ids={i["user_id"] for i in cohort_installs}; ev=[e for uid in ids for e in events[uid]]
        registrations={e["user_id"] for e in ev if e["event"]=="af_complete_registration"}; purchases=[e for e in ev if e["event"]=="af_purchase"]
        native=delivery[ch]; overlapping=[d for d in native if d["date"] in set(cohort_dates)]
        spend=sum(d["spend_eur"] for d in overlapping); platform_spend=sum(d["spend_eur"] for d in native); rev=sum(e["revenue_eur"] for e in purchases)
        row={
            "channel": ch, "availability": "available" if (native or cohort_installs) else "not_available",
            "cohort_start": min(cohort_dates) if cohort_dates else None, "cohort_end": latest if cohort_dates else None,
            "appsflyer_paid_installs": len(ids), "apple_platform_spend_eur": round(platform_spend, 2) if ch == "Apple Ads" else None,
            "apple_platform_installs_total": int(sum(d["platform_installs_total"] for d in native)) if ch == "Apple Ads" else None,
            "matched_native_spend_eur": round(spend, 2) if overlapping else None, "registration_users": len(registrations),
            "activated_users": len(ids & credit_users), "credit_used_events": sum(1 for x in n["credit_used"] if x["user_id"] in ids),
            "purchase_events": len(purchases), "purchasers": len({e["user_id"] for e in purchases}), "purchased_credits": sum(e["purchased_credits"] or 0 for e in purchases), "catalogue_mismatch_count": sum(e["catalogue_mismatch"] for e in purchases), "gross_revenue_eur": round(rev, 2),
            "gross_roas": safe_div(rev, spend), "revenue_per_install_eur": safe_div(rev, len(ids)),
            "registration_rate": safe_div(len(registrations), len(ids)), "credit_per_install": safe_div(sum(1 for x in n["credit_used"] if x["user_id"] in ids), len(ids)),
            "cost_per_activated_user_eur": safe_div(spend, len(ids & credit_users)), "cost_per_purchaser_eur": safe_div(spend, len({e["user_id"] for e in purchases})),
            "d7_mature": m["d7_mature"], "d30_mature": m["d30_mature"], "d90_mature": m["d90_mature"],
            "credit_tracking_available": bool(n["credit_used"]), "click_through_installs": sum(1 for i in cohort_installs if i["touch_type"].lower() == "click"),
            "view_through_installs": sum(1 for i in cohort_installs if i["touch_type"].lower() == "view"), "source_status": n["source_status"]
        }
        row["verdict"],row["blockers"]=verdict(row,c["decision_thresholds"]); rows.append(row)
    result={"analysis_date":c["analysis_date"],"currency":"EUR","scope":"iOS, France, new agencies/professionals; roles unavailable in current snapshot","rows":rows,"quality":n["quality"],"lineage":n["lineage"],"reconciliation":"Apple native spend and Installs (Total) are platform delivery metrics. AppsFlyer paid installs are attributed iOS/FR click-through cohort denominators; the current reporting periods do not overlap, so matched native spend is unavailable. Organic AppsFlyer events are intentionally excluded from paid profitability."}
    write_json(TMP / "02_analyze.json",result)

def privacy_scan(text):
    hits=[x for x in FORBIDDEN if x in text.lower()]
    if hits: raise InputError("privacy scan blocked output; forbidden identifier text: " + ", ".join(hits))

def stage_render(config_path):
    data=json.loads((TMP / "02_analyze.json").read_text()); OUT.mkdir(exist_ok=True)
    fields=[k for k in data["rows"][0] if k not in ("source_status",)]
    with (OUT / "aggregate_metrics.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader(); writer.writerows([{k:r[k] for k in fields} for r in data["rows"]])
    aggregate={k:v for k,v in data.items() if k != "lineage"}; write_json(OUT / "aggregate_metrics.json",aggregate)
    cards="".join(f"<tr><td>{html.escape(r['channel'])}</td><td>{r['availability']}</td><td>{r['appsflyer_paid_installs']}</td><td>{r['gross_revenue_eur']:.2f}</td><td>{r['gross_roas'] if r['gross_roas'] is not None else '—'}</td><td>{r['verdict']}</td><td>{html.escape(' '.join(r['blockers']))}</td></tr>" for r in data['rows'])
    dashboard=f"""<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Paid profitability</title><style>body{{font:16px system-ui;margin:auto;max-width:1100px;padding:24px;color:#18212f}}.table-wrap{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;min-width:760px}}th,td{{text-align:left;border-bottom:1px solid #dbe2ea;padding:12px;vertical-align:top}}th{{background:#edf5ff}}.warn{{background:#fff7df;padding:14px;border-radius:8px}}@media(max-width:650px){{body{{padding:12px}}table{{font-size:13px}}th,td{{padding:7px}}}}</style></head><body><h1>Paid profitability — gross only</h1><p>Analysis date: {data['analysis_date']}. Attribution is not incrementality.</p><section class='warn'><strong>Limit:</strong> Store fees, refunds, taxes, and variable costs are unavailable. Gross ROAS is not net profitability. <strong>Current blocker:</strong> no `credit_used` Product/BI event.</section><h2>Channel decision</h2><div class='table-wrap'><table><thead><tr><th>Channel</th><th>Status</th><th>AF paid installs</th><th>Gross revenue EUR</th><th>Gross ROAS</th><th>Verdict</th><th>Evidence / blocker</th></tr></thead><tbody>{cards}</tbody></table></div><h2>Funnel and cohort maturity</h2><p>Funnel: install → registration → credit_used → purchase → repeat usage. D7 activates on credit use; D30 assesses gross economics; D90 is reserved for strategic outcomes.</p><h2>Data quality & reconciliation</h2><p>{html.escape(data['reconciliation'])}</p><h2>Strategic outcomes</h2><p>Agency, landlord, B2C, and unknown outcomes are unavailable in this snapshot and are never assigned an EUR value.</p></body></html>"""
    privacy_scan(dashboard); (OUT / "dashboard.html").write_text(dashboard,encoding="utf-8")
    lines=["# Paid acquisition decision report", "", f"Analysis date: {data['analysis_date']}", "", "## Verdicts"]
    for r in data['rows']: lines += [f"### {r['channel']} — `{r['verdict']}`", f"- AppsFlyer paid installs: {r['appsflyer_paid_installs']}", f"- Gross revenue: EUR {r['gross_revenue_eur']:.2f}; gross ROAS: {r['gross_roas'] if r['gross_roas'] is not None else 'not measurable'}.", f"- Blockers: {'; '.join(r['blockers']) or 'none'}", "- Next reversible action: provide/validate the missing input contract; do not change campaigns from this report.", ""]
    lines += ["## Reconciliation", data['reconciliation'], "", "## Important limits", "Gross economics only: fees, refunds, taxes, and variable costs are unavailable. Attributed performance is not incrementality. Strategic agency/landlord/B2C outcomes carry no EUR value."]
    report="\n".join(lines)+"\n"; privacy_scan(report); (OUT / "decision_report.md").write_text(report,encoding="utf-8")
    for artifact in OUT.iterdir(): privacy_scan(artifact.read_text(encoding="utf-8"))
