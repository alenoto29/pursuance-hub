# Local native build validation

Date: 2026-10-14. Type: build and packaging acceptance evidence.
Context: the owner authorized a separate candidate after checking available disk space. Reliability source is hub commit `e68afa30`; this run changes documentation only.
Why this works: a clean pinned-source build and real packaged runtime replace the previous synthetic-only distribution evidence, without changing production accounts or consuming inference quota.

## Result

**PASS on this Mac:** macOS 15.6, arm64, Python 3.14.2, Node 24.13.0, npm 11.6.2, trusted Rust 1.95.0. No claim is made for unexecuted Python/Node/macOS architecture combinations.

- Fresh source clone matched upstream `092d3acd6bec3e3a14bdc7e7a2810ab628ab759d` / rust-v0.162.1. Only the current branding patch and documented Cargo.lock normalization were applied. The old installed source/binary were not reused as build output.
- Build used `CARGO_INCREMENTAL=0`, the pinned dev-small profile and three Cargo jobs. HOME, Cargo downloads, target and Rustup metadata were isolated; the already installed trusted compiler was used read-only. A guard would terminate the owned build process group below 3 GiB free.
- Rust compilation finished in 4m58s. Complete preparation finished in **320 seconds**, exit 0. Hash-locked Python wheels, npm integrity data and the pinned official helper archive were verified. All three actual LSP entry points passed initialize smoke; LSP remains disabled in the product toolbox.
- A complete immutable release with **11,109 manifest entries** passed verification: `708b9752a41f88741770`. Native binary SHA256: `d24d158ed10e5545763b94f509d85ba82f96a3a3ff9b1afdce7956b722073a4c`; helper SHA256: `0960435a104cf926e18bb938b8f6f8fcdf7e27be0c8d88e1911bc22a1de7d3e6`. Application source SHA256: `b16ee6aa4b763ad8151142e7057e697a963b32c7db869358510696d3075ce880`.
- `ci/install_smoke.py` passed complete-unit install, upgrade, rollback, relocation and uninstall-preserves-state. Upgrade uses a complete copied release with a fixture generation change; it is not proof of migrating between different upstream versions. All activation in this test occurred only inside the new candidate root with synthetic state.
- **177 offline tests passed, zero skips**, using the newly installed candidate venv after relocation. This includes the existing synthetic launcher SIGTERM, admission, recovery and distribution regressions.
- Native no-auth probes passed before and after relocation, with macOS sandbox-exec denying all network and empty isolated homes. Version, initialize, config/read and two account/read calls without refresh were checked; no authentication file was created. The obsolete managed-reload environment flag did not activate the old missing-auth branch. No authenticated owner-transition, shell continuity, quota read or inference was tested.
- Generated experimental native schema contains 170 exported client methods. These exactly match the 173 classified source methods minus `getAuthStatus`, `getConversationSummary`, `gitDiffToRemote`, intentionally omitted by pinned `app-server-protocol/src/export.rs:76`. This is an export distinction, not a fixture mismatch.
- Installed license metadata inventory was prepared for **2 Python and 36 Node packages**. Owner license/attribution review and signing/publication remain separate decisions.

## Space and retained candidate

The run started with about 12.2 GiB free. Nonincremental target occupied 4.3 GiB, Cargo cache 1.1 GiB and complete release 609 MiB. The whole build root occupied 6.1 GiB before the upgrade fixture. Minimum sampled free space during build was **7.0 GiB**; about **6.4 GiB** remained after the upgrade fixture. The disk guard never triggered.

After all tests, only this run's target/download caches, temporary HOME/toolchain wrappers and copied upgrade fixture were removed. Original installed caches, runtime, source and credentials were not changed. The complete candidate, fresh patched source, compilation record and evidence were retained, totaling about **737 MiB**; free space returned to about **11.9 GiB**.

Local candidate root: `/private/tmp/duocand-fa5aw9ud-relocated`.
Release: `releases/708b9752a41f88741770`.
Evidence: `evidence/compilation.json`, `native-probe.json`, `native-probe-relocated.json`, `offline.log`, `licenses.json`, `receipt.json`; original preparation log and guard record are also retained. Build source is under `cache/092d3acd6bec3e3a-b746eda5ea70880a/source`.

The smoke-test installation pointers were removed by its uninstall step; **production is not activated**. This is a local temporary review artifact, not a published or cross-machine runtime. Rebuilding requires a fresh target/download cache, since those temporary outputs were cleaned. The retained source and release hashes preserve acceptance evidence.

## Remaining gates

Run the minimum/current Python/Node and both macOS architecture CI matrix before broad release support claims. Keep live owner switching, autonomous/batch inference, LSP and second-provider inference disabled until their contracts are implemented and proven. Native refresh journal/generation integration remains an explicit R8/R9 residual; ambiguous versions stop rather than overwrite. Authenticated inference/tool validation, production activation, license selection, signing and publication were not authorized by this build request.
