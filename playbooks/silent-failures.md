# Playbook: Silent Failures (`silent-failures`)

Use when reviewing diffs for swallowed errors, overly broad catches, unjustified fallbacks, or misleading failure telemetry.

## Core Rule
Every failure path must surface cleanly with context or explicitly justify recovery. Silent catch-and-continue blocks and mock/default substitutions in production code are defects.

## Audit Targets (inspect every instance in the diff)
- **Rust:** `let _ = ...`, `.ok()`, `.unwrap_or(...)`, `.unwrap_or_default()`, `.unwrap_or_else(...)`, wildcard `_ =>` match arms swallowing unexpected variants, `if let Ok(...)` dropping `Err`.
- **TS/JS/Python:** `try/catch` or broad `except`, empty handlers, `?.` optional chaining masking required state, `|| default` / `?? fallback` hiding missing config or corrupt data.
- **Shell/CI:** `|| true`, `2>/dev/null` hiding failures, missing `set -euo pipefail`, unchecked command exit codes.

## 5-Axis Check per Handler
1. **Catch specificity:** list concrete unrelated errors this handler could accidentally hide (e.g., `PermissionDenied`, `ENOSPC`, parse failure masked as `NotFound`). Narrow to the exact expected variant.
2. **Fallback justification:** verify the fallback is explicitly specified and safe rather than silently inventing default, stale, or mock state in production.
3. **Logging & context:** confirm failure logs what failed, relevant identifiers/paths (never secrets), and root cause at the right severity.
4. **Propagation vs cleanup:** if cleanup/rollback fails after an initial error, preserve the primary error instead of overwriting or suppressing it.
5. **Actionable caller/user error:** surface what failed and the recovery step without dumping opaque noise or hiding the cause.

## Output Format
List findings by severity (`CRITICAL | HIGH | MEDIUM`):
- `file:line` — handler/expression
- **Hidden error classes:** concrete failures masked
- **Fix:** exact narrowed handling or propagation

<!-- Adapted from anthropics/claude-plugins-official: plugins/pr-review-toolkit/agents/silent-failure-hunter.md (Apache-2.0) -->
