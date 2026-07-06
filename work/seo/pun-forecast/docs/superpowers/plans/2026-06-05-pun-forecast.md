# PUN 30-Day Forecast Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Forecast Italian electricity PUN as a daily average, 30 days ahead, exporting an xlsx + a standalone HTML dashboard.

**Architecture:** Deterministic numeric-prefix pipeline (`00`→`03`) under `work/seo/pun-forecast/`. Raw GME MGP price XML → daily-average PUN series → engineered features → two models (A: Prophet/SARIMAX with uncertainty band, primary; B: GradientBoosting, benchmark) → xlsx + `dashboard.json` → static `dashboard.html`. Manual run via `run_all.py`.

**Tech Stack:** Python 3.9+, pandas, numpy, statsmodels (SARIMAX), scikit-learn (GradientBoosting), xlsxwriter, lxml (XML parse), requests (best-effort fetch). Prophet optional (auto-fallback to SARIMAX).

**Spec:** `work/seo/pun-forecast/docs/superpowers/specs/2026-06-05-pun-forecast-design.md`

---

## File Structure

```
work/seo/pun-forecast/
├── config.yaml              # horizon, history depth, backtest window, paths, model params
├── requirements.txt
├── run_all.py               # orchestrates 00→03
├── 00_fetch_pun.py          # CLI: parse GME XML zips in data/raw/zips → data/raw/pun_daily.csv
├── 01_build_features.py     # CLI: pun_daily.csv → .tmp/features.csv
├── 02_train_forecast.py     # CLI: features → .tmp/forecast.json (A+B+metrics)
├── 03_export.py             # CLI: → pun_forecast_<date>.xlsx + dashboard.json
├── dashboard.html           # standalone, reads dashboard.json
├── lib/
│   ├── __init__.py
│   ├── gme_parse.py         # parse one GME MGPPrezzi XML → list[dict]
│   ├── features.py          # build_features()
│   ├── backtest.py          # walk_forward(), metrics()
│   ├── model_a.py           # forecast_model_a() Prophet→SARIMAX fallback
│   └── model_b.py           # forecast_model_b() GradientBoosting
├── data/raw/zips/           # user drops GME yearly zips here (gitignored)
└── tests/
    ├── fixtures/sample_mgp.xml
    └── test_*.py
```

Logic lives in `lib/` (unit-testable); the `0X_*.py` scripts are thin CLI wrappers. Files that change together live together; split by responsibility.

---

## Task 0: Project scaffold

**Files:**
- Create: `work/seo/pun-forecast/requirements.txt`
- Create: `work/seo/pun-forecast/config.yaml`
- Create: `work/seo/pun-forecast/lib/__init__.py` (empty)
- Create: `work/seo/pun-forecast/.gitignore`

- [ ] **Step 1: Create requirements.txt**

```
pandas>=2.0
numpy>=1.24
statsmodels>=0.14
scikit-learn>=1.3
xlsxwriter>=3.1
lxml>=4.9
requests>=2.31
PyYAML>=6.0
```

- [ ] **Step 2: Create config.yaml**

```yaml
horizon_days: 30
history_min_days: 400        # need >= lag_365 + buffer to train
backtest_holdout_days: 90
backtest_windows: 3          # number of 30-day walk-forward windows
paths:
  raw_zips: data/raw/zips
  pun_daily: data/raw/pun_daily.csv
  features: .tmp/features.csv
  forecast: .tmp/forecast.json
  dashboard_json: dashboard.json
model_b:
  n_estimators: 200
  max_depth: 5
  learning_rate: 0.1
```

- [ ] **Step 3: Create .gitignore**

```
data/raw/
.tmp/
__pycache__/
*.xlsx
dashboard.json
```

- [ ] **Step 4: Create empty lib/__init__.py**

```python
```

- [ ] **Step 5: Install deps and verify**

Run: `cd work/seo/pun-forecast && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
Expected: installs without error. (Append `.venv/` to .gitignore if not covered.)

- [ ] **Step 6: Commit**

```bash
git add work/seo/pun-forecast/requirements.txt work/seo/pun-forecast/config.yaml work/seo/pun-forecast/.gitignore work/seo/pun-forecast/lib/__init__.py
git commit -m "add: pun-forecast scaffold (config, deps, lib package)"
```

---

## Task 1: GME XML parser

Parses one GME MGP price XML file (namespace-agnostic) into hourly rows. Handles both legacy `<PUN>` and 2025+ `<PUNINDEX>` element names; comma decimal separator; `Data` as `YYYYMMDD`.

**Files:**
- Create: `work/seo/pun-forecast/tests/fixtures/sample_mgp.xml`
- Create: `work/seo/pun-forecast/tests/test_gme_parse.py`
- Create: `work/seo/pun-forecast/lib/gme_parse.py`

- [ ] **Step 1: Write the fixture XML**

`tests/fixtures/sample_mgp.xml`:
```xml
<?xml version="1.0" standalone="yes"?>
<NewDataSet>
  <Prezzi>
    <Data>20240101</Data>
    <Ora>1</Ora>
    <Mercato>MGP</Mercato>
    <PUN>78,45</PUN>
    <NORD>80,12</NORD>
  </Prezzi>
  <Prezzi>
    <Data>20240101</Data>
    <Ora>2</Ora>
    <Mercato>MGP</Mercato>
    <PUN>81,55</PUN>
    <NORD>82,00</NORD>
  </Prezzi>
  <Prezzi>
    <Data>20240102</Data>
    <Ora>1</Ora>
    <Mercato>MGP</Mercato>
    <PUN>100,00</PUN>
    <NORD>101,00</NORD>
  </Prezzi>
