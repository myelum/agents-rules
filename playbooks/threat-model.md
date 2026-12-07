# Playbook: Threat Model & Fix Verification (`threat-model`)

Use when designing security-sensitive boundaries or verifying that a reported vulnerability is genuinely remediated.

## Part A: Repo-Grounded Threat Model
1. **Separate runtime from non-runtime code:** isolate production runtime paths from CI, tests, fixtures, and dev scripts (model non-runtime paths separately only where they handle credentials or release artifacts).
2. **Build a concrete trust-boundary table:** map every real entry/exit edge as:
   `Source -> Boundary -> Sink | Protocol/IPC | Auth/Identity | Validation | Size/Rate Limit | Code (file:line)`
3. **State assets and explicit non-capabilities:** list protected assets (credentials, ledger integrity, host filesystem, local network) and what the attacker *cannot* do under the assumed model (e.g., no root, no kernel exploit) to bound scope.
4. **Prioritize concrete abuse paths:** focus on real crossings in this repo (untrusted files/symlinks/reparse points, path traversal, shell/arg injection, IPC/MCP/HTTP parsing, secret leakage, privilege or sandbox escape) rather than generic OWASP checklists.

## Part B: Remediation Verification Gate
1. **Follow moved and refactored code:** a deleted line or renamed symbol never proves a fix. Trace where the behavior moved and confirm every duplicate or sibling code path is patched.
2. **Verify enforcement at the consuming sink:** confirm checks run *after* canonicalization, decoding, redirects, or re-resolution — not only on raw input.
3. **Declare verification mode honestly:** label evidence as `static` (code trace only) or `runtime` (executed regression/exploit test on target OS). Never cite unexecuted runtime checks or assume CI passed without reading output.

## Output Format
- **Boundaries table** + **Assets / Non-capabilities**
- **Top abuse paths & mitigations** (`file:line`)
- **Fix verification:** `static | runtime` mode + exact command/evidence + residual gaps.

<!-- Threat modeling adapted from openai/skills: skills/.curated/security-threat-model/SKILL.md (Apache-2.0); remediation verification adapted in original prose -->
