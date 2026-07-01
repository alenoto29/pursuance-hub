"""Quantile forecaster: LightGBM x3 (p10/p50/p90), single model with
hour+horizon features (design D1/D2), anti-crossing sort (D3), per-horizon
conformal calibration on out-of-sample origin errors (D3/D5).

sklearn GradientBoostingRegressor(loss="quantile") is the degraded fallback
when LightGBM is unavailable: needs imputation (median by (hour, month) +
missing indicators); the model name marks the degradation for the archive.
"""
import numpy as np
import pandas as pd

try:
    import lightgbm as lgb
    HAS_LGBM = True
except Exception:  # ImportError or missing libomp at dlopen time
    HAS_LGBM = False

QUANTILES = (0.1, 0.5, 0.9)
QCOLS = ("p10", "p50", "p90")
DEFAULT_PARAMS = {"n_estimators": 300, "learning_rate": 0.05,
                  "num_leaves": 63, "min_child_samples": 40}


class QuantileModel:
    """Three quantile boosters behind one interface. NaN-native with LightGBM."""

    def __init__(self, params=None, force_fallback=False):
        self.params = {**DEFAULT_PARAMS, **(params or {})}
        self.use_lgbm = HAS_LGBM and not force_fallback
        self.name = "lightgbm-quantile" if self.use_lgbm else "sklearn-gbr-quantile-DEGRADED"
        self.models = {}
        self._impute = None

    def fit(self, X, y, sample_weight=None):
        if self.use_lgbm:
            for q in QUANTILES:
                m = lgb.LGBMRegressor(objective="quantile", alpha=q,
                                      verbose=-1, **self.params)
                m.fit(X, y, sample_weight=sample_weight)
                self.models[q] = m
        else:
            from sklearn.ensemble import GradientBoostingRegressor
            Xi = self._fit_impute(X)
            sk = {"n_estimators": self.params["n_estimators"],
                  "learning_rate": self.params["learning_rate"], "max_depth": 5}
            for q in QUANTILES:
                m = GradientBoostingRegressor(loss="quantile", alpha=q, **sk)
                m.fit(Xi, y, sample_weight=sample_weight)
                self.models[q] = m
        return self

    def predict(self, X):
        """Returns DataFrame[p10, p50, p90], anti-crossing enforced."""
        Xp = X if self.use_lgbm else self._apply_impute(X)
        raw = np.column_stack([self.models[q].predict(Xp) for q in QUANTILES])
        return pd.DataFrame(anti_cross(raw), columns=list(QCOLS), index=X.index)

    # --- fallback imputation: median by (hour, month) + missing indicators ---
    def _fit_impute(self, X):
        self._impute = {}
        for c in X.columns:
            med = X.groupby([X["hour"], X["month"]])[c].median()
            self._impute[c] = (med, X[c].median())
        return self._apply_impute(X)

    def _apply_impute(self, X):
        out = X.copy()
        for c in X.columns:
            if not out[c].isna().any():
                continue
            med, glob = self._impute[c]
            key = pd.MultiIndex.from_arrays([out["hour"], out["month"]])
            fill = pd.Series(med.reindex(key).to_numpy(), index=out.index).fillna(glob)
            out[c + "_missing"] = out[c].isna().astype(int)
            out[c] = out[c].fillna(fill)
        # indicator columns must exist for every fitted column set
        return out.fillna(0.0)


class PerHorizonModel:
    """Seven independent QuantileModels, one per horizon (experiment
    add-pun-per-horizon-models). Same fit/predict contract as QuantileModel;
    X must contain a 'horizon' column. Unseen horizons at predict time fall
    back to the nearest trained one."""

    def __init__(self, params=None, force_fallback=False):
        self._params = params
        self._force_fallback = force_fallback
        self.models = {}
        self.name = None

    def fit(self, X, y, sample_weight=None):
        hz = X["horizon"].to_numpy()
        sw = None if sample_weight is None else np.asarray(sample_weight)
        for h in np.unique(hz):
            mask = hz == h
            m = QuantileModel(params=self._params, force_fallback=self._force_fallback)
            m.fit(X[mask], y[mask],
                  sample_weight=None if sw is None else sw[mask])
            self.models[int(h)] = m
        self.name = next(iter(self.models.values())).name + "-per-horizon"
        return self

    @property
    def use_lgbm(self):
        return next(iter(self.models.values())).use_lgbm if self.models else HAS_LGBM

    def predict(self, X):
        hz = X["horizon"].to_numpy()
        out = pd.DataFrame(np.nan, index=X.index, columns=list(QCOLS))
        for h in np.unique(hz):
            mask = hz == h
            m = self.models.get(int(h)) or self.models[
                min(self.models, key=lambda k: abs(k - int(h)))]
            out.loc[mask, list(QCOLS)] = m.predict(X[mask]).to_numpy()
        return out


