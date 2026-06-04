# Output Contract — model-routing evals

Frozen schemas. The harness (`harness/`) and the dashboard (`model-evals.html`) build against THIS file. Do not change a field without updating both sides.

---

## 1. Case file (`cases/<slug>.md`)

Markdown with required sections. The harness parses these by heading.

```markdown
# <Case title>

- **slug**: <kebab-case, == filename>
- **family**: <one of thresholds.json keys: skill-routing | seo-content | html-edit | seo-audit | outreach | report-data | code-review | full-build>
- **mode**: auto | manual          # auto = single-shot API backbone; manual = agentic lane
- **fixture**: <relative path under cases/fixtures/, or "none">

## Prompt
<the exact task prompt sent to the model. If fixture present, harness appends fixture contents under a "--- INPUT ---" delimiter.>

## Rubric
<weighted criteria, MUST sum to 100>
- <criterion>: <weight>
- ...

## Critical failures
<list of case-specific caps, in addition to the global caps in config/judge.md>
- <condition> -> cap <N>
```

---

## 2. Per-run raw result (`results/raw/<date>_<case>_<model>.json`)

One file per (case, model). Written by `harness/run_eval.py` (generation + metrics) then enriched by `harness/judge.py` (quality).

```json
{
  "date": "2026-06-04",
  "case": "scheda-offerta-copy",
  "family": "seo-content",
  "model": "opus-4-8",
  "backend": "openrouter",
  "run_mode": "auto",

  "input_tokens": 4210,
  "output_tokens": 1830,
  "cost_usd": 0.211,
  "latency_s": 22.4,
  "tok_per_s": 81.7,

  "quality": 88,
  "quality_breakdown": { "seo_intent": 18, "terminology": 20, "factual": 18, "structure": 14, "linking": 12, "italian": 6 },
  "critical_failures": [],
  "value": 417,

  "judge_models": ["opus-4-8", "gpt-5-5"],
  "judge_scores": { "opus-4-8": 90, "gpt-5-5": 86 },
  "judge_divergence": 4,
  "judge_notes": "Solid; one internal link not from link_pool.",

  "output_path": "results/raw/2026-06-04_scheda-offerta-copy_opus-4-8.output.md",
  "error": null
}
```

Field rules:
- `cost_usd`: from OpenRouter generation stats if available; else `tokens × prices.json`. Ollama backend → `0.0`.
- `quality`: mean of the two `judge_scores`, after each judge applied caps. Integer.
- `value`: `round(quality / cost_usd)` (quality-per-dollar). If `cost_usd == 0` (Ollama) → `null` (infinite value; dashboard shows "free" lane separately).
- `judge_divergence`: `abs(score_a - score_b)`. If `> divergence_flag` (config) → still recorded, dashboard flags it.
- `tok_per_s`: `output_tokens / latency_s`.
- `error`: null on success; string on failure (model output still saved if any).

---

## 3. Compiled dashboard data (`results/index.json`)

Written by `harness/build_dashboard_data.py`. Aggregates all `results/raw/*.json`. THE dashboard reads only this file.

```json
{
  "generated": "2026-06-04",
  "roster": [ /* config/roster.json models[] verbatim */ ],
  "prices": { /* config/prices.json prices verbatim */ },
  "thresholds": { /* config/thresholds.json thresholds verbatim */ },

  "runs": [ /* every per-run object from section 2, latest per (case,model) */ ],

  "by_family_model": [
    { "family": "seo-content", "model": "opus-4-8",
      "quality_avg": 88, "cost_avg": 0.21, "speed_avg": 81.7, "value_avg": 419, "n": 2 }
  ],

  "recommendations": [
    { "family": "seo-content", "threshold": 85,
      "recommended": "sonnet-4-6",
      "reason": "cheapest model with quality >= 85",
      "candidates_passing": ["opus-4-8", "sonnet-4-6", "gpt-5-5"] }
  ],

  "chart_scatter": [
    { "model": "opus-4-8", "quality": 88, "price_blended": 30.0, "speed": 81.7, "color": "#D4763B" }
  ]
}
```

Aggregation rules:
- `runs`: keep only the most recent run per (case, model) by `date`.
- `by_family_model`: average quality/cost/speed/value across all cases in a family for that model.
- `recommendations`: per family, `recommended` = the model with the LOWEST blended price among those whose `quality_avg >= threshold`. If none pass → `recommended: null`, `reason: "no model clears threshold"`.
- `price_blended`: `(input_price + output_price) / 2` from prices.json (the artificialanalysis-style $/Mtok axis).
- `chart_scatter`: one entry per model = its overall `quality_avg` (across all families) vs `price_blended`, bubble size from overall `speed_avg`.

---

## 4. Dashboard (`model-evals.html`) requirements

Self-contained single file (no external CDN → offline + embed-ready). Reads `results/index.json`. Must render:
1. **Scatter** Quality (y) vs Price $/Mtok blended (x), bubble size = speed, color per roster. (hero chart)
2. **Grouped bar**: quality per task family per model.
3. **Recommendation table**: per family → recommended model (+ Q/cost/speed + candidates passing). The "newcomer" view.
4. **Value leaderboard**: models by quality-per-$ (Ollama free lane shown separately).
5. **Family filter** + divergence flag indicator on runs where `judge_divergence > threshold`.

Embed-ready: scope all CSS under a root class (e.g. `.mev-root`), expose a single `initModelEvals(rootEl, data)` entry so the future SEO-team hub can mount it as a tab.
