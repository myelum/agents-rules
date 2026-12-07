#!/usr/bin/env node
import { contrast, format, inGamut } from './oklch.mjs'

const [name, hueArg, chromaArg] = process.argv.slice(2)
if (!name || hueArg === undefined) {
  console.error('usage: palette.mjs <name> <hue 0-360> [peak chroma, default 0.20; use 0.03 for a neutral]')
  process.exit(64)
}
const hue = Number(hueArg)
const peak = Number(chromaArg ?? 0.2)
const STEPS = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950]
const LIGHTNESS = [0.975, 0.94, 0.89, 0.82, 0.72, 0.64, 0.56, 0.49, 0.43, 0.38, 0.27]
const CHROMA = peak <= 0.05 ? [0.15, 0.25, 0.35, 0.5, 0.8, 1, 1, 1, 1, 0.95, 0.9] : [0.07, 0.15, 0.28, 0.48, 0.75, 0.93, 1, 0.95, 0.8, 0.62, 0.4]
const white = { l: 1, c: 0, h: 0 }
const black = { l: 0, c: 0, h: 0 }

console.log(`/* ${name}: hue ${hue}, peak chroma ${peak}; ratios are WCAG contrast vs white / vs black */`)
STEPS.forEach((step, i) => {
  const color = { l: LIGHTNESS[i], c: peak * CHROMA[i], h: hue }
  while (!inGamut(color) && color.c > 0) color.c = Math.max(0, color.c - 0.002)
  const onWhite = contrast(color, white).toFixed(2)
  const onBlack = contrast(color, black).toFixed(2)
  console.log(`--${name}-${step}: ${format(color)}; /* ${onWhite} / ${onBlack} */`)
})
