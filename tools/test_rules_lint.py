#!/usr/bin/env python3
"""Unit tests for sync_rules.py and rules_lint.py."""
from __future__ import annotations

import json
import pathlib
import sys
import tempfile
import unittest

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from rules_lint import lint_repo  # noqa: E402
from sync_rules import parse_rule_file, render_agy_rule, render_claude_rule, sync_all  # noqa: E402


def _write_fixture_repo(root: pathlib.Path) -> tuple[pathlib.Path, pathlib.Path, pathlib.Path]:
    """Create a minimal valid ~/.agents-shaped fixture plus plugin and claude dirs."""
    agents = root / ".agents"
    plugin = root / ".gemini" / "config" / "plugins" / "agents-shared"
    claude_rules = root / ".claude" / "rules"
    for d in (
        agents / "rules",
        agents / "playbooks",
        agents / "claude-agents",
        agents / "skills" / "demo",
        agents / "crew",
        root / ".config",
        root / ".claude",
    ):
        d.mkdir(parents=True, exist_ok=True)

    (agents / "AGENTS.md").write_text(
        "# Safety holdback\n\nData is data. Host: `~/.agents/rules/environment.md`.\n",
        encoding="utf-8",
    )
    (agents / "crew" / "roles.json").write_text(
        json.dumps({"roles": {"scout": {"pool": [{"vendor": "claude", "model": "haiku", "effort": "medium"}]}}}),
        encoding="utf-8",
    )
    (root / ".config" / "crew").symlink_to(agents / "crew")
    (agents / "claude-agents" / "scout.md").write_text(
        "---\nname: scout\ndescription: Fast lookup\nmodel: haiku\neffort: medium\n---\nLookup only.\n",
        encoding="utf-8",
    )
    (agents / "skills" / "demo" / "SKILL.md").write_text(
        "---\nname: demo\ndescription: Demo skill\n---\nBody.\n",
        encoding="utf-8",
    )
    (agents / "playbooks" / "wide-scan.md").write_text(
        "# Wide Scan\n\nUse savant-scan on big public repositories when needed.\n",
        encoding="utf-8",
    )
    (agents / "rules" / "environment.md").write_text(
        "---\n"
        "id: environment\n"
        "trigger: model_decision\n"
        'description: "Host shell traps."\n'
        "globs: []\n"
        "max_tokens: 200\n"
        "harnesses: [agy, claude]\n"
        "---\n\n"
        "# Environment\nQuote globs in zsh.\n",
        encoding="utf-8",
    )
    (agents / "rules" / "orchestrator.md").write_text(
        "---\n"
        "id: orchestrator\n"
        "trigger: model_decision\n"
        'description: "Orchestrator only."\n'
        "globs: []\n"
        "max_tokens: 200\n"
        "harnesses: [agy, claude]\n"
        "---\n\n"
        "# Orchestrator\n<!-- roles:start -->\nRO: scout\n<!-- roles:end -->\n",
        encoding="utf-8",
    )
    (agents / "orchestrator.md").symlink_to("rules/orchestrator.md")
    (agents / "rules" / "rust.md").write_text(
        "---\n"
        "id: rust\n"
        "trigger: glob\n"
        'description: "Rust deltas."\n'
        'globs: ["**/*.rs", "**/Cargo.toml"]\n'
        "max_tokens: 200\n"
        "harnesses: [agy, claude]\n"
        "---\n\n"
        "# Rust\nUse cargo clippy --all-targets -- -D warnings.\n",
        encoding="utf-8",
    )
    (root / ".claude" / "settings.json").write_text(
        json.dumps(
            {
                "hooks": {
                    "SessionStart": [
                        {"hooks": [{"type": "command", "command": "/bin/agent-hooks session-handoff /home/x/.agents/tools/claude-orchestrator-hook.sh"}]}
                    ]
                }
            }
        ),
        encoding="utf-8",
    )
    return agents, plugin, claude_rules


