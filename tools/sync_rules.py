#!/usr/bin/env python3
"""Single-source multi-harness rule compiler for ~/.agents.

Reads canonical YAML frontmatter from ~/.agents/rules/*.md and compiles:
  1. Antigravity plugin (~/.gemini/config/plugins/agents-shared/{rules,skills,plugin.json})
  2. Claude Code glob rules (~/.claude/rules/*.md with native `paths:` frontmatter)
  3. ELR v2 route manifest (~/.agents/rules/route-manifest.json)
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import pathlib
import re
import shutil
import subprocess
import sys
from typing import Any

HOME = pathlib.Path.home()
AGENTS_ROOT = pathlib.Path(__file__).resolve().parent.parent
PLUGIN_ROOT = HOME / ".gemini" / "config" / "plugins" / "agents-shared"
CLAUDE_RULES_DIR = HOME / ".claude" / "rules"
VALID_TRIGGERS = frozenset({"model_decision", "glob"})
VALID_HARNESSES = frozenset({"agy", "claude", "pi", "codex"})


@dataclass(frozen=True, slots=True)
class RuleDoc:
    """Parsed canonical rule document with frontmatter metadata and body."""

    path: pathlib.Path
    rule_id: str
    trigger: str
    description: str
    globs: tuple[str, ...]
    max_tokens: int
    harnesses: tuple[str, ...]
    body: str


def _parse_yaml_scalar_or_list(raw: str) -> Any:
    """Parse a simple YAML scalar or inline JSON-style list without external deps."""
    val = raw.strip()
    if not val:
        return ""
    if val.startswith("[") and val.endswith("]"):
        inner = val[1:-1].strip()
        if not inner:
            return []
        try:
            parsed = json.loads(val)
            if isinstance(parsed, list):
                return [str(x).strip() for x in parsed]
        except json.JSONDecodeError:
            pass
        return [item.strip().strip('"').strip("'") for item in inner.split(",") if item.strip()]
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        return val[1:-1]
    if re.fullmatch(r"-?\d+", val):
        return int(val)
    return val


def split_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Split leading YAML frontmatter (`--- ... ---`) from markdown body."""
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    raw_meta = text[4:end]
    body = text[end + 5 :].lstrip("\n")
    meta: dict[str, Any] = {}
    for line in raw_meta.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" in line and not line.startswith(" "):
            key, raw_val = line.split(":", 1)
            meta[key.strip()] = _parse_yaml_scalar_or_list(raw_val)
    return meta, body


def parse_rule_file(path: pathlib.Path) -> tuple[RuleDoc | None, list[str]]:
    """Parse and validate a canonical ~/.agents/rules/*.md file."""
    errors: list[str] = []
    meta, body = split_frontmatter(path.read_text(encoding="utf-8"))
    if not meta:
        return None, [f"frontmatter: {path.name} missing canonical YAML header"]

    required = ("id", "trigger", "description", "globs", "max_tokens", "harnesses")
    missing = [k for k in required if k not in meta]
    if missing:
        return None, [f"frontmatter: {path.name} missing keys {', '.join(missing)}"]

    rule_id = str(meta["id"]).strip()
    if rule_id != path.stem:
        errors.append(f"frontmatter: {path.name} id={rule_id!r} != stem {path.stem!r}")

    trigger = str(meta["trigger"]).strip()
    if trigger not in VALID_TRIGGERS:
        errors.append(f"frontmatter: {path.name} invalid trigger {trigger!r}")

    desc = str(meta["description"]).strip()
    if not desc:
        errors.append(f"frontmatter: {path.name} empty description")

    globs_raw = meta["globs"]
    if not isinstance(globs_raw, list):
        errors.append(f"frontmatter: {path.name} globs must be a list")
        globs: tuple[str, ...] = ()
    else:
        globs = tuple(str(g).strip() for g in globs_raw if str(g).strip())
    if trigger == "glob" and not globs:
        errors.append(f"frontmatter: {path.name} trigger=glob requires non-empty globs")
    if trigger == "model_decision" and globs:
        errors.append(f"frontmatter: {path.name} trigger=model_decision must have empty globs")

    max_tok_raw = meta["max_tokens"]
    if not isinstance(max_tok_raw, int) or isinstance(max_tok_raw, bool) or max_tok_raw <= 0:
        errors.append(f"frontmatter: {path.name} max_tokens must be positive int")
        max_tokens = 0
    else:
        max_tokens = max_tok_raw

    harnesses_raw = meta["harnesses"]
    if not isinstance(harnesses_raw, list) or not harnesses_raw:
        errors.append(f"frontmatter: {path.name} harnesses must be non-empty list")
        harnesses: tuple[str, ...] = ()
    else:
        harnesses = tuple(str(h).strip() for h in harnesses_raw if str(h).strip())
        bad_h = sorted(set(harnesses) - VALID_HARNESSES)
        if bad_h:
            errors.append(f"frontmatter: {path.name} unknown harnesses {bad_h}")

    if errors:
        return None, errors
    return (
        RuleDoc(
            path=path,
            rule_id=rule_id,
            trigger=trigger,
            description=desc,
            globs=globs,
            max_tokens=max_tokens,
            harnesses=harnesses,
            body=body,
        ),
        [],
    )


