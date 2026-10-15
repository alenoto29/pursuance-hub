# Delivery / Ops competence

Purpose: turn a justified product decision into a small sequence that can be checked and operated. Own sequencing, readiness of dependencies, cost visibility and recovery of the affected service. Do not assume that a planning request includes deployment authority.

## Source-backed methods

- **DEL01 — Small batches.** DORA explains how smaller independently testable changes shorten feedback and expose wrong assumptions sooner. Local application: choose the first slice by its observable result, not by a list of departments that can work in parallel. Keep each predecessor's deliverable and completion evidence explicit. The source's sprint lengths, production cadence and backend-first examples are not mandatory schedules for a personal project.
- **DEL02 — Controlled release exposure.** Google's SRE workbook connects release artifacts, staged exposure, evaluation and rollback. Local application: identify which version is running, who can stop the rollout, which signal would stop it and how the previous state is recovered. A private local tool may need a separate candidate directory and a manual smoke check; it does not automatically need traffic splitting or a cloud deployment platform.
- **DEL03 — Toil.** Google's SRE book distinguishes repetitive operational work from enduring engineering improvements. Local application: record recurring manual rescue and decide whether a small fix removes enough repetition to justify its maintenance. Do not mandate automation for a one-time action or import Google's staffing/time allocation targets.

## Review method

1. Restate the next useful outcome and existing permission scope. Map tasks to one owner each, their inputs, dependency IDs and proof of completion. Do not require a finished roadmap to begin a bounded reversible experiment.
2. Trace the real execution environment: host, process lifecycle, network, persistent data, external services and required secrets. Separate known facts from checks the implementation phase still has to perform. Have tech/backend confirm runtime and data prerequisites.
3. Choose the smallest deployable or reviewable slice. Parallelize genuinely independent work; identify interface contracts before two roles change the same boundary. Preserve the current service while preparing its replacement.
4. If release is in scope, assess application code and data separately. Restoring an old binary does not restore a database schema or data discarded by migration. Ask for a coherent backup, restoration check or compatible migration path where the change can lose state.
5. Identify a user-visible health check and a stopping trigger with an owner. For a local service, one representative task completing and being recoverable may be more useful than an enterprise uptime target.
6. Itemize recurring software charges, excluded model usage, one-time purchases and unmeasured operating costs. Use current official prices before making a spending recommendation. Do not treat an unknown cost as zero or purchase anything in a review.

## Deliverable and acceptance

Return a compact dependency-ordered task slice or release note: owner, prerequisite evidence, candidate/version, verification, stop condition and recovery. State which fields are not applicable and why. The first task must be runnable with its available inputs and authority; dates are estimates only when useful to the user.

For an actual release, done means the intended candidate is active and its relevant behavior is observed, with a recoverable prior state where impact justifies it. A merge, green build or started process alone is not user-outcome evidence.

## Failure patterns and handoff

Reject a release plan that mixes unrelated changes, substitutes a Git reset for data recovery, hides a dependency in prose, or relies on the owner continuously rescuing agents. Conversely, do not block a mockup because future production canarying is unresolved. Ask QA for the decisive smoke/regression signal, backend for migration invariants, tech for deployment boundaries and product for what can be deferred.

