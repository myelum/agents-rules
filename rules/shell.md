---
id: shell
trigger: glob
description: "Bash safety traps, global EXIT tmp, flock, set -e gotchas, shellcheck."
globs: ["**/*.sh", "**/*.bash"]
max_tokens: 200
harnesses: [agy, claude]
---

# Shell Scripts
>150L or structured data -> Python/Bun TS.
- Bash only (set -euo pipefail, no fish/zsh); functions + main "$@"; readonly UPPER_CASE; -h usage, bad flag exit 2; `script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"`.
- Arrays (no eval); `--` before paths; nullglob/find -print0; errors stderr.
- Global tmp (not local): `trap 'rm -rf -- "$tmp"' EXIT` runs after main; guard `rm -rf -- "${dir:?}"/*`.
- set -e ignored in if/&&/|| and `local x="$(cmd)"` (declare local first).
- Timers: `exec 9>"$lock_file"; flock -n 9 || exit 0`. Destructive: idempotent + --dry-run. Gate: shellcheck -x.