</NewDataSet>
```

- [ ] **Step 2: Write the failing test**

`tests/test_gme_parse.py`:
```python
from pathlib import Path
from lib.gme_parse import parse_mgp_xml

FIXTURE = Path(__file__).parent / "fixtures" / "sample_mgp.xml"


def test_parse_returns_hourly_pun_rows():
    rows = parse_mgp_xml(FIXTURE.read_bytes())
    assert len(rows) == 3
    assert rows[0] == {"date": "2024-01-01", "hour": 1, "pun": 78.45}
    assert rows[1]["pun"] == 81.55
    assert rows[2] == {"date": "2024-01-02", "hour": 1, "pun": 100.00}


def test_parse_handles_pun_index_element():
    xml = b"""<NewDataSet><Prezzi><Data>20250101</Data><Ora>1</Ora>
              <PUNINDEX>90,10</PUNINDEX></Prezzi></NewDataSet>"""
    rows = parse_mgp_xml(xml)
    assert rows[0]["pun"] == 90.10


def test_parse_skips_rows_without_pun():
    xml = b"""<NewDataSet><Prezzi><Data>20240101</Data><Ora>1</Ora>
              <NORD>80,00</NORD></Prezzi></NewDataSet>"""
    assert parse_mgp_xml(xml) == []
```

- [ ] **Step 3: Run test to verify it fails**

Run: `cd work/seo/pun-forecast && python3 -m pytest tests/test_gme_parse.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'lib.gme_parse'`

- [ ] **Step 4: Write minimal implementation**

`lib/gme_parse.py`:
```python
from lxml import etree

PUN_TAGS = {"PUN", "PUNINDEX"}


def _localname(tag):
    return tag.rsplit("}", 1)[-1]  # strip namespace if present


def _to_float(text):
    return float(text.strip().replace(".", "").replace(",", "."))


def parse_mgp_xml(xml_bytes):
    """Parse one GME MGP price XML into hourly PUN rows.

    Returns list of {"date": "YYYY-MM-DD", "hour": int, "pun": float}.
    Rows without a PUN/PUNINDEX value are skipped.
    """
    root = etree.fromstring(xml_bytes)
    rows = []
    for prezzi in root.iter():
        if _localname(prezzi.tag) != "Prezzi":
            continue
        fields = {_localname(c.tag): c.text for c in prezzi}
        pun_text = next((fields[t] for t in PUN_TAGS if fields.get(t)), None)
        if pun_text is None:
            continue
        d = fields["Data"].strip()
        rows.append({
            "date": f"{d[0:4]}-{d[4:6]}-{d[6:8]}",
            "hour": int(fields["Ora"]),
            "pun": _to_float(pun_text),
        })
    return rows
```

Note on `_to_float`: GME uses comma decimals and may use `.` as thousands sep (e.g. `1.234,56`); stripping `.` then swapping `,`→`.` handles both.

- [ ] **Step 5: Run test to verify it passes**

Run: `cd work/seo/pun-forecast && python3 -m pytest tests/test_gme_parse.py -v`
Expected: 3 passed

- [ ] **Step 6: Commit**

```bash
git add work/seo/pun-forecast/lib/gme_parse.py work/seo/pun-forecast/tests/test_gme_parse.py work/seo/pun-forecast/tests/fixtures/sample_mgp.xml
git commit -m "add: GME MGP XML parser (PUN/PUNINDEX, comma decimals)"
```

---

## Task 2: Ingest script (00_fetch_pun.py)

Unzips GME yearly zips from `data/raw/zips/`, parses every XML, aggregates hourly PUN → daily mean, writes `data/raw/pun_daily.csv`. Includes a best-effort downloader with documented manual fallback (GME requires in-browser terms acceptance).

**Files:**
- Create: `work/seo/pun-forecast/lib/ingest.py`
- Create: `work/seo/pun-forecast/tests/test_ingest.py`
- Create: `work/seo/pun-forecast/00_fetch_pun.py`

- [ ] **Step 1: Write the failing test**

`tests/test_ingest.py`:
```python
import io, zipfile
from pathlib import Path
from lib.ingest import daily_from_zips

FIXTURE = (Path(__file__).parent / "fixtures" / "sample_mgp.xml").read_bytes()


def _make_zip(tmp_path, name, members):
    p = tmp_path / name
    with zipfile.ZipFile(p, "w") as z:
        for fn, data in members.items():
            z.writestr(fn, data)
    return p


def test_daily_from_zips_aggregates_hourly_to_daily_mean(tmp_path):
    zips_dir = tmp_path / "zips"
    zips_dir.mkdir()
    _make_zip(zips_dir, "2024.zip", {"20240101MGPPrezzi.xml": FIXTURE})
    df = daily_from_zips(zips_dir)
    assert list(df.columns) == ["date", "pun"]
    assert len(df) == 2
    # 2024-01-01: mean(78.45, 81.55) == 80.00
    row = df[df["date"] == "2024-01-01"].iloc[0]
    assert round(row["pun"], 2) == 80.00
    # sorted ascending by date
    assert df.iloc[0]["date"] == "2024-01-01"


def test_daily_from_zips_empty_dir_returns_empty(tmp_path):
    zips_dir = tmp_path / "zips"
    zips_dir.mkdir()
    df = daily_from_zips(zips_dir)
    assert df.empty
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd work/seo/pun-forecast && python3 -m pytest tests/test_ingest.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'lib.ingest'`

- [ ] **Step 3: Write minimal implementation**

`lib/ingest.py`:
```python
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd work/seo/pun-forecast && python3 -m pytest tests/test_ingest.py -v`
Expected: 2 passed

- [ ] **Step 5: Write the CLI wrapper**

`00_fetch_pun.py`:
```python
"""Build daily-average PUN CSV from GME MGP yearly XML zips.

Manual data acquisition (GME requires in-browser terms acceptance):
  1. Open https://www.mercatoelettrico.org/Home/Esiti/Elettricita/MGP/Download/Download
  2. Accept terms, select MGP / Prezzi, pick year(s), download the XML zip(s).
  3. Drop the .zip files into data/raw/zips/
  4. Run: python3 00_fetch_pun.py
"""
import sys
import yaml
from pathlib import Path
from lib.ingest import daily_from_zips

