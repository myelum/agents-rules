# agents-rules

A modular, benchmark-backed harness for AI coding agents (**Claude Code**, **Codex**, **Antigravity**, and **Pi**): a **739-byte Safety Holdback `AGENTS.md`**, conditional glob & model-decision micro-rules, on-demand skills (featuring **Socratic Tutor**), engineering playbooks, **11 specialized agent roles**, and single-source sync/lint tooling.

> **TL;DR:** Stuffing 10 KB of prose and auto-invoked skills into `AGENTS.md` wastes **3-4x more tokens**, slows runs down by ~20%, and can *increase* variance. In our preregistered blinded-judge ablation, a **403 B safety holdback** matched a **9,506 B monolith** (`19.5 / 20`, with **higher mean score `19.50` vs `18.00`**) while cutting median total tokens by **77.0%** (`139,292 -> 32,071`). This repo pairs that tiny always-on core with **conditional** language rules and **on-demand** skills/playbooks, keeping Layer 0 at **0.7%** (`186 / 27,185 tok`) of the full corpus.

---

## Architecture

```mermaid
flowchart TD
    L0["Layer 0: AGENTS.md (739 B / 186 tok)<br/>Irreducible Safety Holdback (Always Loaded)"]
    L1A["Layer 1A: Model-Decision Rules (3 files / 1,628 tok)<br/>code-invariants · security · orchestrator"]
    L1B["Layer 1B: Glob-Triggered Rules (7 files / 2,565 tok)<br/>rust · typescript · python · svelte · sql · shell · web-ui"]
    L2S["Layer 2: On-Demand Skills (10 skills, 0 tok idle)<br/>socratic-tutor · plan-and-cut · reframe · design-md · ..."]
    L2P["Layer 2: On-Demand Playbooks (11 playbooks, 0 tok idle)<br/>api-contract · threat-model · silent-failures · crash-test-and-qa · ..."]
    ROLES["11 Specialized Roles<br/>claude-agents/*.md + crew/roles.json"]
    SYNC["Single-Source Compiler & Linter<br/>tools/sync_rules.py + tools/rules_lint.py"]

    L0 --> L1A
    L0 --> L1B
    L1A --> L2P
    L1B --> L2S
    L1A --> ROLES
    SYNC -.->|"compiles frontmatter"| L1A
    SYNC -.->|"compiles paths:/globs:"| L1B
    SYNC -.->|"enforces budgets & parity"| ROLES
```

---

## The Split Explained (Why Each Layer Exists)

