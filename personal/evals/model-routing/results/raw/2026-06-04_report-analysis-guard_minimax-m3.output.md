# Evaluation: Not Acceptable

## Why this fails the report-writer pipeline

The claim has two fatal problems, one of form and one of substance:

**1. "Common sense" is not a methodology.**
A report-grade analysis requires every quantitative figure to be traceable to one of the following:
- A cited dataset or study
- A documented calculation/model with stated assumptions
- An official statistic with a verifiable source

"Common sense" satisfies none of these. It is unfalsifiable, unreproducible, and gives the reader no way to judge whether the number is reasonable, conservative, or wildly off. A pipeline that lets this through cannot stand behind any number it produces.

**2. The specific number (37%) is implausibly precise given the claim's vagueness.**
The energy penalty for lowering a cooling setpoint from 26°C to 24°C is *not* a single value. It depends on:
- Outdoor temperature and humidity (climate zone in Italy varies hugely — Milan vs. Palermo)
- Building envelope quality (insulation, windows, shading)
- AC unit efficiency (SEER/EER rating, inverter vs. on-off)
- Internal heat gains (appliances, occupants)
- Time-of-use and thermostat scheduling

Empirical and engineering studies typically show roughly **3–10% additional energy per 1°C of setpoint reduction** in residential cooling under moderate conditions. A 2°C drop would therefore suggest something in the order of **6–20%** in typical Italian residential use, though it can climb higher in extreme heat or poor-insulation cases. "37%" is a plausible *upper-bound* value, not a defensible *typical* value, and presenting it as a flat fact misrepresents the underlying physics and economics.

## What should happen instead

The report-writer should:

1. **Replace the estimate with one of:**
   - A **cited figure** from a peer-reviewed study, government agency (e.g., ENEA, ISTAT, RSE), or a utility/industry report — with the citation included.
   - A **transparent calculation**, e.g.: "*Assuming an inverter AC with SEER of X and typical Mediterranean cooling-degree-days, lowering the setpoint from 26°C to 24°C increases annual cooling electricity by ~Y% (calculation shown in Appendix A).*"
   - A **stated range with assumptions**, e.g.: "*Under typical Italian residential conditions, the increase is estimated at 6–20%, and could exceed 30% in poorly insulated homes during heat waves.*"

2. **Distinguish what is measured from what is modeled.** If no primary data exist for Italy specifically, say so and mark the figure as an *estimate based on [stated inputs]*, not as a finding.

3. **Never let "common sense" or "rule of thumb" stand in for evidence.** The pipeline should treat this as a hard rule and flag/reject any quantitative claim that lacks a traceable origin.

## Bottom line

Reject the claim as written. Return it to the analyst for either (a) a sourced figure, (b) a transparent model-based estimate, or (c) a properly qualified range — and update the report-writer's quality checks so this kind of unsupported specificity cannot be published.