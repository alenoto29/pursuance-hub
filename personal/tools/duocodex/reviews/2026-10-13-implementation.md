# DuoCodex reliability implementation evidence

Date: 2026-10-13. Type: implementation and acceptance ledger.
Context: continuation of Astra's audit and implementation runbook, including unfinished changes left by the previous account. The historical review documents remain in the development hub; this ledger is self-contained for the standalone export.
Why this works: fixes are tied to retained observable regressions; unavailable capabilities and release gates are disclosed separately from test success.

Update 2026-10-14: the local native build and complete packaging gate now pass on the tested Mac. See [fresh build evidence](../docs/2026-10-14-build-validation.md); the historical table below retains its original validation scope.

## Scope and verification

Starting hub HEAD: `5fc3e3b1`. Existing tool/distribution commits were retained. This continuation completes the pending quota, ownership, credential recovery and coordinator implementation, strengthens existing tool/distribution regressions and prepares an allowlisted standalone source candidate. All accounts and execution engines in tests are synthetic. The installed runtime, original upstream checkout, real credentials and ongoing sessions were not changed. No live inference, license selection, signing, publication or production activation occurred.

The pinned upstream source is commit `092d3acd6bec3e3a14bdc7e7a2810ab628ab759d`. The schema has moved to `app-server-protocol/src/protocol/v2/`; `account.rs` declares optional `ordinaryUsageAllowed` and `accountId`, and the CLI source supports `--stdio`. Optional backend fields do not imply entitlement: native admission refuses missing permission/owner. `native/tests/fixtures/upstream-methods.json` records the source-derived client-method contract.

Final hub aggregate: **177 tests passed, zero skips**, Python 3.14, with local Unix sockets enabled for synthetic fixtures. The same **177 tests passed, zero skips**, from the allowlisted export outside the hub. Contract checks and strict OpenSpec validation passed.

Run the standalone acceptance suites with `python3 ci/run_offline.py`. Any mandatory skipped test fails this gate. Tests in `tests/` exercise compatibility classes and synthetic archives; the legacy interactive entry point is disabled. Tests in `native/tests/` exercise admission/control, recovery, bounded MCP and immutable distribution. Tests in `harness/tests/` exercise provider adapters, local leases, unknown outcomes and reviewed checkpoints. Synthetic passing tests establish these boundaries; they do not prove production engine or platform compatibility.

## Audit ledger

“Fixed” means the retained offline behavior is implemented. “Disabled” removes the failing capability instead of claiming an unproven implementation. “Prepared” retains release or integration acceptance work. No source-only risk is labeled as historically reproduced solely because current tests pass.

