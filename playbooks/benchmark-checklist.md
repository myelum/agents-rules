# Playbook: Benchmark Checklist (`benchmark-checklist`)

Run all 7 gates before reporting any speedup, throughput number, latency claim, or regression.

## 7 Mandatory Gates
1. **Verify the work actually ran:** inspect outputs, row/byte counts, checksums, or `black_box` barriers so dead-code elimination, caching, or early-error short-circuits are ruled out.
2. **Identify the limiter:** name what actually bounds the number (CPU IPC, memory bandwidth, disk fsync, lock contention, network RTT, GPU KV-cache/HBM, tokenizer overhead) backed by a profiler or counter (`perf`, `hyperfine`, GPU util, I/O wait).
3. **Controlled comparison:** hold all non-tested variables constant across baseline and candidate (compiler flags/`--release`/LTO, toolchain, thread counts, batch sizes, quantization/context length, warm vs cold cache state); vary only the stated independent variable (so compiler flags or toolchain can be the tested variable when benchmarking them).
4. **Repeatability & variance:** never report a single run; report median, dispersion (MAD/IQR/stddev), and sample size `n`. Require a sufficient sample size before reporting tail percentiles (e.g. `n >= 20` for p95, `n >= 100` for p99); for smaller `n`, report min/median/max (or IQR) instead of noisy p95/p99 estimates.
5. **Warmup & isolation:** discard warmup passes (or measure cold start explicitly), avoid concurrent heavy builds/VMs/background indexers on the host.
6. **Memory & hidden cost:** record peak RSS/VRAM, allocation count, startup time, and accuracy/quality delta (a faster broken or lower-quality answer is not a speedup).
7. **Pin the environment:** log exact git SHA, CPU/GPU model, OS/kernel, toolchain/runtime versions, dataset size, and exact reproducible command.

## Reporting rule
Never write "2x faster" without baseline absolute time, candidate absolute time, variance, sample size, and limiter.