HERE = Path(__file__).parent


def main():
    cfg = yaml.safe_load((HERE / "config.yaml").read_text())
    zips_dir = HERE / cfg["paths"]["raw_zips"]
    out = HERE / cfg["paths"]["pun_daily"]
    zips_dir.mkdir(parents=True, exist_ok=True)
    df = daily_from_zips(zips_dir)
    if df.empty:
        print(f"WARN: no PUN rows. Drop GME zips into {zips_dir} (see module docstring).")
        sys.exit(1)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"OK: {len(df)} daily PUN rows {df['date'].iloc[0]}..{df['date'].iloc[-1]} -> {out}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 6: Commit**

```bash
git add work/seo/pun-forecast/lib/ingest.py work/seo/pun-forecast/tests/test_ingest.py work/seo/pun-forecast/00_fetch_pun.py
git commit -m "add: GME zip ingest + daily-mean PUN CSV (00_fetch_pun)"
```

---

## Task 3: Feature builder

Calendar features + lags ≥ horizon (`lag_30`, `lag_365`) + `roll_30` (forward-shifted to prevent leakage). Only lags ≥ horizon are used so 30-day-ahead needs no recursion.

**Files:**
- Create: `work/seo/pun-forecast/tests/test_features.py`
- Create: `work/seo/pun-forecast/lib/features.py`
- Create: `work/seo/pun-forecast/01_build_features.py`

- [ ] **Step 1: Write the failing test**

`tests/test_features.py`:
```python
import numpy as np
import pandas as pd
from lib.features import build_features


def _series(n=800):
    dates = pd.date_range("2022-01-01", periods=n, freq="D")
    pun = 100 + 10 * np.sin(np.arange(n) / 7.0)
    return pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "pun": pun})


def test_build_features_columns_present():
    df = build_features(_series(), horizon=30)
    for col in ["dow", "month", "doy", "year", "is_weekend",
                "lag_30", "lag_365", "roll_30"]:
        assert col in df.columns


def test_lag_30_equals_value_30_rows_earlier():
    src = _series()
    df = build_features(src, horizon=30)
    # lag_30 at row i == pun at row i-30 (after NaN rows dropped, align via date)
    merged = df.set_index("date")
    some_date = df["date"].iloc[100]
    prior = pd.Timestamp(some_date) - pd.Timedelta(days=30)
    assert round(merged.loc[some_date, "lag_30"], 6) == round(
        merged.loc[prior.strftime("%Y-%m-%d"), "pun"], 6)


def test_no_nan_rows_returned():
    df = build_features(_series(), horizon=30)
    assert not df.isna().any().any()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd work/seo/pun-forecast && python3 -m pytest tests/test_features.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'lib.features'`

- [ ] **Step 3: Write minimal implementation**

`lib/features.py`:
```python
import pandas as pd


def build_features(daily, horizon=30):
    """Add calendar + lag(>=horizon) + rolling features to daily PUN.

    daily: DataFrame[date(str), pun(float)] sorted ascending.
    Returns feature frame with NaN rows (warm-up) dropped.
    """
    df = daily.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)

    dt = df["date"].dt
    df["dow"] = dt.dayofweek
    df["month"] = dt.month
    df["doy"] = dt.dayofyear
    df["year"] = dt.year
    df["is_weekend"] = (df["dow"] >= 5).astype(int)

    df["lag_30"] = df["pun"].shift(30)
    df["lag_365"] = df["pun"].shift(365)
    # rolling mean of the 30 days ending one horizon ago (known at forecast time)
    df["roll_30"] = df["pun"].shift(horizon).rolling(30).mean()

    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    return df.dropna().reset_index(drop=True)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd work/seo/pun-forecast && python3 -m pytest tests/test_features.py -v`
Expected: 3 passed

- [ ] **Step 5: Write CLI wrapper**

`01_build_features.py`:
```python
import yaml
from pathlib import Path
import pandas as pd
from lib.features import build_features

HERE = Path(__file__).parent


def main():
    cfg = yaml.safe_load((HERE / "config.yaml").read_text())
    daily = pd.read_csv(HERE / cfg["paths"]["pun_daily"])
    feats = build_features(daily, horizon=cfg["horizon_days"])
    out = HERE / cfg["paths"]["features"]
    out.parent.mkdir(parents=True, exist_ok=True)
    feats.to_csv(out, index=False)
    print(f"OK: {len(feats)} feature rows -> {out}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 6: Commit**

```bash
git add work/seo/pun-forecast/lib/features.py work/seo/pun-forecast/tests/test_features.py work/seo/pun-forecast/01_build_features.py
git commit -m "add: feature builder (calendar + lag_30/365 + roll_30)"
```

---

## Task 4: Backtest metrics

Pure metric functions used by both models.

**Files:**
- Create: `work/seo/pun-forecast/tests/test_backtest.py`
- Create: `work/seo/pun-forecast/lib/backtest.py`

- [ ] **Step 1: Write the failing test**

`tests/test_backtest.py`:
```python
import numpy as np
from lib.backtest import metrics