def count_tokens_batch(texts: list[str]) -> list[int]:
    """Count exact cl100k_base tokens for a batch of texts using tiktoken (direct or via uv)."""
    if not texts:
        return []
    try:
        import tiktoken  # type: ignore[import-not-found]

        enc = tiktoken.get_encoding("cl100k_base")
        return [len(enc.encode(t)) for t in texts]
    except ImportError:
        pass

    uv = shutil.which("uv")
    if uv:
        helper = (
            "import json, sys, tiktoken; "
            "enc = tiktoken.get_encoding('cl100k_base'); "
            "items = json.load(sys.stdin); "
            "print(json.dumps([len(enc.encode(x)) for x in items]))"
        )
        payload = json.dumps(texts)
        for extra in (["--offline"], []):
            proc = subprocess.run(
                [uv, "run", *extra, "--with", "tiktoken", "python3", "-c", helper],
                input=payload,
                capture_output=True,
                text=True,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                try:
                    counts = json.loads(proc.stdout)
                    if isinstance(counts, list) and len(counts) == len(texts):
                        return [int(c) for c in counts]
                except json.JSONDecodeError:
                    pass
    raise RuntimeError("tiktoken (cl100k_base) unavailable; install tiktoken or run via `uv run --with tiktoken`")


def yaml_quote(s: str) -> str:
    """Safely double-quote a single-line YAML string."""
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ").strip() + '"'


def render_agy_rule(doc: RuleDoc) -> str:
    """Compile a canonical RuleDoc to Antigravity plugin rule markdown (single frontmatter)."""
    if doc.trigger == "glob":
        fm = (
            "---\n"
            "trigger: glob\n"
            f"globs: {yaml_quote(', '.join(doc.globs))}\n"
            f"description: {yaml_quote(doc.description)}\n"
            "---\n\n"
        )
    else:
        fm = (
            "---\n"
            "trigger: model_decision\n"
            f"description: {yaml_quote(doc.description)}\n"
            "---\n\n"
        )
    return fm + doc.body


def render_claude_rule(doc: RuleDoc) -> str:
    """Compile a glob RuleDoc to Claude Code ~/.claude/rules/<id>.md (`paths:` frontmatter)."""
    path_lines = "\n".join(f"  - {yaml_quote(g)}" for g in doc.globs)
    fm = f"---\npaths:\n{path_lines}\n---\n\n"
    return fm + doc.body


def load_rules(agents_root: pathlib.Path) -> list[RuleDoc]:
    """Load and validate all canonical rules under `<agents_root>/rules/*.md`."""
    docs: list[RuleDoc] = []
    all_errors: list[str] = []
    for src in sorted((agents_root / "rules").glob("*.md")):
        if ".bak" in src.name or src.name.endswith(".example.md"):
            continue
        doc, errs = parse_rule_file(src)
        if errs:
            all_errors.extend(errs)
        elif doc is not None:
            docs.append(doc)
    if all_errors:
        raise ValueError("\n".join(all_errors))
    return docs


def _playbook_meta(path: pathlib.Path) -> tuple[str, str]:
    """Extract heading title and first non-empty summary line from a playbook."""
    title = path.stem
    summary = ""
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("# "):
            title = s[2:].strip()
            continue
        if not s.startswith("#"):
            summary = s
            break
    return title, summary


def build_route_manifest(agents_root: pathlib.Path, docs: list[RuleDoc] | None = None) -> dict[str, Any]:
    """Build deterministic ELR v2 route-manifest.json payload with exact cl100k_base counts."""
    docs = load_rules(agents_root) if docs is None else docs
    agents_text = (agents_root / "AGENTS.md").read_text(encoding="utf-8")
    playbooks = sorted(p for p in (agents_root / "playbooks").glob("*.md") if ".bak" not in p.name)
    playbook_texts = [p.read_text(encoding="utf-8") for p in playbooks]

    batch = [agents_text, *[d.body for d in docs], *playbook_texts]
    counts = count_tokens_batch(batch)
    agents_tok = counts[0]
    rule_toks = counts[1 : 1 + len(docs)]
    pb_toks = counts[1 + len(docs) :]

    rules_out = [
        {
            "description": d.description,
            "file": f"rules/{d.path.name}",
            "globs": list(d.globs),
            "harnesses": list(d.harnesses),
            "id": d.rule_id,
            "layer": "L1A" if d.trigger == "model_decision" else "L1B",
            "maxTokens": d.max_tokens,
            "tokens": tok,
            "trigger": d.trigger,
        }
        for d, tok in zip(docs, rule_toks, strict=True)
    ]
    playbooks_out = []
    for p, tok in zip(playbooks, pb_toks, strict=True):
        title, summary = _playbook_meta(p)
        playbooks_out.append(
            {
                "file": f"playbooks/{p.name}",
                "id": p.stem,
                "layer": "L2",
                "summary": summary,
                "title": title,
                "tokens": tok,
            }
        )

    return {
        "layer0": {
            "bytes": len(agents_text.encode("utf-8")),
            "file": "AGENTS.md",
            "tokens": agents_tok,
        },
        "playbooks": playbooks_out,
        "rules": rules_out,
        "schemaVersion": 1,
    }


def _sync_role_playbooks(agents_root: pathlib.Path, skills_dir: pathlib.Path) -> list[str]:
    """Sync ~/.agents/claude-agents/*.md into Antigravity skills/role-playbooks (1x quota)."""
    playbooks_dir = skills_dir / "role-playbooks"
    refs_dir = playbooks_dir / "references"
    if playbooks_dir.exists():
        shutil.rmtree(playbooks_dir)
    refs_dir.mkdir(parents=True, exist_ok=True)
    migrated: list[str] = []
    index_rows: list[str] = []
    for src in sorted((agents_root / "claude-agents").glob("*.md")):
        if ".bak" in src.name:
            continue
        meta, body = split_frontmatter(src.read_text(encoding="utf-8"))
        name = str(meta.get("name") or src.stem)
        desc = str(meta.get("description") or f"Shared {name} role playbook from ~/.agents.")
        (refs_dir / f"{name}.md").write_text(f"# Role: {name}\n\n{body.lstrip()}", encoding="utf-8")
        migrated.append(name)
        index_rows.append(f"- `{name}` (`references/{name}.md`): {desc}")
    skill_md = (
        "---\n"
        "name: role-playbooks\n"
        "description: Shared engineering role playbooks (api-builder, ui-builder, reviewer, scout, architect, tester, etc.) for default Agent and built-in self/research subagents at 1x quota.\n"
        "---\n\n"
        "# Role Playbooks (1x Quota Mode)\n\n"
        "Custom plugin Agents (`agents/*.md`, `--agent`) trigger a 4x quota multiplier in Antigravity.\n"
        "Use only the default Agent and built-in subagents (`self`, `research`, `browser`), and read\n"
        "the matching role playbook under `references/` when acting in or briefing that role:\n\n"
        + "\n".join(index_rows)
        + "\n"
    )
    (playbooks_dir / "SKILL.md").write_text(skill_md, encoding="utf-8")
    return migrated


def _sync_skills(agents_root: pathlib.Path, skills_dir: pathlib.Path) -> list[str]:
    """Sync ~/.agents/skills/* into Antigravity plugin skills/ and prune stale dirs."""
    src_root = agents_root / "skills"
    migrated: list[str] = []
    keep: set[str] = set()
    if src_root.is_dir():
        for skill_dir in sorted(p for p in src_root.iterdir() if p.is_dir() and (p / "SKILL.md").is_file()):
            dest = skills_dir / skill_dir.name
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(skill_dir, dest)
            migrated.append(skill_dir.name)
            keep.add(skill_dir.name)
    for existing in list(skills_dir.iterdir()):
        if existing.name not in keep:
            if existing.is_dir():
                shutil.rmtree(existing)
            else:
                existing.unlink()
    return migrated


def sync_all(
    agents_root: pathlib.Path = AGENTS_ROOT,
    plugin_root: pathlib.Path = PLUGIN_ROOT,
    claude_rules_dir: pathlib.Path = CLAUDE_RULES_DIR,
    *,
    write_manifest: bool = True,
) -> dict[str, Any]:
    """Compile all 3 targets from canonical ~/.agents/rules/*.md frontmatter."""
    docs = load_rules(agents_root)

    # 1. Antigravity plugin (prune custom agents/ for 1x quota)
    agents_dir = plugin_root / "agents"
    rules_dir = plugin_root / "rules"
    skills_dir = plugin_root / "skills"
    if agents_dir.exists():
        shutil.rmtree(agents_dir)
    rules_dir.mkdir(parents=True, exist_ok=True)
    skills_dir.mkdir(parents=True, exist_ok=True)

    plugin_meta = {
        "name": "agents-shared",
        "displayName": "Shared Rules & Skills",
        "version": "2.0.0",
        "description": "Shared engineering rules and skills compiled from ~/.agents canonical frontmatter (0 custom agents — 1x quota).",
    }
    (plugin_root / "plugin.json").write_text(json.dumps(plugin_meta, indent=2) + "\n", encoding="utf-8")

    agy_synced: list[str] = []
    agy_keep: set[str] = set()
    for doc in docs:
        if "agy" not in doc.harnesses:
            continue
        rendered = render_agy_rule(doc)
        (rules_dir / doc.path.name).write_text(rendered, encoding="utf-8")
        agy_synced.append(doc.path.name)
        agy_keep.add(doc.path.name)
    for existing in rules_dir.glob("*.md"):
        if existing.name not in agy_keep:
            existing.unlink()

    synced_skills = _sync_skills(agents_root, skills_dir)
    synced_roles = _sync_role_playbooks(agents_root, skills_dir)

    # 2. Claude Code glob rules (~/.claude/rules/*.md with native paths: frontmatter)
    claude_rules_dir.mkdir(parents=True, exist_ok=True)
    claude_synced: list[str] = []
    claude_keep: set[str] = set()
    for doc in docs:
        if doc.trigger == "glob" and "claude" in doc.harnesses:
            (claude_rules_dir / doc.path.name).write_text(render_claude_rule(doc), encoding="utf-8")
            claude_synced.append(doc.path.name)
            claude_keep.add(doc.path.name)
    for existing in claude_rules_dir.glob("*.md"):
        if existing.name not in claude_keep:
            existing.unlink()

    # 3. ELR v2 route-manifest.json
    manifest_path = agents_root / "rules" / "route-manifest.json"
    manifest_written = False
    if write_manifest:
        manifest = build_route_manifest(agents_root, docs)
        encoded = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
        if not manifest_path.is_file() or manifest_path.read_text(encoding="utf-8") != encoded:
            manifest_path.write_text(encoded, encoding="utf-8")
            manifest_written = True

    return {
        "agy_rules": agy_synced,
        "claude_rules": claude_synced,
        "skills": synced_skills,
        "role_playbooks": synced_roles,
        "manifest_written": manifest_written,
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for compiling rules to Antigravity, Claude Code, and route-manifest.json."""
    args = sys.argv[1:] if argv is None else argv
    if "--manifest-only" in args:
        docs = load_rules(AGENTS_ROOT)
        manifest = build_route_manifest(AGENTS_ROOT, docs)
        manifest_path = AGENTS_ROOT / "rules" / "route-manifest.json"
        encoded = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
        changed = not manifest_path.is_file() or manifest_path.read_text(encoding="utf-8") != encoded
        if changed:
            manifest_path.write_text(encoded, encoding="utf-8")
        print(f"Manifest updated: {changed} ({len(manifest['rules'])} rules, {len(manifest['playbooks'])} playbooks)")
        return 0
    write_manifest = "--no-manifest" not in args
    res = sync_all(write_manifest=write_manifest)
    print(f"AGY rules ({len(res['agy_rules'])}): {', '.join(res['agy_rules'])}")
    print(f"Claude glob rules ({len(res['claude_rules'])}): {', '.join(res['claude_rules'])}")
    print(f"Skills ({len(res['skills'])}): {', '.join(res['skills'])}")
    print(f"Role playbooks ({len(res['role_playbooks'])}): {', '.join(res['role_playbooks'])}")
    print(f"Manifest updated: {res['manifest_written']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
