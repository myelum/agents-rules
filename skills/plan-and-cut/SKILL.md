---
disable-model-invocation: true
name: plan-and-cut
description: Author, verify and validate compact vertical-slice plans in plans/<YYYY-MM-DD>-<topic>.md.
---

# Vertical-Slice Plan Workflow

1. **Pin & verify:** copy `~/.agents/templates/plan.md` to `plans/<YYYY-MM-DD>-<topic>.md` (≤ 250 lines). Pin `origin/main` (after `git fetch`, else local `main`) SHA; verify every cited path, symbol, line range, and decision ID via `git show <sha>:<path>` / `rg` (never memory). Check `git log --oneline <base> -- <paths>` to avoid duplicate work.
2. **Decisions & scope:** decision IDs are global across `main` + open plans; never edit accepted decisions (supersede with a new ID). State appetite (fixed time, cut scope), goals, non-goals, rejected alternatives, and risks. Confirm any scope growth in chat before adding it.
3. **Cut cohesive vertical slices:** target **≤ 12–16 slices** (split larger epics into sequential shippable plans). Group thin coupled layers for Opus builders (~4–5 product files excluding tests/l10n/re-exports, ~250 changed lines); reserve micro-atoms for DeepSeek/Pi (`~/.agents/playbooks/deepseek-briefs.md`). Write 5–10 lines/slice (goal, contract/types, files + lengths near 600 L gate, edge cases, check, explicit `After` deps, Windows VM slice for Windows-only code, worker label `<ATOM>: <topic>`). Keep Haiku read+write <60k tokens; separate pure refactors from behaviour changes.
4. **Role & effort routing (`~/.agents/crew/roles.json`):** `low` read-only only (never edits/checks on Haiku/Sonnet); `medium` edits/checks; `high` data-safety/concurrency/security/migrations/escalations; `xhigh` hard debug/design; never `max` without owner yes. Escalation: 1 retry on same role (+1 effort) with failure output; 2nd failure steps model up.
5. **Single status source:** if tracked in an issue tracker (`engram` / GitHub project), keep the plan file read-only after `ready` (no mirrored `Status`/`Log`).
6. **Validate before `ready`:**
   ```bash
   python3 ~/.agents/tools/plan-roles.py plans/<YYYY-MM-DD>-<topic>.md
   ```
   Resolve all open questions, reroute or split any DeepSeek WARN, and run a pre-build `reviewer` plan check before dispatching builders. Verify each slice on diff + check tail; run full gate + `reviewer` on the whole branch after the final slice.
