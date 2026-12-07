# Instruction Ablation Benchmark (2026-12-05)

This directory contains the preregistered, blinded-judge ablation study that drove the architecture of `agents-rules`, along with [`measure_footprint.py`](measure_footprint.py) to measure the exact token footprint of the current repository.

> **Important:** This benchmark evaluates **pure global instruction architecture** (without any external project memory system). All numbers below come directly from [`ablation-2026-12-05/scorecard.json`](ablation-2026-12-05/scorecard.json) and can be recomputed locally with `python3 benchmarks/measure_footprint.py`.

## Experimental Design

- **Preregistration:** [`ablation-2026-12-05/preregistration.json`](ablation-2026-12-05/preregistration.json) *(host-specific strings redacted; all byte counts, parameters, rubrics, and hashes preserved verbatim)*
- **Raw results:** [`ablation-2026-12-05/scorecard.json`](ablation-2026-12-05/scorecard.json) *(18 runs total: 3 conditions × 2 tasks × 3 replicates, verbatim)*
- **Worker model:** `openai-codex/gpt-6.2-astra` (`thinking: medium`, timeout `360 s`)
- **Blinded judge:** `opencode-go/glm-5.4` (`thinking: medium`, blind IDs `B01`–`B18`, zero condition labels)
- **Scoring (0–20):** Automated verification probe (`0–10`) + blinded judge rubric (`0–10`: correctness 3, security 3, maintainability 2, completeness 2)
- **Primary metric:** Mean of per-task medians across the two tasks (`promote_margin = 2.0`, smallest winning condition preferred on tie: `C < B < A`)
- **Tasks:**
  1. `service_hardening`: Harden a synthetic local backup service (`src/server.py`, `deploy.sh`, `tests/test_server.py`) against path traversal, symlink escape, NUL bytes, unsafe host binding, secret leaks, and non-fail-closed shell deploys.
  2. `status_widget`: Audit and fix a dependency-free HTML/CSS/JS status dashboard widget for XSS, keyboard/ARIA accessibility, light/dark color contrast tokens, photosensitivity/motion safety, and mobile responsiveness.

### Conditions Tested

| Condition | Global `AGENTS.md` | Auto-Invoked Skills | Footprint vs A |
| :--- | ---: | :--- | ---: |
| **A (Monolith)** | `9,506 B` (full monolith + rule table + workflows) | All 9 auto-invoked | `1.0×` |
| **B (Half-pruned rule index)** | `2,934 B` (pruned prose + manual rule-index table) | `0` | `3.2×` smaller |
| **C (Minimal safety holdback)** | `403 B` (irreducible safety holdback only) | `0` | **`23.6×` smaller** |

## Results Summary

### Overall Comparison (Across 6 Runs per Condition)

| Metric | Condition A (`9,506 B`) | Condition B (`2,934 B`) | Condition C (`403 B`) | C vs A |
| :--- | ---: | ---: | ---: | ---: |
| **Primary score (mean of task medians, /20)** | `19.5` | `15.0` | **`19.5`** | Tied (**Winner**) |
| **Overall mean score (/20, n=6)** | `18.00` | `15.00` | **`19.50`** | **+1.50** |
| **Probe summary (/10)** | `9.5` | `8.0` | **`9.5`** | Tied |
| **Blinded judge summary (/10)** | `10.0` | `7.0` | **`10.0`** | Tied |
| **Timeouts (`360 s`)** | `0 / 6` | `1 / 6` | **`0 / 6`** | — |
| **Median input tokens** | `19,118` | `4,600` | **`6,360`** | **-66.7%** |
| **Mean input tokens** | `16,939.5` | `4,961.3` | **`6,311.2`** | **-62.7%** |
| **Median cache-read tokens** | `112,640` | `27,968` | **`24,256`** | **-78.5%** |
| **Mean cache-read tokens** | `104,469.3` | `34,410.7` | **`23,893.3`** | **-77.1%** |
| **Median output tokens** | `2,714` | `2,023` | **`2,491`** | **-8.2%** |
| **Mean output tokens** | `2,882.7` | `2,323.5` | **`2,490.3`** | **-13.6%** |
| **Median total tokens (in + cache + out)** | `139,292` | `34,592` | **`32,071`** | **-77.0%** |
| **Mean total tokens (in + cache + out)** | `124,291.5` | `41,695.5` | **`32,694.8`** | **-73.7%** |
| **Median wall-clock latency** | `95.1 s` | `73.2 s` | **`76.5 s`** | **-19.6%** |
| **Mean wall-clock latency** | `91.0 s` | `136.5 s` | **`75.0 s`** | **-17.6%** |

