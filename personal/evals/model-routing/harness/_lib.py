"""
_lib.py — shared utilities for the model-routing eval harness.

Backends
--------
openrouter : POST https://openrouter.ai/api/v1/chat/completions
             API key read from /Users/alessandro.noto/pursuance-hub/openrouter.env
             (OPENROUTER_API_KEY=...)
ollama     : POST http://localhost:11434/api/chat
             cost_usd = 0.0 always
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
_HERE = Path(__file__).parent                      # harness/
_BASE = _HERE.parent                               # model-routing/
_CFG  = _BASE / "config"
_CASES = _BASE / "cases"

OPENROUTER_ENV_FILE = Path("/Users/alessandro.noto/pursuance-hub/openrouter.env")

# ---------------------------------------------------------------------------
# Config loaders
# ---------------------------------------------------------------------------

def load_roster() -> dict:
    return json.loads((_CFG / "roster.json").read_text())


def load_prices() -> dict[str, dict]:
    raw = json.loads((_CFG / "prices.json").read_text())
    return raw["prices"]  # { "opus-4-8": {"input": ..., "output": ...}, ... }


def load_thresholds() -> dict:
    raw = json.loads((_CFG / "thresholds.json").read_text())
    return raw  # { "thresholds": {...}, "divergence_flag": N }


def load_judge_prompt() -> str:
    return (_CFG / "judge.md").read_text()


def load_all_config() -> tuple[dict, dict, dict, str]:
    """Return (roster_raw, prices, thresholds_raw, judge_prompt)."""
    return load_roster(), load_prices(), load_thresholds(), load_judge_prompt()


# ---------------------------------------------------------------------------
# API key
# ---------------------------------------------------------------------------

def read_openrouter_api_key() -> str:
    """Read the OpenRouter key from openrouter.env.

    Tolerant of the var name (OPENROUTER_API_KEY, Openrouter_API, ...): grabs the
    first sk-or- token anywhere in the file.
    """
    import re
    path = OPENROUTER_ENV_FILE
    if not path.exists():
        raise FileNotFoundError(f"openrouter.env not found at {path}")
    m = re.search(r"sk-or-[A-Za-z0-9_-]+", path.read_text())
    if m:
        return m.group(0)
    raise ValueError("no sk-or- key found in openrouter.env")


# ---------------------------------------------------------------------------
# Cost helpers
# ---------------------------------------------------------------------------

def compute_cost(model_id: str, prices: dict, input_tokens: int, output_tokens: int) -> float:
    """Compute cost in USD from token counts and prices.json ($/Mtok)."""
    p = prices.get(model_id)
    if p is None:
        return 0.0
    return (input_tokens * p["input"] + output_tokens * p["output"]) / 1_000_000


def blended_price(model_id: str, prices: dict) -> float | None:
    """(input_price + output_price) / 2 in $/Mtok. None if unknown."""
    p = prices.get(model_id)
    if p is None:
        return None
    return (p["input"] + p["output"]) / 2


def compute_value(quality: int | None, cost_usd: float) -> int | None:
    """round(quality/cost_usd). None if cost==0 (ollama free) or quality is None."""
    if quality is None:
        return None
    if cost_usd == 0.0:
        return None
    return round(quality / cost_usd)


# ---------------------------------------------------------------------------
# call_model
# ---------------------------------------------------------------------------

def call_model(model_cfg: dict, prompt: str, effort: str = None) -> dict:
    """
    Call one model and return:
      {text, input_tokens, output_tokens, cost_usd, latency_s}

    Raises on HTTP error. Does NOT catch network errors — let caller decide.
    """
    import urllib.request

    backend = model_cfg["backend"]
    prices = load_prices()

    if backend == "openrouter":
        return _call_openrouter(model_cfg, prompt, prices, effort)
    elif backend == "ollama":
        return _call_ollama(model_cfg, prompt)
    else:
        raise ValueError(f"Unknown backend: {backend!r}")


def _call_openrouter(model_cfg: dict, prompt: str, prices: dict, effort: str = None) -> dict:
    import urllib.request
    import urllib.error

    api_key = read_openrouter_api_key()
    model_id = model_cfg["id"]
    openrouter_id = model_cfg["openrouter_id"]

    body_obj = {
        "model": openrouter_id,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 8000 if effort else 4000,
    }
    if effort:
        body_obj["reasoning"] = {"effort": effort}
    payload = json.dumps(body_obj).encode()

    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/pursuance-hub",
            "X-Title": "model-routing-eval",
        },
        method="POST",
    )

    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=120) as resp:
        body = json.loads(resp.read())
    latency_s = round(time.monotonic() - t0, 2)

    text = body["choices"][0]["message"]["content"]
    usage = body.get("usage", {})
    input_tokens  = usage.get("prompt_tokens", 0)
    output_tokens = usage.get("completion_tokens", 0)

    # Prefer OpenRouter's reported cost if present
    cost_usd = None
    # OpenRouter may return usage.cost (dollars) in some responses
    if "cost" in usage:
        cost_usd = float(usage["cost"])
    # Some OpenRouter responses embed x_openrouter_processing_time or cost at top level
    if cost_usd is None and "x-openrouter-cost" in body:
        cost_usd = float(body["x-openrouter-cost"])
    if cost_usd is None:
        cost_usd = compute_cost(model_id, prices, input_tokens, output_tokens)

    return {
        "text": text,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost_usd": cost_usd,
        "latency_s": latency_s,
    }


def _call_ollama(model_cfg: dict, prompt: str) -> dict:
    import urllib.request

    ollama_id = model_cfg.get("ollama_id", model_cfg["id"])

    payload = json.dumps({
        "model": ollama_id,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
    }).encode()

    req = urllib.request.Request(
        "http://localhost:11434/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=300) as resp:
        body = json.loads(resp.read())
    latency_s = round(time.monotonic() - t0, 2)

    text = body["message"]["content"]
    # Ollama returns eval_count (output tokens) and prompt_eval_count (input tokens)
    input_tokens  = body.get("prompt_eval_count", 0)
    output_tokens = body.get("eval_count", 0)

    return {
        "text": text,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost_usd": 0.0,
        "latency_s": latency_s,
    }


# ---------------------------------------------------------------------------
# Case parser
# ---------------------------------------------------------------------------
# Two case formats are handled:
#
# FORMAT A (SCHEMA.md canonical — new cases):
#   Bullet front-matter: slug, family, mode, fixture
#   ## Prompt  /  ## Rubric  /  ## Critical failures
#
# FORMAT B (legacy cases in repo, 6 existing):
#   Infer slug from filename; family unknown → infer from keywords or default;
#   ## Task  /  ## Scoring (lines "- <criterion>: <weight>")  /
#   ## Critical failures  (inline "Critical failure: ..." at end of Scoring)
#
# Both produce the same output dict.
# ---------------------------------------------------------------------------

_FAMILY_KEYWORDS = {
    # Keys checked in order; first family whose ANY keyword matches the slug wins.
    # Use exact slug-token matches (hyphen-delimited) to avoid substring collisions
    # (e.g. "pr" inside "report" / "approval"). Full-text fallback uses \b word boundary.
    "skill-routing": ["skill-routing", "routing", "skill", "route"],
    "code-review":   ["code-review", "bughunt", "diff"],
    "seo-audit":     ["seo-audit", "audit"],
    "html-edit":     ["html-surgical", "html-edit", "cta"],
    "report-data":   ["report-data", "report-analysis", "analysis-guard", "report", "guard"],
    "outreach":      ["outreach", "journalist", "discovery"],
    "seo-content":   ["scheda-offerta", "copy", "scheda", "offerta", "seo-content"],
    "full-build":    ["full-build", "comparison-tool"],
}


def _infer_family(slug: str, text: str) -> str:
    """
    Infer task family from the case slug first (exact token match in slug),
    then fall back to word-boundary search in full text.
    """
    slug_lower = slug.lower()
    for family, kws in _FAMILY_KEYWORDS.items():
        # Slug match: any keyword is a substring of the slug
        if any(kw in slug_lower for kw in kws):
            return family

    # Full-text fallback with word boundaries (avoids "pr" inside "report")
    text_lower = text.lower()
    for family, kws in _FAMILY_KEYWORDS.items():
        for kw in kws:
            pattern = r"\b" + re.escape(kw) + r"\b"
            if re.search(pattern, text_lower):
                return family

    return "seo-content"  # safe fallback


def _parse_rubric_lines(rubric_text: str) -> dict[str, int]:
    """Parse '- criterion: weight' lines into {criterion: weight}."""
    criteria = {}
    for line in rubric_text.splitlines():
        line = line.strip().lstrip("- ")
        m = re.match(r"^(.+?):\s*(\d+)\s*$", line)
        if m:
            criteria[m.group(1).strip()] = int(m.group(2))
    return criteria


def _parse_critical_failures(text: str) -> list[str]:
    """Extract critical failure conditions from a block of text."""
    failures = []
    for line in text.splitlines():
        line = line.strip()
        # "- <condition> -> cap N" format (SCHEMA)
        m = re.match(r"^[-*]\s*(.+?)\s*->\s*cap\s*\d+", line)
        if m:
            failures.append(m.group(1).strip())
            continue
        # "Critical failure: ..." inline
        m2 = re.match(r"^[Cc]ritical\s+failure[s]?:\s*(.+)", line)
        if m2:
            # Could be comma-separated
            parts = [p.strip() for p in m2.group(1).split(" or ")]
            failures.extend(parts)
            continue
        # Simple bullet list item inside a ## Critical failures section
        if line.startswith("-") or line.startswith("*"):
            item = line.lstrip("-* ").strip()
            if item:
                failures.append(item)
    return failures


def _section_body(content: str, heading: str) -> str:
    """
    Extract the text between '## heading' and the next '##' heading.
    Case-insensitive. Returns empty string if not found.
    """
    pattern = re.compile(
        r"^##\s+" + re.escape(heading) + r"\s*$",
        re.IGNORECASE | re.MULTILINE,
    )
    m = pattern.search(content)
    if not m:
        return ""
    start = m.end()
    next_h = re.search(r"^##\s+", content[start:], re.MULTILINE)
    end = start + next_h.start() if next_h else len(content)
    return content[start:end].strip()


def parse_case(path: str | Path) -> dict:
    """
    Parse a case .md file. Returns:
      {slug, family, mode, fixture, prompt, rubric, critical_failures}
    rubric: dict of {criterion: weight}
    critical_failures: list of strings
    """
    path = Path(path)
    content = path.read_text()
    slug = path.stem

    # -----------------------------------------------------------------------
    # Try FORMAT A (canonical SCHEMA.md)
    # -----------------------------------------------------------------------
    # Front-matter bullet list at top of file (after # Title)
    fm_family  = None
    fm_mode    = "auto"
    fm_fixture = "none"

    front_matter_block = ""
    # Look for the bullet list before the first ##
    title_end = re.search(r"^##\s+", content, re.MULTILINE)
    if title_end:
        front_matter_block = content[:title_end.start()]

    for line in front_matter_block.splitlines():
        line = line.strip()
        m = re.match(r"\*\*slug\*\*:\s*(.+)", line)
        if m:
            slug = m.group(1).strip()
        m = re.match(r"\*\*family\*\*:\s*(.+)", line)
        if m:
            fm_family = m.group(1).strip()
        m = re.match(r"\*\*mode\*\*:\s*(.+)", line)
        if m:
            fm_mode = m.group(1).strip()
        m = re.match(r"\*\*fixture\*\*:\s*(.+)", line)
        if m:
            fm_fixture = m.group(1).strip()

    # Sections — try SCHEMA headings first, fall back to legacy
    prompt_text = _section_body(content, "Prompt")
    rubric_text = _section_body(content, "Rubric")
    crit_text   = _section_body(content, "Critical failures")

    if not prompt_text:
        # FORMAT B legacy: use ## Task as prompt
        prompt_text = _section_body(content, "Task")

    if not rubric_text:
        # Legacy: ## Scoring contains "- criterion: weight" lines
        rubric_text = _section_body(content, "Scoring")

    if not crit_text:
        # Legacy: critical failure may be at end of ## Scoring section
        scoring_full = _section_body(content, "Scoring")
        crit_text = scoring_full  # _parse_critical_failures handles inline

    # Rubric dict
    rubric = _parse_rubric_lines(rubric_text)

    # Critical failures list
    critical_failures = _parse_critical_failures(crit_text)

    # Family
    family = fm_family or _infer_family(slug, content)

    # Fixture — append contents to prompt if set
    if fm_fixture and fm_fixture.lower() != "none":
        fixture_path = _CASES / "fixtures" / fm_fixture
        if fixture_path.exists():
            fixture_content = fixture_path.read_text()
            prompt_text = prompt_text + "\n\n--- INPUT ---\n" + fixture_content
        else:
            # Fixture declared but missing — warn but don't crash
            print(f"  WARNING: fixture {fm_fixture!r} not found at {fixture_path}", file=sys.stderr)

    return {
        "slug": slug,
        "family": family,
        "mode": fm_mode,
        "fixture": fm_fixture,
        "prompt": prompt_text,
        "rubric": rubric,
        "critical_failures": critical_failures,
    }


# ---------------------------------------------------------------------------
# Budget guard
# ---------------------------------------------------------------------------
_DEFAULT_INPUT_TOKENS  = 3000   # conservative assumption per call
_DEFAULT_OUTPUT_TOKENS = 1500


def project_cost(
    cases: list[dict],
    models: list[dict],
    prices: dict,
    input_tok: int = _DEFAULT_INPUT_TOKENS,
    output_tok: int = _DEFAULT_OUTPUT_TOKENS,
) -> float:
    """Estimate full sweep cost in USD (input + output tokens × prices)."""
    total = 0.0
    for model in models:
        mid = model["id"]
        if model["backend"] == "ollama":
            continue
        p = prices.get(mid, {})
        per_run = (
            input_tok  * p.get("input",  0) +
            output_tok * p.get("output", 0)
        ) / 1_000_000
        total += per_run * len(cases)
    return total


def check_budget(cases: list[dict], models: list[dict], prices: dict, max_usd: float) -> None:
    """Abort if projected cost exceeds max_usd. Prints projection regardless."""
    proj = project_cost(cases, models, prices)
    print(f"  Projected sweep cost: ${proj:.4f} USD ({len(cases)} cases × {len(models)} models)")
    if proj > max_usd:
        print(f"  ABORT: projection ${proj:.4f} exceeds --max-usd {max_usd:.4f}", file=sys.stderr)
        sys.exit(1)


# ---------------------------------------------------------------------------
# Self-test (DRY — zero network calls)
# ---------------------------------------------------------------------------

def _selftest():
    print("=== _lib.py selftest (dry) ===")
    errors = []

    # 1. Load configs
    print("1. Loading configs...")
    roster_raw, prices, thresholds_raw, judge_prompt = load_all_config()
    models = roster_raw["models"]
    thresholds = thresholds_raw["thresholds"]
    divergence_flag = thresholds_raw["divergence_flag"]
    print(f"   roster: {len(models)} models")
    print(f"   prices: {len(prices)} entries")
    print(f"   thresholds: {len(thresholds)} families, divergence_flag={divergence_flag}")
    print(f"   judge_prompt: {len(judge_prompt)} chars")

    # 2. Validate all openrouter_id are strings
    print("2. Validating roster openrouter_id fields...")
    for m in models:
        if m["backend"] == "openrouter":
            if not isinstance(m.get("openrouter_id"), str):
                errors.append(f"   ERROR: {m['id']} has non-string openrouter_id: {m.get('openrouter_id')!r}")
    if not errors:
        print("   All openrouter_id fields are strings.")

    # 3. Parse all cases
    print("3. Parsing case files...")
    case_files = sorted(_CASES.glob("*.md"))
    if not case_files:
        print("   WARNING: no case files found in cases/")
    parsed_cases = []
    for cf in case_files:
        try:
            c = parse_case(cf)
            parsed_cases.append(c)
            rubric_sum = sum(c["rubric"].values())
            issues = []
            if rubric_sum != 100:
                issues.append(f"rubric sum={rubric_sum} (expected 100)")
            if c["fixture"] and c["fixture"].lower() != "none":
                fx_path = _CASES / "fixtures" / c["fixture"]
                if not fx_path.exists():
                    issues.append(f"fixture {c['fixture']!r} missing")
            status = "WARN: " + "; ".join(issues) if issues else "OK"
            print(f"   {c['slug']}: family={c['family']}, mode={c['mode']}, "
                  f"rubric_sum={rubric_sum}, crits={len(c['critical_failures'])} — {status}")
            if issues:
                for issue in issues:
                    errors.append(f"   {c['slug']}: {issue}")
        except Exception as exc:
            errors.append(f"   PARSE ERROR {cf.name}: {exc}")
            print(f"   ERROR parsing {cf.name}: {exc}")

    # 4. Cost projection
    print("4. Projecting full-sweep cost...")
    proj = project_cost(parsed_cases, models, prices)
    n_cases = len(parsed_cases)
    n_models = len(models)
    print(f"   {n_cases} cases × {n_models} models = {n_cases * n_models} runs")
    print(f"   Assumptions: {_DEFAULT_INPUT_TOKENS} input tok, {_DEFAULT_OUTPUT_TOKENS} output tok per run")
    print(f"   Projected cost: ${proj:.4f} USD")
    print(f"   Per-model costs:")
    for m in models:
        mid = m["id"]
        if m["backend"] == "ollama":
            print(f"     {mid}: free (ollama)")
        else:
            p = prices.get(mid, {})
            per_run = (
                _DEFAULT_INPUT_TOKENS  * p.get("input",  0) +
                _DEFAULT_OUTPUT_TOKENS * p.get("output", 0)
            ) / 1_000_000
            print(f"     {mid}: ${per_run:.5f}/run × {n_cases} cases = ${per_run * n_cases:.4f}")

    # 5. Summary
    print("")
    if errors:
        print(f"SELFTEST COMPLETE — {len(errors)} issue(s):")
        for e in errors:
            print(e)
    else:
        print("SELFTEST COMPLETE — all checks passed.")

    return len(errors)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true", help="Run dry self-test (no network calls)")
    args = parser.parse_args()
    if args.selftest:
        sys.exit(_selftest())
    else:
        parser.print_help()
