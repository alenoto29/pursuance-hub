import zipfile
from pathlib import Path
import pandas as pd
from lib.gme_parse import parse_mgp_xml


def daily_from_zips(zips_dir):
    """Read all GME yearly zips, parse XML members, return daily-mean PUN.

    Returns DataFrame[date(str YYYY-MM-DD), pun(float)] sorted ascending.
    """
    rows = []
    for zip_path in sorted(Path(zips_dir).glob("*.zip")):
        with zipfile.ZipFile(zip_path) as z:
            for member in z.namelist():
                if not member.lower().endswith(".xml"):
                    continue
                rows.extend(parse_mgp_xml(z.read(member)))
    if not rows:
        return pd.DataFrame(columns=["date", "pun"])
    df = pd.DataFrame(rows)
    daily = df.groupby("date", as_index=False)["pun"].mean()
    return daily.sort_values("date").reset_index(drop=True)
