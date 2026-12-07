#!/usr/bin/env python3
"""Measure exact prompt footprint of this harness and summarize the 2026-12-05 ablation scorecard.

Run: `python3 benchmarks/measure_footprint.py [--json]`
"""
from __future__ import annotations

import json
import pathlib
import statistics
import sys
from typing import Any

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS_DIR = REPO_ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from sync_rules import count_tokens_batch, load_rules  # noqa: E402


def _count_tokens_safe(texts: list[str]) -> tuple[list[int], str]:
    """Return exact cl100k_base token counts, falling back to bytes/4 estimate if tiktoken is absent."""
    try:
        return count_tokens_batch(texts), "cl100k_base"
    except RuntimeError:
        return [max(1, round(len(t.encode("utf-8")) / 4)) for t in texts], "approx_bytes_div_4"


def measure_repo(repo_root: pathlib.Path = REPO_ROOT) -> dict[str, Any]:
    """Compute exact bytes, lines, and tokens across Layer 0, Layer 1A, Layer 1B, and Layer 2."""
    agents_path = repo_root / "AGENTS.md"
    agents_text = agents_path.read_text(encoding="utf-8")
    docs = load_rules(repo_root)
    playbooks = sorted(p for p in (repo_root / "playbooks").glob("*.md") if ".bak" not in p.name)
    skills = sorted((repo_root / "skills").glob("*/SKILL.md"))

    all_texts = [
        agents_text,
        *[d.body for d in docs],
        *[p.read_text(encoding="utf-8") for p in playbooks],
        *[s.read_text(encoding="utf-8") for s in skills],
    ]
    counts, tok_mode = _count_tokens_safe(all_texts)

    idx = 0
    agents_tok = counts[idx]
    idx += 1
    rule_toks = counts[idx : idx + len(docs)]
    idx += len(docs)
    pb_toks = counts[idx : idx + len(playbooks)]
    idx += len(playbooks)
    skill_toks = counts[idx : idx + len(skills)]

    l1a = []
    l1b = []
    for doc, tok in zip(docs, rule_toks, strict=True):
        entry = {
            "id": doc.rule_id,
            "file": f"rules/{doc.path.name}",
            "bytes": len(doc.body.encode("utf-8")),
            "lines": len(doc.body.splitlines()),
            "tokens": tok,
            "max_tokens": doc.max_tokens,
            "globs": list(doc.globs),
        }
        (l1a if doc.trigger == "model_decision" else l1b).append(entry)

    l2_playbooks = [
        {
            "file": f"playbooks/{p.name}",
            "bytes": p.stat().st_size,
            "lines": len(p.read_text(encoding="utf-8").splitlines()),
            "tokens": tok,
        }
        for p, tok in zip(playbooks, pb_toks, strict=True)
    ]
    l2_skills = [
        {
            "file": f"skills/{s.parent.name}/SKILL.md",
            "bytes": s.stat().st_size,
            "lines": len(s.read_text(encoding="utf-8").splitlines()),
            "tokens": tok,
        }
        for s, tok in zip(skills, skill_toks, strict=True)
    ]

    return {
        "tokenizer": tok_mode,
        "layer0": {
            "file": "AGENTS.md",
            "bytes": len(agents_text.encode("utf-8")),
            "lines": len(agents_text.splitlines()),
            "tokens": agents_tok,
        },
        "layer1a_model_decision": {
            "count": len(l1a),
            "bytes": sum(x["bytes"] for x in l1a),
            "lines": sum(x["lines"] for x in l1a),
            "tokens": sum(x["tokens"] for x in l1a),
            "items": l1a,
        },
        "layer1b_glob": {
            "count": len(l1b),
            "bytes": sum(x["bytes"] for x in l1b),
            "lines": sum(x["lines"] for x in l1b),
            "tokens": sum(x["tokens"] for x in l1b),
            "items": l1b,
        },
        "layer2_playbooks": {
            "count": len(l2_playbooks),
            "bytes": sum(x["bytes"] for x in l2_playbooks),
            "lines": sum(x["lines"] for x in l2_playbooks),
            "tokens": sum(x["tokens"] for x in l2_playbooks),
        },
        "layer2_skills": {
            "count": len(l2_skills),
            "bytes": sum(x["bytes"] for x in l2_skills),
            "lines": sum(x["lines"] for x in l2_skills),
            "tokens": sum(x["tokens"] for x in l2_skills),
        },
    }


