---
id: sql
trigger: glob
description: "SQLite WAL/SidecarKeeper, STRICT, BEGIN IMMEDIATE, and Postgres migrations."
globs: ["**/*.sql"]
max_tokens: 320
harnesses: [agy, claude]
---

# SQL & Databases
Deltas over code-invariants.md + security.md. SQLite = single-writer; Postgres = multi-writer. No SQL in routes/UI.

## SQLite Invariants
- Every connection: PRAGMA journal_mode=WAL; foreign_keys=ON; busy_timeout=5000; synchronous=NORMAL (FULL for power-loss durability).
- WAL sidecar close invariant: closing the last writable WAL connection deletes -wal/-shm, breaking read-only sandbox opens. Preserve/restore sidecars on writable close (declare a guard before the connection so it drops after).
- Write txns: `BEGIN IMMEDIATE`; new tables `STRICT`; live backups: `sqlite3 app.db ".backup 'copy.db'"` or `VACUUM INTO` (never cp open WAL DB).

## Queries & Migrations
- Allowlist dynamic identifiers; keyset pagination (WHERE id > ? ORDER BY id LIMIT ?, no large OFFSET); EXPLAIN QUERY PLAN/ANALYZE on large tables (full scan = bug); reuse prepared statements; idempotent ON CONFLICT.
- PG IDs: bigint generated always as identity or UUIDv7; explicit ON DELETE.
- Migrations: never edit applied migrations; txn-wrapped; test empty+previous on copy; backup+restore cmd first; expand-and-contract renames; owner OK before drops/bulk deletes.
- PG: CREATE INDEX CONCURRENTLY + lock_timeout; non-superuser owner role; statement_timeout; bounded pool closed on shutdown.
