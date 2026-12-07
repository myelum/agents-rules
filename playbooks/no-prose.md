# Playbook: No Prose (`no-prose`)

Use when auditing `AGENTS.md`, `CLAUDE.md`, rules files, or system prompts to cut context bloat and enforce rules mechanically.

## Protocol
1. **Decompose into atomic claims:** list every sentence/bullet in the target instruction file.
2. **Classify each claim:**
   - **Mechanical (convert & verify before deleting):** style, line limits, forbidden calls, formatting, import direction, secret patterns -> move into compiler lint, `xtask`, pre-commit hook, or CI check; delete the prose rule only after confirming equivalent mechanical enforcement across its full scope (every harness, agent, and action path it governs).
   - **Default model behavior (delete):** anything the base model already does without being told (generic best practices, obvious advice).
   - **On-demand reference (move out of always-on):** domain recipes, rare quirks, deep checklists -> move to `~/.agents/playbooks/` or project docs and pull only when relevant.
   - **Irreducible always-on (keep — never drop):** safety holdbacks, identity/privacy boundaries, and host-breaking traps. Safety and privacy holdbacks are NEVER dropped regardless of ablation results.
3. **Blind ablation test (non-safety candidates only):** exclude all safety and privacy holdbacks from ablation (never drop them). For other candidate lines, remove them, run representative tasks without them, and keep a line only if removing it measurably degrades outcomes.
4. **Report before/after:** exact token/line count removed, every mechanical check added, and every kept line's justification.

## Behavioral-Eval Fix Discipline
1. **Fix the root failure mode, never overfit:** address the underlying behavioral gap with a structural barrier or general engineering principle — never a brittle syntax banlist or prompt patch tuned to one failing example.
2. **Prune context and tools before adding prose:** an agent loop is `context + toolset + prompt`; cut noisy context, duplicate rules, or colliding tool/skill descriptions before writing new instructions.
3. **Assertion fidelity:** never simplify or soften a realistic failing prompt to force a pass, and audit eval assertions themselves (passing a weak assertion creates false confidence).
4. **Blind A/B grading with untouchable holdbacks:** compare before/after outputs without identity labels on representative tasks. Safety and privacy holdbacks remain untouchable — never alter or drop them to chase an eval score.

<!-- Eval-fix discipline adapted from google-gemini/gemini-cli (.gemini/skills/behavioral-evals/references/fixing.md) and anthropics/skills (skills/skill-creator) (Apache-2.0) -->
