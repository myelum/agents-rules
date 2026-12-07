#!/usr/bin/env python3
"""Fail-closed rules-lint engine for ~/.agents (local + CI).

Checks:
  - Canonical YAML frontmatter schema on every rules/*.md
  - Exact cl100k_base token budgets (L0, L1A, L1B, AGY index, L0+L1 total)
  - Dead local file and quoted heading references
  - Secrets, private keys, API tokens, and personal-URL leaks
  - Dateless-rules invariant (no YYYY-MM-DD in rules/*.md)
  - 5-gram overlap cap (<= 15%) across L1 rules and L1<->L2 playbooks
  - Single-source-of-truth parity (roles.json, orchestrator.md, manifest, host sync/hook)
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from sync_rules import (  # noqa: E402
    RuleDoc,
    build_route_manifest,
    count_tokens_batch,
    parse_rule_file,
    render_agy_rule,
    render_claude_rule,
    split_frontmatter,
)

MAX_AGENTS_BYTES = 900
MAX_AGENTS_TOKENS = 225
MAX_L1A_RULE_TOKENS = 750
MAX_ORCHESTRATOR_TOKENS = 800
MAX_L1B_RULE_TOKENS = 550
MAX_AGY_INDEX_TOKENS = 250
MAX_L0_L1_TOTAL_TOKENS = 6500
MAX_FIVEGRAM_OVERLAP = 0.15

# rules-lint:ignore-secrets-patterns
SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("personal-duckdns", re.compile(r"duckdns\.org", re.IGNORECASE)),
    ("private-key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("openrouter-key", re.compile(r"\bsk-or-v1-[A-Za-z0-9]{16,}")),
    ("github-pat", re.compile(r"\b(?:ghp|gho|ghu|ghs)_[A-Za-z0-9]{20,}")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{20,}")),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{16,}")),
)
DATE_RE = re.compile(r"\b20\d\d-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])\b")
LOCAL_PATH_REF_RE = re.compile(
    r"(?<![A-Za-z0-9_./:-])(?:~/\.agents/)?(rules|playbooks|skills|templates|tools|crew|opencode-agents)/"
    r"([A-Za-z0-9_./-]+\.(?:md|py|mjs|sh|json))"
)
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
QUOTED_SECTION_RE = re.compile(r"`([A-Za-z0-9_./-]+\.md)`\s+\"([^\"]+)\"")


def _extract_words(text: str) -> list[str]:
    """Tokenize markdown body into lowercase alphanumeric words for n-gram comparison."""
    return re.findall(r"[a-z0-9]+", text.lower())


def _fivegrams(words: list[str]) -> set[tuple[str, ...]]:
    """Return the set of 5-word shingles for a word sequence."""
    return {tuple(words[i : i + 5]) for i in range(max(0, len(words) - 4))}


def _check_token_budgets(agents_root: pathlib.Path, docs: list[RuleDoc], home: pathlib.Path) -> list[str]:
    """Enforce exact cl100k_base token and byte caps across L0 and L1."""
    errors: list[str] = []
    agents_path = agents_root / "AGENTS.md"
    raw = agents_path.read_bytes()
    if len(raw) > MAX_AGENTS_BYTES:
        errors.append(f"budget: AGENTS.md is {len(raw)} B (cap {MAX_AGENTS_BYTES} B)")
    agents_text = raw.decode("utf-8")

    idx_lines = [
        f"- file://{home / '.gemini/config/plugins/agents-shared/rules' / d.path.name}: {d.description}"
        for d in docs
        if d.trigger == "model_decision" and "agy" in d.harnesses
    ]
    idx_text = "\n".join(idx_lines)

    counts = count_tokens_batch([agents_text, idx_text, *[d.body for d in docs]])
    agents_tok, idx_tok = counts[0], counts[1]
    rule_toks = counts[2:]

    if agents_tok > MAX_AGENTS_TOKENS:
        errors.append(f"budget: AGENTS.md is {agents_tok} tok (cap {MAX_AGENTS_TOKENS} tok)")
    if idx_tok > MAX_AGY_INDEX_TOKENS:
        errors.append(f"budget: AGY model_decision index is {idx_tok} tok (cap {MAX_AGY_INDEX_TOKENS} tok)")

    total_l0_l1 = agents_tok
    for doc, tok in zip(docs, rule_toks, strict=True):
        total_l0_l1 += tok
        if tok > doc.max_tokens:
            errors.append(f"budget: rules/{doc.path.name} is {tok} tok > frontmatter max_tokens={doc.max_tokens}")
        layer_cap = (
            MAX_ORCHESTRATOR_TOKENS
            if doc.rule_id == "orchestrator"
            else (MAX_L1A_RULE_TOKENS if doc.trigger == "model_decision" else MAX_L1B_RULE_TOKENS)
        )
        if tok > layer_cap:
            errors.append(f"budget: rules/{doc.path.name} is {tok} tok (layer cap {layer_cap} tok)")

    if total_l0_l1 > MAX_L0_L1_TOTAL_TOKENS:
        errors.append(f"budget: Layer 0+1 total is {total_l0_l1} tok (cap {MAX_L0_L1_TOTAL_TOKENS} tok)")
    return errors


def _check_dead_refs(agents_root: pathlib.Path) -> list[str]:
    """Verify explicit local file references and quoted section headings resolve cleanly."""
    errors: list[str] = []
    scan_files: list[pathlib.Path] = [agents_root / "AGENTS.md"]
    for sub in ("rules", "claude-agents", "templates", "playbooks"):
        d = agents_root / sub
        if d.is_dir():
            scan_files.extend(sorted(p for p in d.glob("*.md") if ".bak" not in p.name))
    skills_dir = agents_root / "skills"
    if skills_dir.is_dir():
        scan_files.extend(sorted(skills_dir.glob("*/SKILL.md")))

    for path in scan_files:
        if not path.is_file():
            continue
        rel_src = path.relative_to(agents_root)
        text = HTML_COMMENT_RE.sub("", path.read_text(encoding="utf-8"))
        for m in LOCAL_PATH_REF_RE.finditer(text):
            folder, rest = m.group(1), m.group(2)
            if any(ch in rest for ch in ("<", ">", "*", "{", "}")):
                continue
            target = agents_root / folder / rest
            if not target.exists():
                errors.append(f"dead-ref: {rel_src} references missing {folder}/{rest}")
        for m in QUOTED_SECTION_RE.finditer(text):
            ref_file, heading = m.group(1), m.group(2)
            candidates = [agents_root / ref_file, agents_root / "rules" / ref_file, agents_root / "playbooks" / ref_file]
            found = next((c for c in candidates if c.is_file()), None)
            if found is None:
                errors.append(f"dead-ref: {rel_src} references missing file {ref_file!r}")
                continue
            target_text = found.read_text(encoding="utf-8")
            if heading.lower() not in target_text.lower():
                errors.append(f"dead-ref: {rel_src} cites missing section {heading!r} in {ref_file}")
    return errors


def _check_secrets_and_dates(agents_root: pathlib.Path, docs: list[RuleDoc]) -> list[str]:
    """Scan tracked text files for leaked secrets/personal URLs and enforce dateless rules."""
    errors: list[str] = []
    targets: list[pathlib.Path] = [agents_root / "AGENTS.md"]
    for sub in ("rules", "playbooks", "claude-agents", "templates", "opencode-agents"):
        d = agents_root / sub
        if d.is_dir():
            targets.extend(sorted(p for p in d.glob("*.md") if ".bak" not in p.name))
    skills_dir = agents_root / "skills"
    if skills_dir.is_dir():
        targets.extend(sorted(skills_dir.glob("*/SKILL.md")))

    for path in targets:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(agents_root)
        for label, pat in SECRET_PATTERNS:
            if pat.search(text):
                errors.append(f"secret-scan: {rel} matched forbidden pattern {label}")

    for doc in docs:
        if DATE_RE.search(doc.body):
            errors.append(f"dateless-rule: rules/{doc.path.name} contains hardcoded YYYY-MM-DD date")
    return errors


def _check_overlap(agents_root: pathlib.Path, docs: list[RuleDoc]) -> list[str]:
    """Fail if any pair of L1 rules or L1<->L2 playbook exceeds 15% 5-gram containment overlap."""
    errors: list[str] = []
    rule_grams = [(d.path.name, _fivegrams(_extract_words(d.body))) for d in docs]
    for i in range(len(rule_grams)):
        for j in range(i + 1, len(rule_grams)):
            n1, g1 = rule_grams[i]
            n2, g2 = rule_grams[j]
            denom = min(len(g1), len(g2))
            if denom == 0:
                continue
            ratio = len(g1 & g2) / denom
            if ratio > MAX_FIVEGRAM_OVERLAP:
                errors.append(f"overlap: rules/{n1} <-> rules/{n2} 5-gram overlap {ratio:.1%} > {MAX_FIVEGRAM_OVERLAP:.0%}")

    pb_dir = agents_root / "playbooks"
    if pb_dir.is_dir():
        for pb in sorted(p for p in pb_dir.glob("*.md") if ".bak" not in p.name):
            _, pb_body = split_frontmatter(pb.read_text(encoding="utf-8"))
            pg = _fivegrams(_extract_words(pb_body))
            if not pg:
                continue
            for rn, rg in rule_grams:
                denom = min(len(rg), len(pg))
                if denom == 0:
                    continue
                ratio = len(rg & pg) / denom
                if ratio > MAX_FIVEGRAM_OVERLAP:
                    errors.append(
                        f"overlap: rules/{rn} <-> playbooks/{pb.name} 5-gram overlap {ratio:.1%} > {MAX_FIVEGRAM_OVERLAP:.0%}"
                    )
    return errors


def _check_parity(agents_root: pathlib.Path, docs: list[RuleDoc], *, check_host: bool, home: pathlib.Path) -> list[str]:
    """Verify roles.json parity, route-manifest freshness, and local harness sync."""
    errors: list[str] = []
    roles_path = agents_root / "crew" / "roles.json"
    roles = json.loads(roles_path.read_text(encoding="utf-8"))["roles"]

    # 1. orchestrator.md role table parity & root symlink
    orch_rule = agents_root / "rules" / "orchestrator.md"
    orch_link = agents_root / "orchestrator.md"
    if not orch_link.is_symlink() or orch_link.resolve() != orch_rule.resolve():
        errors.append("parity: ~/.agents/orchestrator.md must symlink to rules/orchestrator.md")
    orch_text = orch_rule.read_text(encoding="utf-8")
    block_m = re.search(r"<!-- roles:start -->(.*?)<!-- roles:end -->", orch_text, re.S)
    if not block_m:
        errors.append("parity: rules/orchestrator.md missing <!-- roles:start --> ... <!-- roles:end --> block")
    else:
        block = block_m.group(1)
        for role_name in sorted(roles):
            if not re.search(rf"\b{re.escape(role_name)}\b", block):
                errors.append(f"parity: role {role_name!r} from crew/roles.json missing in orchestrator.md")

    # 2. route-manifest.json freshness
    manifest_path = agents_root / "rules" / "route-manifest.json"
    expected_manifest = json.dumps(build_route_manifest(agents_root, docs), indent=2, sort_keys=True) + "\n"
    if not manifest_path.is_file():
        errors.append("manifest: missing rules/route-manifest.json (run tools/sync_rules.py)")
    elif manifest_path.read_text(encoding="utf-8") != expected_manifest:
        errors.append("manifest: rules/route-manifest.json is stale (run tools/sync_rules.py)")

    if not check_host:
        return errors

    # 3. Host single-source roles.json parity
    cfg_roles = home / ".config" / "crew" / "roles.json"
    if not cfg_roles.exists() or cfg_roles.resolve() != roles_path.resolve():
        errors.append("parity: ~/.config/crew/roles.json must resolve to ~/.agents/crew/roles.json")

    # 4. Claude Code SessionStart hook gates orchestrator.md away from worker subagents
    settings_path = home / ".claude" / "settings.json"
    if settings_path.is_file():
        settings = json.loads(settings_path.read_text(encoding="utf-8"))
        ss_cmds = [
            h.get("command", "")
            for grp in settings.get("hooks", {}).get("SessionStart", [])
            for h in grp.get("hooks", [])
        ]
        if not any("claude-orchestrator-hook.sh" in c for c in ss_cmds):
            errors.append("parity: ~/.claude/settings.json SessionStart must gate orchestrator.md via claude-orchestrator-hook.sh")
        if any("jq -Rs" in c and "orchestrator.md" in c for c in ss_cmds):
            errors.append("parity: ~/.claude/settings.json still injects ungated orchestrator.md into Claude workers")

    # 5. Compiled Antigravity plugin rules exact parity
    plugin_rules = home / ".gemini" / "config" / "plugins" / "agents-shared" / "rules"
    expected_agy = {d.path.name: render_agy_rule(d) for d in docs if "agy" in d.harnesses}
    actual_agy = {p.name: p.read_text(encoding="utf-8") for p in plugin_rules.glob("*.md")} if plugin_rules.is_dir() else {}
    for name, want in sorted(expected_agy.items()):
        if actual_agy.get(name) != want:
            errors.append(f"sync: AGY rule {name} out of sync (run tools/sync_rules.py)")
    for stale in sorted(set(actual_agy) - set(expected_agy)):
        errors.append(f"sync: stale AGY rule {stale} (run tools/sync_rules.py)")

    # 6. Compiled Claude Code glob rules (~/.claude/rules/*.md) exact parity
    claude_rules = home / ".claude" / "rules"
    expected_claude = {
        d.path.name: render_claude_rule(d) for d in docs if d.trigger == "glob" and "claude" in d.harnesses
    }
    actual_claude = (
        {p.name: p.read_text(encoding="utf-8") for p in claude_rules.glob("*.md")} if claude_rules.is_dir() else {}
    )
    for name, want in sorted(expected_claude.items()):
        if actual_claude.get(name) != want:
            errors.append(f"sync: Claude glob rule ~/.claude/rules/{name} out of sync (run tools/sync_rules.py)")
    for stale in sorted(set(actual_claude) - set(expected_claude)):
        errors.append(f"sync: stale Claude rule ~/.claude/rules/{stale} (run tools/sync_rules.py)")

    return errors


def lint_repo(
    agents_root: pathlib.Path,
    *,
    check_host: bool = True,
    home: pathlib.Path | None = None,
) -> list[str]:
    """Run all rules-lint checks and return a list of human-readable error strings."""
    home_dir = pathlib.Path.home() if home is None else home
    errors: list[str] = []
    docs: list[RuleDoc] = []
    for src in sorted((agents_root / "rules").glob("*.md")):
        if ".bak" in src.name or src.name.endswith(".example.md"):
            continue
        doc, errs = parse_rule_file(src)
        errors.extend(errs)
        if doc is not None:
            docs.append(doc)
    if errors:
        return errors

    errors.extend(_check_token_budgets(agents_root, docs, home_dir))
    errors.extend(_check_dead_refs(agents_root))
    errors.extend(_check_secrets_and_dates(agents_root, docs))
    errors.extend(_check_overlap(agents_root, docs))
    errors.extend(_check_parity(agents_root, docs, check_host=check_host, home=home_dir))
    return errors


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for `rules_lint.py [--ci | --host]`."""
    args = sys.argv[1:] if argv is None else argv
    root = pathlib.Path(__file__).resolve().parent.parent
    is_home_agents = root == (pathlib.Path.home() / ".agents").resolve()
    check_host = "--host" in args or (is_home_agents and "--ci" not in args)
    errors = lint_repo(root, check_host=check_host)
    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        print(f"rules-lint: {len(errors)} issue(s) found", file=sys.stderr)
        return 1
    mode = "full" if check_host else "repo"
    print(f"rules-lint ({mode}): all checks passed (frontmatter, budgets, refs, secrets, dates, overlap, parity)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
