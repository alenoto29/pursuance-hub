#!/usr/bin/env python3
"""Aggrega le fonti del sistema in un singolo dashboard-data.json per la UI.

Fonti (tutte locali, nessuna API live):
  - Cluster status + Metric  -> work/seo/operating-system/CLAUDE.md (parse tabelle MD)
  - SEO KPI + delta          -> work/seo/seo-dashboard/data/gsc/28d_queries.json
  - Progetti WIP             -> work/seo/*/CLAUDE.md (escludendo PROJECTS_INACTIVE.md)
  - Git stats                -> git log
  - Night-run ultimo         -> work/seo/operating-system/night-runs/<date>/
  - Pending decisions        -> vault/*decision*.md con check-back < oggi+7
  - Todo                     -> jarvis/dashboard/todo.md

Riesegui prima di aprire la dashboard (lo fa gia' lo script `jarvis`).
La dashboard e' una VIEW: la source of truth restano CLAUDE.md + vault.
"""
import json
import re
import subprocess
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent     # jarvis/dashboard
HUB = HERE.parents[1]                       # pursuance-hub
WORK = HUB / "work"
OS_DIR = WORK / "operating-system"         # source: CLAUDE.md cluster/metric + night-runs
VAULT = HUB / "vault" / "decisions"
OUT = HERE / "dashboard-data.json"
OUT_JS = HERE / "dashboard-data.js"        # per caricamento via file:// senza CORS

warnings: list[str] = []


def warn(msg: str) -> None:
    warnings.append(msg)
    print(f"WARN: {msg}", file=sys.stderr)


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as e:
        warn(f"non leggibile {path}: {e}")
        return ""