def test_metrics_perfect_prediction_zero_error():
    y = np.array([10.0, 20.0, 30.0])
    m = metrics(y, y)
    assert m["rmse"] == 0.0
    assert m["mae"] == 0.0
    assert m["mape"] == 0.0


def test_metrics_known_values():
    y_true = np.array([100.0, 200.0])
    y_pred = np.array([110.0, 180.0])
    m = metrics(y_true, y_pred)
    assert round(m["mae"], 4) == 15.0          # mean(|10|,|20|)
    assert round(m["rmse"], 4) == round((250.0) ** 0.5, 4)  # sqrt(mean(100,400))
    assert round(m["mape"], 4) == 10.0         # mean(10%,10%)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd work/seo/pun-forecast && python3 -m pytest tests/test_backtest.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'lib.backtest'`

- [ ] **Step 3: Write minimal implementation**

`lib/backtest.py`:
```python
import numpy as np


def metrics(y_true, y_pred):
    """RMSE, MAE, MAPE (%) for two equal-length arrays."""
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    err = y_pred - y_true
    rmse = float(np.sqrt(np.mean(err ** 2)))
    mae = float(np.mean(np.abs(err)))
    mape = float(np.mean(np.abs(err / y_true)) * 100.0)
    return {"rmse": rmse, "mae": mae, "mape": mape}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd work/seo/pun-forecast && python3 -m pytest tests/test_backtest.py -v`
Expected: 2 passed

- [ ] **Step 5: Commit**

```bash
git add work/seo/pun-forecast/lib/backtest.py work/seo/pun-forecast/tests/test_backtest.py
git commit -m "add: backtest metrics (rmse/mae/mape)"
```

---

## Task 5: Model B — GradientBoosting

Direct 30-day-ahead daily prediction using calendar + lag_30 + lag_365 + roll_30 (all known at horizon). No recursion.

**Files:**
- Create: `work/seo/pun-forecast/tests/test_model_b.py`
- Create: `work/seo/pun-forecast/lib/model_b.py`

- [ ] **Step 1: Write the failing test**

`tests/test_model_b.py`:
```python
import numpy as np
import pandas as pd
from lib.features import build_features
from lib.model_b import forecast_model_b

FEATURES = ["dow", "month", "doy", "year", "is_weekend", "lag_30", "lag_365", "roll_30"]


def _daily(n=900):
    dates = pd.date_range("2022-01-01", periods=n, freq="D")
    pun = 100 + 10 * np.sin(np.arange(n) / 30.0)
    return pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "pun": pun})


def test_forecast_b_returns_horizon_rows():
    feats = build_features(_daily(), horizon=30)
    fc = forecast_model_b(feats, horizon=30, features=FEATURES,
                          params={"n_estimators": 50, "max_depth": 3, "learning_rate": 0.1})
    assert list(fc.columns) == ["date", "pred"]
    assert len(fc) == 30
    # forecast dates strictly after last feature date
    assert fc["date"].iloc[0] > feats["date"].iloc[-1]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd work/seo/pun-forecast && python3 -m pytest tests/test_model_b.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'lib.model_b'`

- [ ] **Step 3: Write minimal implementation**

`lib/model_b.py`:
```python
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor


def _future_feature_rows(daily, horizon, features):
    """Build feature rows for the next `horizon` days.

    lag_30/lag_365/roll_30 for a future day d are values that already exist in
    history because they look back >= horizon days, so no recursion is needed.
    """
    df = daily.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").set_index("date")
    pun = df["pun"]
    last = pun.index[-1]
    future = pd.date_range(last + pd.Timedelta(days=1), periods=horizon, freq="D")
    out = []
    for d in future:
        row = {
            "dow": d.dayofweek, "month": d.month, "doy": d.dayofyear,
            "year": d.year, "is_weekend": int(d.dayofweek >= 5),
            "lag_30": pun.get(d - pd.Timedelta(days=30)),
            "lag_365": pun.get(d - pd.Timedelta(days=365)),
            "roll_30": pun.loc[: d - pd.Timedelta(days=horizon)].tail(30).mean(),
        }
        out.append(row)
    fut = pd.DataFrame(out, index=future)[features].dropna()
    return fut


def forecast_model_b(features_df, horizon, features, params):
    """Train GradientBoosting on feature rows, predict next `horizon` days.

    features_df: output of build_features (has 'pun' target + feature cols).
    Returns DataFrame[date(str), pred(float)].
    """
    X = features_df[features]
    y = features_df["pun"]
    model = GradientBoostingRegressor(**params)
    model.fit(X, y)

    daily = features_df[["date", "pun"]]
    fut = _future_feature_rows(daily, horizon, features)
    preds = model.predict(fut)
    return pd.DataFrame({
        "date": fut.index.strftime("%Y-%m-%d"),
        "pred": preds,
    }).reset_index(drop=True)
```

Note: `_future_feature_rows` reconstructs lags from raw history, so callers pass the full feature frame (which retains `pun`). `roll_30` for a future day averages the 30 days ending `horizon` days before it — all in history.

- [ ] **Step 4: Run test to verify it passes**

Run: `cd work/seo/pun-forecast && python3 -m pytest tests/test_model_b.py -v`
Expected: 1 passed

- [ ] **Step 5: Commit**

```bash
git add work/seo/pun-forecast/lib/model_b.py work/seo/pun-forecast/tests/test_model_b.py
git commit -m "add: model B GradientBoosting 30-day direct forecast"
```

---

## Task 6: Model A — Prophet with SARIMAX fallback

Primary forecaster: trend + seasonality + uncertainty band. Tries Prophet; on ImportError falls back to statsmodels SARIMAX. Both return the same shape.

**Files:**
- Create: `work/seo/pun-forecast/tests/test_model_a.py`
- Create: `work/seo/pun-forecast/lib/model_a.py`

