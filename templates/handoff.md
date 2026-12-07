# Handoff — <YYYY-MM-DD HH:MM from `date`> — <project / topic>

Written by the session that stops; read first by the session that continues. Keep these exact
headings so automated handoff readers can parse the last two sections reliably. Every heading stays;
"none" means checked, nothing.

## Goal and current state

- Base sha (`origin/main` after `git fetch` when the repo has a remote, else `main`): `<sha>`.
- Branches and worktrees in flight: `<branch> → <worktree path> → <building / in review / ready to merge>`.
- One line per open thread, including the ones nothing happened to: where it stands, the next
  step, who does it (orchestrator / role / owner).
- Open risks: what can go wrong, how it shows, what to do; or "none checked".

## Done this session (with file paths and what was verified)

## In progress (include subagents and background tasks still running, with their names and output file paths)

- Agents, crew, Pi lanes and agyw runs: `<id, what, where its log is>`.
- Scheduled wake prompts and loops: `<when, what it will do>`. Cancel the stale ones first.

## Next steps (numbered, most important first)

- End each step with `[safe]` (the next session may do it without the owner) or `[owner]` (it
  waits for the owner's yes in chat). Deploys, deletes, releases and scope choices are `[owner]`.
- Step 1 is a command or atom with its check.

## Decisions and standing user preferences

- `D<n>`: one line each, with the plan file that holds it. Review points accepted as decisions
  are listed here, so the next session does not reopen them.

## Open questions for the user

- Plain numbered text, no pickers: `<n. question — recommended answer>`.
- What the owner last asked for, in their words, and whether it was answered.

## Key files, services and commands

- Tracker: name it (e.g. `engram` story/tickets or GitHub project) and list its in-progress items with their real state.
- Old-session chains and waiters still running (pid, what they will send or dispatch next).

## Gotchas and traps found

- Each one is a bullet in your local environment rule (copied from `~/.agents/rules/environment.example.md`) already (say which), or the reason it
  is not general. A handoff never carries a quirk alone.

## Misses and corrections (what went wrong, who caught it, at which stage)
