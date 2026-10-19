# DuoCodex

A local harness for supported personal subscriptions, native tools and approvals, truthful quota snapshots, and recoverable runs. This candidate passed a fresh local source build, complete packaging/relocation smoke and 177 offline tests; see [local build evidence](docs/2026-10-14-build-validation.md). It has not been activated in production, published, or tested with live subscription inference during this change.

Codex uses its native app server and managed profiles. The second-provider Gemini ACP transport and capability probe are prepared around its official native engine. Gemini inference remains blocked until session policy and subscription-only billing provenance can be verified; see [provider contracts](docs/PROVIDERS.md). Unknown quota remains unknown. Local leases cannot reserve capacity against another laptop. Included-quota exhaustion never silently triggers API billing or a different model. An uncertain execution outcome is journaled and must be reconciled; it is never automatically replayed.

The native wrapper supports interactive pinned-owner sessions, including resume/fork. Batch `exec`/`e`/`review`, queue starts, autonomous goals/realtime and owner replacement within a running engine are rejected. AccountSelect saves a preference for a subsequent engine; it cannot switch the current one. Native admission requires explicit ordinary included-usage permission and a matching backend quota owner. Older or incomplete quota responses pause admission. See [routing safety](docs/ROUTING-SAFETY.md) and [audit evidence](reviews/2026-10-13-implementation.md) for the exact supported surface and remaining release gates.

## Prepare a separate candidate

The source-build target is macOS Apple Silicon or Intel, Python 3.11–3.14, Node >=22.22.2, npm >=10, Xcode Command Line Tools, and an independently installed trusted Rust 1.95.0 toolchain. The CI matrix is prepared, not evidence of successful execution on every target. Linux production runtime is not claimed.

```sh
# From this standalone project directory. Choose a NEW root, not the active installation.
sh bootstrap.sh /tmp/duocodex-candidate
```

This stages a complete release, dependency environment, verified official helper, source/resources and integrity manifest. It does not change the active installation. Network/build failure leaves existing releases and state untouched. No downloaded Rust bootstrap is executed. Python dependencies require pinned hashes; npm uses its locked integrity data and disables install scripts.

After the owner reviews the concrete candidate, activation and command preparation are explicit:

```sh
python3 native/release.py --root /tmp/duocodex-candidate verify /tmp/duocodex-candidate/releases/RELEASE_ID
python3 native/release.py --root /tmp/duocodex-candidate activate /tmp/duocodex-candidate/releases/RELEASE_ID
sh install.sh /tmp/duocodex-candidate /tmp/duocodex-candidate/commands
/tmp/duocodex-candidate/commands/duocodex --help
```

Activation refuses while a session holds the lifecycle lock. Existing releases are complete immutable units; `current` changes atomically and `previous` retains rollback. The wrapper resolves its release once. Source edits or relocation of the checkout cannot alter installed code. Keep the system Python and Node prerequisites available; their binaries are not bundled.

```sh
python3 native/release.py --root /tmp/duocodex-candidate rollback
python3 native/release.py --root /tmp/duocodex-candidate uninstall
```

Uninstall removes installation pointers, preserving state and releases; remove the candidate command explicitly if desired. No account data is erased automatically. Garbage collection is deliberately manual until retention/session references are reviewed. See [distribution and recovery](docs/DISTRIBUTION.md).

## Tools and session safety

Use native shell, file, image, search, plan, and agent capabilities. The reduced MCP toolbox supplies structured tasks/account controls and explicitly trusted LSP support; [tool matrix](native/tool-matrix.md) is authoritative. Native engine policies and approvals remain in charge. Unsupported execution modes must be rejected explicitly. Provider checkpoint transfer moves reviewed context/artifact evidence; it cannot migrate a live shell, Node REPL, or pending approval between different engines.

Account preference does not change a busy run's owner. Status distinguishes desired owner, actual owner, observation freshness, authoritative denial, and unknown data. Model catalogs do not establish entitlement. Credential stores remain local and opaque to prompts, diagnostics and exported release artifacts. Live validation consumes quota and requires a separate owner decision. In a native session, `/prompts:account-status` calls AccountStatus and reports both profiles' quotas, resets and routing preference without changing accounts.

## Offline verification and release preparation

```sh
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s native/tests -v
python3 -m unittest discover -s harness/tests -v
python3 export.py --destination /tmp/duocodex-export --archive /tmp/duocodex-source.tar
```

Actual LSP tests require the isolated dependency setup and `DUOCODEX_LSP_BIN_DIR`; skipping those tests cannot establish a release support claim. CI templates live under `ci/` and must be installed as `.github/workflows/` in the standalone repository. Release gates include platform source build, provenance, integrity, privacy review, upgrade/rollback, and unresolved-finding disclosure. [License choice](LICENSE-DECISION.md), signing identity, publication, activation and live testing remain owner decisions.

The legacy textual client is compatibility-only; archived records are preserved. It does not establish native process continuity or support automatic replay after uncertainty.