- [ ] **Step 1: Write the failing test**

`tests/test_model_a.py`:
```python
import numpy as np
import pandas as pd
from lib.model_a import forecast_model_a


def _daily(n=500):
    dates = pd.date_range("2023-01-01", periods=n, freq="D")
    pun = 100 + 10 * np.sin(np.arange(n) / 7.0) + np.linspace(0, 5, n)
    return pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "pun": pun})


def test_forecast_a_shape_and_band_order():
    fc = forecast_model_a(_daily(), horizon=30)
    assert list(fc.columns) == ["date", "pred", "lo", "hi"]
    assert len(fc) == 30
    assert (fc["lo"] <= fc["pred"]).all()
    assert (fc["pred"] <= fc["hi"]).all()
    assert fc["date"].iloc[0] > _daily()["date"].iloc[-1]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd work/seo/pun-forecast && python3 -m pytest tests/test_model_a.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'lib.model_a'`

- [ ] **Step 3: Write minimal implementation**

`lib/model_a.py`:
```python
import pandas as pd


def _forecast_prophet(daily, horizon):
    from prophet import Prophet  # heavy optional dep
    df = daily.rename(columns={"date": "ds", "pun": "y"}).copy()
    df["ds"] = pd.to_datetime(df["ds"])
    m = Prophet(weekly_seasonality=True, yearly_seasonality=True, daily_seasonality=False)
    m.fit(df)
    future = m.make_future_dataframe(periods=horizon, freq="D")
    fc = m.predict(future).tail(horizon)
    return pd.DataFrame({
        "date": fc["ds"].dt.strftime("%Y-%m-%d").values,
        "pred": fc["yhat"].values,
        "lo": fc["yhat_lower"].values,
        "hi": fc["yhat_upper"].values,
    }).reset_index(drop=True)


def _forecast_sarimax(daily, horizon):
    from statsmodels.tsa.statespace.sarimax import SARIMAX
    s = daily.copy()
    s["date"] = pd.to_datetime(s["date"])
    y = s.set_index("date")["pun"].asfreq("D").interpolate()
    # weekly seasonality; orders kept light for robustness/speed
    model = SARIMAX(y, order=(2, 1, 1), seasonal_order=(1, 0, 1, 7),
                    enforce_stationarity=False, enforce_invertibility=False)
    res = model.fit(disp=False)
    pred = res.get_forecast(steps=horizon)
    mean = pred.predicted_mean
    ci = pred.conf_int(alpha=0.20)  # 80% band
    return pd.DataFrame({
        "date": mean.index.strftime("%Y-%m-%d"),
        "pred": mean.values,
        "lo": ci.iloc[:, 0].values,
        "hi": ci.iloc[:, 1].values,
    }).reset_index(drop=True)


def forecast_model_a(daily, horizon=30):
    """Primary forecaster with uncertainty band.

    Tries Prophet; falls back to SARIMAX if Prophet is not installed.
    Returns DataFrame[date(str), pred, lo, hi].
    """
    try:
        return _forecast_prophet(daily, horizon)
    except ImportError:
        return _forecast_sarimax(daily, horizon)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd work/seo/pun-forecast && python3 -m pytest tests/test_model_a.py -v`
Expected: PASS (uses SARIMAX path unless Prophet installed). May print convergence warnings — acceptable.

- [ ] **Step 5: Commit**

```bash
git add work/seo/pun-forecast/lib/model_a.py work/seo/pun-forecast/tests/test_model_a.py
git commit -m "add: model A Prophet forecast w/ SARIMAX fallback + band"
```

---

## Task 7: Train + backtest script (02_train_forecast.py)

Runs both models on full history for the live 30-day forecast, plus a walk-forward backtest for metrics. Writes `.tmp/forecast.json`.

**Files:**
- Create: `work/seo/pun-forecast/lib/run_forecast.py`
- Create: `work/seo/pun-forecast/tests/test_run_forecast.py`
- Create: `work/seo/pun-forecast/02_train_forecast.py`

- [ ] **Step 1: Write the failing test**

`tests/test_run_forecast.py`:
```python
import numpy as np
import pandas as pd
from lib.run_forecast import run_all_models

FEATURES = ["dow", "month", "doy", "year", "is_weekend", "lag_30", "lag_365", "roll_30"]


def _daily(n=900):
    dates = pd.date_range("2022-01-01", periods=n, freq="D")
    pun = 100 + 10 * np.sin(np.arange(n) / 30.0) + np.linspace(0, 8, n)
    return pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "pun": pun})


def test_run_all_models_output_structure():
    cfg = {
        "horizon_days": 30, "backtest_holdout_days": 90, "backtest_windows": 2,
        "model_b": {"n_estimators": 50, "max_depth": 3, "learning_rate": 0.1},
    }
    out = run_all_models(_daily(), cfg, features=FEATURES)
    assert len(out["forecast_a"]) == 30
    assert len(out["forecast_b"]) == 30
    assert {"a", "b"} <= set(out["metrics"].keys())
    for model in ("a", "b"):
        assert {"rmse", "mae", "mape"} <= set(out["metrics"][model].keys())
    assert len(out["history"]) == len(_daily())
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd work/seo/pun-forecast && python3 -m pytest tests/test_run_forecast.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'lib.run_forecast'`

- [ ] **Step 3: Write minimal implementation**