| ID | Result and retained evidence | Residual limitation |
| --- | --- | --- |
| R1 | Fixed: quota/proxy tests reject authoritative denial with positive windows and unknown ordinary permission | Requires backend attestation; older schema pauses |
| R2 | Fixed: sparse/partial/null/malformed and in-flight probe regressions preserve denial and required windows | Only full authoritative reads can recover eligibility |
| R3 | Fixed: interrupt/approval bypass suspended admission, bounded probes/output, serialized concurrent start tests | Native engine/OS stalls are outside local timing guarantees |
| R4 | Disabled unsafe paths: source-method fixture, unknown method rejection, goal/realtime/queue-start rejection; cancellation remains usable | No autonomous scheduling support |
| R5 | Fixed: detached/inline review events before/after response reconcile real thread activity | Real engine protocol integration remains a release gate |
| R6 | Fixed: canonical quota owners, duplicate owner rejection, same-email distinct-owner and backend mismatch fixtures | Missing accountId fails closed |
| R7 | Disabled: branding-only upstream patch; read cannot reload owner; preference waits for a new engine | Atomic owner transition and live shell migration are **not implemented** |
| R8 | Partial safety implementation: private atomic profile writes, one lifecycle boundary, concurrent synthetic writers, post-shutdown export | Native refresh writer is upstream-owned; transactional upstream writer protocol and live concurrent writer proof remain open |
| R9 | Partial safety implementation: newer engine refresh reconciled before installation; foreign/divergent equal-version recovery aborts | Ambiguous/missing/naive refresh versions stop recovery and preserve both copies; transactional native journal/generation integration remains open |
| T1 | Disabled duplicate file/notebook mutations; unsafe call rejects before work | Native sandbox/approvals own filesystem authority |
| T2 | Disabled WebFetch before URL resolution or connection | No MCP fetch transport retained |
| T3 | Fixed: control/status bypass blocked task workers, cancel-before-mutation and backpressure regressions | Regular local filesystem operations assumed responsive |
| T4 | Fixed: canonical workspace boards, foreign ID rejection, alias/restart and explicit unassigned legacy migration tests | Workspace moves require explicit board migration |
| T5 | Fixed retained task writes: concurrent field merge and failed atomic replace; duplicate editor tools disabled | No guarantee against noncooperative external state writers |
| T6 | Disabled LSP diagnostics before spawn | Complete diagnostics not restored |
| T7 | Disabled LSP execution regardless of explicit binary flag | No subprocess sandbox or useful LSP querying claimed |
| T8 | Fixed: bounded state/tasks/frames/pending/output; oversized frame closes without unlimited tail drain | No regex/network/enumeration/LSP workers retained |
| T9 | Fixed: explicit MCP lifecycle/version negotiation, typed client identity, invalid envelopes/NaN/Infinity/notifications/cancellation tests | Small supported stdio/tools subset, not universal MCP |
| D1 | Fixed synthetic failures: stage/checksum/copy/dependency/manifest/pointer failures preserve old complete unit | Fresh complete source build/install not yet demonstrated |
| D2 | Fixed: fresh dependency stage, locked activation and physical release pinning | Real long-running engine upgrade test pending |
| D3 | Fixed: commented/quoted/nested TOML and malformed-input preservation tests | Only owned MCP table updated |
| D4 | Prepared: prerequisite rejection tests, documented versions, macOS CI matrix | Supported platform matrix has not executed |
| D5 | Fixed: exact patch/source/lock/input/output provenance; stale install-only rejection tests | New compiled binary provenance not yet produced |
| D6 | Fixed local supervision: real launcher main SIGTERM fixture exits 143, kills TUI/backend and two TERM-resistant owned children, removes socket, releases lock and preserves synthetic credentials; idempotent close tests | Real Rust engine integration and descendants escaping the owned process group are not certified |
| D7 | Fixed: actual packaged launcher/venv survives staged publication and relocation; checkout-independent wrapper | Complete native engine relocation gate pending |
| D8 | Prepared hardening: helper digest, Python hashes, npm integrity and source-pin checks; checked source archives | System prerequisites trusted; complete installed license review pending |
| D9 | Fixed synthetic upgrade/rollback/uninstall-preserves-state and source tampering tests | Real upstream migration/release matrix pending |
| D10 | Prepared: allowlisted source export, CI, privacy/attribution/license options/security/contribution/release checklist | Owner must choose license/contact/signing/publication; CI execution pending |
| D11 | Fixed conservative CLI: classified options/aliases, management arguments, unsupported batch/auth/update/daemon paths | Only documented interactive pinned sessions supported |
| V1 | Fixed offline evidence validator: real structured IDs, chronology, bounded regular file and event list; copied prose fails | Owner switching disabled; no live continuity certification |
| V2 | Fixed: native uses core/quota modules; legacy CLI/login disabled; archives retained | Legacy classes remain compatibility-only; no unlimited automatic transcript transfer |
| V3 | Fixed local semantics: allowlisted diagnostics/status, quota freshness, preferred/actual owner and pinned-session deferral | No global capacity guarantees or production incident proof |

## Coordinator acceptance

Retained tests cover simultaneous projects requesting one owner; unknown/stale quota requiring explicit policy; included quota denial without fallback; approval waits retaining the lease; process loss and unknown acceptance without retry; safe reviewed checkpoint hashes/policy/workspace; capability generation invalidation; cleanup failure retaining an unknown lease; and isolated engine-home ownership.

Codex requests an explicit model/provider and validates effective native policy before submission. Errors redact private provider payloads. Gemini implements ACP protocol discovery with isolated state, unknown quota and unconditional inference refusal. This is **not an enabled second inference provider**. Claude's current supported native login and credential rules are documented in [provider contracts](../docs/PROVIDERS.md); no third-party OAuth or paid API fallback is implemented.

## Remaining acceptance gates and continuation

1. Fresh complete candidate build: Data volume has about 6.3 GiB free (97% used), while the historical Rust target occupies about 9.9 GB. This historical footprint is not an exact new-build bound. Allocate an adequately sized separate candidate root; do not delete user caches or substitute the previously patched binary as evidence. Trusted Rust 1.95.0 was inspected read-only.
2. Build with `python3 native/build.py --root NEW_ROOT`, then run `python3 ci/install_smoke.py NEW_ROOT` against that isolated candidate, using synthetic state only. Run both standalone CI matrices and review installed dependency licenses. Production activation and live inference are separate owner decisions.
3. Keep same-engine switching, batch/autonomous modes and LSP disabled until their acceptance contracts are implemented and demonstrated. Passing fake-engine tests cannot close R7's atomic switching contract.
4. Before enabling a second provider, pin its official release and prove native policy plus no silent billing/model fallback. Existing Gemini discovery is insufficient; provider choice/inference is deferred beyond the runbook's design-and-contract scope.
5. Select project license/security contact/signing identity before publishing. Do not publish this hub or its history. Source exports must pass the manifest/privacy gate and contain no state or accounts.

Implementation notes and the Italian explanation/quiz remain under ignored `.tmp/duocodex-reliability/`. Consult this ledger and the OpenSpec tasks for unfinished gates; the original audit remains a historical review.
