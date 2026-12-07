---
disable-model-invocation: true
name: textured-gradients
description: Procedural textured-gradient design system (20 Damir Sokolovsky specimens, 6 tactile texture families, and CSS/SVG/Canvas/GPUI recipes). Use when designing atmospheric UI surfaces, themes, headers, hero cards, empty states, or tactile gradients.
---

# Textured Gradients Design System

Tactile, luminance-coupled procedural textures over smooth multi-stop gradients. Adapted from the
20-card Damir Sokolovsky textured-gradient collection and aligned with `~/.agents/rules/web-ui.md`
(Swiss/Rams/Ma restraint, WCAG 2.2 AA contrast, zero flicker).

## Core Principle ("Slightly Textured, Never Noisy")

A textured gradient feels *crafted* rather than *noisy* when three rules hold together:

1. **Smooth tonal ramp underneath:** 5 stops (`0%`, `25%`, `50%`, `75%`, `100%`) interpolated in
   OKLCH or linear sRGB so chroma stays natural without muddy midtones.
2. **Luminance-coupled micro-texture:** dot radius, line stroke, grain lightness delta, or glyph
   weight tracks the underlying gradient stop luminance — the texture *breathes* with the ramp
   instead of sitting on top like static wallpaper.
3. **Calm density discipline (UI vs hero):**
   - **Scanning surfaces** (result rows, tables, editors, code, body copy): **0% texture** (flat
     opaque or native backdrop token) so text stays razor-sharp.
   - **Framing chrome** (launcher frame scrim, Workbench rail header, title strip, sidebar cap,
     drawer accent bar): **3–5% lightness delta** (subtle tactile grain or micro-lattice).
   - **Showcase / cover surfaces** (theme picker cards, empty states, welcome banners, splash art,
     specimen cards): **full specimen strength** (8–15% modulation) with a readable scrim behind
     any overlaid label.

## The 6 Texture Families (20 Verified Specimens)

Full hex stops (`0/25/50/75/100%`), CSS variables, and procedural code live in
`references/catalog-20.md`.

| Family | Specimens (Index · Name · Effect · Param) | Best UI Surface Role |
| --- | --- | --- |
| **Micro-grain & mezzotint** | `03` Moon haze (`film grain`, `5% lightness`) · `15` Tottori dunes (`mezzotint`, `grain 4 px`) | Anti-banding backdrop scrims, dark-mode chrome, mica/acrylic fallback |
| **Geometric halftone & dot screens** | `05` Harbor dawn (`ring halftone`, `13 px`) · `07` Yuzu grove (`triangle dots`, `18 px`) · `08` Aurora field (`LED matrix`, `13 px`) · `09` Sage horizon (`hex dots`, `13 px`) · `16` Autumn ridge (`diamond dots`, `13 px`) · `20` Red horizon (`halftone`, `14 px @ 45°`) | Theme preview cards, Workbench header caps, warm/hardware brand surfaces |
| **Directional lines & engraving** | `01` Indigo hour (`hatching`, `11 px`) · `02` Cedar smoke (`flow lines`, `12 px`) · `06` Moss light (`engraving`, `3 layers @ 9 px`) · `11` Low tide (`wave lines`, `14 px`) | Editorial banners, empty-state illustrations, release cards |
| **Optical glass & contours** | `10` Kelp forest (`fluted glass`, `rib 14 px`) · `12` Fuji morning (`contour bands`, `5.5% lightness`) | Split-pane dividers, elevation headers, quiet light-mode hero cards |
| **Typographic & data matrices** | `04` Kyoto dusk (`digits`, `cell 15 px`) · `13` Snow country (`ascii`, `ramp .:-=+*#%@`) · `14` Lantern dusk (`braille`, `dot pitch 7 px`) | Dev-tool headers, command launcher hero/empty states, telemetry cards |
| **Ordered & CRT dither** | `17` Persimmon haze (`Bayer dither`, `8×8 @ 5 px`) · `18` Plum ember (`pixel dither`, `cell 10 px`) · `19` Shrine gate (`CRT scanlines`, `triad 18 px`) | Retro/hardware accents, badge chips, high-craft artwork |

## Hard Guardrails (Accessibility, Photosensitivity & Performance)

- **Contrast (WCAG 2.2 AA):** Body text & labels ≥ `4.5:1`, large text & UI controls/borders ≥
  `3.0:1`. Verify every foreground/background pair with `node ~/.agents/rules/tools/contrast.mjs`.
  Add a clean translucent/solid scrim behind text whenever it overlaps a multi-stop gradient.
- **Photosensitivity & reduced effects:** Procedural textures are **strictly static** (deterministic
  seed per cell/pixel — never animated TV snow, never flickering grain, never scrolling scanlines).
  When `prefers-reduced-motion: reduce`, `prefers-contrast: more`, Windows High Contrast, or app
  `reduce_effects` is active, disable the texture layer and keep flat high-contrast semantic tokens.
- **GPU / 120 Hz budget (≤ 8 ms frame):**
  - **Web / CSS:** Prefer lightweight pre-baked seamless tileable SVG data URIs or a single
    `128×128` offscreen Canvas/PNG grain tile with `mix-blend-mode: soft-light` / `overlay` at
    `0.06–0.14` opacity over a CSS `linear-gradient(...)`. Avoid full-viewport live `<feTurbulence>`
    repaints during scroll.
  - **Desktop / GPUI (Rust):** Pre-bake a tiny tileable `128×128` alpha/luminance mask once at theme
    load (zero per-frame CPU work) OR sample a cheap branchless fragment shader (hash grain /
    repeating cell SDF diamond dot) capped to header/framing rects. Never rasterize full-window
    textures on the UI thread.

## References in This Skill

- `references/catalog-20.md` — Pixel-verified hex stops for all 20 specimens plus Web (CSS/SVG/Canvas)
  and GPUI/WGSL shader recipes for each texture family.
- `references/tokens.css` & `references/tokens.json` — Ready-to-use CSS variables and DTCG tokens
  for all 20 verified gradient specimens.