`lib/run_forecast.py`:
```python
import numpy as np
import pandas as pd
from lib.features import build_features
from lib.model_a import forecast_model_a
from lib.model_b import forecast_model_b
from lib.backtest import metrics


def _backtest(daily, cfg, features):
    """Walk-forward: for each window, train on data up to a cutoff, forecast
    `horizon` days, compare to held-out actuals. Returns per-model metric dicts."""
    h = cfg["horizon_days"]
    n_win = cfg["backtest_windows"]
    holdout = cfg["backtest_holdout_days"]
    daily = daily.sort_values("date").reset_index(drop=True)
    a_true, a_pred, b_true, b_pred = [], [], [], []

    # evenly spaced cutoffs inside the holdout tail
    cut_points = np.linspace(len(daily) - holdout, len(daily) - h, n_win).astype(int)
    for cut in cut_points:
        train = daily.iloc[:cut]
        actual = daily.iloc[cut:cut + h]
        if len(actual) < h:
            continue
        fa = forecast_model_a(train, horizon=h)
        feats = build_features(train, horizon=h)
        fb = forecast_model_b(feats, horizon=h, features=features,
                              params=cfg["model_b"])
        a_true.extend(actual["pun"].values); a_pred.extend(fa["pred"].values[:len(actual)])
        b_true.extend(actual["pun"].values[:len(fb)]); b_pred.extend(fb["pred"].values)
    return {
        "a": metrics(a_true, a_pred) if a_true else {"rmse": None, "mae": None, "mape": None},
        "b": metrics(b_true, b_pred) if b_true else {"rmse": None, "mae": None, "mape": None},
    }


def run_all_models(daily, cfg, features):
    """Produce live forecasts (A+B) on full history + backtest metrics."""
    h = cfg["horizon_days"]
    fa = forecast_model_a(daily, horizon=h)
    feats = build_features(daily, horizon=h)
    fb = forecast_model_b(feats, horizon=h, features=features, params=cfg["model_b"])
    return {
        "history": daily.to_dict(orient="records"),
        "forecast_a": fa.to_dict(orient="records"),
        "forecast_b": fb.to_dict(orient="records"),
        "metrics": _backtest(daily, cfg, features),
    }
```

- [ ] **Step 4: Run test to verify it passes**

Run: `cd work/seo/pun-forecast && python3 -m pytest tests/test_run_forecast.py -v`
Expected: 1 passed (slower — fits models several times)

- [ ] **Step 5: Write CLI wrapper**

`02_train_forecast.py`:
```python
import json
import yaml
from pathlib import Path
import pandas as pd
from lib.run_forecast import run_all_models

HERE = Path(__file__).parent
FEATURES = ["dow", "month", "doy", "year", "is_weekend", "lag_30", "lag_365", "roll_30"]


def main():
    cfg = yaml.safe_load((HERE / "config.yaml").read_text())
    daily = pd.read_csv(HERE / cfg["paths"]["pun_daily"])
    if len(daily) < cfg["history_min_days"]:
        raise SystemExit(f"Need >= {cfg['history_min_days']} days, have {len(daily)}.")
    out = run_all_models(daily, cfg, features=FEATURES)
    dest = HERE / cfg["paths"]["forecast"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, indent=2))
    print(f"OK: forecast + metrics -> {dest}")
    print(f"  metrics: {out['metrics']}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 6: Commit**

```bash
git add work/seo/pun-forecast/lib/run_forecast.py work/seo/pun-forecast/tests/test_run_forecast.py work/seo/pun-forecast/02_train_forecast.py
git commit -m "add: train+backtest orchestration (02_train_forecast)"
```

---

## Task 8: Export script (03_export.py)

Writes the xlsx (5 sheets) and `dashboard.json`.

**Files:**
- Create: `work/seo/pun-forecast/lib/export.py`
- Create: `work/seo/pun-forecast/tests/test_export.py`
- Create: `work/seo/pun-forecast/03_export.py`

- [ ] **Step 1: Write the failing test**

`tests/test_export.py`:
```python
import json
from pathlib import Path
import pandas as pd
from lib.export import write_outputs


def _forecast_obj():
    return {
        "history": [{"date": "2024-01-01", "pun": 100.0}],
        "forecast_a": [{"date": "2024-01-31", "pred": 110.0, "lo": 100.0, "hi": 120.0}],
        "forecast_b": [{"date": "2024-01-31", "pred": 108.0}],
        "metrics": {"a": {"rmse": 1, "mae": 1, "mape": 1},
                    "b": {"rmse": 2, "mae": 2, "mape": 2}},
    }


def test_write_outputs_creates_xlsx_and_json(tmp_path):
    feats = pd.DataFrame({"date": ["2024-01-01"], "pun": [100.0], "lag_30": [99.0]})
    xlsx = tmp_path / "out.xlsx"
    djson = tmp_path / "dashboard.json"
    write_outputs(_forecast_obj(), feats, xlsx, djson)
    assert xlsx.exists()
    data = json.loads(djson.read_text())
    assert "forecast_a" in data and "metrics" in data
    sheets = pd.read_excel(xlsx, sheet_name=None)
    assert set(sheets) == {"raw_daily", "features", "forecast_A", "forecast_B", "metrics"}
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd work/seo/pun-forecast && python3 -m pytest tests/test_export.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'lib.export'`

- [ ] **Step 3: Write minimal implementation**

`lib/export.py`:
```python
import json
import pandas as pd


def write_outputs(forecast_obj, features_df, xlsx_path, dashboard_json_path):
    """Write the 5-sheet xlsx and dashboard.json from a run_all_models result."""
    history = pd.DataFrame(forecast_obj["history"])
    fa = pd.DataFrame(forecast_obj["forecast_a"])
    fb = pd.DataFrame(forecast_obj["forecast_b"])
    met = pd.DataFrame(forecast_obj["metrics"]).T.reset_index().rename(
        columns={"index": "model"})

    with pd.ExcelWriter(xlsx_path, engine="xlsxwriter") as xw:
        history.to_excel(xw, sheet_name="raw_daily", index=False)
        features_df.to_excel(xw, sheet_name="features", index=False)
        fa.to_excel(xw, sheet_name="forecast_A", index=False)
        fb.to_excel(xw, sheet_name="forecast_B", index=False)
        met.to_excel(xw, sheet_name="metrics", index=False)

    dashboard_json_path.write_text(json.dumps(forecast_obj, indent=2))
