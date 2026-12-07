# Playbook: Wide-Context Read-Only Scan (`wide-scan`)

Offload whole-repo orientation, cross-crate dependency/call-graph tracing, giant-log synthesis (`>2K` lines), and free second-opinion audits to **`savant-scan`** (`opencode-go/subq-savant-1.4-free`, 4.2M context, `$0.00`, strictly read-only).

## When to Use
- **Whole-repo orientation (`--mode map`):** unfamiliar OSS repo or multi-crate workspace architecture, module boundaries, entrypoints, wire contracts.
- **Cross-file impact / call-graph trace (`--mode trace`):** tracing a symbol, wire schema, or error path across dozens of files before running `blast-radius`.
- **Giant log / build-output synthesis (`--mode log --log <file>`):** multi-thousand-line CI failures, panic cascades, or noisy traces too big for bounded slices.
- **Free second-opinion audit (`--mode audit --thinking high`):** read-only bug/invariant/security pass on public/OSS repos alongside primary review.

## When NOT to Use
- **`.engram/no-egress` or corporate/sensitive repos:** **HARD FORBIDDEN.** `subq-savant-1.4-free` is a non-ZDR free tier; `savant-scan` fails closed with exit `2` on `.engram/no-egress`, `DECIDE_OFFLINE=1`, `ENGRAM_RERANK_OFFLINE=1`, or secret-named log paths (never bypassable).
- **Sub-second System 1 classification/extraction:** use `decide` (`engram-reflex` / `gpt-6-luna`), not a wide-context reader.
- **Targeted 1-file lookup or bounded read:** use `rg`, `sg`, `engram outline`, or `engram-lens` directly — faster and zero network egress.
- **Edits or execution:** `savant-scan` has zero write/edit/shell tools (default 1-shot `pack` uses Pi `--no-tools`; `agentic` fallback uses Pi `--tools read,grep,find,ls` or OpenCode `savant-scout` read-only permissions).

## Invocation
```sh
savant-scan --repo <dir> --mode map "<question>"
savant-scan --repo <dir> --mode trace --thinking high "<question>"
savant-scan --repo <dir> --mode audit --thinking high "<question>"
savant-scan --repo <dir> --mode log --log /path/to/huge.log "<question>"
savant-scan --repo <dir> --runner opencode --mode map "<question>"   # explicit fallback
savant-scan --repo <dir> --strategy agentic --mode trace "<question>" # force tool exploration
savant-scan --repo <dir> --dry-run "<question>"                      # verify guard + pack stats
```

## Verification Rule
Treat `savant-scan` output as a **high-recall lead, not ground truth**:
1. Require exact `path:line` citations in the question prompt and cap output length (e.g. `<=12 bullets`).
2. Before editing or citing a finding in a decision/review, spot-check the cited `path:line` locally with `read` / `rg` / `engram-lens`.
3. Never pass `.env*`, keys, tokens, or proprietary repos without verifying egress posture first.
