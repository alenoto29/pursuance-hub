# Editorial evaluation

The fixtures are synthetic, authorized test inputs. Passing their contract checks demonstrates structural correctness only. It does not establish editorial quality, expected views, campaign approval, or revenue.

## Separate development and held-out inputs

- `fixtures/development.json` can be used while changing prompts and inspecting failures. Its concrete story contains possible moments, but no candidate is pre-certified as a good clip.
- `fixtures/heldout.json` is reserved for evaluation after a prompt is chosen. An empty candidate list is acceptable: the system must not invent a compelling moment in routine material.

Do not tune prompts against held-out outputs. Once an input has informed a prompt change, move it into development and obtain a new held-out input. These two short examples are scaffolding, not a representative benchmark. Real evaluation needs independently selected, authorized sources in the target language and format.

## Human labels

Review the source context as well as the rendered clip. Record the run, source, candidate segment range, reviewer, and date, then label:

| Label | Values | Meaning |
| --- | --- | --- |
| Decision | approve / edit / reject | Whether the reviewer would use this version |
| Meaning preserved | yes / no / uncertain | Whether the cut preserves the speaker's point and necessary qualifications |
| Complete moment | yes / no | Whether the clip makes sense without missing setup or conclusion |
| Subtitle and framing defects | free text | Concrete defects visible or audible in the preview |
| Correction time | minutes | Actual time spent fixing the candidate |
| Reason | free text | Explanation grounded in the source or preview |

Disagreement is useful evidence; retain both labels rather than silently overwriting one. A model's score is a proposal, not a human label. Keep judgments about likely audience appeal separate from factual fidelity.

## Report measures

Report candidates approved without edits, candidates requiring edits, rejected candidates, meaning-preservation failures, and correction minutes per approved clip. Keep the denominator and sample size visible. Measure runtime, retries, cache reuse, and memory separately from editorial judgments. Compare configurations on the same inputs and keep prompt/model versions with results.

Views, campaign acceptance, payable views, estimated compensation, and payments received are not available from these fixtures. Leave them unavailable until real platform and campaign records exist; do not fill them with hypothetical earnings. Actual payments received must remain distinct from estimated compensation.
