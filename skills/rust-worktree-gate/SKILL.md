---
disable-model-invocation: true
name: rust-worktree-gate
description: Safe workflow for Rust workspace worktrees, isolated CARGO_TARGET_DIR, and gate checks.
---

# Rust Worktree & Gate Workflow

1. **Isolated worktree from `origin/main`** (never edit a shared main checkout):
   ```bash
   git -C <repo> fetch origin
   git -C <repo> worktree add -b feat/<topic>-<YYYYMMDD> \
     "$HOME/.worktrees/<short-name>" origin/main
   ```
   Check `df -h` before seeding a `target/` (30–40 GB on non-reflink filesystems). On any seeded target,
   run `CARGO_TARGET_DIR="$PWD/target" cargo clean -p xtask` first so `xtask` targets this tree.

2. **Run checks with own target + log tail:**
   ```bash
   mkdir -p target/xdg
   CARGO_TARGET_DIR="$PWD/target" XDG_RUNTIME_DIR="$PWD/target/xdg" bash -euo pipefail -c '
     cargo fmt --all --check && cargo clippy --workspace --all-targets -- -D warnings &&
     cargo test --workspace
   ' > target/gate.log 2>&1; rc=$?; tail -n 40 target/gate.log; echo "EXIT=$rc"
   ```
   If the repo has a custom gate (e.g. `cargo xtask gate`, `taplo check`, `typos`), run the repo's
   own gate commands from its `AGENTS.md`.

3. **Traps:** raising `clippy.toml` thresholds makes obsolete `#[expect]` fail `-D warnings`
   (remove them & lower any ratchet baseline); stage files by name (never `git add -A`); mark
   platform-only code (e.g. `#[cfg(windows)]`) `UNTESTED` until verified on that platform.
