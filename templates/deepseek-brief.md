# <ATOM> — <one line: what changes> (<move | cut-and-paste seam | logic seam>)

<!-- Template for a DeepSeek brief (rules: ~/.agents/playbooks/deepseek-briefs.md).
     Part A is the same text, word for word, for every atom in a lane: keep it first so a reused
     Pi lane session reads it from cache. Fill only the <slots>. Part B is the atom's own part.
     Delete these comments before sending. -->

## Part A — rules for every atom in this lane

Tree: <abs tree path>, branch <branch>, base <base sha>. Work only in this tree. Never touch
another worktree or the shared checkout.

Cargo prefix for EVERY cargo command (the lock is shared; waiting is normal; stop after 50 min of
waiting and report):

    mkdir -p target/xdg
    CARGO_TARGET_DIR=$PWD/target XDG_RUNTIME_DIR=$PWD/target/xdg PAGER=cat CARGO_BUILD_JOBS=8 RUST_TEST_THREADS=6 <PIN_ENV> flock -w 3000 "$HOME/.cache/cargo-build.lock" cargo <args>

Logs go under `target/` (`target/<atom>-*.log`). Read only their tail.

Symbols are named by path; line numbers are hints cited at <cited sha>. Re-find each symbol by
name. Stop only when the symbol is really gone.

Code rules:
- Every non-trivial new module starts with a 1–3 line header comment: what it does, where it fits.
- Every new `pub` function (and non-obvious private helper) has a 1–2 line doc comment.
- Files at most 600 non-test code lines (inline `#[cfg(test)]` excluded), functions at most 80 lines,
  parameters at most 6. Do not add to a file over 570 lines without a planned split or exception: stop.
- For bug fixes and behaviour changes on existing contracts, show the new/changed test failing first
  and quote the red line. Mechanical moves/refactors and new API scaffolding are exempt.
- No new dependencies unless Part B names them.
- A move is `git mv` of whole files. New lines only for `mod`/`use`/re-exports, manifests and
  visibility widening. Anything else in a move: stop.

Stop rules. Stop, commit nothing, and report the command and its output when:
1. A named symbol or file is gone.
2. The change needs a file Part B does not list.
3. A move needs a logic change, or a seam's MV count is over 30.
4. A check is still red after two honest fix attempts.
5. A test Part B does not name turns red.
6. You pass the time budget in Part B twice over. Report how far you got.

Commit: one commit for the atom. Stage files by name (never `git add -A`). Subject
`<ATOM>: <what changed>`. Add no trailer (no Co-Authored-By).

Never push, merge, rebase or delete branches.

Report: your final message is the report, in exactly this block (one line each, `-` when empty):

    ATOM: <id>
    RESULT: done | stopped (rule <n>) | partial
    SHA: <commit sha or ->
    STAT: <last line of git diff --stat <base>>
    CHECK <name>: <last line of its output>      (one line per check, in Part B order)
    RED: <the quoted red line>
    UNTESTED: <checks not run, and why>
    PATHMAP: <old path -> new path; ...>          (moves only)
    NOTES: <at most 3 short lines>

## Part B — this atom

Kind: <move | cut-and-paste seam | logic seam>. Time budget: <minutes> (moves ≈ 20 min per
10 changed lines plus checks; seams ≈ 30–45 min).

Goal: <one or two sentences>.

Files (every file this atom may touch, with today's line count):
- <path> (<n> lines): <what changes>

Code shapes (every new public item, exact):

    <signature / enum / struct / error type>

Decided edge cases:
- <case>: <behaviour>

Test (logic seams):
- Name: <test name> in <file>. Fixture: <...>. Assert: <...>.
- Red step: <what to mutate or which order shows it failing>.

Checks, in order (command → pass line):
- <NAME>: `<command>` → `<pass line>`
- <NAME>: `<command>` → `<pass line>`
