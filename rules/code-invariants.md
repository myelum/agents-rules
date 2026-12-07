---
id: code-invariants
trigger: model_decision
description: "Non-trivial code (>20L): size gates, data safety, layers, gates."
globs: []
max_tokens: 580
harnesses: [agy, claude]
---

# Code Invariants
Cross-language gates (+ language glob; + security.md for input/auth/secrets/deps).
## Size Gates (product code; tests/generated/fixtures/migrations exempt)
- File <=450 (600 hard; cohesive exception <=1000); UI <=200 (350); fn <=50 (80); params <=4 (6; window/cx exempt); nesting <=3 (4); match <=8 (12).
- Anti-fragmentation: split by hidden knowledge, not line counts; avoid <80L single-caller files, 4+ micro-files/impl, utils/helpers grab-bags; group >15-20 files by feature.

## Data Safety, State & Layers
- Parse once at edge into typed values (illegal states unrepresentable); fail loudly with cause; never swallow errors (playbooks/silent-failures.md) or leak traces/secrets.
- Zero data loss: same-dir temp + fsync file + crash-safe replace + fsync dir; cross-volume copy->verify->delete; checksummed journal; open-handle file identity; never overwrite/delete without backup/trash/undo/confirm.
- Never fail open on safety, identity, redaction, or permissions.
- Store UTC (local TZ display); integer minor units for money; full migrations on renames/moves. No locks across I/O or await; bound queues/caches/pages (>200 rows virtualised); structured logs (no secrets/hot-loops/log-and-rethrow).
- One-way layers (lib->adapters->services->routes/ui; playbooks/api-contract.md; CLIs: playbooks/cli-contract.md). Desktop: pure core (no I/O/OS/UI)->platform->background (owned snapshots, revision tag, cancel-on-drop)->ui (8ms/120Hz, non-blocking, crash-only recovery).
- Deterministic guardrails: keep AST/log slicers offline and zero-ML; never replace deterministic security/egress/FS guardrails with probabilistic classifiers.

## Proof & Gates
- Bug/contract fixes: red test first (quote red line; layout/refactors/scaffolding exempt). Deterministic tests (injected clock/RNG/FS, condition waits no sleep, stub docker/systemctl first); stress concurrency (--stress-count 200+); recipe: playbooks/crash-test-and-qa.md.
- Unrun platform = UNTESTED. Perf: playbooks/benchmark-checklist.md; instruction audits: playbooks/no-prose.md.
- Gate: verify/check first (warnings fail; language rules list gates). Pre-merge: playbooks/dedupe-review.md. Base-red tests pass only if identically red on base (name test+run; no skips). Done = gate green + real run + callers checked + unrun named.
