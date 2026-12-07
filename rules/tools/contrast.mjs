#!/usr/bin/env node
import { contrast, parse } from './oklch.mjs'

const [fg, bg] = process.argv.slice(2)
if (!fg || !bg) {
  console.error('usage: contrast.mjs "oklch(L C H)" "oklch(L C H)"')
  process.exit(64)
}
const ratio = contrast(parse(fg), parse(bg))
const verdict = (min) => (ratio >= min ? 'pass' : 'FAIL')
console.log(`${ratio.toFixed(2)}:1  body text (4.5) ${verdict(4.5)} · large text and UI parts (3.0) ${verdict(3)} · AAA body (7.0) ${verdict(7)}`)
process.exit(ratio >= 4.5 ? 0 : 1)
