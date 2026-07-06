"""Programmatic GME zip download (MGP electric + MGP-GAS), shared downloader.

Endpoint, params and mandatory DNN headers verified in the 2026-06-10 data
spike (docs/superpowers/2026-06-10-pun-v2-data-spike.md). ModuleId/TabId are
hardcoded and re-scraped from the public download page on 401.
"""
import re
import datetime as dt
from pathlib import Path

import requests

BASE = "https://www.mercatoelettrico.org"
ENDPOINT = BASE + "/DesktopModules/GmeDownload/API/ExcelDownload/downloadzipfile"

MARKETS = {
    "MGP": {
        "params": {"Mercato": "MGP", "Settore": "Prezzi"},
        "module_id": "12067",
        "tab_id": "1706",
        "page": BASE + "/Home/Esiti/Elettricita/MGP/Download/Download",
    },
    "MGPGAS": {
        "params": {"Mercato": "MGPGAS", "Settore": "SintesiScambio"},
        "module_id": "12091",
        "tab_id": "1869",
        "page": BASE + "/Home/Esiti/Gas/MGP-GAS/Download/NegoziazioneContinua?valore=SintesiScambio",
    },
}


class GmeAuthError(RuntimeError):
    pass


def _scrape_ids(page_url, fetch=requests.get):
    html = fetch(page_url, timeout=60).text
    m_mod = re.search(r'ModuleId"\s*:\s*(\d+)', html)
    m_tab = re.search(r'TabId"\s*:\s*(\d+)', html)
    if not (m_mod and m_tab):
        raise GmeAuthError(
            f"Cannot extract ModuleId/TabId from {page_url} — GME page layout changed, "
            "update lib/gme_fetch.MARKETS (see data spike note 2026-06-10).")
    return m_mod.group(1), m_tab.group(1)


def download_zip(market, start, end, fetch=requests.get):
    """Download one zip for `market` ('MGP'|'MGPGAS'), start/end = 'YYYYMMDD'.

    Returns zip bytes. On 401 re-scrapes ModuleId/TabId once; explicit error
    if still unauthorized.
    """
    cfg = MARKETS[market]
    params = {"DataInizio": start, "DataFine": end, "Date": end,
              "FiltroDate": "InizioFine", **cfg["params"]}
    headers = {"ModuleId": cfg["module_id"], "TabId": cfg["tab_id"]}
    r = fetch(ENDPOINT, params=params, headers=headers, timeout=120)
    if r.status_code == 401:
        mod, tab = _scrape_ids(cfg["page"], fetch=fetch)
        r = fetch(ENDPOINT, params=params,
                  headers={"ModuleId": mod, "TabId": tab}, timeout=120)
        if r.status_code == 401:
            raise GmeAuthError(
                f"GME 401 for {market} even after re-scraping ModuleId/TabId from "
                f"{cfg['page']} — header extraction step failed, manual check needed.")
    r.raise_for_status()
    return r.content


def fetch_year_cached(market, year, zips_dir, today=None, fetch=requests.get):
    """One zip per (market, year) in zips_dir, incremental.

    Past years: cached forever as <MARKET>_<year>.zip.
    Current year: partial, self-describing name <MARKET>_<year>.upto-YYYYMMDD.zip;
    stale partials are replaced and deleted.
    Returns the cached Path. No network call when the cache is warm.
    """
    zips_dir = Path(zips_dir)
    zips_dir.mkdir(parents=True, exist_ok=True)
    today = today or dt.date.today()
    if year < today.year:
        path = zips_dir / f"{market}_{year}.zip"
        if path.exists():
            return path
        path.write_bytes(download_zip(market, f"{year}0101", f"{year}1231", fetch=fetch))
        return path
    end_s = min(dt.date(year, 12, 31), today).strftime("%Y%m%d")
    path = zips_dir / f"{market}_{year}.upto-{end_s}.zip"
    if path.exists():
        return path
    data = download_zip(market, f"{year}0101", end_s, fetch=fetch)
    for old in zips_dir.glob(f"{market}_{year}.upto-*.zip"):
        old.unlink()
    path.write_bytes(data)
    return path


def fetch_history(market, start_year, zips_dir, today=None, fetch=requests.get):
    """Fetch/refresh all yearly zips start_year..today, incremental. Returns paths."""
    today = today or dt.date.today()
    return [fetch_year_cached(market, y, zips_dir, today=today, fetch=fetch)
            for y in range(start_year, today.year + 1)]
