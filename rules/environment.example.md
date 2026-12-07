---
id: environment
trigger: model_decision
description: "Host OS, shell, local paths, and machine-specific quirks (copy to local environment.md)."
globs: []
max_tokens: 250
harnesses: [agy, claude]
---

# Host Environment (Template)
Copy this template to `environment.md` in this directory (gitignored) and record only non-obvious local traps:
- **Shell:** e.g. login shell is `zsh` (quote globs like `**/*.rs`, avoid bash-only `shopt` outside `bash -c`).
- **Tools installed:** e.g. `rg`, `fd`, `jq`, `uv`, `bun`, `cargo-nextest`, `shellcheck`.
- **Browser / headless QA:** e.g. Playwright bundled Chromium (`~/.cache/ms-playwright`); wait 5s on cold profile.
- **Worktrees & ports:** e.g. create worker trees under `~/.worktrees/<name>` and reserve local ports `41000-41099`.
- **Check loop:** redirect verbose build/test logs to a temp file and inspect only the last 40 lines + exit code.
