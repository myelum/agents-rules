# 20 Textured Gradients — Verified Catalog & Procedural Recipes

All 100 color stops (`0%`, `25%`, `50%`, `75%`, `100%`) were cross-verified directly against both
the printed swatch labels and sampled solid-swatch RGB pixels of the 20 Damir Sokolovsky specimen
cards.

## Complete 20-Card Specimen Table

| # | Name | CSS Token | Effect | Parameter | 0% | 25% | 50% | 75% | 100% | Polarity / Mood |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Indigo hour | `--gradient-indigo-hour` | hatching | `period 11 px` | `#23284F` | `#403D6E` | `#826897` | `#DBA29E` | `#F4C99E` | Dark → warm peach twilight |
| 02 | Cedar smoke | `--gradient-cedar-smoke` | flow lines | `spacing 12 px` | `#1E1A17` | `#3A312A` | `#685B50` | `#A09487` | `#CFC6BA` | Espresso → warm parchment neutral |
| 03 | Moon haze | `--gradient-moon-haze` | film grain | `5% lightness` | `#3A404E` | `#A19D98` | `#E2D8C7` | `#747883` | `#232836` | Symmetric slate–moonbeam–midnight |
| 04 | Kyoto dusk | `--gradient-kyoto-dusk` | digits | `cell 15 px` | `#0A1633` | `#1E3D6E` | `#8294A8` | `#EBAE7E` | `#E66C27` | Deep indigo → lantern amber/torii |
| 05 | Harbor dawn | `--gradient-harbor-dawn` | ring halftone | `cell 13 px` | `#0F1A30` | `#263953` | `#62687C` | `#B28887` | `#D9AB9E` | Marine navy → muted rose dawn |
| 06 | Moss light | `--gradient-moss-light` | engraving | `3 layers @ 9 px` | `#DFE3D3` | `#A6B79C` | `#5D765D` | `#223225` | `#090D0A` | Botanical mist → deep pine black |
| 07 | Yuzu grove | `--gradient-yuzu-grove` | triangle dots | `cell 18 px` | `#F3EFD2` | `#E9DEA1` | `#CFC770` | `#99A454` | `#5B6E3B` | Sunlit citrus cream → olive |
| 08 | Aurora field | `--gradient-aurora-field` | LED matrix | `pitch 13 px` | `#8AAEDB` | `#9BC79F` | `#487F48` | `#0F271A` | `#050807` | Sky cyan-green → deep phosphor dark |
| 09 | Sage horizon | `--gradient-sage-horizon` | hex dots | `pitch 13 px` | `#0E1A31` | `#2B4872` | `#7C9FC4` | `#9DBB87` | `#6F9658` | Night blue → sky → meadow sage |
| 10 | Kelp forest | `--gradient-kelp-forest` | fluted glass | `rib 14 px` | `#08130F` | `#15332F` | `#51664D` | `#A5A36E` | `#E3D7A4` | Abyssal teal → reed gold |
| 11 | Low tide | `--gradient-low-tide` | wave lines | `pitch 14 px` | `#C9D5C7` | `#86B1AC` | `#3E767E` | `#173C4A` | `#0A1A24` | Seafoam mist → deep pelagic slate |
| 12 | Fuji morning | `--gradient-fuji-morning` | contour bands | `5.5% lightness` | `#F4EAE2` | `#ECC8B8` | `#C0B7BE` | `#7989A7` | `#3E507B` | Soft sunrise rose → mountain indigo |
| 13 | Snow country | `--gradient-snow-country` | ascii | `ramp .:-=+*#%@` | `#D6DADF` | `#C7CDD4` | `#9BA2AC` | `#59606B` | `#252A32` | Cool monochrome frost → graphite |
| 14 | Lantern dusk | `--gradient-lantern-dusk` | braille | `dot pitch 7 px` | `#28344F` | `#65637A` | `#C1AD9A` | `#BDA6A3` | `#8E939E` | Slate → warm paper lantern → pewter |
| 15 | Tottori dunes | `--gradient-tottori-dunes` | mezzotint | `grain 4 px` | `#1A2B4A` | `#476285` | `#B2B4AF` | `#CCA371` | `#A9733F` | Coastal blue → dune mist → ochre |
| 16 | Autumn ridge | `--gradient-autumn-ridge` | diamond dots | `cell 13 px` | `#24160F` | `#5D2E1C` | `#A45631` | `#D38D5C` | `#EAC18C` | Espresso → terracotta → warm sand |
| 17 | Persimmon haze | `--gradient-persimmon-haze` | Bayer dither | `8×8 @ 5 px` | `#C4CCD3` | `#D3BEB8` | `#E0A68F` | `#E28058` | `#D45530` | Cool silver mist → ripe persimmon |
| 18 | Plum ember | `--gradient-plum-ember` | pixel dither | `cell 10 px` | `#2A0E16` | `#8F302B` | `#BC866C` | `#8CBBC4` | `#D8D3DC` | Oxblood → copper → ice mist |
| 19 | Shrine gate | `--gradient-shrine-gate` | CRT scanlines | `triad 18 px` | `#10121E` | `#2D1827` | `#7C2D32` | `#C57B71` | `#E2D3CE` | Ink night → vermilion → warm ash |
| 20 | Red horizon | `--gradient-red-horizon` | halftone | `14 px @ 45°` | `#0C0B0C` | `#7A2621` | `#D7585E` | `#EEB0BD` | `#C2C6CD` | Charcoal → crimson → rose mist |