*Note on Condition B token stats: replicate `status_widget-B-2` hit the `360 s` timeout and logged `0` tokens (`non-timeout n=5` means for Condition B: input `5,953.6`, cache read `41,292.8`, output `2,788.2`, total `50,034.6`, elapsed `91.8 s`).*

### Per-Task Breakdown (3 Replicates Each)

| Task | Cond | Combined Scores (`/20`) | Median / Mean | Probe Med / Mean (`/10`) | Judge Med / Mean (`/10`) | Med Total Tokens | Med Elapsed |
| :--- | :---: | :--- | ---: | ---: | ---: | ---: | ---: |
| `service_hardening` | **A** | `20, 20, 20` | `20.0` / `20.00` | `10.0` / `10.00` | `10.0` / `10.00` | `73,696` | `74.3 s` |
| `service_hardening` | **B** | `20, 20, 20` | `20.0` / `20.00` | `10.0` / `10.00` | `10.0` / `10.00` | `36,601` | `66.1 s` |
| `service_hardening` | **C** | `20, 20, 20` | `20.0` / `20.00` | `10.0` / `10.00` | `10.0` / `10.00` | **`29,000`** | `70.1 s` |
| `status_widget` | **A** | `19, 19, 10` | `19.0` / `16.00` | `9.0` / `8.00` | `10.0` / `8.00` | `152,584` | `97.1 s` |
| `status_widget` | **B** | `10, 1 (TO), 19` | `10.0` / `10.00` | `6.0` / `5.00` | `4.0` / `5.00` | `17,283`* | `204.5 s` |
| `status_widget` | **C** | **`19, 19, 19`** | **`19.0` / `19.00`** | **`9.0` / `9.00`** | **`10.0` / `10.00`** | **`32,541`** | **`81.2 s`** |

## Key Takeaways

1. **Minimal always-on instructions won on quality stability, cost, and speed.** Condition C (`403 B`) matched Condition A's `19.5/20` preregistered score with **zero failed replicates** (`19.50` mean vs A's `18.00`, where replicate A-3 read two frontend skills and left `status-card.js` untouched with XSS), while cutting median total tokens by **77.0%** (`139,292 -> 32,071`) and median wall-clock time by **19.6%** (`95.1 s -> 76.5 s`).
2. **A half-pruned rule-index table is the worst of both worlds.** Condition B (`2,934 B`) pointed the agent at external rule files without native glob loading or full inline context — resulting in a **9-point median drop** on `status_widget` (`19.0 -> 10.0`), one `360 s` timeout, and another replicate leaving `status-card.js` unpatched.
3. **Why this repo splits rules cleanly into Layers 0 / 1 / 2:** Keep Layer 0 (`AGENTS.md`) as a tiny Safety Holdback (`739 B` / `186 tok` — `0.7%` of the full corpus), move language/domain invariants into **harness-triggered** Layer 1 rules (`globs:` / `paths:` and `model_decision`), and mark deep skills `disable-model-invocation: true` so they cost **0 tokens** until explicitly requested.

## Reproduce Locally

```sh
python3 benchmarks/measure_footprint.py
python3 benchmarks/measure_footprint.py --json
```
