---
disable-model-invocation: true
name: design-md
description: Read, create, update, validate, compare, or export DESIGN.md files using Google's design-system format. Use when a project has a DESIGN.md or when asked to document visual design tokens and their rationale.
metadata:
  upstream: https://github.com/google-labs-code/design.md
  cli-version: "0.4.0"
---

# DESIGN.md

`DESIGN.md` records a project's visual identity as machine-readable YAML tokens and Markdown rationale. This skill adapts the upstream specification; it does not prescribe a visual style.

1. Read the project's existing `DESIGN.md` and design tokens before changing the UI. Reuse its token names and values. If the documentation disagrees with the implementation, flag the mismatch instead of silently inventing or changing values.
2. Create or edit `DESIGN.md` only when the task calls for documenting or changing the design system. Put exact values in YAML and explain intent, usage, and exceptions in prose. Preserve project-specific sections. Use `{colors.primary}`-style references for shared tokens instead of repeating values.
3. Consult the CLI's `spec` command for the schema supported by the pinned release. The [upstream specification](https://github.com/google-labs-code/design.md/blob/db977b3c1d1f309269f43d5d17ae828d54bd6ae3/docs/spec.md) provides further context. Follow the project's own design and accessibility rules as well.
4. After changing `DESIGN.md`, run `lint` and resolve errors. Review warnings, especially low color contrast and missing token definitions. Use `diff` when a baseline exists; export only when the task requests it.

```sh
npm exec --ignore-scripts --yes --package=@google/design.md@0.4.0 -- designmd spec
npm exec --ignore-scripts --yes --package=@google/design.md@0.4.0 -- designmd lint DESIGN.md
npm exec --ignore-scripts --yes --package=@google/design.md@0.4.0 -- designmd diff DESIGN-before.md DESIGN.md
npm exec --ignore-scripts --yes --package=@google/design.md@0.4.0 -- designmd export --format dtcg DESIGN.md
```

These commands do not add a project dependency. If the CLI is unavailable, review the document against the spec and report that lint was not run.
