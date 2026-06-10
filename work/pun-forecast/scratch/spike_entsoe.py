"""SPIKE (throwaway): validate ENTSO-E Transparency API fetch for IT.

Checks, on a 1-week sample:
  - A65 (system total load forecast, day-ahead) for IT CTA/BZN
  - A71 (generation forecast, day-ahead)
  - resolution, value plausibility, no-data acknowledgement format
Token from docs/superpowers/entsoe.env (never printed).
"""
import sys
import time
from pathlib import Path
from xml.etree import ElementTree as ET

import requests

HERE = Path(__file__).parent.parent
ENV = HERE / "docs/superpowers/entsoe.env"
BASE = "https://web-api.tp.entsoe.eu/api"

# Italy candidates: CTA (country) and BZN North as a fallback probe
EIC_IT_CTA = "10YIT-GRTN-----B"


def load_token():
    for line in ENV.read_text().splitlines():
        if line.strip().startswith("Entsoen_APIKEY"):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("token key not found in entsoe.env")


def fetch(token, params, label):
    p = {"securityToken": token, **params}
    r = requests.get(BASE, params=p, timeout=60)
    print(f"[{label}] HTTP {r.status_code}, {len(r.content)} bytes")
    return r


def localname(tag):
    return tag.rsplit("}", 1)[-1]


def summarize(xml_bytes, label):
    root = ET.fromstring(xml_bytes)
    doc = localname(root.tag)
    print(f"[{label}] root: {doc}")
    if doc == "Acknowledgement_MarketDocument":
        for el in root.iter():
            if localname(el.tag) == "text":
                print(f"[{label}] ack text: {el.text}")
        return
    n_ts, points, res, psr = 0, 0, set(), {}
    created = None
    for el in root.iter():
        ln = localname(el.tag)
        if ln == "createdDateTime":
            created = el.text
        elif ln == "TimeSeries":
            n_ts += 1
        elif ln == "resolution":
            res.add(el.text)
        elif ln == "quantity":
            points += 1
    # sample values from first TimeSeries
    vals = [float(el.text) for el in root.iter() if localname(el.tag) == "quantity"][:6]
    # psrType breakdown (generation forecast may split by type)
    for el in root.iter():
        if localname(el.tag) == "psrType":
            psr[el.text] = psr.get(el.text, 0) + 1
    print(f"[{label}] created={created} timeseries={n_ts} points={points} "
          f"resolutions={sorted(res)} psrTypes={psr or 'none'}")
    print(f"[{label}] first values (MW): {vals}")


def main():
    token = load_token()
    week = ("202605270000", "202606030000")  # sample week (past, fully published)

    # 1. A65 day-ahead total load forecast, IT CTA
    r = fetch(token, {
        "documentType": "A65", "processType": "A01",
        "outBiddingZone_Domain": EIC_IT_CTA,
        "periodStart": week[0], "periodEnd": week[1]}, "A65 load fc IT")
    summarize(r.content, "A65 load fc IT")
    time.sleep(2)

    # 2. A71 day-ahead generation forecast, IT CTA
    r = fetch(token, {
        "documentType": "A71", "processType": "A01",
        "in_Domain": EIC_IT_CTA,
        "periodStart": week[0], "periodEnd": week[1]}, "A71 gen fc IT")
    summarize(r.content, "A71 gen fc IT")
    time.sleep(2)

    # 3. no-data probe: far future range -> expect Acknowledgement
    r = fetch(token, {
        "documentType": "A65", "processType": "A01",
        "outBiddingZone_Domain": EIC_IT_CTA,
        "periodStart": "202712010000", "periodEnd": "202712080000"}, "A65 future probe")
    summarize(r.content, "A65 future probe")


if __name__ == "__main__":
    main()
