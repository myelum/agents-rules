---
id: python
trigger: glob
description: "Python uv-only tooling, ruff/pyright strict, frozen slots, concurrency."
globs: ["**/*.py", "**/pyproject.toml"]
max_tokens: 320
harnesses: [agy, claude]
---

# Python
Deltas over code-invariants.md.

## Tooling (uv only)
- Pin CPython (.python-version + requires-python); manage solely via uv (init/add/run/lock/sync --locked); commit uv.lock; no pip install or new requirements.txt.
- Single-file scripts: PEP 723 (`#!/usr/bin/env -S uv run --script` + uv add --script); packages: src/<pkg>/ + tests/ (uv init --package), [project.scripts].
- Gate: uv run ruff format --check, ruff check, pyright, pytest.
- Baseline: Ruff E,W,F,I,N,UP,B,A,C4,SIM,PTH,RET,S,DTZ,ASYNC,RUF (tests/** ignores S101); Pyright strict; pytest --strict-markers + filterwarnings=error.

## Types, Concurrency & Services
- No Any past edge (object+narrow); ignore comments need reason. Values: `@dataclass(frozen=True, slots=True)`; edge: Pydantic/msgspec; closed sets: StrEnum/Literal; adapters: Protocol.
- Concurrency: asyncio.TaskGroup + asyncio.timeout(); offload I/O (to_thread) + CPU (ProcessPoolExecutor); no GIL reliance (free-threaded needs Lock/Queue).
- Services: FastAPI + pydantic-settings at start; uvicorn --host 127.0.0.1 behind a reverse proxy (trust forwarded headers only from proxy); respx + Hypothesis.