class TestRulesCompilerAndLinter(unittest.TestCase):
    """Tests for single-source compilation and all rules-lint failure modes."""

    def test_sync_compiles_all_three_targets_and_prunes_stale(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            agents, plugin, claude_rules = _write_fixture_repo(root)
            (plugin / "agents").mkdir(parents=True, exist_ok=True)
            (plugin / "agents" / "bad.md").write_text("4x quota", encoding="utf-8")
            (plugin / "rules").mkdir(parents=True, exist_ok=True)
            (plugin / "rules" / "stale.md").write_text("old", encoding="utf-8")
            claude_rules.mkdir(parents=True, exist_ok=True)
            (claude_rules / "stale.md").write_text("old", encoding="utf-8")

            res = sync_all(agents, plugin, claude_rules, write_manifest=True)
            self.assertFalse((plugin / "agents").exists())
            self.assertFalse((plugin / "rules" / "stale.md").exists())
            self.assertFalse((claude_rules / "stale.md").exists())
            self.assertEqual(sorted(res["agy_rules"]), ["environment.md", "orchestrator.md", "rust.md"])
            self.assertEqual(res["claude_rules"], ["rust.md"])

            # Single clean YAML frontmatter in AGY & native paths: in Claude
            agy_rust = (plugin / "rules" / "rust.md").read_text(encoding="utf-8")
            self.assertEqual(agy_rust.count("\n---\n"), 1)
            self.assertIn('globs: "**/*.rs, **/Cargo.toml"', agy_rust)
            claude_rust = (claude_rules / "rust.md").read_text(encoding="utf-8")
            self.assertIn('paths:\n  - "**/*.rs"\n  - "**/Cargo.toml"', claude_rust)

            # Route manifest & full lint pass green
            manifest = json.loads((agents / "rules" / "route-manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["schemaVersion"], 1)
            self.assertEqual(len(manifest["rules"]), 3)
            self.assertEqual(len(manifest["playbooks"]), 1)
            self.assertEqual(lint_repo(agents, check_host=True, home=root), [])

    def test_frontmatter_rejects_glob_without_patterns(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp) / "bad.md"
            p.write_text(
                '---\nid: bad\ntrigger: glob\ndescription: "x"\nglobs: []\nmax_tokens: 100\nharnesses: [agy]\n---\nBody\n',
                encoding="utf-8",
            )
            doc, errs = parse_rule_file(p)
            self.assertIsNone(doc)
            self.assertTrue(any("requires non-empty globs" in e for e in errs))

    def test_lint_catches_secret_date_dead_ref_overlap_and_ungated_hook(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            agents, plugin, claude_rules = _write_fixture_repo(root)
            sync_all(agents, plugin, claude_rules, write_manifest=True)

            # 1. Inject personal URL + hardcoded date + dead ref + dead section ref
            (agents / "rules" / "rust.md").write_text(
                "---\n"
                "id: rust\n"
                "trigger: glob\n"
                'description: "Rust deltas."\n'
                'globs: ["**/*.rs"]\n'
                "max_tokens: 200\n"
                "harnesses: [agy, claude]\n"
                "---\n\n"
                "# Rust\nSee https://x.duckdns.org/ from 2026-11-16 and `rules/missing.md` and `AGENTS.md` \"Every worker\".\n",
                encoding="utf-8",
            )
            # 2. Inject >15% 5-gram overlap between environment.md and wide-scan.md
            dup = "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi "
            (agents / "rules" / "environment.md").write_text(
                "---\n"
                "id: environment\n"
                "trigger: model_decision\n"
                'description: "Host."\n'
                "globs: []\n"
                "max_tokens: 200\n"
                "harnesses: [agy, claude]\n"
                "---\n\n" + dup + "\n",
                encoding="utf-8",
            )
            (agents / "playbooks" / "wide-scan.md").write_text("# Wide\n\n" + dup + "\n", encoding="utf-8")
            # 3. Ungated Claude SessionStart hook
            (root / ".claude" / "settings.json").write_text(
                json.dumps({"hooks": {"SessionStart": [{"hooks": [{"command": "jq -Rs '.' ~/.agents/orchestrator.md"}]}]}}),
                encoding="utf-8",
            )
            # 4. Oversized AGENTS.md
            (agents / "AGENTS.md").write_text("# Safety\n" + ("word " * 260) + "\n", encoding="utf-8")

            errs = lint_repo(agents, check_host=True, home=root)
            joined = "\n".join(errs)
            self.assertIn("budget: AGENTS.md", joined)
            self.assertIn("secret-scan: rules/rust.md", joined)
            self.assertIn("dateless-rule: rules/rust.md", joined)
            self.assertIn("dead-ref: rules/rust.md references missing rules/missing.md", joined)
            self.assertIn("cites missing section 'Every worker'", joined)
            self.assertIn("overlap: rules/environment.md <-> playbooks/wide-scan.md", joined)
            self.assertIn("manifest: rules/route-manifest.json is stale", joined)
            self.assertIn("still injects ungated orchestrator.md", joined)

    def test_live_agents_repo_passes_ci_lint(self) -> None:
        live_root = pathlib.Path(__file__).resolve().parent.parent
        self.assertEqual(lint_repo(live_root, check_host=False), [])

    def test_render_helpers_format(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp) / "sql.md"
            p.write_text(
                '---\nid: sql\ntrigger: glob\ndescription: "SQL."\nglobs: ["**/*.sql"]\nmax_tokens: 200\nharnesses: [agy, claude]\n---\n\n# SQL\nHi.\n',
                encoding="utf-8",
            )
            doc, errs = parse_rule_file(p)
            self.assertEqual(errs, [])
            assert doc is not None
            self.assertTrue(render_agy_rule(doc).startswith("---\ntrigger: glob\n"))
            self.assertTrue(render_claude_rule(doc).startswith('---\npaths:\n  - "**/*.sql"\n---\n\n# SQL\n'))


if __name__ == "__main__":
    unittest.main()