def parse_md_table(md: str, heading: str) -> list[dict]:
    """Estrae la prima tabella MD sotto un heading (## heading)."""
    lines = md.splitlines()
    rows: list[dict] = []
    headers: list[str] = []
    in_section = False
    in_table = False
    for ln in lines:
        if ln.startswith("## "):
            in_section = heading.lower() in ln.lower()
            in_table = False
            headers = []
            continue
        if not in_section:
            continue
        if ln.strip().startswith("|"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if not headers:
                headers = [h.replace("**", "") for h in cells]
                continue
            if set("".join(cells)) <= set("-: "):   # separatore |---|
                in_table = True
                continue
            if in_table:
                rows.append(dict(zip(headers, [c.replace("**", "") for c in cells])))
        elif in_table:
            break   # tabella finita
    return rows


def clusters() -> list[dict]:
    md = read(OS_DIR / "CLAUDE.md")
    out = []
    for r in parse_md_table(md, "Cluster status"):
        name = r.get("Cluster", "").strip()
        if not name:
            continue
        out.append({"name": name, "status": r.get("Status", ""), "note": r.get("Note", "")})
    return out


def metrics() -> list[dict]:
    md = read(OS_DIR / "CLAUDE.md")
    out = []
    for r in parse_md_table(md, "Metric"):
        m = r.get("Metric", "").strip()
        if not m:
            continue
        out.append({
            "metric": m,
            "baseline": r.get("Baseline", ""),
            "target": r.get("Target fine giugno") or r.get("Target", ""),
        })
    return out


GSC_DIR = WORK / "seo-dashboard" / "data" / "gsc"
PERIOD_DAYS = {"7d": 7, "28d": 28, "3mo": 91, "16mo": 487}
PERIOD_LABEL = {"7d": "7 giorni", "28d": "28 giorni", "3mo": "3 mesi", "16mo": "16 mesi"}
DIMS = ("queries", "pages", "devices")


def _load_gsc(period: str, dim: str) -> dict:
    f = GSC_DIR / f"{period}_{dim}.json"
    if not f.exists():
        return {}
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        warn(f"GSC {period}_{dim} illeggibile: {e}")
        return {}


def seo() -> dict:
    if not GSC_DIR.exists():
        warn(f"GSC mancante {GSC_DIR} (esporta da seo-dashboard)")
        return {}
    out = {"periods": {}, "period_days": PERIOD_DAYS}
    for p in PERIOD_DAYS:
        pdata = {"label": PERIOD_LABEL[p], "dims": {}}
        for dim in DIMS:
            d = _load_gsc(p, dim)
            if not d:
                continue
            tbl = d.get("table", {})
            rows = tbl.get("rows", [])[:50]            # top 50 per drill, niente dump enorme
            pdata["dims"][dim] = {
                "kpi": d.get("kpi", {}),
                "delta": d.get("delta", {}),
                "chart": d.get("chart", {}),
                "table": {"columns": tbl.get("columns", []), "rows": rows,
                          "total": len(tbl.get("rows", []))},
            }
        if pdata["dims"]:
            out["periods"][p] = pdata
    if not out["periods"]:
        warn("nessun dato GSC caricato")
    return out


def inactive_projects() -> set[str]:
    md = read(WORK / "PROJECTS_INACTIVE.md")
    # match nomi tipo `work/seo/foo/` o backtick `foo`
    found = set(re.findall(r"work/seo/([A-Za-z0-9_\- ]+?)/", md))
    return {x.strip() for x in found}


def projects_wip() -> list[dict]:
    inactive = inactive_projects()
    out = []
    for d in sorted(WORK.iterdir()):
        if not d.is_dir() or not (d / "CLAUDE.md").exists():
            continue
        if d.name in inactive:
            continue
        # ultimo commit che ha toccato la cartella
        last = git(["log", "-1", "--format=%cs", "--", str(d.relative_to(HUB))])
        out.append({"name": d.name, "last_touch": last or "—"})
    out.sort(key=lambda p: p["last_touch"], reverse=True)
    return out


def git(args: list[str]) -> str:
    try:
        return subprocess.run(
            ["git", "-C", str(HUB), *args],
            capture_output=True, text=True, timeout=15,
        ).stdout.strip()
    except (subprocess.SubprocessError, OSError) as e:
        warn(f"git {' '.join(args)} fallito: {e}")
        return ""


def git_stats() -> dict:
    c7 = git(["log", "--since=7 days ago", "--oneline"])
    c14 = git(["log", "--since=14 days ago", "--oneline"])
    last = git(["log", "-1", "--format=%s|%cs"])
    subj, _, when = last.partition("|")
    return {
        "commits_7d": len([x for x in c7.splitlines() if x]),
        "commits_14d": len([x for x in c14.splitlines() if x]),
        "last_subject": subj,
        "last_date": when,
        "branch": git(["rev-parse", "--abbrev-ref", "HEAD"]),
    }


def last_night_run() -> dict:
    nr = OS_DIR / "night-runs"
    if not nr.exists():
        return {}
    dirs = sorted([d for d in nr.iterdir() if d.is_dir()], reverse=True)
    if not dirs:
        return {}
    latest = dirs[0]
    out_md = latest / "output.md"
    summary = ""
    if out_md.exists():
        txt = read(out_md).strip()
        summary = txt[:280] + ("…" if len(txt) > 280 else "")
    return {"date": latest.name, "has_output": out_md.exists(), "summary": summary}


def pending_decisions(horizon_days: int = 7) -> list[dict]:
    if not VAULT.exists():
        return []
    cutoff = date.today() + timedelta(days=horizon_days)
    out = []
    for f in VAULT.glob("*.md"):
        txt = read(f)
        m = re.search(r"Check-back date\s*\n+\s*(\d{4}-\d{2}-\d{2})", txt) \
            or re.search(r"Check-back[^\n]*?(\d{4}-\d{2}-\d{2})", txt)
        title_m = re.search(r"^#\s+(.+)", txt, re.M)
        if not m:
            continue
        try:
            cb = datetime.strptime(m.group(1), "%Y-%m-%d").date()
        except ValueError:
            continue
        if cb <= cutoff:
            out.append({
                "title": title_m.group(1).strip() if title_m else f.stem,
                "check_back": m.group(1),
                "overdue": cb < date.today(),
                "file": str(f.relative_to(HUB)),
            })
    out.sort(key=lambda d: d["check_back"])
    return out


def todos() -> list[dict]:
    f = HERE / "todo.md"
    if not f.exists():
        return []
    out = []
    for ln in read(f).splitlines():
        m = re.match(r"\s*[-*]\s*\[( |x|X)\]\s*(.+)", ln)
        if m:
            out.append({"done": m.group(1).lower() == "x", "text": m.group(2).strip()})
    return out


def main(today: str | None = None) -> None:
    data = {
        "generated": today or "",     # passa la data: i moduli usano date.today() solo per i diff
        "clusters": clusters(),
        "metrics": metrics(),
        "seo": seo(),
        "projects": projects_wip(),
        "git": git_stats(),
        "night_run": last_night_run(),
        "decisions": pending_decisions(),
        "todos": todos(),
        "warnings": warnings,
    }
    payload = json.dumps(data, ensure_ascii=False, indent=2)
    OUT.write_text(payload, encoding="utf-8")
    OUT_JS.write_text(f"window.DASHBOARD_DATA = {payload};\n", encoding="utf-8")
    print(f"OK -> {OUT}  ({len(data['projects'])} progetti, "
          f"{len(data['clusters'])} cluster, {len(data['todos'])} todo, "
          f"{len(warnings)} warning)")


if __name__ == "__main__":
    stamp = sys.argv[1] if len(sys.argv) > 1 else date.today().isoformat()
    main(stamp)
