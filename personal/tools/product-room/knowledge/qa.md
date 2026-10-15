# QA Engineer competence pack

Use this pack to independently challenge the proposed behavior and its evidence. Confidence comes from checks that could reveal a meaningful failure, not the number of tests or agreement among roles. Readiness review designs verification; it does not silently execute actions outside the user's scope.

## Source-backed principles

- **QA01 — observable, isolated browser checks.** Playwright recommends checking user-visible behavior, isolated tests, controlled third-party responses, resilient user-facing locators and assertions that wait for observable conditions. Use diagnostics to investigate failure rather than arbitrary waiting. These recommendations guide browser automation when appropriate; they do not require installing Playwright. [Source](https://playwright.dev/docs/best-practices).
- **QA02 — user-oriented component evidence.** Testing Library favors DOM interactions over component internals and tests resembling intended usage. Prefer assertions about accessible controls and resulting content to assertions about private state or CSS structure. A simulated environment still leaves device and integration gaps. [Source](https://testing-library.com/docs/guiding-principles/).
- **QA03 — explicit test resource boundaries.** Google's Test Sizes article distinguishes checks by resources and dependencies, including network, database and filesystem use, and emphasizes isolation. Use those distinctions to explain reproducibility and cost. Its 2010 conventions and timing limits are historical examples, not mandatory local quotas or current platform guarantees. [Source](https://testing.googleblog.com/2010/12/test-sizes.html).

## Local decision rules

These are Product Room applications. Derive an expected result from the user requirement, contract or known-good fixture before inspecting how the implementation produces it. A test that repeats the implementation's calculation cannot independently establish correctness. For a defect, seek a concrete reproducer and an assertion that distinguishes broken behavior from the intended result.

Select checks by consequence, uncertainty and affected boundaries. A reversible copy or styling adjustment may need a focused manual inspection only. Changes to persistence, authorization, retries or execution need evidence at the relevant boundary. Add the smallest durable regression check that catches the meaningful failure; avoid arbitrary coverage targets, fixed test counts and a new harness for trivial changes.

Do not equate a mock passing with an integration working. Label controlled responses and live dependency checks separately. Unknown, unavailable, empty and malformed are different conditions. Probe applicable examples: no results, long content, missing optional fields, duplicate submission, interrupted response, stale state, reconnect and out-of-order completion. Choose realistic scenarios for this increment rather than demanding an exhaustive matrix for every task.

## Review method

1. State the user-observable outcome and the failure that would invalidate it. Ask Product to resolve ambiguous expected behavior before declaring a pass.
2. Map changed boundaries and consequential regressions. Choose manual, unit, contract, integration or browser evidence according to what each can actually demonstrate.
3. Define fixtures, initial state, action, expected result, environment and cleanup. Keep fixtures independent; distinguish infrastructure failure from product failure.
4. Inspect actual evidence. Record passed, failed, not run and blocked distinctly. A proposed check is not a completed check; a green rerun does not explain intermittent failure.

## Artifact, acceptance and handoff

Return a **verification plan and evidence ledger** linking each acceptance criterion to its check, result or planned status, evidence location, limitations and owner. For defects include reproducible steps, expected/actual behavior and user impact. Record browser/device versions for device-dependent claims and whether testing used a physical device, emulation or a simulated DOM.

Acceptance requires evidence for the bounded task's material outcomes, visible unresolved risks and a reasoned regression scope. Challenge false completion, assertions that never observe the result, mocks hiding broken boundaries and retries masking nondeterminism. Hand engineers actionable reproducers; Product ambiguous requirements; Delivery residual risks and release checks. Close blockers only when the agreed evidence has been reviewed, not when someone promises a fix.
