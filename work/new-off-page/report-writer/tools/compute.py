"""Deterministic compute for report analyses — stdlib only (statistics, math).

IRON RULE: numbers come from THIS code, never from LLM reasoning. Every function
takes numeric series in and returns a number out, with provenance. Methods not
implemented here (GARCH, structural break, synthetic control) are flagged
[DA CALCOLARE], never faked.

Result contract (consumed by docx_writer / charts):
  computed:  {"analysis_id","method","metric","value","unit","inputs","computed":True[,"note"]}
  infeasible:{"analysis_id","method","computed":False,"flag":"[DA CALCOLARE: <reason>]"}
"""
from __future__ import annotations

import math
import statistics as st
from statistics import NormalDist

# methods we CAN compute deterministically with stdlib (Easy/Med tier)
FEASIBLE = {
    "descriptive", "pct_change", "event_study_car", "correlation",
    "pass_through", "lead_lag", "cross_country",
}
# methods that need libs/assumptions we don't ship in MVP -> flag, never fake
HARD = {"garch", "structural_break", "synthetic_control"}


def _flag(analysis_id, method, reason):
    return {"analysis_id": analysis_id, "method": method, "computed": False,
            "flag": f"[DA CALCOLARE: {reason}]"}


def _ok(analysis_id, method, metric, value, unit, inputs, note=None):
    r = {"analysis_id": analysis_id, "method": method, "metric": metric,
         "value": value, "unit": unit, "inputs": list(inputs), "computed": True}
    if note:
        r["note"] = note
    return r


# --- primitives (pure math on lists of floats) ---

def descriptive(series):
    s = [float(x) for x in series]
    return {"mean": st.mean(s), "median": st.median(s),
            "stdev": st.stdev(s) if len(s) > 1 else 0.0,
            "min": min(s), "max": max(s), "n": len(s)}


def pct_change(series):
    """First -> last percentage change."""
    s = [float(x) for x in series]
    if s[0] == 0:
        raise ValueError("baseline is zero, % change undefined")
    return (s[-1] - s[0]) / abs(s[0]) * 100.0


def event_study_car(series, event_index, window):
    """Descriptive cumulative abnormal change: mean(post) vs mean(pre) over a
    +/- window around event_index, with a normal-approx t-stat & two-sided p.
    Returns CAR% + t + p. p is a NORMAL approximation (valid large-n) — labelled."""
    s = [float(x) for x in series]
    pre = s[max(0, event_index - window):event_index]
    post = s[event_index:event_index + window]
    if len(pre) < 2 or len(post) < 2:
        raise ValueError("window too small for pre/post means")
    car = (st.mean(post) - st.mean(pre)) / abs(st.mean(pre)) * 100.0
    # two-sample t (unequal var, Welch) on levels
    m1, m2 = st.mean(pre), st.mean(post)
    v1, v2 = st.variance(pre), st.variance(post)
    n1, n2 = len(pre), len(post)
    se = math.sqrt(v1 / n1 + v2 / n2)
    t = (m2 - m1) / se if se else float("inf")
    p = 2 * (1 - NormalDist().cdf(abs(t)))  # normal approx
    return {"car_pct": car, "t_stat": t, "p_value_normal_approx": p}


def correlation(x, y):
    a = [float(v) for v in x]
    b = [float(v) for v in y]
    return st.correlation(a, b)  # Pearson


def pass_through(wholesale, retail):
    """OLS slope retail~wholesale = pass-through coefficient (+ intercept)."""
    w = [float(v) for v in wholesale]
    r = [float(v) for v in retail]
    res = st.linear_regression(w, r)
    return {"pass_through_coef": res.slope, "intercept": res.intercept}


def lead_lag(x, y, max_lag):
    """Lag k (in steps) that maximizes |corr(x[t], y[t+k])|. Positive k => x leads y."""
    a = [float(v) for v in x]
    b = [float(v) for v in y]
    best = {"lag": 0, "corr": 0.0}
    for k in range(-max_lag, max_lag + 1):
        if k >= 0:
            xa, yb = a[:len(a) - k], b[k:]
        else:
            xa, yb = a[-k:], b[:len(b) + k]
        if len(xa) > 2 and len(set(xa)) > 1 and len(set(yb)) > 1:
            c = st.correlation(xa, yb)
            if abs(c) > abs(best["corr"]):
                best = {"lag": k, "corr": c}
    return best


def cross_country(it_series, other_series):
    """Mean ratio + % gap of Italy vs another country on a common unit."""
    it_m = st.mean([float(v) for v in it_series])
    ot_m = st.mean([float(v) for v in other_series])
    return {"it_mean": it_m, "other_mean": ot_m,
            "ratio": it_m / ot_m if ot_m else float("inf"),
            "gap_pct": (it_m - ot_m) / abs(ot_m) * 100.0 if ot_m else float("inf")}


# --- dispatcher: map a brief method string -> a FEASIBLE key, else flag ---

def classify_method(method_text):
    """Loose map from the brief's free-text 'Method' column to a compute key."""
    m = (method_text or "").lower()
    if "garch" in m:
        return "garch"
    if "bai" in m or "structural break" in m or "chow" in m:
        return "structural_break"
    if "synthetic" in m or "counterfactual" in m:
        return "synthetic_control"
    if "event study" in m or "abnormal" in m or "car" in m:
        return "event_study_car"
    if "pass-through" in m or "pass through" in m or "ecm" in m:
        return "pass_through"
    if "cross-country" in m or "normaliz" in m:
        return "cross_country"
    if "lead-lag" in m or "lead lag" in m or "cross-correl" in m:
        return "lead_lag"
    if "correlation" in m or "regression" in m or "index" in m or "composite" in m:
        return "correlation"
    if "descriptive" in m:
        return "descriptive"
    return None


def run(analysis_id, method_text, data, unit="", inputs=()):
    """Dispatch one analysis. `data` carries the series the chosen method needs.
    Hard / unknown / missing-data methods -> [DA CALCOLARE] flag, never a fake number."""
    key = classify_method(method_text)
    if key is None:
        return _flag(analysis_id, method_text, f"metodo non riconosciuto: '{method_text}'")
    if key in HARD:
        return _flag(analysis_id, method_text, f"metodo {key} non implementato nell'MVP")
    try:
        if key == "descriptive":
            val, metric = descriptive(data["series"]), "descrittive (mean/median/stdev)"
        elif key == "pct_change":
            val, metric = pct_change(data["series"]), "variazione %"
        elif key == "event_study_car":
            val = event_study_car(data["series"], data["event_index"], data["window"])
            metric = "CAR % + t-stat (p normal-approx)"
        elif key == "correlation":
            val, metric = correlation(data["x"], data["y"]), "correlazione (Pearson)"
        elif key == "pass_through":
            val = pass_through(data["wholesale"], data["retail"])
            metric = "coefficiente di pass-through (OLS)"
        elif key == "lead_lag":
            val = lead_lag(data["x"], data["y"], data.get("max_lag", 10))
            metric = "lead-lag (giorni)"
        elif key == "cross_country":
            val = cross_country(data["it"], data["other"])
            metric = "gap cross-country (%/ratio)"
        else:  # pragma: no cover
            return _flag(analysis_id, method_text, f"dispatch mancante per {key}")
    except (KeyError, ValueError, ZeroDivisionError, st.StatisticsError) as e:
        return _flag(analysis_id, method_text, f"dati insufficienti/non validi: {e}")
    return _ok(analysis_id, method_text, metric, val, unit, inputs,
               note="p_value normal-approx" if key == "event_study_car" else None)
