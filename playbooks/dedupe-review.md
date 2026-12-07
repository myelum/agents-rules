# Playbook: Deduplication Review (`dedupe-review`)

Pre-merge wheel-reinvention check before finalizing new helpers, parsers, retry loops, filesystem ops, or CLI/UI utilities.

## Protocol
1. **Strip domain naming:** describe what each new helper *mechanically does* (e.g., "atomic staged write + rename", "bounded retry with backoff", "path canonicalization", "table truncation"), ignoring local feature or variable names.
2. **Check existing dependencies first:** inspect `Cargo.toml`, `package.json`, or workspace crates before writing custom utilities; reuse vetted crates/packages already in the tree.
3. **Search by underlying APIs and structure:** use `rg`, `sg` (ast-grep), and `engram outline` across the repo and sibling workspace crates:
   - Match low-level syscalls/stdlib calls (`OpenOptions`, `rename`, `Command::new`, `serde_json`, path/regex/hash APIs).
   - Match verb/concept stems and docstrings in shared modules (`core/`, `contract/`, `common/`, `utils/`).
4. **Verify shared cross-cutting primitives:** ensure new code reuses existing error types, logging/tracing helpers, secret screeners, path guards, and UI/theme tokens instead of defining local copies.
5. **Decide reuse vs deliberate separation:**
   - **Reuse or extract** when mechanics and invariants match.
   - **Keep separate** only when sharing would couple unrelated domains or violate layer boundaries (e.g., `store` importing `source`); state the reason explicitly.

## Output Format
For each duplicate or near-duplicate:
- **New:** `file:line` (`symbol`)
- **Existing:** `file:line` (`symbol`) + behavior delta
- **Action:** exact import/replacement snippet, or why separation is intentional.

<!-- Adapted from google-gemini/gemini-cli: .gemini/skills/review-duplication/SKILL.md (Apache-2.0) -->