```

Note: `dashboard.json` reuses the full `run_all_models` object (history + both forecasts + metrics) — the HTML reads exactly this.

- [ ] **Step 4: Run test to verify it passes**

Run: `cd work/seo/pun-forecast && python3 -m pytest tests/test_export.py -v`
Expected: 1 passed

- [ ] **Step 5: Write CLI wrapper**

`03_export.py`:
```python
import json
import yaml
from pathlib import Path
import pandas as pd
from lib.export import write_outputs

HERE = Path(__file__).parent


def main():
    cfg = yaml.safe_load((HERE / "config.yaml").read_text())
    forecast_obj = json.loads((HERE / cfg["paths"]["forecast"]).read_text())
    feats = pd.read_csv(HERE / cfg["paths"]["features"])
    # date for filename comes from last history row (no Date.now in scripts is fine here)
    last = forecast_obj["history"][-1]["date"]
    xlsx = HERE / f"pun_forecast_{last}.xlsx"
    djson = HERE / cfg["paths"]["dashboard_json"]
    write_outputs(forecast_obj, feats, xlsx, djson)
    print(f"OK: {xlsx.name} + {djson.name}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 6: Commit**

```bash
git add work/seo/pun-forecast/lib/export.py work/seo/pun-forecast/tests/test_export.py work/seo/pun-forecast/03_export.py
git commit -m "add: xlsx (5 sheets) + dashboard.json export (03_export)"
```

---

## Task 9: Standalone dashboard.html

Self-contained page that loads `dashboard.json` (served from same dir) and draws history + forecast A + band + B overlay + metrics table. Chart.js via CDN.

**Files:**
- Create: `work/seo/pun-forecast/dashboard.html`

- [ ] **Step 1: Write the page**

`dashboard.html`:
```html
<!doctype html>
<html lang="it">
<head>
  <meta charset="utf-8">
  <title>PUN — Previsione 30 giorni</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4"></script>
  <style>
    body { font-family: system-ui, sans-serif; margin: 2rem; color: #1a1a1a; }
    h1 { font-size: 1.3rem; }
    table { border-collapse: collapse; margin-top: 1rem; }
    th, td { border: 1px solid #ccc; padding: 4px 10px; text-align: right; }
    th:first-child, td:first-child { text-align: left; }
    #err { color: #b00; }
  </style>
</head>
<body>
  <h1>PUN — Previsione 30 giorni (media giornaliera, €/MWh)</h1>
  <p id="err"></p>
  <canvas id="chart" height="120"></canvas>
  <h2>Backtest metrics</h2>
  <table id="metrics"><thead><tr><th>Model</th><th>RMSE</th><th>MAE</th><th>MAPE %</th></tr></thead><tbody></tbody></table>

  <script>
  async function main() {
    let data;
    try {
      data = await (await fetch('dashboard.json')).json();
    } catch (e) {
      document.getElementById('err').textContent =
        'Impossibile caricare dashboard.json — servi la cartella: python3 -m http.server';
      return;
    }
    const histTail = data.history.slice(-90);
    const labels = histTail.map(r => r.date).concat(data.forecast_a.map(r => r.date));
    const pad = histTail.map(() => null);

    const ds = [
      { label: 'Storico', data: histTail.map(r => r.pun).concat(data.forecast_a.map(() => null)),
        borderColor: '#444', pointRadius: 0, tension: .2 },
      { label: 'Forecast A', data: pad.concat(data.forecast_a.map(r => r.pred)),
        borderColor: '#1f6feb', pointRadius: 0, tension: .2 },
      { label: 'Banda lo', data: pad.concat(data.forecast_a.map(r => r.lo)),
        borderColor: 'rgba(31,111,235,.2)', backgroundColor: 'rgba(31,111,235,.12)',
        fill: '+1', pointRadius: 0 },
      { label: 'Banda hi', data: pad.concat(data.forecast_a.map(r => r.hi)),
        borderColor: 'rgba(31,111,235,.2)', pointRadius: 0, fill: false },
      { label: 'Forecast B', data: pad.concat(data.forecast_b.map(r => r.pred)),
        borderColor: '#e36209', borderDash: [5,4], pointRadius: 0, tension: .2 },
    ];

    new Chart(document.getElementById('chart'), {
      type: 'line',
      data: { labels, datasets: ds },
      options: { responsive: true, interaction: { mode: 'index', intersect: false },
        scales: { y: { title: { display: true, text: '€/MWh' } } } }
    });

    const tb = document.querySelector('#metrics tbody');
    for (const m of ['a', 'b']) {
      const v = data.metrics[m];
      const tr = document.createElement('tr');
      const f = x => x == null ? '—' : x.toFixed(2);
      tr.innerHTML = `<td>${m.toUpperCase()}</td><td>${f(v.rmse)}</td><td>${f(v.mae)}</td><td>${f(v.mape)}</td>`;
      tb.appendChild(tr);
    }
  }
  main();
  </script>
</body>
</html>
```

- [ ] **Step 2: Manual verification**

Run: `cd work/seo/pun-forecast && python3 -m http.server 8765` then open `http://localhost:8765/dashboard.html`.
Expected: chart renders history + forecast + band + B overlay; metrics table populated. (Requires a real `dashboard.json` — produced after Task 10 end-to-end run. Until then verify no JS console errors + the "impossibile caricare" message shows gracefully.)

- [ ] **Step 3: Commit**

```bash
git add work/seo/pun-forecast/dashboard.html
git commit -m "add: standalone PUN forecast dashboard (chart.js)"
```

---

## Task 10: Orchestrator + smoke test

`run_all.py` runs 00→03 in order. `tests/test_smoke.py` runs the whole modeling path on a synthetic series (no GME needed) and asserts the contract.

**Files:**
- Create: `work/seo/pun-forecast/run_all.py`
- Create: `work/seo/pun-forecast/tests/test_smoke.py`

- [ ] **Step 1: Write the smoke test**

`tests/test_smoke.py`:
```python
import json
import numpy as np
import pandas as pd
from lib.run_forecast import run_all_models
from lib.export import write_outputs

FEATURES = ["dow", "month", "doy", "year", "is_weekend", "lag_30", "lag_365", "roll_30"]


def _daily(n=900):
    dates = pd.date_range("2022-01-01", periods=n, freq="D")
    pun = 110 + 15 * np.sin(np.arange(n) / 30.0) + np.linspace(0, 10, n)
    return pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "pun": pun})


def test_end_to_end_modeling_contract(tmp_path):
    cfg = {
        "horizon_days": 30, "backtest_holdout_days": 90, "backtest_windows": 2,
        "model_b": {"n_estimators": 50, "max_depth": 3, "learning_rate": 0.1},
    }
    out = run_all_models(_daily(), cfg, features=FEATURES)
    assert len(out["forecast_a"]) == 30
    # band ordering holds
    for r in out["forecast_a"]:
        assert r["lo"] <= r["pred"] <= r["hi"]

    feats = pd.DataFrame(out["history"])  # minimal stand-in for features sheet
    xlsx = tmp_path / "out.xlsx"
    djson = tmp_path / "dashboard.json"
    write_outputs(out, feats, xlsx, djson)
    data = json.loads(djson.read_text())
    assert len(data["forecast_b"]) == 30
    assert {"a", "b"} <= set(data["metrics"].keys())
```

- [ ] **Step 2: Run smoke test**

Run: `cd work/seo/pun-forecast && python3 -m pytest tests/test_smoke.py -v`
Expected: 1 passed

- [ ] **Step 3: Write orchestrator**

`run_all.py`:
```python
"""Run the full PUN forecast pipeline: 00 -> 01 -> 02 -> 03."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
STEPS = ["00_fetch_pun.py", "01_build_features.py", "02_train_forecast.py", "03_export.py"]


def main():
    for step in STEPS:
        print(f"\n=== {step} ===")
        r = subprocess.run([sys.executable, str(HERE / step)])
        if r.returncode != 0:
            sys.exit(f"FAILED at {step}")
    print("\nPipeline OK. Serve dashboard: python3 -m http.server")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run full suite**

Run: `cd work/seo/pun-forecast && python3 -m pytest tests/ -v`
Expected: all tests pass.

- [ ] **Step 5: Commit**

```bash
git add work/seo/pun-forecast/run_all.py work/seo/pun-forecast/tests/test_smoke.py
git commit -m "add: run_all orchestrator + end-to-end smoke test"
```

---

## Task 11: First real run (manual, after GME data acquired)

Not code — operational validation once real data is in place.

- [ ] **Step 1:** Download GME MGP XML zip(s) for the last ~2 years from the [Download page](https://www.mercatoelettrico.org/Home/Esiti/Elettricita/MGP/Download/Download) (accept terms in browser), drop into `data/raw/zips/`.
- [ ] **Step 2:** Run `python3 run_all.py`. Expected: each step prints OK; `pun_forecast_<date>.xlsx` + `dashboard.json` created.
- [ ] **Step 3:** Serve + open dashboard, sanity-check the forecast curve + metrics. Note real MAPE in spec's accuracy section.
- [ ] **Step 4:** (Optional) If Prophet wanted over SARIMAX, `pip install prophet` and re-run; Model A auto-uses it.

---

## Self-Review

**Spec coverage:**
- PUN daily-average target → Task 2 (daily mean). ✓
- 30-day horizon → config `horizon_days`, used in all models. ✓
- GME true PUN source → Tasks 1–2 (XML parser + zip ingest + manual-download doc). ✓
- Model A (Prophet/SARIMAX + band) → Task 6. ✓
- Model B (GradientBoosting, lags ≥ horizon, no recursion) → Tasks 3 + 5. ✓
- Backtest RMSE/MAE/MAPE → Tasks 4 + 7. ✓
- xlsx 5 sheets → Task 8. ✓
- Standalone HTML dashboard → Task 9. ✓
- Manual `run_all.py` → Task 10. ✓
- Smoke test contract → Task 10. ✓
- YAGNI cuts (gas exog, scheduler, hybrid) → not built. ✓

**Placeholder scan:** No TBD/TODO; GME XML format resolved (concrete fixture + parser); only the open risk (real GME format drift) is validated operationally in Task 11. No "add error handling" placeholders — fetch warn-skip and history guard are coded.

**Type consistency:** Feature column list `FEATURES` identical across Tasks 5/7/8/10. `forecast_model_a` → `[date,pred,lo,hi]`; `forecast_model_b` → `[date,pred]`; `run_all_models` keys (`history/forecast_a/forecast_b/metrics`) consumed unchanged by `write_outputs` and `dashboard.html`. `metrics()` returns `{rmse,mae,mape}` used everywhere. Consistent.

All paths passed to `write_outputs` are real `Path` objects from the CLI wrappers, and `.write_text` is called directly on them — no shadowing.
