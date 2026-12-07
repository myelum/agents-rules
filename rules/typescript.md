---
id: typescript
trigger: glob
description: "TypeScript 6/7, React 19, Next.js, and Bun deltas."
globs: ["**/*.ts", "**/*.tsx", "**/tsconfig.json"]
max_tokens: 350
harnesses: [agy, claude]
---

# TypeScript, React & Bun
Deltas over code-invariants.md (Svelte: svelte.md; DB: sql.md).

## Compiler & Tooling
- TS 7 (native tsc) unless tools need TS API (Svelte, Astro, Vue, typescript-eslint stay TS 6.x).
- tsconfig: strict, noUncheckedIndexedAccess, exactOptionalPropertyTypes, noImplicitOverride, verbatimModuleSyntax, erasableSyntaxOnly; set module, moduleResolution (bundler/nodenext), target, rootDir, and types explicitly (TS 6/7 default types:[] -> list ["bun"]).
- TS 7 rejects baseUrl, moduleResolution node/node10/classic, target es5, esModuleInterop:false (relative paths).
- Single lockfile (no mixing npm/pnpm/bun). Gate: `bunx biome ci .`, `tsc --noEmit` (or svelte-check), `bun test`.

## Language, React 19 & Bun
- @ts-expect-error needs reason; @ts-ignore banned. No enum/namespace/ctor param props (erasableSyntaxOnly); as const/unions, type over interface, satisfies; no app barrel index.ts.
- React/Next: Server Components default ('use client' on leaves); Server Actions validate+authorise; React 19 ref prop (no forwardRef); React Compiler = no manual useMemo/useCallback/memo.
- Bun.serve: bind 127.0.0.1, set maxRequestBodySize, no SQL in routes, SIGTERM server.stop() drain + close DB; integration tests use isolated DB+port.
