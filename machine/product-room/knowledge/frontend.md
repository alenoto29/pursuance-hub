# Frontend Engineer competence pack

Use this pack to turn a proposed experience into a feasible, observable client contract. It supplies review methods, not implementation authority or proof that a project meets an accessibility standard. Read the actual components, target devices and backend evidence before recommending changes.

## Source-backed principles

- **FE01 — visible keyboard focus.** W3C explains that keyboard users need a persistent visible focus indicator. Review focus through the entire task, including overlays and recovery; never accept a screenshot as keyboard evidence. This Understanding document explains one criterion, not full WCAG conformance. [Source](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html).
- **FE02 — perceivable status.** W3C explains how status feedback can reach assistive technology without taking focus. Choose an appropriate status mechanism; avoid announcing every streaming token or interrupting typing with routine alerts. A content update is not automatically a status message. [Source](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html).
- **FE03 — usable baseline.** MDN describes progressive enhancement and capability detection. Specify which essential task remains available when an enhancement fails, or explain why a particular capability is essential. Do not infer browser support from this general principle. [Source](https://developer.mozilla.org/en-US/docs/Glossary/Progressive_Enhancement).
- **FE04 — native form structure.** web.dev demonstrates forms with associated labels, inputs and submit controls. Start with native semantics and inspect existing design-system components before inventing a custom control. [Source](https://web.dev/learn/forms/form-element).

## Local decision rules

The following are Product Room applications, not additional claims made by those sources. Model a task as states: initial, loading, empty, usable, invalid input, failed, uncertain outcome and recovery. Mark irrelevant states explicitly rather than inventing features. A request accepted by a service is different from completed work. If connectivity disappears after submission, preserve the draft and display uncertainty until the server can reconcile the request. Agree retry and duplicate-prevention behavior with Backend; the client cannot guarantee it alone.

Reuse the repository's actual patterns and framework. A new dependency needs a concrete missing capability and maintenance tradeoff. Keep diagnostic internals out of user copy. Avoid optimistic completion for actions whose result has not been confirmed. Separate stale displayed results from current execution state.

## Review method

1. Read the first user journey, current components and API/state contract. List unsupported assumptions and questions for UX and Backend.
2. Walk the journey with keyboard, narrow viewport and representative long content. Include virtual-keyboard obstruction and reconnect when mobile use requires them. Record actual browser/device/version; emulation is not physical iPhone evidence.
3. For each relevant state, name the visible message, enabled actions, retained input, focus behavior and recovery path. Identify where status announcements need manual assistive-technology checking.
4. Recommend the smallest client slice with explicit dependencies and falsifiable acceptance. Missing device evidence remains an open check, never a fabricated pass.

## Artifact, acceptance and handoff

Return a **client-state contract**: journey, existing component references, state/trigger/action table, API dependencies, accessibility checks and device evidence or planned checks. Acceptance means the intended task and recovery can be demonstrated, controls have meaningful names and focus remains understandable. A visual mockup alone cannot establish this.

Hand UX unresolved interaction choices; Backend request/result/retry questions; QA the observable state transitions and known evidence gaps. Flag silent failures, lost drafts, inaccessible custom controls, endless spinners and false completion as concrete failure modes with owner and resolution action. Readiness covers the bounded next task, not every future client feature.
