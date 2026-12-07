# Playbook: Agent CLI Contract (`cli-contract`)

Design and audit checklist for agent-facing and human-facing CLIs (default: single Rust binary).

## Command & Ergonomics Contract
1. **Consistent grammar:** use `tool <noun> <verb>` (or flat verbs for single-domain tools) with uniform global flags (`--json`, `--quiet`, `--dry-run`, `--limit`, `--root`) and zero hidden positional traps.
2. **`--help` as the agent interface:** keep `--help` terse, self-contained, and accurate (defaults, examples, exit codes); agents should never need external docs to call a command safely.
3. **Canonical agent workflow shape:**
   - **Discover:** bounded search/list with `--limit` and explicit `truncated`/cursor indicator.
   - **Resolve:** return canonical stable IDs rather than fragile display names.
   - **Read:** exact bounded fetch by ID, line range, or byte cap.
   - **Write:** support `--dry-run` preview plus idempotency key or precondition check.
   - **Raw escape hatch:** explicit low-level passthrough when structured verbs lag.
4. **Diagnostics via `doctor --json`:** emit binary version, resolved paths, schema/protocol version, and auth source *category* (env, keychain, offline, fixture) — never print tokens, keys, or raw credentials.
5. **Streams, structured errors, and exit codes:**
   - `stdout`: clean payload only (`--json` emits strictly valid JSON with zero ANSI codes or banners).
   - `stderr`: progress and diagnostics only.
   - Distinct, stable exit codes (usage/validation, auth/permission, not-found, conflict, transient/internal). JSON errors return `{code, message, retryable, hint}` with zero secret leakage.
6. **Safe non-interactive defaults:** cap output size/rows by default, reject duplicate JSON keys on strict inputs, honor `NO_COLOR`, and fail fast instead of hanging on TTY prompts when stdin is non-interactive.

<!-- Adapted from openai/skills: skills/.curated/cli-creator/{SKILL.md,references/agent-cli-patterns.md} (Apache-2.0) -->