def summarize_ablation(repo_root: pathlib.Path = REPO_ROOT) -> dict[str, Any]:
    """Compute exact per-condition medians and means from benchmarks/ablation-2026-12-05/scorecard.json."""
    base = repo_root / "benchmarks" / "ablation-2026-12-05"
    sc = json.loads((base / "scorecard.json").read_text(encoding="utf-8"))
    pr = json.loads((base / "preregistration.json").read_text(encoding="utf-8"))

    summary: dict[str, Any] = {"winner": sc["winner"], "conditions": {}}
    for cond in ("A", "B", "C"):
        rows = [r for r in sc["rows"] if r["condition"] == cond]
        non_to = [r for r in rows if not r["timed_out"]]
        totals = [r["input_tokens"] + r["cache_read_tokens"] + r["output_tokens"] for r in rows]
        summary["conditions"][cond] = {
            "label": pr["conditions"][cond]["label"],
            "agents_bytes": pr["conditions"][cond]["agents_bytes"],
            "combined_summary_0_20": sc["combined_summaries_0_20"][cond],
            "probe_summary_0_10": sc["probe_summaries_0_10"][cond],
            "judge_summary_0_10": sc["judge_summaries_0_10"][cond],
            "task_medians": sc["per_condition_task_medians"][cond],
            "overall_mean_score": round(statistics.mean(r["combined_score"] for r in rows), 2),
            "timeouts": sum(1 for r in rows if r["timed_out"]),
            "median_input_tokens": round(statistics.median(r["input_tokens"] for r in rows)),
            "mean_input_tokens": round(statistics.mean(r["input_tokens"] for r in rows), 1),
            "median_cache_read_tokens": round(statistics.median(r["cache_read_tokens"] for r in rows)),
            "mean_cache_read_tokens": round(statistics.mean(r["cache_read_tokens"] for r in rows), 1),
            "median_output_tokens": round(statistics.median(r["output_tokens"] for r in rows)),
            "mean_output_tokens": round(statistics.mean(r["output_tokens"] for r in rows), 1),
            "median_total_tokens": round(statistics.median(totals)),
            "mean_total_tokens": round(statistics.mean(totals), 1),
            "median_elapsed_s": round(statistics.median(r["elapsed_s"] for r in rows), 1),
            "mean_elapsed_s": round(statistics.mean(r["elapsed_s"] for r in rows), 1),
            "non_timeout_runs": len(non_to),
        }
    return summary


def main(argv: list[str] | None = None) -> int:
    """Print human-readable or JSON report of current footprint and ablation metrics."""
    args = sys.argv[1:] if argv is None else argv
    fp = measure_repo()
    ab = summarize_ablation()
    if "--json" in args:
        print(json.dumps({"footprint": fp, "ablation": ab}, indent=2))
        return 0

    l0 = fp["layer0"]
    l1a = fp["layer1a_model_decision"]
    l1b = fp["layer1b_glob"]
    l2p = fp["layer2_playbooks"]
    l2s = fp["layer2_skills"]
    total_all_tok = l0["tokens"] + l1a["tokens"] + l1b["tokens"] + l2p["tokens"] + l2s["tokens"]

    print(f"=== Harness Footprint (tokenizer: {fp['tokenizer']}) ===")
    print(f"Layer 0  (always-on AGENTS.md):          {l0['bytes']:>6} B | {l0['lines']:>4} lines | {l0['tokens']:>5} tok  (1 file)")
    print(f"Layer 1A (model-decision rules):         {l1a['bytes']:>6} B | {l1a['lines']:>4} lines | {l1a['tokens']:>5} tok  ({l1a['count']} files)")
    print(f"Layer 1B (glob-triggered rules):         {l1b['bytes']:>6} B | {l1b['lines']:>4} lines | {l1b['tokens']:>5} tok  ({l1b['count']} files)")
    print(f"Layer 2  (on-demand playbooks):          {l2p['bytes']:>6} B | {l2p['lines']:>4} lines | {l2p['tokens']:>5} tok  ({l2p['count']} files)")
    print(f"Layer 2  (on-demand skills SKILL.md):    {l2s['bytes']:>6} B | {l2s['lines']:>4} lines | {l2s['tokens']:>5} tok  ({l2s['count']} files)")
    print(f"Always-on share of full corpus:          {l0['tokens'] / total_all_tok:.1%} ({l0['tokens']} / {total_all_tok} tok)")

    print("\n--- Per-Rule Breakdown ---")
    for grp_name, grp in (("L1A model_decision", l1a["items"]), ("L1B glob", l1b["items"])):
        for item in grp:
            print(f"  [{grp_name:18}] {item['file']:26} {item['bytes']:>5} B | {item['lines']:>3} L | {item['tokens']:>4} / {item['max_tokens']} tok")

    print("\n=== 2026-12-05 Blinded Instruction Ablation Summary ===")
    print(f"Winner: Condition {ab['winner']} (mean of per-task medians, 0-20 scale)")
    for cond in ("A", "B", "C"):
        c = ab["conditions"][cond]
        print(
            f"  Cond {cond} ({c['agents_bytes']:>4} B): score {c['combined_summary_0_20']:>4.1f}/20 "
            f"(mean {c['overall_mean_score']:>5.2f}, probe {c['probe_summary_0_10']:.1f}/10, judge {c['judge_summary_0_10']:.1f}/10) | "
            f"med tok in={c['median_input_tokens']:>5} cache={c['median_cache_read_tokens']:>6} out={c['median_output_tokens']:>4} | "
            f"med {c['median_elapsed_s']:>4.1f}s (timeouts={c['timeouts']})"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
