#!/usr/bin/env python3
"""Step 1 — validate input.json against schemas/input.json + cross-field checks.

Enforces:
- JSON schema (Draft-07) via `jsonschema` lib (pip install jsonschema) or manual
  fallback if unavailable.
- Commodity x tariffa matrix: luce-gas only with tariffa=fisso.
- highlighted=true on exactly 1 podio item.
- URL logo_url reachable (HEAD, timeout 3s; skipped offline).
- Normalization: trim strings, unify €/, output .tmp/{c}_{t}/01_validated.json.

Exit codes:
- 0 = valid + normalized
- 1 = validation failure (messaggio puntuale su stderr)
- 2 = unexpected error (stack trace)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

try:
    from jsonschema import Draft7Validator  # type: ignore
    HAVE_JSONSCHEMA = True
except ImportError:
    HAVE_JSONSCHEMA = False

ALLOWED_COMBOS = {
    ("luce", "fisso"),
    ("luce", "variabile"),
    ("gas", "fisso"),
    ("gas", "variabile"),
    ("luce-gas", "fisso"),
}


def err(msg: str) -> None:
    print(f"[validate_input] ERROR: {msg}", file=sys.stderr)


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def validate_schema(data: dict, schema_path: Path) -> list[str]:
    schema = load_json(schema_path)
    if HAVE_JSONSCHEMA:
        validator = Draft7Validator(schema)
        return [
            f"{'.'.join(map(str, e.path)) or '<root>'}: {e.message}"
            for e in sorted(validator.iter_errors(data), key=lambda x: x.path)
        ]
    return _manual_check(data, schema)


def _manual_check(data: dict, schema: dict) -> list[str]:
    """Lightweight fallback if jsonschema not installed.
    Covers required fields, enum, lengths. Not exhaustive — install jsonschema."""
    errors: list[str] = []
    for field in schema.get("required", []):
        if field not in data:
            errors.append(f"missing required field: {field}")
    if "commodity" in data and data["commodity"] not in {"luce", "gas", "luce-gas"}:
        errors.append(f"commodity invalid: {data['commodity']}")
    if "tariffa" in data and data["tariffa"] not in {"fisso", "variabile"}:
        errors.append(f"tariffa invalid: {data['tariffa']}")
    if "podio" in data and len(data["podio"]) != 3:
        errors.append(f"podio must have 3 items, got {len(data['podio'])}")
    if "cluster" in data and len(data["cluster"]) != 6:
        errors.append(f"cluster must have 6 items, got {len(data['cluster'])}")
    if "cluster" in data:
        for i, c in enumerate(data["cluster"]):
            if len(c.get("offerte", [])) != 3:
                errors.append(f"cluster[{i}].offerte must have 3 items")
    if "tabella" in data:
        if len(data["tabella"].get("visibili", [])) != 7:
            errors.append("tabella.visibili must have 7 items")
        if len(data["tabella"].get("accordion", [])) != 5:
            errors.append("tabella.accordion must have 5 items")
    if "fornitori" in data and len(data["fornitori"]) < 8:
        errors.append(f"fornitori must have >=8 items, got {len(data['fornitori'])}")
    return errors


def cross_checks(data: dict) -> list[str]:
    errors: list[str] = []

    commodity = data.get("commodity")
    tariffa = data.get("tariffa")
    combo = (commodity, tariffa)
    if combo not in ALLOWED_COMBOS:
        errors.append(f"combo not allowed: {combo}. Allowed: {sorted(ALLOWED_COMBOS)}")

    podio = data.get("podio", [])
    highlighted = [p for p in podio if p.get("highlighted")]
    if len(highlighted) != 1:
        errors.append(f"exactly 1 podio item must have highlighted=true, got {len(highlighted)}")

    cluster_titles = [c.get("titolo") for c in data.get("cluster", [])]
    if len(set(cluster_titles)) != len(cluster_titles):
        errors.append("cluster titles must be unique (no duplicates)")

    sc = data.get("seed_consumi", {})
    if commodity == "luce" and not (sc.get("kwh_annui") or sc.get("kwh_mensili")):
        errors.append("commodity=luce requires seed_consumi.kwh_annui (or legacy kwh_mensili)")
    if commodity == "gas" and not (sc.get("smc_annui") or sc.get("smc_mensili")):
        errors.append("commodity=gas requires seed_consumi.smc_annui (or legacy smc_mensili)")
    if commodity == "luce-gas":
        has_luce = sc.get("kwh_annui") or sc.get("kwh_mensili")
        has_gas = sc.get("smc_annui") or sc.get("smc_mensili")
        if not (has_luce and has_gas):
            errors.append("commodity=luce-gas requires both kwh_annui and smc_annui")

    is_var_luce = commodity == "luce" and tariffa == "variabile"
    is_var_gas = commodity == "gas" and tariffa == "variabile"

    if is_var_luce and not data.get("pun_kwh"):
        errors.append("commodity=luce + tariffa=variabile requires pun_kwh (€/kWh mese corrente)")
    if is_var_gas and not data.get("psv_smc"):
        errors.append("commodity=gas + tariffa=variabile requires psv_smc (€/Smc mese corrente)")

    def _check_variable_fields(item: dict, path: str) -> None:
        if is_var_luce:
            missing = [f for f in ("f1_kwh", "ccv_anno") if f not in item]
            if missing:
                errors.append(f"{path} missing variable-luce fields: {missing}")
        elif is_var_gas:
            missing = [f for f in ("f1_smc", "ccv_anno_gas") if f not in item]
            if missing:
                errors.append(f"{path} missing variable-gas fields: {missing}")
        else:
            if "prezzo_mese" in item.get("__required_keys__", []) and not item.get("prezzo_mese"):
                errors.append(f"{path} missing prezzo_mese (required for tariffa=fisso)")

    if is_var_luce or is_var_gas:
        for i, p in enumerate(podio):
            _check_variable_fields(p, f"podio[{i}]")
        for i, r in enumerate(data.get("tabella", {}).get("visibili", [])):
            _check_variable_fields(r, f"tabella.visibili[{i}]")
        for i, r in enumerate(data.get("tabella", {}).get("accordion", [])):
            _check_variable_fields(r, f"tabella.accordion[{i}]")
        for ci, c in enumerate(data.get("cluster", [])):
            for oi, o in enumerate(c.get("offerte", [])):
                _check_variable_fields(o, f"cluster[{ci}].offerte[{oi}]")
    else:
        for i, p in enumerate(podio):
            if not p.get("prezzo_mese"):
                errors.append(f"podio[{i}].prezzo_mese required for tariffa={tariffa}")
        for i, r in enumerate(data.get("tabella", {}).get("visibili", [])):
            if not r.get("stima_mensile"):
                errors.append(f"tabella.visibili[{i}].stima_mensile required for tariffa={tariffa}")
        for i, r in enumerate(data.get("tabella", {}).get("accordion", [])):
            if not r.get("stima_mensile"):
                errors.append(f"tabella.accordion[{i}].stima_mensile required for tariffa={tariffa}")
        for ci, c in enumerate(data.get("cluster", [])):
            for oi, o in enumerate(c.get("offerte", [])):
                if not o.get("prezzo"):
                    errors.append(f"cluster[{ci}].offerte[{oi}].prezzo required for tariffa={tariffa}")

    return errors


def check_url_reachable(url: str, timeout: float = 3.0) -> bool:
    try:
        import urllib.request
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return 200 <= resp.status < 400
    except Exception:
        return False


def normalize(data: dict) -> dict:
    def trim_strings(obj):
        if isinstance(obj, str):
            return obj.strip()
        if isinstance(obj, dict):
            return {k: trim_strings(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [trim_strings(v) for v in obj]
        return obj

    return trim_strings(data)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--schema", type=Path, default=None)
    ap.add_argument("--out-dir", type=Path, default=Path(".tmp"))
    ap.add_argument("--skip-urls", action="store_true", help="skip logo_url HEAD checks")
    args = ap.parse_args()

    if not args.input.exists():
        err(f"input file not found: {args.input}")
        return 1

    schema_path = args.schema or Path(__file__).parent.parent / "schemas" / "input.json"
    if not schema_path.exists():
        err(f"schema file not found: {schema_path}")
        return 2

    try:
        data = load_json(args.input)
    except json.JSONDecodeError as e:
        err(f"invalid JSON: {e}")
        return 1

    errors = validate_schema(data, schema_path)
    errors += cross_checks(data)

    if errors:
        err("validation failed:")
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    if not args.skip_urls:
        for i, p in enumerate(data["podio"]):
            url = p.get("logo_url")
            if url and not check_url_reachable(url):
                print(f"[validate_input] WARN: podio[{i}].logo_url not reachable: {url}",
                      file=sys.stderr)

    data_norm = normalize(data)

    slug = f"{data_norm['commodity']}_{data_norm['tariffa']}"
    out_dir = args.out_dir / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "01_validated.json"
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(data_norm, f, ensure_ascii=False, indent=2)

    print(f"[validate_input] OK -> {out_path}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        sys.exit(2)
