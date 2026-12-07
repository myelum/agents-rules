# Playbook: DeepSeek Briefs (`deepseek-briefs`)

How to cut and write an atom that DeepSeek (in Pi) builds reliably. Follow for every plan row routed to DS and every dispatch brief.

## Strengths & Failure Modes
- **Strong:** whole-file moves (`git mv` + re-exports), cut-and-paste seams, renames, pure non-UI model code, fixed-contract CLI glue, test splits, following explicit stop rules and quoting check output.
- **Weak:** open design choices, Windows API/VM-only code, GPUI focus/keys/layout, plans/contracts, review judgement, fix rounds after a prior DS failure.
- **Slow:** wall-clock bound (~20 min for a small move + checks). State a time budget in Part B; worker self-stops at 2×; orchestrator inspects at 2× and stops/reroutes to Claude/Codex at 3× with no commit/log progress.

## Route
- **Send to DS:** whole-file moves, cut-and-paste seams, pure logic with fixed contracts, CLI glue, test splits.
- **Never send to DS:** data-safety code, Windows APIs, GPUI focus/keys/layout, plan authoring, reviews, or fix rounds after a DS failure.

## Cut the Atom
- One atom, one shape: move, cut-and-paste seam, or logic seam (`skills/plan-and-cut/SKILL.md`).
- Logic seam: ≤ 4–5 product files, ~250 changed lines (tests excluded). Name every file.
- Verify every symbol by full path and real `pub` signature at pinned SHA (scout first); DS stops on the first missing symbol.
- Explicitly state function (50/80L) and file (450/600L) caps and keep shapes inside project lints (e.g. request struct when >6 args).
- Give exact code shapes (signatures, enums, errors), exact test spec (name, fixture, assert, red-run mutation), and decide every edge case up front. Keep Windows-only branches out or explicitly marked `UNTESTED` for VM proof.

## Write the Brief (Cache-Ordered)
DS does not load `~/.agents/rules/`; start from `~/.agents/templates/deepseek-brief.md`.
- **Part A (prefix — identical word-for-word per lane for KV cache reuse):** worktree/branch/base SHA ("work only here"), exact cargo prefix (`flock`, own `CARGO_TARGET_DIR`, `XDG_RUNTIME_DIR=$PWD/target/xdg`), logs under `target/` (sandbox blocks `../`), symbols-by-name hint rule, code rules, 6 numbered stop rules, single commit (stage by name, never `git add -A`, no Co-Authored-By), fixed report block (`ATOM`, `RESULT`, `SHA`, `STAT`, `CHECK`, `RED`, `UNTESTED`, `PATHMAP`, `NOTES`).
- **Part B (tail — atom-specific):** kind, time budget, goal, file list + lengths, exact code shapes, decided edge cases, test spec, ordered checks with expected pass lines (verify test filters at plan time).

## Run & Verify in Pi
- Launch from worktree with `PI_OFFLINE=1 PI_SKIP_VERSION_CHECK=1 setsid nohup timeout 5400 pi -p --session-dir ~/.pi/lanes --session-id <lane> --model <model> --thinking high @<brief.md> < /dev/null > <log> 2>&1 & disown`.
- One prompt at a time per `--session-id` (`pgrep -af 'session-id <lane>'` empty first).
- Reuse one `--session-id` for follow-up atoms in the same area (high prompt-cache hit rate); start fresh on new tree or after a failed turn.
- If a run dies mid-way, tell the next worker the exact tree state (continue after verifying, or reset to base).
- A workspace guard extension can block `git push` in print mode — rerun push-dependent fixtures outside it and note in report. Sandbox `TMPDIR` is in-tree: run the full gate on the merged base before starting the next atom.
- Review every DS diff before merge (`git diff -M` for moves, fresh `reviewer` for logic seams).
