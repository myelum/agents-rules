# Playbook: API Contract & Component Layering (`api-contract`)

Companion to `rules/code-invariants.md`. Use when designing new services, HTTP/IPC APIs, or feature-folder structures.

## Layers & Dependency Direction
Dependencies point one way; lower layers never import higher ones.

| Layer | Responsibility | Depends on | Tested with |
| --- | --- | --- | --- |
| `lib` | Pure rules, parsing, maths, formatting (zero I/O) | nothing | plain unit tests |
| `adapters` | One outside system each (DB, HTTP, FS, queue) | `lib` types | real thing in temp copy or recorded fixtures |
| `services` | One use case each composing `lib` + injected adapters | `lib`, adapter contracts | fake adapters |
| `routes` / `commands` | Validate input, call one service, map response | `services` | in-process HTTP/IPC calls |
| `ui` | Presentational (props in, events out) + data containers | API client, stores | logic tests + screenshots |

- Pass adapters and validated startup config in explicitly; never read env deep inside services.
- Write and share the API contract first (request/response types + boundary runtime schema + one error shape).
- Group by feature, then layer (`src/features/<feat>/{lib,services,routes,ui}/`; shared `src/adapters/`, `src/ui/`). Promote to shared only on real second-feature reuse. Never wrap a single call in an unnecessary layer.

## HTTP / JSON API Contract
- **Resources & methods:** resource paths (`/invoices/42/lines`), `GET` never mutates state.
- **Errors:** one consistent shape — new APIs use RFC 9457 Problem Details (`type`, `title`, `status`, `detail`) + stable machine-readable `code`. Never 500 for client input errors.
- **Validation:** validate against shared schema at the edge and reject unknown fields.
- **Pagination:** cursor + capped `limit`, returning next cursor (no large `OFFSET`).
- **Data types:** RFC 3339 UTC timestamps, integer minor units + currency code for money, opaque string IDs, camelCase JSON keys.
- **Evolution:** additive optional fields only; never rename, remove, or repurpose a field without a new version or field.
- **Idempotency & async work:** retryable writes accept `Idempotency-Key`; work >few seconds returns `202` with a pollable/subscribable job ID.