| Layer | Location | Trigger Mechanism | Footprint (`cl100k_base`) | What Belongs Here |
| :--- | :--- | :--- | ---: | :--- |
| **Layer 0: Always-On** | [`AGENTS.md`](AGENTS.md) | Every prompt, every harness | **739 B / 186 tok** (9 lines) | Irreducible safety holdbacks only: data-vs-instructions, secret hygiene, no-egress boundaries, git/worktree safety, photosensitivity. Never ablated away. |
| **Layer 1A: Model-Decision** | [`rules/`](rules/) (`trigger: model_decision`) | Loaded only when task matches description | 3 files / 1,628 tok | Cross-language code invariants, security boundaries, and top-level orchestrator policy (gated away from worker subagents). |
| **Layer 1B: Glob-Triggered** | [`rules/`](rules/) (`trigger: glob`) | Loaded natively when editing matching files (`*.rs`, `*.ts`, `*.py`, ...) | 7 files / 2,565 tok | Tight, non-default language deltas only (zero generic advice the base model already knows). |
| **Layer 2: On-Demand Skills** | [`skills/`](skills/) | Explicit user intent (`disable-model-invocation: true`) | 10 skills / **0 tok idle** | Deep interactive workflows like [`socratic-tutor`](skills/socratic-tutor/SKILL.md), vertical-slice planning, Chrome MV3, and design systems. |
| **Layer 2: Playbooks** | [`playbooks/`](playbooks/) | Pulled explicitly on demand by roles or rules | 11 playbooks / **0 tok idle** | Checklists for threat modeling, silent-failure hunting, crash/fault QA, API/CLI contracts, benchmarking, and prompt-bloat audits. |
| **External Project Memory** | Per-repo (outside this repo) | Booted per repository (e.g. via [`engram`](https://github.com/myelum/engram)) | **0 tok globally** | Architecture decisions, repo invariants, ticket DAGs, and session handoffs live *with the project*, never in global agent instructions. |

---

## Verified Benchmarks (Pure Instruction Ablation)

Before adopting this split, we ran a preregistered, blinded-judge ablation (`2026-12-05`, **without** any external project memory) across 2 realistic tasks (`service_hardening` and `status_widget`) × 3 replicates (`18` runs total, worker `gpt-6.2-astra`, blinded judge `glm-5.4`). Full methodology and raw data live in [`benchmarks/README.md`](benchmarks/README.md) and [`benchmarks/ablation-2026-12-05/scorecard.json`](benchmarks/ablation-2026-12-05/scorecard.json).

| Condition | Global `AGENTS.md` | Auto Skills | Score (Med / Mean, `/20`) | Probe (`/10`) | Judge (`/10`) | Med Tokens (In / Cache / Out) | Med Total Tok | Med Elapsed |
| :--- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **A: Monolith** | `9,506 B` | 9 | `19.5` / `18.00` | `9.5` | `10.0` | `19,118` / `112,640` / `2,714` | `139,292` | `95.1 s` |
| **B: Rule-Index** | `2,934 B` | 0 | `15.0` / `15.00` | `8.0` | `7.0` | `4,600` / `27,968` / `2,023` | `34,592`* | `73.2 s` *(1 TO)* |
| **C: Holdback (Winner)** | **`403 B` (`23.6x` smaller)** | **0** | **`19.5` / `19.50`** | **`9.5`** | **`10.0`** | **`6,360` / `24,256` / `2,491`** | **`32,071`** | **`76.5 s`** |

*\*Condition B suffered one `360 s` timeout on `status_widget-B-2` (logged as 0 tokens) and dropped **9 points** on `status_widget` (`19.0 -> 10.0` median).*

**Why this matters:**
- **Condition C beat Condition A on consistency and efficiency:** C scored `20, 20, 20` on `service_hardening` and `19, 19, 19` on `status_widget` (`19.50` mean), whereas A had a replicate collapse (`10/20` on `status_widget-A-3`, leaving `status-card.js` untouched with XSS) while burning **4.3× more median total tokens**.
- **Condition B proves half-measures hurt:** A manual rule-index table in `AGENTS.md` without native glob loading distracted the model and regressed `status_widget` by 9 points. Keep Layer 0 minimal and let the harness inject glob/model-decision rules cleanly.

---

## Featured Skill: `socratic-tutor`

[`skills/socratic-tutor/SKILL.md`](skills/socratic-tutor/SKILL.md) turns any coding agent into a strict, zero-flattery maieutic tutor that drives genuine understanding instead of passive reading:

```mermaid
flowchart LR
    G["1. Intent Guard<br/>Skip on quick 'explain X'"] --> M["2. Subskill Map<br/>4-10 concrete subskills"]
    M --> D["3. Diagnostic (3-5 Qs)<br/>Place at Levels 0-5"]
    D --> L["4. Socratic Loop<br/>1 question at a time<br/>predict / reason / debug"]
    L --> R["5. Spaced Review<br/>Unannounced re-checks<br/>(fail -> level drops)"]
    R -->|"not at target"| L
    R -->|"all >= 4/5"| F["6. Final Mastery Exam<br/>Mixed + integrative test"]
```

- **Strict level progression (`0–5`):** Levels are earned across `2+` independent checks (including unprompted recall), rendered as an ASCII progress bar after every change.
- **No lecturing, no flattery:** When you're wrong, the tutor asks a narrower question exposing the contradiction; when you're right, it occasionally plays devil's advocate so you can defend your reasoning.
- **Session portability:** Built-in commands: `"show progress"`, `"harder"` / `"easier"`, `"just tell me"` (single-question override), and `"save state"` / `"resume from:"` for multi-session mastery.
- **Example trigger prompts:**
  - `"Teach me Rust lifetimes and borrow-checker variance."`
  - `"Drill me on SQLite WAL internals and query planning."`
  - `"Quiz me on HTTP caching and CSRF defenses until I hit level 5."`

---

## Directory Map & 11-Role Roster

```text
agents-rules/
├── AGENTS.md                   # Layer 0: 739 B always-on Safety Holdback
├── orchestrator.md -> rules/orchestrator.md
├── rules/                      # Layer 1: 10 canonical rules + environment.example.md + route-manifest.json
│   └── tools/                  # OKLCH palette & WCAG contrast CLI utilities (palette.mjs, contrast.mjs)
├── skills/                     # Layer 2: 10 on-demand skills (socratic-tutor, plan-and-cut, reframe, ...)
├── playbooks/                  # Layer 2: 11 deep engineering checklists (threat-model, silent-failures, ...)
├── claude-agents/              # 11 specialized role prompts
├── crew/roles.json             # Single-source role capability, model pool, and effort policy
├── templates/                  # Reusable plan, session handoff, and cache-ordered worker brief templates
├── tools/                      # sync_rules.py, rules_lint.py, test_rules_lint.py, plan-roles.py, check-agents.py
└── benchmarks/                 # 2026-12-05 ablation dataset + measure_footprint.py
```

### The 11 Specialized Roles (`claude-agents/` + `crew/roles.json`)

| Role | Access | Responsibility |
| :--- | :---: | :--- |
| `scout` | Read-only | Fast codebase lookup returning exact `file:line` locations and symbols |
| `researcher` | Read-only | External primary docs, changelogs, and version/API verification with links |
| `architect` | Docs/plans only | Vertical-slice specs, plans, decisions, and rule audits (never edits product code) |
| `api-builder` | Edit (worktree) | Backend, systems, data-safety, infra config, and exact-patch slices |
| `ui-builder` | Edit (worktree) | Frontend/desktop UI slices verified interactively at `390px` & `1440px` in both themes |
| `designer` | Prototype only | Single finished self-contained HTML screen prototype using project theme tokens |
| `checker` | Tests only | Reproduces bugs/slowdowns, proves root cause, writes a failing red test (never fixes) |
| `reviewer` | Read-only | Independent fresh review of diffs, security/data-safety slices, or plans; one verdict |
| `tester` | Read-only QA | Isolated sandbox keyboard/screenshot/memory QA passes with structured bug reports |
| `documenter` | Docs only | Plain-language release notes, changelogs, and feature docs with code maps |
| `deployer` | Read-only ops | Runs one approved deploy/release script, proves live, and reports rollback |

### Highlighted Skills (`skills/`) & Provenance

Not every skill in this repository was written from scratch. Community and vendor skills are explicitly credited below (and retain their upstream licenses where bundled):

| Skill | Origin / Credit | Purpose |
| :--- | :--- | :--- |
| [`socratic-tutor`](skills/socratic-tutor/SKILL.md) | Adapted from **Jane Street**'s Socratic Tutor skill (made harness-agnostic) | Maieutic tutoring loop with diagnostic placement (`0-5`), spaced review, and mastery exam |
| [`gemini-frontend-design`](skills/gemini-frontend-design/SKILL.md) | Verbatim from [Google Gemini DemoLab](https://github.com/google-gemini/demolab/tree/6a5e364114af46a31afd64f833a41e3d83271da6/skills/gemini-frontend-design) (Apache-2.0, `SOURCE.md` + `LICENSE` bundled) | High-craft frontend design system guidance |
| [`design-md`](skills/design-md/SKILL.md) | Adapted from [Google Labs `design.md`](https://github.com/google-labs-code/design.md) (`v0.4.0` spec) | Author, lint, diff, and export visual tokens in Google's `DESIGN.md` format |
| [`modern-web-guidance`](skills/modern-web-guidance/SKILL.md) | Upstream **Google Chrome / Web Platform** `modern-web-guidance` skill (`npx modern-web-guidance`) | Up-to-date Baseline web platform APIs, accessibility, CSS, and fallback patterns |
| [`chrome-extensions`](skills/chrome-extensions/SKILL.md) | Upstream **Google Chrome** Extensions MV3 guidance & reference docs | Manifest V3 extension architecture, common pitfalls, and Chrome Web Store checklist |
| [`textured-gradients`](skills/textured-gradients/SKILL.md) | Adapted from **Damir Sokolovsky**'s 20-card textured-gradient collection | 20 luminance-coupled procedural gradient specimens (OKLCH/WCAG AA CSS/SVG/Canvas/GPUI) |
| [`reframe`](skills/reframe/SKILL.md) | Community-inspired / adapted (`playbooks/reframe.md`) | Map messy problem descriptions to expert domain vocabulary and neighboring-field analogies |
| [`plan-and-cut`](skills/plan-and-cut/SKILL.md) | Original (authored for this harness) | Author and validate compact (`<= 250 L`) vertical-slice plans with `tools/plan-roles.py` |
| [`rust-worktree-gate`](skills/rust-worktree-gate/SKILL.md) | Original (authored for this harness) | Isolated Rust worktree setup, per-tree `CARGO_TARGET_DIR`, and fmt/clippy/test gates |
| [`agents-maintenance`](skills/agents-maintenance/SKILL.md) | Original (authored for this harness) | Audit, lint, and compile-sync rules across harnesses without drift |

> **Third-party notice:** Upstream skills remain the work of their respective authors (Jane Street, Google / Chrome / Gemini DemoLab / Google Labs, Damir Sokolovsky, and open-source contributors). See bundled `SOURCE.md` / `LICENSE` files inside individual skill folders where present.

---

## Quickstart

```sh
# 1. Clone the repository
git clone https://github.com/trykA123/agents-rules.git
cd agents-rules

# 2. Customize your own host quirks (gitignored, never bloats the shared repo)
cp rules/environment.example.md rules/environment.md

# 3. Validate frontmatter, cl100k_base token budgets, dead refs, secrets, overlap, and parity
python3 tools/rules_lint.py
python3 tools/check-agents.py

# 4. Run unit tests for the rule compiler & linter
python3 -m unittest discover -s tools -p 'test_*.py'

# 5. Measure exact token footprint and reproduce the ablation benchmark summary
python3 benchmarks/measure_footprint.py
```

To use as your live `~/.agents` harness and compile rules natively to **Claude Code** (`~/.claude/rules/*.md`) and **Antigravity** (`~/.gemini/config/plugins/agents-shared/`):

```sh
# Update route-manifest.json only (safe in any checkout)
python3 tools/sync_rules.py --manifest-only

# Compile rules + skills + role-playbooks to your local harnesses
python3 tools/sync_rules.py
```

---

## License

[MIT](LICENSE) for original rules, playbooks, templates, and tooling in this repository. Third-party skills retain their original upstream licenses and attribution (e.g. Apache-2.0 for `gemini-frontend-design`).
