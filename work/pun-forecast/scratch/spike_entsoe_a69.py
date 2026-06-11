"""Spike (throwaway, add-pun-entsoe-renewables task 1.1-1.2): verify A69+A01
(day-ahead wind & solar forecast) for IT — psrTypes, resolution, coverage,
history depth. Token never printed.
"""
import sys
import time
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

import requests

sys.path.insert(0, str(Path(__file__).parent.parent))
from lib.fetch_entsoe import BASE_URL, EIC_IT, load_token

token = load_token(Path(__file__).parent.parent / "docs/superpowers/entsoe.env")
assert token, "token missing"


def fetch(start, end):
    params = {"securityToken": token, "documentType": "A69", "processType": "A01",
              "in_Domain": EIC_IT, "periodStart": start, "periodEnd": end}
    time.sleep(1)
    r = requests.get(BASE_URL, params=params, timeout=120)
    return r


def summarize(label, r):
    print(f"--- {label}: HTTP {r.status_code}, {len(r.content)} bytes")
    if r.status_code != 200:
        print(r.text[:300].replace(token, "***"))
        return
    root = ET.fromstring(r.content)
    tag = root.tag.rsplit("}", 1)[-1]
    if tag == "Acknowledgement_MarketDocument":
        reason = "".join(e.text or "" for e in root.iter() if e.tag.endswith("text"))
        print(f"  ACK (no data): {reason[:120]}")
        return
    psr, res, periods = Counter(), Counter(), []
    for ts in root.iter():
        if not ts.tag.endswith("TimeSeries"):
            continue
        p = None
        for el in ts.iter():
            ln = el.tag.rsplit("}", 1)[-1]
            if ln == "psrType":
                p = el.text
            elif ln == "resolution":
                res[el.text] += 1
            elif ln == "start":
                periods.append(el.text)
        psr[p] += 1
    print(f"  psrTypes: {dict(psr)} | resolutions: {dict(res)}")
    print(f"  period starts: {sorted(set(periods))[:4]} .. {sorted(set(periods))[-1]}")


# 1-week recent sample (published days)
summarize("recent week 2026-06-01..08", fetch("202606010000", "202606080000"))
# history depth probes
summarize("2022-01 sample", fetch("202201010000", "202201080000"))
summarize("2023-01 sample", fetch("202301010000", "202301080000"))
# day-ahead-only coverage: ask for tomorrow+2 (beyond day-ahead)
import datetime as dt
d2 = dt.date.today() + dt.timedelta(days=2)
d3 = d2 + dt.timedelta(days=1)
summarize(f"beyond day-ahead {d2}", fetch(d2.strftime("%Y%m%d0000"), d3.strftime("%Y%m%d0000")))
# tomorrow (should exist)
d1 = dt.date.today() + dt.timedelta(days=1)
summarize(f"tomorrow {d1}", fetch(d1.strftime("%Y%m%d0000"), d2.strftime("%Y%m%d0000")))
