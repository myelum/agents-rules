#!/usr/bin/env python3
"""Checks a plan's atom tables against crew roles: every Role exists, every Effort and model is one the role accepts.

Run before a plan is marked ready: `python3 ~/.agents/tools/plan-roles.py [--strict] plans/<file>.md`.
Exit 0 when every open atom fits, 1 when one does not (one line each), 2 on a usage error.

DeepSeek check (heuristic, playbooks/deepseek-briefs.md "Never send to DS"): an open atom whose Role or Route
cell names dshq, dshw or DeepSeek is scanned, row plus its `### <ATOM> — …` section, for Windows API,
data-safety and GPUI focus/keys/layout markers (MARKERS below; whole words, case-insensitive except
the all-caps Win32 terms). Sections under Decisions/Risks headings are skipped. Each hit prints
`WARN <ATOM>: …`; warnings keep exit 0 unless `--strict` is given (then 1).
`--self-test` runs the built-in samples.
"""

import json
import os
import pathlib
import re
import sys
import tempfile

_LOCAL_ROLES = pathlib.Path(__file__).resolve().parent.parent / "crew" / "roles.json"
ROLES_FILE = os.environ.get(
    "CREW_ROLES",
    str(_LOCAL_ROLES) if _LOCAL_ROLES.is_file() else os.path.expanduser("~/.config/crew/roles.json"),
)
# Rows run by the orchestrator or the owner have no agent role to check.
NOT_AGENTS = {"orchestrator", "owner", "me", "inline"}
# A named non-Claude model runs outside fleet (dshw, agyw, or a crew override), which checks its own efforts.
OTHER_VENDORS = re.compile(
    r"deepseek|dshw|dshq|qwen|gemini|antigravity|agyw|hydrogen|argon|sol|terra|luna|gpt|codex"
)
CLAUDE_TIERS = ("opus", "sonnet", "haiku", "fable")
DEEPSEEK = re.compile(r"\b(?:dshq|dshw|deepseek)\b", re.IGNORECASE)
# Words playbooks/deepseek-briefs.md keeps away from DeepSeek; all-caps Win32 terms match case-sensitively.
MARKERS = [
    *(
        (w, re.IGNORECASE)
        for w in (
            "cfg(windows)", "Win32", "windows-sys", "ConPTY", "AppContainer", "CreateProcess",
            "ReplaceFileW", "MoveFileExW", "Velopack", "windows.rs",
            "data-safety", "data safety", "copy/move", "delete", "atomic write", "rename",
            "undo", "overwrite", "focus", "keymap", "key binding", "layout",
        )
    ),
    *((w, 0) for w in ("HRESULT", "HANDLE", "ACL", "ACE", "SID")),
]
MARKER_RES = [
    (w, re.compile(rf"(?<![\w/-]){re.escape(w)}(?![\w/-])", flags)) for w, flags in MARKERS
]
ATOM_ID = re.compile(r"\b[A-Z][A-Za-z]*\d+[a-z0-9]*\b")
SKIPPED_SECTIONS = re.compile(r"decision|risk", re.IGNORECASE)


def cells(line):
    """Splits one markdown table row into stripped cells; returns [] for a non-row."""
    line = line.strip()
    if not line.startswith("|"):
        return []
    return [c.strip() for c in line.strip("|").split("|")]


def problems(role_cell, effort_cell, roles, aliases=None):
    """Returns the reasons one atom's role, model hint and effort do not fit roles.json (empty when they fit)."""
    text = role_cell.replace("`", "").replace("*", "").strip().lower()
    found = re.match(r"[a-z][a-z-]*", text)
    name = found.group(0) if found else ""
    hint = text[len(name) :]
    effort = effort_cell.replace("`", "").strip().lower()
    if not name or name in NOT_AGENTS or OTHER_VENDORS.fullmatch(name):
        return []
    if aliases and name in aliases:
        name = aliases[name]
    role = roles.get(name)
    if role is None:
        return [f"unknown role {name!r}"]
    if OTHER_VENDORS.search(hint):
        return []
    out = []
    claude = list(
        dict.fromkeys(
            e["model"] for e in role.get("pool", []) if e.get("vendor") == "claude"
        )
    )
    for tier in CLAUDE_TIERS:
        if tier in hint and tier not in claude:
            out.append(
                f"{name} does not run on {tier} (pool: {', '.join(claude) or 'no Claude model'})"
            )
    efforts = role.get("efforts") or []
    if effort and effort not in {"—", "-"} and efforts and effort not in efforts:
        out.append(f"{name} refuses effort {effort} (accepts {', '.join(efforts)})")
    return out


