---
id: web-ui
trigger: glob
description: "HTML/CSS, OKLCH tokens, WCAG 2.2 AA, keyboard/focus, motion, taste."
globs: ["**/*.css", "**/*.html", "**/*.svelte", "**/*.tsx"]
max_tokens: 550
harnesses: [agy, claude]
---

# Web UI, Accessibility, Keyboard & Tokens
Tools: ~/.agents/rules/tools/{palette,contrast}.mjs.
## WCAG 2.2 AA, Keyboard & Focus
- Semantic HTML (button=action, a=nav, `<dialog>`+showModal()), aria-invalid/describedby, aria-live="polite".
- Keyboard: 1 Tab stop/group (arrows, Home/End); F6/Shift+F6 cycle panes, Tab in dialogs; Esc closes topmost layer -> stops work -> clears selection (no back nav); never repurpose OS keys (F2/Del/Shift+Del/F3/F5/Ctrl+Z/Y/0); bare keys type in inputs; no traps; safe initial focus.
- :focus-visible 2-3px offset (3:1); distinct focus/hover/selection; hover opens on focus, Esc closes.
- Targets >=24x24px pointer, >=44px touch; zero horizontal scroll 320/390px & 200% zoom; undo over confirms; verify keyboard + Playwright (getByRole/ariaSnapshot).
## OKLCH Tokens, Contrast & Type
- Two :root layers: OKLCH 11-step scales (palette.mjs, neutral 0.02-0.04 chroma) + semantic tokens (--bg/--surface/--text/--text-muted/--border/--accent/--accent-text/--ok/--warn/--danger); components use semantic tokens only.
- Theme swap: light :root, dark @media (prefers-color-scheme:dark) guarded by :root:not([data-theme="light"]) + :root[data-theme="dark"]; named --z-*, nesting <=3, no !important except 3rd-party.
- One accent + status hues (pair glyph/text). Check both themes via contrast.mjs: 4.5:1 text/labels, 3:1 large text/UI/focus; no purple slop gradients, blanket glassmorphism, neon on black.
- Type/motion: 5-6 rem sizes (min 12px, web 16px, dense 13-14px, mobile inputs >=16px), tabular-nums, <=2 families+mono (no bare Roboto/Arial/Poppins/Montserrat body), self-host woff2/swap. Motion: transform/opacity only (120-300ms, prefers-reduced-motion, never flash). Check 390+1440px.
- Taste: Swiss/Rams/Tufte/Ma quiet grid; soft depth/blur only as high-contrast accent.
