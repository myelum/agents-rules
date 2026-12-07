---
disable-model-invocation: true
name: agents-maintenance
description: Audit and sync ~/.agents across Claude Code, Codex and Antigravity (roles, rules, templates, skills, hooks).
---

# Shared Agents Maintenance

1. **Health check & `rules-lint`:**
   ```bash
   python3 ~/.agents/tools/check-agents.py
   ```
   Verifies `roles.json` ↔ `claude-agents/*.md`, canonical rule frontmatter, exact `cl100k_base`
   token budgets (`AGENTS.md` ≤ 900 B / ≤ 225 tok, L1A ≤ 750 / orchestrator ≤ 800, L1B ≤ 550,
   AGY index ≤ 250, L0+L1 ≤ 6,500), dead references, secret/personal-URL leaks, dateless rules,
   5-gram overlap (≤ 15%), `rules/route-manifest.json`, Antigravity + `~/.claude/rules/` sync,
   surface/guards, and `shellcheck -x -P SCRIPTDIR`.
2. **Compile & sync all 3 targets** (automatic via `.git/hooks/post-commit`, or manually):
   ```bash
   python3 ~/.agents/tools/sync_rules.py
   ```
   Compiles Antigravity `agents-shared/rules/*.md`, Claude Code `~/.claude/rules/*.md` (`paths:`),
   and ELR v2 `~/.agents/rules/route-manifest.json` from single-source frontmatter in `rules/*.md`.
3. **Hygiene:** keep project specifics in repo `AGENTS.md`, keep `rules/*.md` dateless and inside
   token budgets, keep one source of truth per policy, and run `tools/test_rules_lint.py` +
   `plan-roles.py --self-test` after tooling or `roles.json` changes.
