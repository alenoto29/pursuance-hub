# Distribution and recovery

Layout: `ROOT/releases/ID/{native,bin,runtime,duocodex.py,core.py,quota.py,harness,manifest.json}`. `ROOT/current` and `ROOT/previous` are relative symlinks. `ROOT/state/session.lock` is shared with the launcher. User state, profiles and sessions belong under state and are never included in an artifact.

`build.py --root NEW_ROOT` clones a fresh source directory keyed by commit and patch digest. It validates the pinned commit, applies only the patch and documented Cargo.lock normalization, builds with the pinned preinstalled toolchain, and records commit, patch, normalized lock, diff, architecture, toolchain, profile, dependency inputs and binary hash. Install-only requires the compilation record to match current inputs and artifact hash. It cannot relabel an arbitrary old target. A failed source build leaves a cache for inspection; use install-only only when a complete verified record exists, or choose a new root. No source directory is reset.

The official helper archive always has a pinned SHA256; an adjacent CLI's version is never treated as proof of helper identity. Python wheels are hash locked and binary-only. npm lock integrity is enforced and lifecycle scripts disabled. System Python, Node, compiler, Rust installation and their trust remain explicit prerequisites. The packaged venv interpreter may point to the system Python; relocation is within a compatible machine, not a promise of portability to an arbitrary OS.

Preparation never touches `current`. A failed dependency install, checksum, source copy, manifest write or staging operation removes only its newly created, never-activated release. Verification detects changed, missing and extra components and escaping symlinks. Activation verifies the whole unit and takes the nonblocking session lock before changing the pointer. Rollback verifies the previous unit, changes the pointer using the same lock, and retains independent state. An interrupted pointer replacement leaves the old unit coherent.

Preparation uses a unique hidden stage and publishes the stable release ID only after verification. Concurrent builders own separate stages. The ID includes the helper checksum and dependency mode, so an intentionally incomplete development candidate cannot masquerade as the complete candidate. Complete verification requires the Python interpreter/configuration, websockets package and all three LSP entry points even when a manifest is regenerated. Runtime maintenance uses a fresh build; packaged venv console scripts such as pip are not a supported upgrade interface. The wrapper invokes the relocatable interpreter directly.

State migration is conservative: existing production state is not automatically copied into a candidate. Test candidates use synthetic profiles. An owner-approved migration should first back up the old state and preserve its schema; never copy credentials into a source export. Cross-release data migration is a separate action if a future schema needs it.

Release artifacts: `export.py` copies explicit source allowlists and creates `EXPORT-MANIFEST.json`, a deterministic source tar and `.sha256`. It excludes hub history, reviews, runtime state, account metadata and local configurations. Secret pattern checking is defense in depth, not proof of absence; reviewers must inspect the allowlist and public artifact. Owner-selected signing can sign the checksum and provenance (`gpg --detach-sign` or an approved Sigstore workflow). Nothing is signed or published implicitly.

The exporter snapshots the scanned source bytes before copying. Archiving verifies the export manifest against a fresh snapshot, rejects symlinks, changed/extra files and output paths inside the export, then publishes the completed tar atomically. A checksum covers the exact emitted archive.

Release reviewer checklist:

- All audit IDs are closed with acceptance evidence or explicitly disabled/disclosed.
- Minimum/current Python and Node, both macOS architectures, actual LSP, source build and pristine install/upgrade/rollback pass in standalone CI.
- No mandatory skipped tests; no real subscription inference in ordinary CI.
- Export allowlist, privacy/secret scan and dependency license inventory reviewed.
- Original-code license selected by owner; upstream LICENSE/NOTICE preserved.
- Signing identity and publication approved separately.
- Candidate activation/live validation approved after reviewing actual results.

Offline tests demonstrate transaction invariants with synthetic files. They do not establish an executed clean-machine Rust build or signed release on every CI target; those gates remain open until run.

Local build blocker rechecked 2026-10-13: the historical dev-small target occupies 9.9 GB (5.6 GB incremental and 3.7 GB dependencies), Cargo cache 1.1 GB and source 129 MB; the writable Data volume has only 6.3 GiB free (97% used). This is an observed historical footprint, not a measured fresh-build upper bound. A fresh independent build has not been shown to fit with adequate margin. No large build or cleanup of user files is started. Use an adequately sized separate volume/candidate root or owner-managed free space, then execute the source-build and clean-install CI gates. The existing Rust 1.95.0 toolchain was verified read-only; Cargo dependency caches and build targets must point exclusively into the candidate root.
