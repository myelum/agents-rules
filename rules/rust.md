---
id: rust
trigger: glob
description: "Rust, Cargo, xtask, GPUI, and Tauri deltas."
globs: ["**/*.rs", "**/Cargo.toml"]
max_tokens: 480
harnesses: [agy, claude]
---

# Rust, Cargo, GPUI & Tauri
Deltas over code-invariants.md.

## Tooling, Errors & Unsafe
- Ed2024; pin rust-toolchain.toml + rust-version; workspace lints in [workspace.lints]; item-only #[expect(clippy::..., reason="...")] (no module #[allow]).
- Gate: cargo fmt --all -- --check, cargo clippy --all-targets -- -D warnings, nextest/test, cargo deny check; CI/release --locked.
- Under expect_used="deny": justify prod expect() via #[expect] only without typed recovery; checked_*/try_from on untrusted sizes; OsStr for non-UTF-8 paths.
- Unsafe: // SAFETY: + undocumented_unsafe_blocks; Ed2024 inner unsafe {}, unsafe extern, #[unsafe(no_mangle)], unsafe env::set_var/remove_var; run peak-RSS tests solo.

## Cargo & Worktree Traps
- Serialize heavy parallel builds with flock (report orphan lock holders, never kill other workers).
- Own CARGO_TARGET_DIR per worktree; clear after rename; seeded targets need `cargo clean -p xtask` (stale CARGO_MANIFEST_DIR); check `df -h` before copying large target dirs on non-reflink filesystems.
- cargo fmt -p edits outside slice (stage by name); red/baseline nextest: --no-fail-fast; RO sandbox: XDG_RUNTIME_DIR="$PWD/target/xdg"; Cargo 1.100+ outputs in target/<profile>/build/<pkg>/*/out/ (no deps/).

## GPUI & Tauri
- GPUI: WeakEntity<T> + owned Task<()> (cancel on drop) + monotonic revision; pure core (no GPUI); single-threaded test scheduler (non-blocking fakes); snapshots() only registered elements (check TestTextExt/texts()+bounds). render()/(window, cx) exempt from tight splits.
- Tauri/wry: async #[tauri::command] -> Result<T, AppError> (no panics), camelCase serde, minimal caps, strict CSP, offline assets.