def anti_cross(raw):
    """Sort each row so p10 <= p50 <= p90 always holds (design D3)."""
    return np.sort(np.asarray(raw, dtype=float), axis=1)


def daily_triplets(pred_df):
    """Hourly predictions -> daily product triplets.

    pred_df: ts_utc (tz-aware), horizon, p10, p50, p90 [+ y optional].
    Mean per local day and quantile; y averaged too when present.
    """
    local_date = pred_df["ts_utc"].dt.tz_convert("Europe/Rome").dt.strftime("%Y-%m-%d")
    cols = [c for c in ("p10", "p50", "p90", "y") if c in pred_df.columns]
    out = (pred_df.assign(date=local_date)
           .groupby(["date", "horizon"], as_index=False)[cols].mean())
    return out.sort_values(["date", "horizon"]).reset_index(drop=True)


def conformal_offsets(cal_daily, target_coverage=0.8):
    """Per-horizon CQR offsets from out-of-sample daily triplets with y.

    score = max(p10 - y, y - p90); offset_h = quantile of scores at
    (1 - alpha)(1 + 1/n). Positive widens, negative narrows.
    """
    alpha = 1.0 - target_coverage
    offsets = {}
    for h, grp in cal_daily.dropna(subset=["y"]).groupby("horizon"):
        scores = np.maximum(grp["p10"] - grp["y"], grp["y"] - grp["p90"]).to_numpy()
        n = len(scores)
        if n == 0:
            offsets[int(h)] = 0.0
            continue
        level = min(1.0, (1 - alpha) * (1 + 1 / n))
        offsets[int(h)] = float(np.quantile(scores, level))
    return offsets


def apply_offsets(daily, offsets):
    """Widen/narrow the band per horizon, then re-enforce anti-crossing."""
    out = daily.copy()
    off = out["horizon"].map(lambda h: offsets.get(int(h), 0.0))
    out["p10"] = out["p10"] - off
    out["p90"] = out["p90"] + off
    tri = anti_cross(out[["p10", "p50", "p90"]].to_numpy())
    out[["p10", "p50", "p90"]] = tri
    return out


def coverage_by_horizon(daily, lo=0.75, hi=0.85):
    """Empirical band coverage per horizon on rows with y; flags out-of-target."""
    rows = []
    for h, grp in daily.dropna(subset=["y"]).groupby("horizon"):
        cov = float(((grp["y"] >= grp["p10"]) & (grp["y"] <= grp["p90"])).mean())
        rows.append({"horizon": int(h), "coverage": cov, "n": len(grp),
                     "in_target": bool(lo <= cov <= hi)})
    return pd.DataFrame(rows)


def crossfit_calibrated_coverage(wf_daily, target_coverage=0.8):
    """Honest coverage: 2-fold by origin — offsets fit on one fold, applied to
    the other. Returns (coverage_df, offsets_all) where offsets_all uses every
    origin (the production offsets)."""
    origins = sorted(wf_daily["origin"].unique())
    fold_a = set(origins[::2])
    parts = []
    for fold in (fold_a, set(origins) - fold_a):
        fit_df = wf_daily[~wf_daily["origin"].isin(fold)]
        eval_df = wf_daily[wf_daily["origin"].isin(fold)]
        if fit_df.empty or eval_df.empty:
            continue
        parts.append(apply_offsets(eval_df, conformal_offsets(fit_df, target_coverage)))
    calibrated = pd.concat(parts, ignore_index=True) if parts else wf_daily
    return coverage_by_horizon(calibrated), conformal_offsets(wf_daily, target_coverage)