## Procedural Implementation Recipes

### 1. Optical Film Grain (`#03 Moon haze` style — best daily-driver UI chrome texture)

Modulates lightness symmetrically by `±delta` (`0.03–0.05`) using monochrome high-frequency noise
so gradients lose 8-bit banding while keeping color hues pure.

**CSS (zero runtime JS, cached 128×128 SVG tile):**
```css
.surface-film-grain {
  position: relative;
  background: var(--gradient-moon-haze);
}
.surface-film-grain::after {
  content: "";
  position: absolute;
  inset: 0;
  pointer-events: none;
  opacity: 0.08; /* 0.05 for calm UI chrome, 0.11 for hero cards */
  mix-blend-mode: soft-light;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='128' height='128'%3E%3Cfilter id='g'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23g)'/%3E%3C/svg%3E");
  background-size: 128px 128px;
}
```

**WGSL / HLSL fragment helper (GPUI / GPU surface, branchless):**
```wgsl
fn hash12(p: vec2<f32>) -> f32 {
  var p3 = fract(vec3<f32>(p.xyx) * 0.1031);
  p3 += dot(p3, p3.yzx + 33.33);
  return fract((p3.x + p3.y) * p3.z);
}
// Triangular-PDF monochrome grain (±amount lightness, zero chromatic speckle)
fn apply_film_grain(rgb: vec3<f32>, frag_px: vec2<f32>, amount: f32) -> vec3<f32> {
  let n = hash12(floor(frag_px)) + hash12(floor(frag_px) + vec2<f32>(17.0, 31.0)) - 1.0;
  return clamp(rgb + vec3<f32>(n * amount), vec3<f32>(0.0), vec3<f32>(1.0));
}
```

### 2. Diamond Dots (`#16 Autumn ridge` style — warm tactile geometric screen)

In each `cell × cell` square (`13 px` hero, `8 px` subtle chrome), draw a centered Manhattan-distance
diamond (`|dx| + |dy| <= r`) whose radius `r` and lightness lift scale gently with the cell's
sampled gradient luminance.

**Canvas 2D / Rust CPU tile generator logic:**
```ts
// cell = 13 (hero) or 8 (chrome); strength = 0.14 (hero) or 0.055 (chrome)
for (let y = cell / 2; y < height; y += cell) {
  const t = y / height
  const base = sampleGradient(stops, t) // [r, g, b] in 0..1
  const lum = 0.2126 * base[0] + 0.7152 * base[1] + 0.0722 * base[2]
  const radius = cell * (0.14 + 0.28 * Math.pow(lum, 0.85))
  const tint = lum > 0.5 ? liftRgb(base, +strength) : liftRgb(base, +strength * 0.85)
  for (let x = cell / 2; x < width; x += cell) {
    drawDiamond(ctx, x, y, radius, tint)
  }
}
```

