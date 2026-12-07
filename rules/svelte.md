---
id: svelte
trigger: glob
description: "Svelte 5 runes, SvelteKit 2 server/auth traps, and adapter-bun."
globs: ["**/*.svelte", "**/*.svelte.ts"]
max_tokens: 430
harnesses: [agy, claude]
---

# Svelte 5 & SvelteKit 2
Stay Svelte 5 + SK2 (no SK3 @next, #lib, experimental.async, remoteFunctions unless opted in).
## Runes & Syntax
- Runes only ($state, $state.raw, $derived/$derived.by, $effect, $props, $bindable); no export let/$:/$$props/<slot>/local stores.
- $effect = external sync only (cleanup), never derive state/user actions; strip $inspect before commit.
- onclick={fn}, <svelte:window>/<svelte:document>, {#snippet}/{@render}, {@attach}, array/object class, style:--var, <Thing />.
## Server Leak & Layout-Auth Traps
- Shared state: .svelte.ts class + $state (SvelteMap/Set/URL, MediaQuery); shareable UI in URL.
- Server leak: server module state is shared across ALL users — per-user state goes in context/event.locals/DB.
- Server-only: $lib/server/ or *.server.ts; secrets $env/*/private; $app/state (no $app/stores); App.Locals/PageData/Error in src/app.d.ts.
- Layout-auth: auth in hooks.server.ts handle; guard hooks or EVERY +page.server.ts load (layout loads skip reruns). Form actions (use:enhance+fail(400)) & +server.ts self-authorize. Keep CSRF + kit.csp (mode:'auto', default-src 'self', no unsafe-inline script-src).
## Bun Adapter & Gate
- @sveltejs/adapter-bun (Bun>=1.4): bun run --bun build, bun ./build (HOST=127.0.0.1, PORT; static: adapter-static). Behind reverse proxy: PROTOCOL_HEADER/HOST_HEADER/ADDRESS_HEADER (proxy-only); BODY_SIZE_LIMIT; close DB on sveltekit:shutdown. Gate: svelte-kit sync && svelte-check; bun test (.ts)/Vitest (.svelte*).
