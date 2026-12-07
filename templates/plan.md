# <Title>

Status: drafting | ready | running | done · Repo: `<path>` · Branch: `<branch>` · Base: `<origin/main or main>@<sha>` · Started: <YYYY-MM-DD> · Tracker: `<none | tracker:<epic-id>>`

<!-- Keep plans compact (<= 250 lines, <= 12-16 cohesive vertical slices). When Tracker is set,
     live Status and Log live in the tracker only — this file stays read-only after `ready`. -->

Not in scope: one line naming what the owner did not ask for and this plan will not add.

## Goal

Two or three sentences: what the user can do afterwards that they cannot do now.

## Decisions

Final. Workers never reopen them; a worker that finds one wrong stops and reports.

- D1 — …
- D2 — …

## Risks and rollback

What could lose data, break live users or open a security hole, how each is prevented, and the
rollback command. "None" is a valid answer for low-risk work.

- R1 — …

## Components

What exists, what is new, what changes. Atoms below refer to these names.

| Component | Layer | Contract (in → out) | New / change | Test |
| --- | --- | --- | --- | --- |
| `invoice-total` | lib | `Line[] → Money` | new | `invoice-total.test.ts` |
| `create-invoice` | service | `Draft, Db → Invoice \| Error` | change | `create-invoice.test.ts` |

## Atoms

| Atom | Component | Role | Effort | After | Check | Status | Cost |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A1 | `invoice-total` | patcher | medium | — | `bun test invoice-total` | ready | |
| A2 | `create-invoice` | api-builder | high | A1 | `bun test create-invoice` | blocked | |

### A1 — <one line>

- **Read:** `path:lines` (include file length when approaching 600 lines), …
- **Change:** the exact edit (for `patcher`, the code shape itself) or the decided design, with
  every contract it touches written out.
- **Check:** the command, and what it must print. For bug fixes and contract changes: red run first,
  then green. For Windows-only code: the VM atom that proves it.
- **Stop if:** the code does not match what this brief describes, or the check needs product-code
  changes outside the files above (tests, locale files and re-exports are fine).

### A2 — …

## Done when

Observable outcomes, each with how it is checked. The quality gate passes; the change is deployed
and live if the app has users.

## Log

Dated lines with the time from `date`, newest last: what ran, escalations, surprises, costs.

- <YYYY-MM-DD HH:MM> — …
