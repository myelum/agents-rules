#!/usr/bin/env python3
"""Health check and rules-lint gate for ~/.agents.

Verifies roles/frontmatter alignment, canonical rule frontmatter, cl100k_base token budgets,
dead references, secret/personal-URL leaks, dateless rules, 5-gram overlap, route-manifest.json,
templates, Antigravity + Claude Code rule sync state, surface/guards, and shellcheck.

Run: `python3 ~/.agents/tools/check-agents.py [--ci]`
Exit 0 when healthy, 1 when any drift or defect is found.
"""
from __future__ import annotations

import json
import pathlib
import re
import shutil
import subprocess
import sys

HOME = pathlib.Path.home()
AGENTS = pathlib.Path(__file__).resolve().parent.parent
PLUGIN = HOME / ".gemini" / "config" / "plugins" / "agents-shared"
CLAUDE_HOOKS = HOME / ".claude" / "hooks"
MAX_ROOT_AGENTS_BYTES = 900

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from rules_lint import lint_repo  # noqa: E402


def check_roles_and_agents() -> list[str]:
    """Verify every Claude role in crew/roles.json matches claude-agents/<role>.md."""
    errors: list[str] = []
    roles = json.loads((AGENTS / "crew" / "roles.json").read_text(encoding="utf-8"))["roles"]
    for name, cfg in roles.items():
        claude_pool = [p for p in cfg.get("pool", []) if p.get("vendor") == "claude"]
        if not claude_pool:
            continue
        md_path = AGENTS / "claude-agents" / f"{name}.md"
        if not md_path.is_file():
            errors.append(f"roles: missing {md_path.relative_to(AGENTS)}")
            continue
        txt = md_path.read_text(encoding="utf-8")
        m_model = re.search(r"^model:\s*(\S+)", txt, re.M)
        m_effort = re.search(r"^effort:\s*(\S+)", txt, re.M)
        want_m, want_e = claude_pool[0]["model"], claude_pool[0]["effort"]
        got_m = m_model.group(1) if m_model else None
        got_e = m_effort.group(1) if m_effort else None
        if got_m != want_m or got_e != want_e:
            errors.append(
                f"roles: {name}.md has model/effort {got_m}/{got_e}, roles.json wants {want_m}/{want_e}"
            )
    return errors


def check_templates() -> list[str]:
    """Ensure templates stay aligned with current size limits."""
    errors: list[str] = []
    ds_tpl = (AGENTS / "templates" / "deepseek-brief.md").read_text(encoding="utf-8")
    if "400 lines" in ds_tpl or "over 380 lines" in ds_tpl:
        errors.append("templates/deepseek-brief.md still carries old 400/380 line limits")
    return errors


def check_plugin_skills_and_quota() -> list[str]:
    """Verify Antigravity agents-shared plugin skills sync and 0 custom agents (1x quota)."""
    errors: list[str] = []
    if not PLUGIN.is_dir():
        return [f"plugin: {PLUGIN} not found"]
    if (PLUGIN / "agents").exists():
        errors.append(
            "quota: ~/.gemini/config/plugins/agents-shared/agents/ must not exist "
            "(plugin custom agents incur 4x Antigravity quota; run sync-from-agents.py)"
        )
    if not (PLUGIN / "skills" / "role-playbooks" / "SKILL.md").is_file():
        errors.append("sync: missing plugin skill role-playbooks (run sync-from-agents.py)")
    for skill in sorted(p for p in (AGENTS / "skills").iterdir() if p.is_dir() and (p / "SKILL.md").is_file()):
        dst = PLUGIN / "skills" / skill.name / "SKILL.md"
        if not dst.is_file() or dst.read_text(encoding="utf-8") != (skill / "SKILL.md").read_text(encoding="utf-8"):
            errors.append(f"sync: plugin skill {skill.name} is out of sync (run sync-from-agents.py)")
    return errors


def check_skills_frontmatter() -> list[str]:
    """Verify every skill SKILL.md has matching name and description frontmatter."""
    errors: list[str] = []
    for bak in sorted(AGENTS.glob("*.bak*")):
        errors.append(f"surface: stale backup in root {bak.name} (move to backups/)")
    for skill in sorted(p for p in (AGENTS / "skills").iterdir() if p.is_dir() and (p / "SKILL.md").is_file()):
        text = (skill / "SKILL.md").read_text(encoding="utf-8")
        fm_m = re.match(r"^---\n(.*?)\n---", text, re.S)
        fm = fm_m.group(1) if fm_m else ""
        nm_m = re.search(r"^name:\s*(\S+)", fm, re.M)
        if not nm_m or nm_m.group(1) != skill.name:
            errors.append(f"surface: skill {skill.name} frontmatter name mismatch")
        if not re.search(r"^description:\s*\S", fm, re.M):
            errors.append(f"surface: skill {skill.name} missing description")
    return errors


