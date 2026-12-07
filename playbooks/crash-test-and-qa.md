# Playbook: Crash Testing, Fault Injection & Real-App QA (`crash-test-and-qa`)

Companion to `rules/code-invariants.md`. Use for data-safety slices, concurrent code, parsers, and Windows VM / pre-release tester passes.

## Reliability & Non-Flakiness
- **Condition waits only:** poll with generous deadlines (seconds, not ms); fail with last observed state. No wall-clock latency asserts outside benchmarks (`playbooks/benchmark-checklist.md`).
- **Determinism:** inject clock, RNG (print seed on failure), and filesystem behind small interfaces; real and fake pass identical contract tests. Use unique temp dirs (`tempfile`/`mkdtemp`), zero leaked handles/threads, order/TZ/locale independent.
- **Stub live-system commands FIRST:** any code invoking `docker`, `systemctl`, or host services must have an injection seam BEFORE running a red test.
- **Loaded-host timeouts:** set CPU-bound test timeouts to ~10× idle time (never Bun's 5 s default).
- **Concurrency stress:** run `cargo nextest run --stress-count 200+` on new/changed concurrent tests and report counts. Retries only with `--flaky-result fail`; quarantine unfixable flakes with owner + expiry.

## Proof & Edge Coverage
- Quote the red run for bug/contract tests. Clear stale test binaries after renames/merges.
- Assert on user-visible state (never run a WAL checkpoint/cleanup/retry that masks corruption first).
- Test boundaries (`limit - 1`, `limit`, `limit + 1`) and both sides of every rule.
- Parsers & file-op sequences: property/fuzz tests with hostile inputs (giant line, deep nesting, truncation); commit `proptest-regressions` and fuzz-crash fixtures.
- Platform paths (Windows `\\?\`, reserved names, case-only diffs, locks, junctions, NTFS/FAT/SMB) stay `UNTESTED` until run on that platform (+ Windows clippy). No golden-pixel UI diffs.

## Data-Safety Crash & Fault Recipe
For every write, move, delete, undo, or recovery path:
1. Define allowed on-disk states (zero partial content under a final name).
2. Route I/O through a numbered call layer (create, write, flush, sync, rename, sync-dir, delete).
3. **Fault loop:** fail call `n = 1..k` (single + persistent: `ENOSPC`, `EACCES`, sharing violation).
4. **Crash loop:** test recovery on every call-trace prefix (including dropped/reordered unsynced writes), and repeat faults/crashes during recovery itself.
5. Verify invariants: zero source byte loss, zero partial final files, zero leftover temps, journal matches disk, idempotent recovery.
6. Prove syncs matter: temporarily remove file/dir `fsync` and verify a crash case fails. Keep failing images as fixtures; add medium tests on real small full/FAT/SMB volumes.

## Real-App Tester Pass & Pre-Release Sweeps
- Run in isolated VM/machine, never live data. Charter (60–120 min), append report incrementally.
- Drive keyboard-first then mouse. Every bug includes numbered steps, expected/actual, screenshot path, repro count, and rationale. Sample memory/handles across cycles (>10% post-warmup growth = suspect). Clean up only tester-started processes/folders.
- **Pre-release sweeps:**
  - **Theme:** all themes + Windows high-contrast, screenshots.
  - **Keyboard:** every action + visible focus ring + no traps.
  - **Scale:** 100/150/200% + multi-monitor DPI move.
  - **Big data:** 50k+ entries, >1 GB files, long paths.
  - **Hostile env:** slow/dropped SMB, RO/locked files, AV/EDR, low disk, junction loops.
  - **Accessibility:** FastPass, tab stops, Narrator name/role/state, 200% text.
