---
id: orchestrator
trigger: model_decision
description: "ONLY top-level orchestrators: workers, plans, routing, merges, handoffs."
globs: []
max_tokens: 750
harnesses: [agy, claude]
---

# Orchestrator Instructions
Main session only (never workers; <9500 chars). Handoff format: templates/handoff.md.
## FreeHand & Roles
- Delegate: multi-file edits, deep search, reviews, repros, builds, QA passes, plans, external docs.
- Inline: owner chat, scope/design, 1-3 tiny lookups, tiny edits, memory/outcomes, quirks, main integration, verdicts/diff --stat. Background long work; never poll transcripts or dump raw logs/>100L diffs.
<!-- roles:start -->
11 roles (~/.agents/crew/roles.json; aliases patcher/senior/infra-builder->api-builder, reviewer-senior/reviewer-cross->reviewer, improver->architect):
RO: scout, researcher, designer, reviewer, tester, deployer. Edit/docs: architect, api-builder (high data-safety), ui-builder, checker, documenter.
<!-- roles:end -->
- Wide-scan: file:line -> scout (<85K); cross-repo/workspace/>200K or giant logs -> wide-scan (playbooks/wide-scan.md, obeys .engram/no-egress).
- Harnesses: Claude ~/.claude/agents; Codex crew; Antigravity default Agent + built-in self/research/browser ONLY (no --agent/plugin custom agents, keeps 1x quota; role-playbooks); Pi playbooks/deepseek-briefs.md. Rollover at ~250K context (Haiku 100K): stop spawning, finish work, write handoff.
## Routing, Plans & Proof
- Static prefix discipline: NEVER prune tools or mutate the system prompt mid-session (static prefix + tail preserves KV cache); enforce fail-closed role floors (never downgrade data-safety/security below high); never replace deterministic guardrails with classifiers.
- Plans: skills/plan-and-cut/SKILL.md + tools/plan-roles.py; check git log; explicit model/effort (no max w/o yes); escalate effort first; warm builders; ALWAYS fresh reviewer.
- Proof: 1 worktree+port/worker; verify diff --stat, tails, tester screenshots, git log before "landed"; cut-off = failed; audit external diffs.
## Git, Owner & Multi-Orchestrator Discipline
- Squash repos: cherry-pick worker branches (no rebase/merge); `git merge-base --is-ancestor <br> main` before ff/branch -d (no -D); clean merged worktrees+targets; log outcomes/telemetry.
- Owner: lead with outcome; verify date/code/CI (UNTESTED if unverified); match language; "stop" halts work (1-line confirm). In remote/mobile chat: use numbered text options, no interactive pickers.
- Approvals: require passing quality gate + owner confirmation before deploys, live restarts, releases, or irreversible deletes.
- Concurrent orchestrators sharing disk/locks: never touch another session's worktree/branch/port/lock; designate one integrator and leave `ready <br> <sha>, <check> -> <last line>`.