def check_surface_and_guards() -> list[str]:
    """Verify host symlinks, Claude @import, savant-scan symlink, and guard parity."""
    errors: list[str] = []
    target = (AGENTS / "AGENTS.md").resolve()
    symlinks = (
        HOME / ".codex" / "AGENTS.md",
        HOME / ".gemini" / "config" / "GEMINI.md",
        HOME / ".pi" / "agent" / "AGENTS.md",
    )
    for link in symlinks:
        if not link.is_symlink() or link.resolve() != target:
            errors.append(f"surface: {link} must symlink to {AGENTS / 'AGENTS.md'}")
    savant_link = HOME / ".local" / "bin" / "savant-scan"
    savant_src = (AGENTS / "tools" / "savant-scan").resolve()
    if savant_src.is_file() and (not savant_link.is_symlink() or savant_link.resolve() != savant_src):
        errors.append(f"surface: {savant_link} must symlink to {AGENTS / 'tools' / 'savant-scan'}")
    claude_md = HOME / ".claude" / "CLAUDE.md"
    if not claude_md.is_file() or claude_md.read_text(encoding="utf-8").strip() != "@~/.agents/AGENTS.md":
        errors.append("surface: ~/.claude/CLAUDE.md must contain only '@~/.agents/AGENTS.md'")

    # Guard parity: optional workspace-guard.ts extension patterns
    pi_guard = HOME / ".pi" / "agent" / "extensions" / "workspace-guard.ts"
    if pi_guard.is_file():
        src = pi_guard.read_text(encoding="utf-8")
        for needle in (r"git\s+add\s+(-A|--all|\.)", r"worktree\s+add", "--agent", r"auth\.json"):
            if needle not in src:
                errors.append(f"guards: workspace-guard.ts missing parity pattern {needle!r}")
    return errors


def check_shellcheck(*, ci_mode: bool) -> list[str]:
    """Run shellcheck -x on tools/*.sh (and host hooks/post-commit outside --ci)."""
    if not shutil.which("shellcheck"):
        return ["shellcheck: binary not found"]
    scripts = sorted((AGENTS / "tools").glob("*.sh"))
    if not ci_mode:
        hook = AGENTS / ".git" / "hooks" / "post-commit"
        if hook.is_file():
            scripts.append(hook)
        if CLAUDE_HOOKS.is_dir():
            scripts.extend(sorted(CLAUDE_HOOKS.glob("*.sh")))
    if not scripts:
        return []
    res = subprocess.run(
        ["shellcheck", "-x", "-P", "SCRIPTDIR", *[str(p) for p in scripts]],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        first = res.stdout.strip().splitlines()[:6]
        return ["shellcheck failed:\n" + "\n".join(first)]
    return []


def check_plan_roles_selftest() -> list[str]:
    """Run tools/plan-roles.py --self-test."""
    res = subprocess.run(
        [sys.executable, str(AGENTS / "tools" / "plan-roles.py"), "--self-test"],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        return [f"plan-roles: --self-test failed ({res.stdout.strip() or res.stderr.strip()})"]
    return []


def main(argv: list[str] | None = None) -> int:
    """Run all checks and report a concise summary."""
    args = sys.argv[1:] if argv is None else argv
    is_home_agents = AGENTS == (HOME / ".agents").resolve()
    check_host = "--host" in args or (is_home_agents and "--ci" not in args)
    ci_mode = not check_host
    errors: list[str] = []
    errors.extend(check_roles_and_agents())
    errors.extend(check_templates())
    errors.extend(check_skills_frontmatter())
    errors.extend(lint_repo(AGENTS, check_host=check_host))
    errors.extend(check_plan_roles_selftest())
    errors.extend(check_shellcheck(ci_mode=ci_mode))
    if check_host:
        errors.extend(check_plugin_skills_and_quota())
        errors.extend(check_surface_and_guards())
    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        print(f"check-agents: {len(errors)} issue(s) found", file=sys.stderr)
        return 1
    mode = "full" if check_host else "repo"
    print(f"check-agents ({mode}): all checks passed (roles, rules-lint, templates, skills, parity, self-test)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