def check(path, roles, aliases=None):
    """Prints one line per misfit in the plan at `path`; returns the number of open atoms checked and misfits."""
    checked, bad, cols = 0, 0, None
    with open(path, encoding="utf-8") as f:
        for number, line in enumerate(f, 1):
            row = cells(line)
            if not row:
                cols = None
                continue
            if cols is None:
                heads = [h.lower() for h in row]
                role_col = next(
                    (i for i, h in enumerate(heads) if h.startswith("role")), None
                )
                if role_col is not None and "effort" in heads:
                    cols = (
                        role_col,
                        heads.index("effort"),
                        heads.index("status") if "status" in heads else None,
                    )
                continue
            if set("".join(row)) <= set("-: "):
                continue
            role_col, effort_col, status_col = cols
            if max(role_col, effort_col) >= len(row):
                continue
            if (
                status_col is not None
                and status_col < len(row)
                and row[status_col].lower().startswith("done")
            ):
                continue
            checked += 1
            for reason in problems(row[role_col], row[effort_col], roles, aliases):
                bad += 1
                print(f"{path}:{number}: {reason}")
    return checked, bad


def atom_sections(lines):
    """Maps atom id to the text of its `### <ATOM> — …` sections, skipping Decisions/Risks parts."""
    sections, current, skip = {}, [], False
    for line in lines:
        if line.startswith("## "):
            current, skip = [], bool(SKIPPED_SECTIONS.search(line))
        elif line.startswith("### "):
            current = [] if skip else ATOM_ID.findall(line[4:].split(" — ")[0])
            for atom in current:
                sections.setdefault(atom, [])
        for atom in current:
            sections[atom].append(line)
    return {atom: "".join(text) for atom, text in sections.items()}


def deepseek_rows(lines):
    """Yields (atom id, row text) for each open atom routed to DeepSeek in the plan's atom tables."""
    cols = None
    for line in lines:
        row = cells(line)
        if not row:
            cols = None
            continue
        if cols is None:
            heads = [h.lower() for h in row]
            route = [i for i, h in enumerate(heads) if h.startswith(("role", "route"))]
            status = heads.index("status") if "status" in heads else None
            cols = (route, status) if route and heads[0] in {"atom", "id", "#"} else ([], None)
            continue
        route, status = cols
        if not route or set("".join(row)) <= set("-: "):
            continue
        if status is not None and status < len(row) and row[status].lower().startswith("done"):
            continue
        if any(i < len(row) and DEEPSEEK.search(row[i]) for i in route):
            yield row[0].replace("`", "").replace("*", "").strip(), line


def deepseek_warnings(path):
    """Returns one WARN line per DeepSeek-routed open atom whose row or section names a never-DS marker."""
    with open(path, encoding="utf-8") as f:
        lines = f.readlines()
    sections = atom_sections(lines)
    out = []
    for atom, row in deepseek_rows(lines):
        text = row + sections.get(atom, "")
        found = [w for w, pattern in MARKER_RES if pattern.search(text)]
        if found:
            out.append(
                f"WARN {atom}: routed to DeepSeek but mentions {', '.join(found)}"
                " (playbooks/deepseek-briefs.md: never DS)"
            )
    return out


SAMPLE_HEAD = "## Atoms\n\n| Atom | Role | Effort | Status |\n| --- | --- | --- | --- |\n"
SAMPLES = (
    (
        SAMPLE_HEAD + "| U3 | api-builder (dshq) | high | ready |\n\n"
        "### U3 — Profile removal\n\nCall DeleteAppContainerProfile from the AppContainer helper.\n",
        ["AppContainer"],
    ),
    (
        SAMPLE_HEAD + "| P1 | api-builder (dshq) | high | ready |\n\n"
        "### P1 — Query parser\n\nParse `name:` and `depth:` tokens into a struct.\n\n"
        "## Risks\n\n### P1 — note\n\nA later delete of the old parser.\n",
        [],
    ),
)


def self_test():
    """Runs deepseek_warnings on the inline samples; returns 0 when every sample gives its expected markers."""
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        for n, (plan, expected) in enumerate(SAMPLES):
            path = os.path.join(tmp, f"sample{n}.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write(plan)
            got = deepseek_warnings(path)
            ok = (len(got) == 1 and all(m in got[0] for m in expected)) if expected else not got
            failed += not ok
            print(f"sample {n}: {'ok' if ok else 'FAIL'} {got}")
    return 1 if failed else 0


def main(argv):
    """Checks every plan named in `argv`; exit code 1 when any open atom misfits."""
    if "--self-test" in argv:
        return self_test()
    strict = "--strict" in argv
    argv = [a for a in argv if a != "--strict"]
    if not argv or argv[0] in {"-h", "--help"}:
        print(__doc__.strip(), file=sys.stderr)
        return 0 if argv else 2
    with open(ROLES_FILE, encoding="utf-8") as f:
        data = json.load(f)
    roles = data["roles"]
    aliases = data.get("aliases", {})
    total_checked, total_bad, total_warn = 0, 0, 0
    for path in argv:
        checked, bad = check(path, roles, aliases)
        total_checked += checked
        total_bad += bad
        for warning in deepseek_warnings(path):
            total_warn += 1
            print(f"{path}: {warning}")
    print(
        f"plan-roles: {total_checked} open atoms checked, {total_bad} misfits, "
        f"{total_warn} DeepSeek warnings",
        file=sys.stderr,
    )
    return 1 if total_bad or (strict and total_warn) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
