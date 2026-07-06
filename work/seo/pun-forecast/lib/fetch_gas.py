"""MGP-GAS day-ahead price: download (shared GME downloader) + dedicated parser.

Format verified in the 2026-06-10 data spike: NewDataSet/negoziazione_continua,
DOT decimals (xs:decimal — never reuse the electric comma parser), products
without trades have empty/absent price tags, one session can quote several
deliveries (Friday quotes Sat/Sun/Mon).
"""
import datetime as dt
import zipfile
from pathlib import Path

import pandas as pd
from lxml import etree


def _localname(tag):
    return tag.rsplit("}", 1)[-1]


def parse_gas_xml(xml_bytes):
    """Parse one MGPGASSintesiScambio XML.

    Returns list of {"session": YYYY-MM-DD, "delivery": YYYY-MM-DD, "price": float}
    for MGP-* products with a PrezzoMedio; tradeless products are skipped.
    """
    root = etree.fromstring(xml_bytes)
    rows = []
    for el in root.iter():
        if _localname(el.tag) != "negoziazione_continua":
            continue
        fields = {_localname(c.tag): c.text for c in el}
        prodotto = (fields.get("NomeProdotto") or "").strip()
        if not prodotto.startswith("MGP-"):
            continue
        price_text = fields.get("PrezzoMedio")
        if not price_text or not price_text.strip():
            continue
        sess = (fields.get("DataSessione") or "").strip()
        if not sess:
            continue
        s = sess.replace("-", "")
        rows.append({
            "session": f"{s[0:4]}-{s[4:6]}-{s[6:8]}",
            "delivery": prodotto[len("MGP-"):],
            "price": float(price_text.strip()),  # dot decimals
        })
    return rows


def gas_daily_from_zips(zips_dir):
    """All MGPGAS_*.zip -> one day-ahead price per session.

    Per session keeps the product with the earliest delivery >= session
    (the true day-ahead); falls back to the earliest delivery otherwise.
    Returns DataFrame[session, delivery, price] sorted by session.
    """
    rows = []
    for zip_path in sorted(Path(zips_dir).glob("MGPGAS_*.zip")):
        with zipfile.ZipFile(zip_path) as z:
            for member in z.namelist():
                if not member.rsplit("/", 1)[-1].endswith("SintesiScambio.xml"):
                    continue
                rows.extend(parse_gas_xml(z.read(member)))
    if not rows:
        return pd.DataFrame(columns=["session", "delivery", "price"])
    df = pd.DataFrame(rows)
    df["ahead"] = df["delivery"] >= df["session"]
    df = df.sort_values(["session", "ahead", "delivery"], ascending=[True, False, True])
    out = df.drop_duplicates(subset="session", keep="first")[["session", "delivery", "price"]]
    return out.reset_index(drop=True)


def gas_value_for_origin(gas_df, origin, min_lag_days=2):
    """Latest day-ahead gas price with session <= origin - min_lag_days.

    `origin` = datetime.date. Returns (price, session_str, warned); warned=True
    when the chosen session is staler than origin - min_lag_days (publication
    delay) — degrade, never crash. (None, None, True) if nothing available.
    """
    if gas_df.empty:
        return None, None, True
    cutoff = (origin - dt.timedelta(days=min_lag_days)).strftime("%Y-%m-%d")
    eligible = gas_df[gas_df["session"] <= cutoff]
    if eligible.empty:
        return None, None, True
    row = eligible.sort_values("session").iloc[-1]
    warned = row["session"] < cutoff
    return float(row["price"]), str(row["session"]), bool(warned)