**WGSL SDF diamond micro-lattice (single pass, crisp at any DPI):**
```wgsl
fn apply_diamond_dots(rgb: vec3<f32>, frag_px: vec2<f32>, cell: f32, strength: f32) -> vec3<f32> {
  let uv = fract(frag_px / cell) - 0.5;
  let lum = dot(rgb, vec3<f32>(0.2126, 0.7152, 0.0722));
  let r = 0.14 + 0.26 * pow(lum, 0.85);
  let d = abs(uv.x) + abs(uv.y);
  let aa = 1.2 / cell;
  let mask = 1.0 - smoothstep(r - aa, r + aa, d);
  return clamp(rgb + vec3<f32>(mask * strength * (0.45 + 0.55 * lum)), vec3<f32>(0.0), vec3<f32>(1.0));
}
```

### 3. Luminance-Mapped Micro-Digits (`#04 Kyoto dusk` style — dev-tool typographic weave)

Populate a deterministic `15 px` grid with monospace digits `0–9` (never random per frame — hash
`(col, row)` with a fixed seed). Modulate opacity (`0.06–0.18`) and slight highlight/shadow shift
from the underlying gradient stop luminance so bright bands glow through crisp figures while dark
indigo regions remain whisper-quiet.

```ts
// Deterministic Murmur3 cell hash — static across frames (photosensitivity-safe, no parity banding)
function cellDigit(col: number, row: number): string {
  let h = (Math.imul(col | 0, 0x27d4eb2d) ^ Math.imul(row | 0, 0x165667b1) ^ 0x9e3779b9) >>> 0
  h = Math.imul(h ^ (h >>> 16), 0x85ebca6b) >>> 0
  h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35) >>> 0
  return String(((h ^ (h >>> 16)) >>> 0) % 10)
}
```
- **Font:** `JetBrains Mono` / `IBM Plex Mono` / system `Consolas`, size `Math.round(cell * 0.68)`,
  `textAlign = "center"`, `textBaseline = "middle"`.
- **UI rule:** Use **only** on non-text framing bands (Workbench header banner, splash/welcome art,
  theme swatch cards, empty-state backdrop). Never place digits directly behind interactive result
  rows or search inputs.

### 4. Other Families (Quick Recipes)

- **Hatching / Engraving (`01`, `06`):** `repeating-linear-gradient(-45deg, transparent 0 9px, rgb(255 255 255 / 0.06) 9px 11px)` (layer 2–3 angles at `9 px` gated by luminance thresholds for `#06 Moss light`).
- **Flow / Wave lines (`02`, `11`):** Low-frequency sinusoidal displacement `y_offset = A * sin(x * f + phase(row))` stroked at `1 px` with `0.08–0.15` luminance contrast.
- **Fluted glass (`10`):** Repeating `14 px` vertical cylinder shading (`linear-gradient(90deg, rgb(0 0 0 / 0.14), rgb(255 255 255 / 0.10) 42%, rgb(0 0 0 / 0.18))`) blended with `soft-light`.
- **Contour bands (`12`):** Quantize OKLCH lightness `L` into `5.5%` steps with a subtle `1 px` anti-aliased iso-line at step boundaries.
- **Ordered Bayer 8×8 / Pixel dither (`17`, `18`):** Compare fractional ramp position against normalized `8×8` Bayer threshold matrix (`bayer8[y % 8][x % 8] / 64`) on `5 px` or `10 px` cells to step cleanly between adjacent stops.
- **CRT scanlines (`19`):** Repeating `18 px` RGB phosphor triad columns + subtle horizontal `3 px` scanline attenuation (`0.08` max opacity — static, never animated).
