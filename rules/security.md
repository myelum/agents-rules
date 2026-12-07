---
id: security
trigger: model_decision
description: "Outside input, auth, secrets, uploads, SSRF, .engram/no-egress, deps."
globs: []
max_tokens: 450
harnesses: [agy, claude]
---

# Security Invariants
Non-default deltas (code-invariants.md, playbooks/threat-model.md).

## Zero-Egress & Boundaries
- `.engram/no-egress` or `DECIDE_OFFLINE=1`: zero outbound HTTP/LLM/telemetry (fail closed); offline mode only, no external snippets or uploads.
- Reject unknown fields; allowlists; cap body/string/array/nesting/page sizes; fail closed.
- Paths/archives: canonicalise in base, reject .., NUL, escaping symlinks; zip-slip + unpacked cap.
- SSRF: https only, resolve DNS, block private/loopback/link-local IPs, re-check every redirect. Cap user regex length; no nested quantifiers.

## Auth, Browser & Secrets
- Argon2id >=19MiB/2/1; >=128-bit CSPRNG tokens hashed + timing-safe compare; rate-limit auth/reset per account+IP. One server-side object auth guard; test allowed+denied.
- CSRF (SameSite+Origin); exact CORS (no *+creds); CSP default-src 'self' (no unsafe-eval), nosniff, Referrer-Policy strict-origin-when-cross-origin, frame-ancestors 'none', HSTS; verify uploads by content+size, generated names outside served root.
- Secrets: env or ~/.config/<svc>/.env (.env.example only in git); no PUBLIC_/VITE_/NEXT_PUBLIC_ or CLI args; rotate on leak; terminate TLS at reverse proxy.

## Supply Chain & CI
- Lookup latest versions; monthly/release updates; locked installs (bun --frozen-lockfile, uv --locked, cargo --locked).
- 3d age: minimumReleaseAge=259200 (bunfig.toml), exclude-newer="3 days" (uv). Audit add+release (bun/uv audit, cargo deny); no bun pm trust --all; no curl|sh.
- GHA: pin 3rd-party actions to full SHA, minimal permissions (contents: read), no PR checkout under pull_request_target, actionlint.
