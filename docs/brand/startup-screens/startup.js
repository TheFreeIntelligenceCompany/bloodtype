// BloodType startup screen prototypes. One renderer, two outputs:
//   terminal:  node startup.js <capillaries|vessel|flow|drip|stream|pulse|card|moon> [--still SECONDS]
//   browser:   index.html draws the same character cells on a canvas
// Every cell is something a truecolor terminal can show: a character with a
// foreground and background, or a half block (two pixels per cell).
(function (root) {
'use strict'

const C = {
  bg: [9, 9, 9], bone: [242, 242, 242], muted: [162, 162, 162], dim: [137, 137, 137],
  accent: [244, 71, 95], border: [166, 51, 70], blood: [220, 31, 58], deep: [74, 6, 18],
  green: [163, 184, 140], faint: [38, 38, 38], input: [26, 11, 15],
}
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x
const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]
const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k]
const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k]
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t) }
const hash = n => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s) }
const hash2 = (x, y) => hash(x * 1.37 + y * 57.31)
const noise = (x, y) => {
  const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j
  const u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g)
  return (hash2(i, j) * (1 - u) + hash2(i + 1, j) * u) * (1 - v) + (hash2(i, j + 1) * (1 - u) + hash2(i + 1, j + 1) * u) * v
}
const smin = (a, b, k) => { const h = clamp(0.5 + 0.5 * (b - a) / k); return b + (a - b) * h - k * h * (1 - h) }
const easeOut = t => 1 - Math.pow(1 - clamp(t), 3)

// ---------------------------------------------------------------- screen
class Screen {
  constructor(w, h) { this.w = w; this.h = h; this.px = new Array(w * h * 2); this.ch = new Array(w * h) }
  clear(c = C.bg) { this.px.fill(c); this.ch.fill(null) }
  set(x, y, c) { if (x >= 0 && y >= 0 && x < this.w && y < this.h * 2) this.px[y * this.w + x] = c }
  get(x, y) { return this.px[clamp(y, 0, this.h * 2 - 1) * this.w + clamp(x, 0, this.w - 1)] }
  blend(x, y, c, a) { if (a > 0 && x >= 0 && y >= 0 && x < this.w && y < this.h * 2) this.px[y * this.w + x] = mix(this.px[y * this.w + x], c, clamp(a)) }
  text(x, y, s, fg = C.bone, bold = false) {
    if (y < 0 || y >= this.h) return x
    for (const c of s) { if (x >= 0 && x < this.w) this.ch[y * this.w + x] = c === ' ' ? null : { c, fg, bold }; x++ }
    return x
  }
  // cell -> { c, fg, bg, bold }
  cell(x, y) {
    const t = this.px[y * 2 * this.w + x], b = this.px[(y * 2 + 1) * this.w + x], o = this.ch[y * this.w + x]
    if (o) return { c: o.c, fg: o.fg, bg: mix(t, b, 0.5), bold: o.bold }
    return { c: '▀', fg: t, bg: b }
  }
}

// ---------------------------------------------------------------- wordmark
// Lowercase slab letters on the same grid as the "t" in docs/brand/icon-512.png:
// 3-unit strokes, 14-unit ascender. Rects are x, y, w, h. The two smaller cuts are
// drawn for their size, because scaling the big one down blurs its edges.
const GLYPH = {
  b: [9, [0, 0, 3, 14], [3, 4, 5, 3], [6, 5, 3, 8], [3, 11, 5, 3]],
  l: [6, [0, 0, 3, 13], [1, 11, 5, 3]],
  o: [9, [1, 4, 7, 3], [1, 11, 7, 3], [0, 5, 3, 8], [6, 5, 3, 8]],
  d: [9, [6, 0, 3, 14], [1, 4, 5, 3], [0, 5, 3, 8], [1, 11, 5, 3]],
  t: [10, [0, 4, 3, 3], [3, 0, 3, 13], [6, 4, 4, 3], [4, 11, 6, 3]],
  y: [9, [0, 4, 3, 9], [6, 4, 3, 13], [1, 11, 5, 3], [1, 15, 7, 3]],
  p: [9, [0, 4, 3, 14], [3, 4, 5, 3], [6, 5, 3, 8], [3, 11, 5, 3]],
  e: [9, [1, 4, 7, 3], [0, 5, 3, 8], [6, 5, 3, 5], [3, 8, 6, 2], [1, 11, 8, 3]],
  A: [10, [1, 0, 8, 3], [0, 1, 3, 13], [7, 1, 3, 13], [3, 7, 4, 3]],
  B: [10, [0, 0, 3, 14], [3, 0, 6, 3], [3, 5.5, 6, 3], [3, 11, 6, 3], [7, 1, 3, 5], [7, 8, 3, 5]],
  O: [10, [1, 0, 8, 3], [1, 11, 8, 3], [0, 1, 3, 12], [7, 1, 3, 12]],
  '+': [8, [2.5, 3, 3, 8], [0, 5.5, 8, 3]],
  '-': [8, [0, 5.5, 8, 3]],
}
const MEDIUM = {
  b: [6, [0, 0, 2, 10], [2, 3, 3, 2], [4, 4, 2, 5], [2, 8, 3, 2]],
  l: [4, [0, 0, 2, 9], [1, 8, 3, 2]],
  o: [6, [1, 3, 4, 2], [1, 8, 4, 2], [0, 4, 2, 5], [4, 4, 2, 5]],
  d: [6, [4, 0, 2, 10], [1, 3, 3, 2], [0, 4, 2, 5], [1, 8, 3, 2]],
  t: [6, [0, 3, 6, 2], [2, 0, 2, 9], [3, 8, 3, 2]],
  y: [6, [0, 3, 2, 6], [4, 3, 2, 9], [1, 8, 3, 2], [1, 11, 4, 2]],
  p: [6, [0, 3, 2, 10], [2, 3, 3, 2], [4, 4, 2, 5], [2, 8, 3, 2]],
  e: [6, [1, 3, 4, 1], [0, 4, 2, 5], [4, 4, 2, 3], [2, 6, 2, 1], [1, 9, 5, 1]],
}
const SMALL = {
  b: [4, [0, 0, 1, 7], [1, 2, 2, 1], [3, 3, 1, 3], [1, 6, 2, 1]],
  l: [2, [0, 0, 1, 6], [1, 6, 1, 1]],
  o: [4, [1, 2, 2, 1], [0, 3, 1, 3], [3, 3, 1, 3], [1, 6, 2, 1]],
  d: [4, [3, 0, 1, 7], [1, 2, 2, 1], [0, 3, 1, 3], [1, 6, 2, 1]],
  t: [3, [0, 2, 3, 1], [1, 0, 1, 6], [2, 6, 1, 1]],
  y: [4, [0, 2, 1, 4], [3, 2, 1, 6], [1, 6, 2, 1], [1, 8, 2, 1]],
  p: [4, [0, 2, 1, 7], [1, 2, 2, 1], [3, 3, 1, 3], [1, 6, 2, 1]],
  e: [4, [1, 2, 2, 1], [0, 3, 1, 3], [3, 3, 1, 1], [1, 4, 3, 1], [1, 6, 3, 1]],
}
const CUTS = [[GLYPH, 2, 18, 14], [MEDIUM, 1, 13, 10], [SMALL, 1, 9, 7]]
function wordmark(word, maxWidth) {
  const width = ([font, gap]) => [...word].reduce((n, c) => n + (font[c] || [99])[0] + gap, -gap)
  const fit = CUTS.find(c => width(c) <= maxWidth) || CUTS[word === 'bloodtype' ? 2 : 0], [font, gap, high, base] = fit
  let x = 0; const rects = []
  for (const c of word) { const [w, ...rs] = font[c]; for (const r of rs) rects.push([r[0] + x, r[1], r[2], r[3]]); x += w + gap }
  const w = x - gap, s = Math.min(1, maxWidth / w)
  // Signed distance in pixels, negative inside. A little smoothing fuses the joints.
  const sdf = (px, py) => {
    const ux = px / s, uy = py / s; let d = 1e9
    for (const [rx, ry, rw, rh] of rects) {
      const qx = Math.abs(ux - rx - rw / 2) - rw / 2, qy = Math.abs(uy - ry - rh / 2) - rh / 2
      const e = Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0)
      if (e < d) d = e
    }
    return d * s
  }
  return { w: Math.round(w * s), h: high * s, base: base * s, s, sdf }
}
function drawMark(scr, m, x0, y0, color, alpha = () => 1) {
  for (let y = 0; y < m.h + 1; y++) for (let x = -1; x <= m.w; x++) {
    const a = clamp(0.5 - m.sdf(x + 0.5, y + 0.5))
    if (a > 0) scr.blend(x0 + x, y0 + y, typeof color === 'function' ? color(x, y) : color, a * alpha(x, y))
  }
}

// Shades a signed distance grid as thick glossy liquid.
function liquid(scr, x0, y0, w, h, sdf, r = 2.2, tint = null) {
  const W = w + 2, H = new Float32Array(W * (h + 2)), D = new Float32Array(W * (h + 2))
  for (let y = 0; y < h + 2; y++) for (let x = 0; x < W; x++) {
    const d = sdf(x - 0.5, y - 0.5); D[y * W + x] = d
    const t = clamp(-d / r); H[y * W + x] = Math.sqrt(1 - (1 - t) * (1 - t)) * r
  }
  for (let y = 1; y <= h; y++) for (let x = 1; x <= w; x++) {
    const i = y * W + x, a = clamp(0.5 - D[i]); if (a <= 0) continue
    const nx = H[i - 1] - H[i + 1], ny = H[i - W] - H[i + W], l = Math.hypot(nx, ny, 1.5)
    const diff = clamp((nx * -0.45 + ny * -0.65 + 1.5 * 0.62) / l)
    const spec = Math.pow(clamp((nx * -0.42 + ny * -0.62 + 1.5 * 0.66) / l), 26)
    let c = mix([84, 3, 16], [236, 28, 54], diff * 1.08)
    c = add(c, [255, 190, 190], spec * 0.55)
    if (tint) c = tint(c, x - 1, y - 1)
    scr.blend(x0 + x - 1, y0 + y - 1, c.map(v => Math.min(255, v)), a)
  }
}

// ---------------------------------------------------------------- shared chrome
const S = { path: '~/develop/typo-blood', model: 'anthropic/claude-opus-5-6', version: '0.1.51' }
function segs(scr, x, y, parts) { for (const [s, c, b] of parts) x = scr.text(x, y, s, c, b); return x }
const len = parts => parts.reduce((n, [s]) => n + [...s].length, 0)
function center(scr, y, parts, alpha = 1) {
  segs(scr, Math.floor((scr.w - len(parts)) / 2), y, parts.map(([s, c, b]) => [s, mix(C.bg, c, alpha), b]))
}
function chrome(scr, t, info = true) {
  const { w, h } = scr, top = h - 4
  // Everything under the art sits on the plain canvas so the prompt stays readable.
  for (let y = (top - (info ? 4 : 0)) * 2; y < h * 2; y++) for (let x = 0; x < w; x++) scr.set(x, y, C.bg)
  for (let y = top - (info ? 4 : 0); y < h; y++) for (let x = 0; x < w; x++) scr.ch[y * w + x] = null
  const a = smooth(0.2, 0.9, t)
  if (info) {
    center(scr, top - 3, [[S.path, C.muted], ['   ', C.dim], ['● ', C.green], [S.model, C.bone], ['   ', C.dim], [S.version, C.dim]], a)
    const hints = [['/model', 'switch'], ['/help', 'commands'], ['/tutorial', 'tour'], ['@', 'files'], ['!', 'shell'], ['/panel', 'control']]
    const parts = []
    for (const [k, v] of hints) { if (len(parts) + k.length + v.length + 4 > w - 4) break; if (parts.length) parts.push(['   ', C.dim]); parts.push([k, C.accent], [' ' + v, C.dim]) }
    center(scr, top - 2, parts, a)
  }
  scr.text(1, top, '╭' + '─'.repeat(w - 4) + '╮', C.border)
  scr.text(1, top + 1, '│', C.border); scr.text(w - 2, top + 1, '│', C.border)
  scr.text(1, top + 2, '╰' + '─'.repeat(w - 4) + '╯', C.border)
  scr.text(3, top + 1, '›', C.blood, true)
  if ((t * 1.6) % 2 < 1.2) scr.text(5, top + 1, '█', C.bone)
  scr.text(7, top + 1, 'What are we building?', C.dim)
}
const hero = scr => (scr.h - 8) * 2   // pixel rows above the info lines

// ---------------------------------------------------------------- 1 · DRIP
function drip(scr, t) {
  scr.clear()
  const H = hero(scr), m = wordmark('bloodtype', scr.w - 8)
  const x0 = Math.floor((scr.w - m.w) / 2), y0 = Math.max(2, Math.floor(H * 0.12))
  const pool = H - 4.5 - 2.5 * smooth(1, 9, t)
  // Drips start where a letter actually has a bottom edge.
  const spots = [0.015, 0.13, 0.245, 0.29, 0.36, 0.405, 0.475, 0.53, 0.64, 0.735, 0.805, 0.965].map((u, i) => {
    const x = Math.floor(u * m.w) + 0.5; let y = Math.floor(m.h)
    while (y > 0 && m.sdf(x, y) > -0.4) y--
    return { x, y, i, period: 4.6 + hash(i) * 4.5, off: hash(i + 40) * 5 }
  }).filter(d => d.y > m.base * 0.7 && (m.base > 7 || d.i % 2 === 0))
  const fat = m.base > 10 ? 1 : 0.62
  const blobs = [], waves = []
  for (const d of spots) {
    const tt = t - 0.5 - d.off * 0.35; if (tt < 0) continue
    const p = (tt % d.period) / d.period, reach = pool - (y0 + d.y)
    const hang = reach * (0.22 + 0.33 * hash(d.i + 9))
    const base = Math.min(1, tt / d.period + 0.25)         // a residue stays after the first drop
    const grow = p < 0.62 ? easeOut(p / 0.62) : 1 - 0.55 * easeOut((p - 0.62) / 0.3)
    const L = Math.max(1, hang * (0.3 * base + 0.7 * grow)), r = (0.75 + 0.55 * hash(d.i + 3)) * fat
    blobs.push({ x: d.x, y: d.y - 1, L, r, bulb: r + 0.75 * fat * (p < 0.62 ? grow : 0.25) })
    if (p >= 0.62) {
      const f = (p - 0.62) * d.period, y = d.y + hang + 46 * f * f
      if (y0 + y < pool) blobs.push({ x: d.x, y, L: 0.4 + f * 2.2, r: 0.5, bulb: 1.35 })
      const hit = Math.sqrt((reach - hang) / 46); if (f > hit) waves.push({ x: x0 + d.x, age: f - hit })
    }
  }
  const surface = x => {
    let y = pool + 0.35 * Math.sin(x * 0.16 + t * 1.3) + 0.25 * Math.sin(x * 0.07 - t * 0.9)
    for (const w of waves) { const q = Math.abs(x - w.x); y -= 1.7 * Math.exp(-w.age * 2.2) * Math.cos(q * 0.42 - w.age * 8) * Math.exp(-Math.pow(q - w.age * 15, 2) / 70) }
    return y - y0
  }
  const surf = new Float32Array(scr.w + 4); for (let x = -2; x < scr.w + 2; x++) surf[x + 2] = surface(x)
  liquid(scr, 0, y0, scr.w, H - y0, (px, py) => {
    const x = px - x0
    let d = py < m.h + 2 ? m.sdf(x, py) : 1e9
    for (const b of blobs) {
      if (Math.abs(x - b.x) > 6) continue
      const k = clamp((py - b.y) / b.L), rad = b.r * (1 - 0.45 * Math.sin(k * Math.PI)) + (b.bulb - b.r) * smooth(0.6, 1, k)
      d = smin(d, Math.hypot(x - b.x, py - (b.y + k * b.L)) - rad, 1.1 * fat)
    }
    const s = surf[clamp(Math.round(px) + 2, 0, scr.w + 3)] - py
    return s < 8 ? smin(d, s, 1.4) : d
  }, 2.2, (c, x, y) => {
    const wet = smooth(0, 1.2, t * 1.4 - x / scr.w * 0.9)            // bone soaks through to red
    c = y < m.h + 1 ? mix(mix(C.bone, [120, 116, 112], y / m.h * 0.4), c, wet) : c
    return y + y0 > pool + 1 ? mul(c, 1 - 0.13 * (y + y0 - pool)) : c
  })
  chrome(scr, t)
}

// ---------------------------------------------------------------- 2 · BLOODSTREAM
const CELLS = Array.from({ length: 30 }, (_, i) => {
  const z = Math.pow(hash(i + 1), 0.8)                    // 0 far, 1 near
  return { i, z, R: 3.2 + z * 7.5, y: hash(i + 70), v: 5 + z * 17, off: hash(i + 130), a: hash(i + 9) * 6.3, b: hash(i + 19) * 6.3, wa: 0.35 + hash(i + 29) * 0.7, wb: 0.25 + hash(i + 39) * 0.6 }
}).sort((a, b) => a.z - b.z)
function redCell(scr, cx, cy, R, a, b, light, fog) {
  const ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b)
  const f = (x, y, z) => {                                 // biconcave disc, local axis = y
    const y1 = y * ca - z * sa, z1 = y * sa + z * ca, x1 = x * cb - y1 * sb, y2 = x * sb + y1 * cb
    const r = Math.hypot(x1, z1), th = 0.13 + 0.23 * smooth(0.05, 0.68, r)
    return Math.hypot(Math.max(r - 0.7, 0), y2) - th
  }
  const n = Math.ceil(R * 1.1)
  for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) {
    const x = (Math.floor(cx) + i + 0.5 - cx) / R, y = (Math.floor(cy) + j + 0.5 - cy) / R
    if (x * x + y * y > 1.25) continue
    let z = -1.1, d = 1, near = 1
    for (let k = 0; k < 22 && z < 1.1; k++) { d = f(x, y, z); if (d < near) near = d; if (d < 0.012) break; z += Math.max(d * 0.75, 0.012) }
    const cov = d < 0.012 ? 1 : clamp(1 - near * R * 1.3); if (cov <= 0) continue
    if (d >= 0.012) z = 0
    const e = 0.03, nx = f(x + e, y, z) - f(x - e, y, z), ny = f(x, y + e, z) - f(x, y - e, z), nz = f(x, y, z + e) - f(x, y, z - e), l = Math.hypot(nx, ny, nz) || 1
    const df = clamp((-nx * 0.45 - ny * 0.62 - nz * 0.64) / l), rim = Math.pow(1 - clamp(-nz / l), 2.5), sp = Math.pow(df, 22)
    let c = mix([64, 4, 14], [224, 34, 54], df)
    c = add(add(c, [150, 26, 40], rim * 0.45), [255, 170, 160], sp * 0.4)
    scr.blend(Math.floor(cx) + i, Math.floor(cy) + j, mix([20, 5, 9], c, fog).map(v => Math.min(255, v * light)), cov)
  }
}
function stream(scr, t) {
  scr.clear()
  const H = hero(scr), W = scr.w, beat = Math.pow(Math.max(0, Math.sin(t * 3.6)), 6)
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {   // plasma
    const v = noise(x * 0.045 - t * 0.55, y * 0.11), k = Math.pow(Math.sin((y + 0.5) / H * Math.PI), 0.7)
    scr.set(x, y, mix(C.bg, [50, 8, 17], k * (0.25 + 0.75 * v)))
  }
  const m = wordmark('bloodtype', W - 14), x0 = Math.floor((W - m.w) / 2), y0 = Math.floor((H - m.h) / 2)
  const adv = t + 0.05 * Math.sin(t * 3.6) * 3 + 6 * (1 - Math.exp(-t * 1.6))   // rushes in, then settles
  const paint = c => {
    const span = W + c.R * 4, x = ((c.off * span + adv * c.v) % span) - c.R * 2
    const y = H * (front.includes(c) ? 0.86 : 0.06 + 0.88 * c.y) + Math.sin(t * 0.6 + c.i) * 1.5
    redCell(scr, x, y, c.R * Math.min(1, H / 50) * (1 + 0.02 * beat), c.a + t * c.wa, c.b + t * c.wb, 1, 0.22 + 0.78 * c.z)
  }
  const front = CELLS.slice(-1)                            // one near cell crosses the name
  for (const c of CELLS) if (!front.includes(c)) paint(c)
  // Darken around the letters so the name wins over the cells behind it.
  const sh = smooth(0.3, 1.2, t)
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const d = m.sdf(x - x0 + 0.5, y - y0 + 0.5); if (d < 4.5) scr.set(x, y, mul(scr.get(x, y), 1 - 0.8 * sh * smooth(4.5, 0, d)))
  }
  drawMark(scr, m, x0, y0, (x, y) => mix([255, 250, 246], [206, 196, 194], y / m.h), () => sh)
  for (const c of front) paint(c)
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {   // vessel walls
    const e = Math.min(y, H - 1 - y) + 1.2 * noise(x * 0.08 - t * 0.2, y < H / 2 ? 3 : 9) - 0.5
    if (e < 4) scr.set(x, y, mul(scr.get(x, y), clamp(e / 4)))
  }
  chrome(scr, t)
}

// ---------------------------------------------------------------- 3 · PULSE
const RAMP = ' .:-=+*#%@'
const ecg = p => {                                         // p in 0..1, one heartbeat
  const g = (c, w, a) => a * Math.exp(-Math.pow((p - c) / w, 2))
  return g(0.18, 0.03, 0.14) + g(0.275, 0.009, -0.16) + g(0.3, 0.011, 1) + g(0.328, 0.011, -0.34) + g(0.5, 0.045, 0.24)
}
function heart(scr, cx, cy, size, t, beat) {
  const k = 1 + 0.11 * beat, rot = Math.sin(t * 0.55) * 0.55, cr = Math.cos(rot), sr = Math.sin(rot)
  const f = (x, y, z) => { const a = x * x + 2.25 * z * z + y * y - 1; return a * a * a - x * x * y * y * y - 0.1125 * z * z * y * y * y }
  const n = Math.ceil(size * 1.45)
  for (let j = -Math.ceil(n / 2); j <= n / 2; j++) for (let i = -n; i <= n; i++) {
    const X = i / size / k, Y = -(j * 2) / size / k + 0.08
    let prev = 1, hit = null
    for (let s = 0; s < 34; s++) {
      const Z = -1.3 + s * 0.077, x = X * cr + Z * sr, z = -X * sr + Z * cr, v = f(x, Y, z)
      if (v < 0) { const q = prev / (prev - v || 1); hit = Z - 0.077 * (1 - q); break } prev = v
    }
    if (hit === null) continue
    const g = (dx, dy, dz) => { const Xx = X + dx, Zz = hit + dz; return f(Xx * cr + Zz * sr, Y + dy, -Xx * sr + Zz * cr) }
    const e = 0.02, nx = g(e, 0, 0) - g(-e, 0, 0), ny = g(0, e, 0) - g(0, -e, 0), nz = g(0, 0, e) - g(0, 0, -e), l = Math.hypot(nx, ny, nz) || 1
    const d = clamp((-nx * 0.45 + ny * 0.55 - nz * 0.7) / l), sp = Math.pow(d, 18)
    const vein = Math.abs(noise(X * 4 + 7, Y * 4) - 0.5) < 0.03 ? 0.18 : 0
    const v = clamp(0.2 + Math.pow(d, 0.8) * 0.85 - vein), ch = RAMP[Math.max(1, Math.min(9, Math.round(v * 9)))]
    const c = add(mix([120, 8, 26], [255, 48, 72], v), [255, 190, 180], sp * 0.6 + beat * 0.12)
    scr.text(Math.round(cx) + i, Math.round(cy) + j, ch, c.map(q => Math.min(255, q)), v > 0.6)
  }
}
function pulse(scr, t) {
  scr.clear()
  const W = scr.w, rows = scr.h - 8, H = rows * 2, PER = 1.25
  const ph = (t % PER) / PER, since = (ph - 0.3 + 1) % 1 * PER, beat = Math.exp(-since * 6) + 0.45 * Math.exp(-Math.pow((since - 0.28) / 0.07, 2))
  const band = Math.max(4, Math.floor(rows * 0.26)), size = Math.min(W * 0.135, (rows - band) * 0.78), hx = Math.floor(size * 1.6), hy = Math.floor((rows - band) * 0.54)
  for (let y = 0; y < H; y++) for (let x = 0; x < Math.min(W, hx * 3); x++) {      // glow
    const d = Math.hypot(x - hx, y - hy * 2) / size; scr.set(x, y, mix(C.bg, [92, 6, 22], clamp(1.05 - d * 0.5) * (0.22 + 0.5 * beat) * smooth(0, 0.6, t)))
  }
  heart(scr, hx, hy, size, t, beat)
  const lx = Math.floor(hx + size * 1.45), m = wordmark('bloodtype', W - lx - 4), my = Math.floor(hy * 2 - m.base / 2)
  const flash = clamp(beat) * 0.55
  drawMark(scr, m, lx, my, (x, y) => mix(mix(C.bone, [196, 188, 186], y / m.h), C.accent, flash), x => smooth(0, 0.12, t / 1.1 - x / m.w))
  // Braille trace: 2x4 dots a cell, so the line is far finer than the half blocks.
  const by = rows - band, dots = new Map()
  const head = (t * 0.42 % 1) * W * 2, speed = W * 2 * 0.42
  let py = null
  for (let dx = 0; dx < W * 2; dx++) {
    const age = ((head - dx + W * 2) % (W * 2)) / speed, when = t - age; if (when < 0) { py = null; continue }
    const v = ecg((when % PER) / PER), y = Math.round((0.72 - v * 0.66) * (band * 4 - 1))
    const a = Math.pow(clamp(1 - age / 2.25), 1.4)
    const from = py === null || age > 2.36 ? y : py
    for (let q = Math.min(from, y); q <= Math.max(from, y); q++) {
      const key = (Math.floor(q / 4) + by) * W + (dx >> 1), o = dots.get(key) || { b: 0, a: 0 }
      o.b |= [[1, 2, 4, 64], [8, 16, 32, 128]][dx & 1][((q % 4) + 4) % 4]; o.a = Math.max(o.a, a); dots.set(key, o)
    }
    py = y
  }
  for (let y = by; y < rows; y++) for (let x = 0; x < W; x++) if (y % 2 === 0 && x % 6 === 2 && !scr.ch[y * W + x]) scr.text(x, y, '·', [48, 14, 21])
  for (const [key, o] of dots) if (o.a > 0.03) {
    const c = o.a > 0.94 ? [255, 235, 230] : mix([40, 8, 16], [244, 50, 76], o.a)
    scr.text(key % W, Math.floor(key / W), String.fromCharCode(0x2800 + o.b), c, true)
  }
  chrome(scr, t)
}

// ---------------------------------------------------------------- 4 · TYPING CARD
function card(scr, t) {
  scr.clear()
  const W = scr.w, rows = scr.h - 8, H = rows * 2
  const wells = [['ANTI-A', 'model', true, 'connected'], ['ANTI-B', 'tools', true, '3 servers'], ['ANTI-D', 'skills', true, '12 loaded'], ['CONTROL', 'terminal', false, 'truecolor']]
  const resultW = Math.floor(W * 0.27), area = W - resultW - 4, step = area / 4
  const R = Math.min(step * 0.43, (rows - 11) * 0.98), cy = Math.floor(H * 0.55)
  const roomy = H > 44, m = wordmark('bloodtype', 62)
  if (!roomy) scr.text(3, 1, 'bloodtype', C.bone, true)
  else drawMark(scr, m, 3, 2, C.bone, x => smooth(0, 0.2, t * 1.6 - x / m.w))
  wells.forEach(([reagent, name, on, note], i) => {
    const cx = 3 + step * (i + 0.5), t0 = 0.35 + i * 0.32, hit = t0 + 0.38, age = t - hit
    for (let y = Math.floor(cy - R - 2); y <= cy + R + 2; y++) for (let x = Math.floor(cx - R - 2); x <= cx + R + 2; x++) {
      const dx = x + 0.5 - cx, dy = y + 0.5 - cy, d = Math.hypot(dx, dy), ring = clamp(1 - Math.abs(d - R) * 0.9)
      if (d < R) scr.set(x, y, mix([19, 17, 17], [28, 24, 24], clamp((dy + R) / R / 2)))
      scr.blend(x, y, [112, 92, 94], ring * 0.7)
      if (age <= 0) continue
      const ang = Math.atan2(dy, dx), rr = R * 0.86 * easeOut(age / 0.55) * (1 + 0.035 * Math.sin(ang * 3 + i * 2) + 0.025 * Math.sin(ang * 5 - i))
      const cov = clamp(rr - d + 0.5); if (cov <= 0) continue
      const nz = d / rr, sheen = clamp(1 - Math.hypot(dx + R * 0.34, dy + R * 0.4) / (R * 0.42))
      let c = mix([190, 20, 42], [112, 6, 24], Math.pow(nz, 3)); c = add(c, [255, 170, 170], sheen * sheen * 0.45)
      if (on) {                                            // agglutination: cells pull into clumps
        const q = smooth(0.35, 1.9, age), a = Math.cos(t * 0.05) * 1, u = dx * 0.27 * a - dy * 0.05 + i * 31, v = dy * 0.27 + i * 17
        let f1 = 9, f2 = 9, id = 0
        const iu = Math.floor(u), iv = Math.floor(v)
        for (let b = -1; b <= 1; b++) for (let g = -1; g <= 1; g++) {
          const X = iu + g + 0.5 + 0.42 * Math.sin(6.3 * hash2(iu + g, iv + b) + t * 0.5), Y = iv + b + 0.5 + 0.42 * Math.cos(6.3 * hash2(iv + b, iu + g) + t * 0.4)
          const e = Math.hypot(X - u, Y - v); if (e < f1) { f2 = f1; f1 = e; id = hash2(iu + g, iv + b) } else if (e < f2) f2 = e
        }
        const clump = smooth(0.06, 0.3, f2 - f1), body = mix([120, 6, 24], [236, 40, 62], clamp(1.05 - f1 * 1.2 + id * 0.25))
        c = mix(c, mix([52, 13, 19], body, clump), q)
      }
      scr.blend(x, y, c.map(z => Math.min(255, z)), cov)
    }
    if (t > t0 && t < hit) {                               // the falling drop
      const f = (t - t0) / 0.38, y = cy - (cy + 4) * (1 - f * f)
      for (let b = -4; b <= 3; b++) for (let a = -2; a <= 2; a++) scr.blend(Math.floor(cx) + a, Math.floor(y) + b, C.blood, clamp(1.9 - Math.hypot(a, b < 0 ? b * 0.5 : b)))
    }
    const mid = (y, s, c, bold) => scr.text(Math.round(cx - s.length / 2), y, s, c, bold), ly = Math.ceil((cy + R) / 2) + 1, done = age > 1.1
    mid(Math.floor((cy - R) / 2) - 2, reagent, C.dim)
    mid(ly, name, C.bone, true)
    mid(ly + 1, done ? note : 'checking', done ? (on ? C.accent : C.muted) : C.dim)
  })
  const a = smooth(2.5, 3.1, t), g = wordmark('AB+', resultW - 6), gx = W - resultW + Math.floor((resultW - g.w) / 2) - 1, gy = Math.floor(cy - g.h * 0.39)
  for (let y = roomy ? 5 : 2; y < rows - 1; y++) scr.text(W - resultW - 1, y, '│', [58, 28, 34])
  scr.text(W - resultW + 2, Math.floor((cy - R) / 2) - 2, 'YOUR TYPE', C.dim)
  if (a > 0) {
    liquid(scr, gx - 1, gy - 1, g.w + 2, Math.ceil(g.h) + 2, (x, y) => g.sdf(x - 1, y - 1) + (1 - a) * 2.5, g.base > 10 ? 2 : 1.2)
    const ly = Math.ceil((cy + R) / 2) + 1
    scr.text(W - resultW + 2, ly, roomy ? 'Universal recipient' : 'Takes anything', mix(C.bg, C.bone, a), true)
    scr.text(W - resultW + 2, ly + 1, roomy ? 'everything connected' : 'all connected', mix(C.bg, C.accent, a))
  }
  chrome(scr, t)
}

// ---------------------------------------------------------------- 5 · BLOOD MOON
function moon(scr, t) {
  scr.clear()
  const W = scr.w, H = hero(scr), hz = Math.floor(H * 0.64), R = Math.min(H * 0.45, W * 0.27)
  const cx = W / 2, rise = easeOut(t / 2.4), cy = hz - R * 0.12 - (R * 0.44) * rise + (1 - rise) * R * 0.9
  const m = wordmark('bloodtype', W - 14), x0 = Math.floor((W - m.w) / 2), y0 = Math.floor(hz - m.h - 1)
  const ink = smooth(1.0, 2.0, t)
  const sky = (x, y) => {
    const dx = x + 0.5 - cx, dy = y + 0.5 - cy, d = Math.hypot(dx, dy)
    let c = add(C.bg, [150, 14, 32], 0.62 * Math.exp(-Math.max(0, d - R) / (R * 0.42)) * (0.35 + 0.65 * rise))
    if (d > R) { const s = hash2(x * 3 + 1, y * 7 + 5); if (s > 0.991) c = add(c, [190, 160, 160], (0.35 + 0.4 * Math.sin(t * 1.4 + s * 9e3)) * clamp((d - R) / 14)) }
    const cov = clamp(R - d + 0.5)
    if (cov > 0) {
      const u = dx / R, v = dy / R, z = Math.sqrt(Math.max(0, 1 - u * u - v * v))
      const mar = smooth(0.42, 0.66, noise(u * 2.6 + 4.3, v * 2.6 + 1.7) * 0.65 + noise(u * 6 + 9, v * 6 + 2) * 0.35), fine = noise(u * 15, v * 15)
      let b = mix([236, 48, 56], [142, 12, 34], mar); b = mul(b, (0.42 + 0.58 * Math.pow(z, 0.55)) * (0.88 + 0.2 * fine))
      const sh = clamp((-u * 0.5 - v * 0.75 + z * 0.55) + 0.35); c = mix(c, add(mul(b, 0.4 + 0.68 * sh), [255, 120, 90], Math.pow(sh, 5) * 0.08), cov)
    }
    // thin cloud bands
    const cl = smooth(0.6, 0.85, noise(x * 0.028 + t * 0.05, y * 0.28 + 8)); return mul(c, 1 - 0.5 * cl * smooth(hz - 26, hz, y))
  }
  const face = (x, y) => {                                 // sky plus the name
    const c = sky(x, y), d = m.sdf(x - x0 + 0.5, y - y0 + 0.5); if (y - y0 > m.h + 1) return c
    const s = mul(c, 1 - 0.6 * ink * smooth(3.2, 0, d)), a = clamp(0.5 - d) * ink
    return a > 0 ? mix(s, [250, 244, 240], a) : s
  }
  for (let y = 0; y < hz; y++) for (let x = 0; x < W; x++) scr.set(x, y, face(x, y))
  // A drop falls every six seconds and rings spread over the pool in perspective.
  const PER = 6, first = 2.3, k = Math.floor((t - first) / PER), age = t - first - k * PER, wz = 5.2, wx = cx
  const depth = y => 26 / (y - hz + 1.6)                   // screen row -> distance
  for (let y = hz; y < H; y++) {
    const z = depth(y), near = (y - hz) / (H - hz)
    for (let x = 0; x < W; x++) {
      const X = (x - cx) * z / 26
      let s = 0.55 * Math.sin(z * 5 + t * 1.5 + Math.sin(X * 1.1 + t * 0.4)) * 0.5 + 0.5 * (noise(X * 1.5 + t * 0.25, z * 3.2 - t * 0.5) - 0.5)
      if (k >= 0) for (const g of [age, age + PER]) if (g < t - first + 0.01) {
        const r = Math.hypot(X - 0, (z - wz * 0.62) * 1.0), q = r - g * 1.15
        s += 2.6 * Math.exp(-g * 0.55) * Math.exp(-q * q * 5) * Math.sin(q * 9)
      }
      const ry = clamp(hz - 1 - (y - hz) * 1.45 + s * (1 + near * 3), 0, hz - 1), rx = x + s * (0.8 + near * 3)
      let c = mul(face(rx, Math.round(ry)), 0.62 - 0.22 * near)
      c = mix(c, [92, 5, 20], 0.36 + 0.12 * near); c = add(c, [255, 90, 90], clamp(s - 0.42) * 0.24)
      scr.set(x, y, c.map(v => clamp(v, 0, 255)))
    }
  }
  for (let x = 0; x < W; x++) scr.blend(x, hz, [255, 96, 92], 0.4 * rise * Math.exp(-Math.pow((x - cx) / (R * 0.95), 2)))
  const fallAt = age - PER + 0.55, iy = hz + 26 / (wz * 0.62) - 1.6
  const f = t < first ? t - first + 0.55 : fallAt
  if (f > 0 && f < 0.55) {
    const y = iy * Math.pow(f / 0.55, 2)
    for (let b = -5; b <= 2; b++) for (let a = -2; a <= 2; a++) scr.blend(Math.floor(wx) + a, Math.floor(y) + b, b === -1 && a === -1 ? [255, 180, 170] : [230, 24, 48], clamp(1.8 - Math.hypot(a, b < 0 ? b * 0.42 : b)))
  }
  if (k >= 0 && age < 0.75) for (let i = 0; i < 16; i++) {  // crown splash
    const a = i / 16 * 6.283, v = 10 + 5 * hash(i + k), x = wx + Math.cos(a) * v * age * 1.5, y = iy + Math.sin(a) * v * age * 0.35 - (17 + 9 * hash(i + 5)) * age + 42 * age * age
    if (y < iy + 3) scr.blend(Math.floor(x), Math.floor(y), [238, 34, 58], 1.2 - age)
  }
  for (let y = H - 3; y < H; y++) for (let x = 0; x < W; x++) scr.set(x, y, mix(scr.get(x, y), C.bg, (y - H + 4) / 3.4))
  chrome(scr, t)
}

// ================================================================ round two: "type"
// Strands and cells drawn in braille: 2x4 dots a character, square dots, so curves
// stay thin. Overlapping strands add up, which is what makes the bundles glow.
const GLOW = Array.from({ length: 45 }, (_, k) => { const i = k % 9 - 4, j = Math.floor(k / 9) - 2; return Math.exp(-(i * i / 8 + j * j / 2)) })
class Dots {
  constructor(w, rows) { this.w = w; this.rows = rows; this.W = w * 2; this.H = rows * 4; this.v = new Float32Array(this.W * this.H); this.bone = new Uint8Array(this.W * this.H) }
  add(x, y, a) { x = Math.floor(x); y = Math.floor(y); if (x >= 0 && y >= 0 && x < this.W && y < this.H) this.v[y * this.W + x] += a }
  // Walks a curve p(u), u in 0..1, lighting each dot once.
  curve(p, n, a) {
    let lx = -1, ly = -1
    for (let i = 0; i <= n; i++) {
      const u = i / n, q = p(u), x = Math.floor(q[0]), y = Math.floor(q[1])
      if (x === lx && y === ly) continue
      lx = x; ly = y; this.add(x, y, typeof a === 'function' ? a(u) : a)
    }
  }
  // A red cell seen at an angle: a bright rim round a dimmer dimple.
  cell(x, y, r, angle, tilt, a) {
    const c = Math.cos(angle), s = Math.sin(angle), m = Math.max(0.36, Math.abs(tilt)), n = Math.ceil(r + 1)
    for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) {
      const u = (i * c + j * s) / r, v = (-i * s + j * c) / r / m, d = Math.hypot(u, v); if (d > 1.08) continue
      const X = Math.floor(x) + i, Y = Math.floor(y) + j; if (X < 0 || Y < 0 || X >= this.W || Y >= this.H) continue
      this.v[Y * this.W + X] = d > 0.52 || m < 0.5 ? a : 0       // the dimple hides the strand behind it
    }
  }
  // Cuts a gap round the letters, then sets them in bone.
  letters(sdf, x0, y0, x1, y1, half, gap, a) {
    for (let y = Math.max(0, Math.floor(y0)); y < Math.min(this.H, y1); y++) for (let x = Math.max(0, Math.floor(x0)); x < Math.min(this.W, x1); x++) {
      const d = sdf(x + 0.5, y + 0.5) - half, i = y * this.W + x
      if (d < gap) this.v[i] *= 1 - a
      if (d < 0 && a > 0.02) { this.v[i] = a; this.bone[i] = 1 }
    }
  }
  paint(scr, glow = 1) {
    const { w, rows, W } = this, lum = new Float32Array(w * rows)
    for (let y = 0; y < rows; y++) for (let x = 0; x < w; x++) {
      let bits = 0, top = 0, sum = 0, bone = 0
      for (let j = 0; j < 4; j++) for (let i = 0; i < 2; i++) bone += this.bone[(y * 4 + j) * W + x * 2 + i]
      for (let j = 0; j < 4; j++) for (let i = 0; i < 2; i++) {
        const k = (y * 4 + j) * W + x * 2 + i, v = this.v[k]; if (v < 0.035 || (bone && !this.bone[k])) continue   // one colour a cell: letters win
        bits |= [[1, 2, 4, 64], [8, 16, 32, 128]][i][j]; sum += Math.min(v, 1.4); if (v > top) top = v
      }
      lum[y * w + x] = bone ? 0 : sum / 8
      if (bits) scr.text(x, y, String.fromCharCode(0x2800 + bits), bone ? mix(C.bg, [250, 243, 238], clamp(top)) : heat(top), bone > 0)
    }
    for (let y = 0; y < rows; y++) for (let x = 0; x < w; x++) {     // soft light behind bundles
      let g = 0, n = 0
      for (let j = -2; j <= 2; j++) for (let i = -4; i <= 4; i++) { const k = GLOW[(j + 2) * 9 + i + 4]; n += k; const X = x + i, Y = y + j; if (X >= 0 && Y >= 0 && X < w && Y < rows) g += lum[Y * w + X] * k }
      const c = mix(C.bg, [104, 8, 26], clamp(g / n * 1.15 * glow)); scr.set(x, y * 2, c); scr.set(x, y * 2 + 1, c)
    }
  }
}
const HEAT = [[0, [34, 9, 15]], [0.16, [84, 14, 28]], [0.4, [158, 22, 44]], [0.75, [232, 40, 62]], [1.05, [255, 104, 108]], [1.4, [255, 226, 216]]]
const heat = v => { for (let i = 1; i < HEAT.length; i++) if (v <= HEAT[i][0]) return mix(HEAT[i - 1][1], HEAT[i][1], (v - HEAT[i - 1][0]) / (HEAT[i][0] - HEAT[i - 1][0])); return HEAT[HEAT.length - 1][1] }
const bez = (a, b, c, d, u) => { const v = 1 - u; const p = v * v * v, q = 3 * v * v * u, r = 3 * v * u * u, s = u * u * u; return [p * a[0] + q * b[0] + r * c[0] + s * d[0], p * a[1] + q * b[1] + r * c[1] + s * d[1]] }

// Light geometric lowercase, built from lines and arcs. Unit = x-height, baseline at 0.
const arc = (cx, cy, r, a0, a1) => Array.from({ length: 33 }, (_, i) => { const a = (a0 + (a1 - a0) * i / 32) * Math.PI / 180; return [cx + r * Math.cos(a), cy + r * Math.sin(a)] })
const LETTERS = {
  t: [0.74, [[0.3, -1.42], [0.3, -0.28], ...arc(0.58, -0.28, 0.28, 180, 90), [0.72, 0]], [[0, -1], [0.7, -1]]],
  y: [0.92, [[0, -1], [0.46, 0]], [[0.92, -1], [0.36, 0.3], ...arc(0.13, 0.2, 0.25, 25, 95)]],
  p: [1, [[0, -1], [0, 0.46]], arc(0.5, -0.5, 0.5, 0, 360)],
  e: [1, [[0, -0.5], ...arc(0.5, -0.5, 0.5, 0, -318)]],
}
const segDist = (px, py, a, b) => { const x = b[0] - a[0], y = b[1] - a[1], u = clamp(((px - a[0]) * x + (py - a[1]) * y) / (x * x + y * y || 1)); return Math.hypot(px - a[0] - x * u, py - a[1] - y * u) }
// Distance to a run of letters. `at` gives each letter's left edge in dots.
const LETTER_CACHE = new Map()
function lettering(chars, at, base, size) {
  const key = [chars, at, base, size].join(); if (LETTER_CACHE.has(key)) return LETTER_CACHE.get(key)
  const segs = []
  chars.forEach((c, i) => LETTERS[c].slice(1).forEach(line => { for (let k = 1; k < line.length; k++) segs.push([line[k - 1], line[k]].map(p => [at[i] + p[0] * size, base + p[1] * size])) }))
  const seen = new Map(), sdf = (x, y) => {                // the letters never move, so each dot is measured once
    const k = Math.floor(y) * 8192 + Math.floor(x); let d = seen.get(k); if (d !== undefined) return d
    d = 1e9; for (const [a, b] of segs) { const q = segDist(x, y, a, b); if (q < d) d = q } seen.set(k, d); return d
  }
  if (LETTER_CACHE.size > 40) LETTER_CACHE.clear()         // resizing makes new sizes
  LETTER_CACHE.set(key, sdf); return sdf
}
// The prompt sits right under the art; the details go below it.
function footer(scr, t, join) {
  const { w, h } = scr, top = h - 6, a = smooth(0.2, 0.9, t), wire = heat(0.32)
  scr.text(1, top, '╭' + '─'.repeat(w - 4) + '╮', C.border)
  scr.text(1, top + 1, '│', C.border); scr.text(w - 2, top + 1, '│', C.border)
  scr.text(1, top + 2, '╰' + '─'.repeat(w - 4) + '╯', C.border)
  if (join) for (let x = join[0]; x <= join[1]; x++) scr.text(x, top, '─', mix(C.border, [255, 120, 120], 0.75 * a * (0.7 + 0.3 * Math.sin(t * 5 + x))), true)
  scr.text(4, top + 1, '›', C.blood, true); if ((t * 1.6) % 2 < 1.2) scr.text(6, top + 1, '█', C.bone)
  scr.text(8, top + 1, 'What are we building?', C.dim)
  segs(scr, 4, top + 3, [[S.path, mix(C.bg, C.muted, a)], ['   ● ', mix(C.bg, C.green, a)], [S.model, mix(C.bg, C.bone, a)]])
  const parts = []; for (const [k, v] of [['/model', 'switch'], ['/help', 'commands'], ['/tutorial', 'tour'], ['@', 'files'], ['!', 'shell'], ['/panel', 'control']]) { if (len(parts) + k.length + v.length + 4 > w - 8) break; if (parts.length) parts.push(['   ', C.dim]); parts.push([k, mix(C.bg, C.accent, a)], [' ' + v, mix(C.bg, C.dim, a)]) }
  segs(scr, 4, top + 4, parts)
}

// ---------------------------------------------------------------- CAPILLARIES
// Strands gather into the four letters, join into one vessel and feed the prompt.
function capillaries(scr, t) {
  scr.clear()
  const D = new Dots(scr.w, scr.h - 6), { W, H } = D, k = Math.min(W / 220, H / 120)
  const size = Math.round(21 * k), nodeY = H * 0.56, base = nodeY - 13 * k, mid = W / 2, grow = easeOut(t / 1.8)
  const nodes = [0.17, 0.39, 0.61, 0.83].map(u => u * W), trunk = 19 * k, joinY = H * 0.87
  const riders = []
  nodes.forEach((nx, n) => {
    const N = Math.round(9 + 8 * Math.min(1, k))
    for (let i = 0; i < N; i++) {
      const id = n * 100 + i, o = (i / (N - 1) - 0.5) * 2, sway = Math.sin(t * 0.35 + id) * 5 * k
      const far = mid + (hash(id + 3) - 0.5) * W * 1.25 + (nx - mid) * 0.35 + sway, ex = nx + o * 14 * k
      const up = u => bez([far, -4], [far + (hash(id + 8) - 0.5) * 30 * k, H * 0.27], [ex + o * 9 * k, H * 0.27], [ex, nodeY - 3 * k], u)
      const slot = mid + ((n * 0.25 + 0.125 - 0.5) * 1.7 + o * 0.3 + (hash(id + 5) - 0.5) * 0.5) * trunk
      const down = u => u < 0.8 ? bez([ex, nodeY + 3 * k], [ex + o * 2, nodeY + H * 0.2], [slot, joinY - H * 0.24], [slot, joinY], u / 0.8) : [slot, joinY + (H - joinY) * (u - 0.8) / 0.2]
      D.curve(up, 150, u => u < grow * 1.3 ? 0.09 + 0.12 * u * u : 0)
      const g2 = clamp(t / 1.2 - 0.75); if (g2 > 0) D.curve(down, 190, u => u < g2 * 1.4 ? 0.2 + 0.08 * hash(id + 70) : 0)
      riders.push([up, id, 0], [down, id + 50, 1])
    }
  })
  for (const [p, id, below] of riders) {
    if (hash(id * 1.7 + 2) > (below ? 0.34 : 0.42) || t < (below ? 1.9 : 0.5)) continue
    const u = (hash(id + 60) + t * (0.13 + 0.12 * hash(id + 61))) % 1, q = p(u), b = p(Math.max(0, u - 0.012)), a = Math.atan2(q[1] - b[1], q[0] - b[0])
    for (let j = 1; j < 26; j++) { const z = p(Math.max(0, u - j * 0.0045)); D.add(z[0], z[1], 0.5 * (1 - j / 26)) }
    if (hash(id + 62) < 0.6 && u < 0.8) D.cell(q[0], q[1], (3.1 + hash(id + 63) * 1.7) * Math.max(0.7, k), a, Math.cos(t * (0.8 + hash(id + 64)) + id), below ? 1.12 : 0.92)
    else D.add(q[0], q[1], 1.15)
  }
  const show = smooth(0.7, 1.5, t), chars = ['t', 'y', 'p', 'e']
  const at = nodes.map((x, i) => x - LETTERS[chars[i]][0] * size / 2)
  chars.forEach((c, i) => {
    const sdf = lettering([c], [at[i]], base, size)
    D.letters(sdf, at[i] - 9, base - size * 1.7, at[i] + size * 1.4 + 6, nodeY - 2, Math.max(1.05, 1.45 * k), 3.4 * k, show)
    // Each letter stands on a red cell seen from the side.
    for (let y = Math.floor(nodeY - 5); y < nodeY + 6; y++) for (let x = Math.floor(nodes[i] - 24 * k); x < nodes[i] + 24 * k; x++) {
      const u = Math.abs(x + 0.5 - nodes[i]) / (19 * k), r = (1.7 + 1.6 * smooth(0.15, 0.75, u)) * k, d = Math.hypot(Math.max(0, u - 0.84) * 19 * k, y + 0.5 - nodeY) - r, j = y * W + x
      if (d < 1.2) D.v[j] *= 1 - show
      if (d < 0.3 && d > -1.1) D.v[j] = 1.25 * show
    }
  })
  D.paint(scr)
  footer(scr, t, [Math.round((mid - trunk * 1.1) / 2), Math.round((mid + trunk * 1.1) / 2)])
}

// ---------------------------------------------------------------- VESSEL
// One bundle of strands enters, writes the name in a single line and leaves.
const SCRIPT = [[-3.2, -0.2], [-2, 0.12], [-0.9, 0.1], [-0.1, -0.35], [0.33, -1.15], [0.38, -1.62], [0.27, -1.45], [0.22, -0.6], [0.3, -0.1], [0.56, 0.02], [0.86, -0.3], [1.06, -0.95], [1.03, -0.4], [1.16, -0.03], [1.42, -0.04], [1.62, -0.4], [1.7, -0.95], [1.67, -0.2], [1.6, 0.5], [1.38, 0.82], [1.2, 0.62], [1.42, 0.28], [1.95, -0.1], [2.28, -0.62], [2.36, -0.98], [2.32, -0.2], [2.26, 0.8], [2.3, 0.3], [2.36, -0.5], [2.62, -0.95], [2.92, -0.86], [3.0, -0.46], [2.82, -0.06], [2.56, 0.02], [2.86, 0.02], [3.3, -0.2], [3.72, -0.48], [3.92, -0.78], [3.7, -1.02], [3.42, -0.78], [3.38, -0.36], [3.6, -0.02], [4.0, -0.04], [4.45, -0.32], [5.1, -0.4], [6, -0.2], [7.4, -0.45]]
const WORD = [3 / (SCRIPT.length - 1), 1 - 4 / (SCRIPT.length - 1)]    // where the letters begin and end
const spline = (pts, u) => {
  const f = clamp(u) * (pts.length - 1), i = Math.min(pts.length - 2, Math.floor(f)), v = f - i, P = j => pts[clamp(j, 0, pts.length - 1)]
  const a = P(i - 1), b = P(i), c = P(i + 1), d = P(i + 2)
  return [0, 1].map(k => 0.5 * (2 * b[k] + (c[k] - a[k]) * v + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * v * v + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * v * v * v))
}
function vessel(scr, t) {
  scr.clear()
  const D = new Dots(scr.w, scr.h - 6), { W, H } = D, size = Math.min(W / 5.7, H / 2.75), ox = W / 2 - 2.05 * size, oy = H * 0.6
  const L = 900, path = Array.from({ length: L + 1 }, (_, i) => { const p = spline(SCRIPT, i / L); return [ox + p[0] * size, oy + p[1] * size] })
  const head = easeOut(t / 3.2) * 1.02, R = Math.max(1.6, size * 0.085)
  const at = (u, o) => {                                   // point on the path, moved o sideways
    const f = clamp(u) * L, i = Math.min(L - 1, Math.floor(f)), a = path[Math.max(0, i - 4)], b = path[Math.min(L, i + 5)], x = b[0] - a[0], y = b[1] - a[1], l = Math.hypot(x, y) || 1, v = f - i
    return [path[i][0] + (path[i + 1][0] - path[i][0]) * v - y / l * o, path[i][1] + (path[i + 1][1] - path[i][1]) * v + x / l * o]
  }
  // Outside the word the bundle frays into loose capillaries.
  const fray = u => Math.pow(clamp(1 - u / WORD[0]), 1.4) + Math.pow(clamp((u - WORD[1]) / (1 - WORD[1])), 1.4)
  const N = 9, strand = i => u => { const o = (i / (N - 1) - 0.5) * 2, tw = Math.sin(u * 46 + i * 2.1 - t * 0.6) * 0.35; return at(u, (o * 0.85 + tw) * R + o * fray(u) * H * 0.42 + Math.sin(u * 60 + i + t * 0.4) * fray(u) * 5) }
  for (let i = 0; i < 26; i++) {                           // faint capillaries far behind
    const y = hash(i + 300) * H, a = 10 + 26 * hash(i + 310), f = 0.012 + 0.012 * hash(i + 320)
    D.curve(u => [u * W, y + Math.sin(u * W * f + i + t * 0.12) * a + Math.sin(u * W * f * 2.3 + i * 3) * a * 0.3], W, 0.085)
  }
  for (let i = 0; i < N; i++) D.curve(strand(i), 2600, u => u > head ? 0 : (0.23 + 0.9 * Math.exp(-Math.pow((u - head) * 26, 2)) * (head < 1 ? 1 : 0)) * (1 - 0.35 * clamp(fray(u))))
  // The bar of the t is a second, shorter vessel.
  const bar = clamp(t / 1.2 - 1); if (bar > 0) for (let i = 0; i < 5; i++) D.curve(u => [ox + (-0.22 + u * 0.98) * size, oy - (0.98 + 0.07 * Math.sin(u * 3 + 0.4)) * size + (i - 2) * R * 0.42 + Math.sin(u * 9 + i) * 0.6], 160, u => u < bar ? 0.36 : 0)
  for (let i = 0; i < 34; i++) {
    const u = (hash(i + 400) + t * 0.036 * (0.8 + 0.5 * hash(i + 401))) % 1; if (u > head) continue
    const s = strand(Math.floor(hash(i + 402) * N)), q = s(u), b = s(u - 0.003)
    for (let j = 1; j < 30; j++) { const z = s(u - j * 0.0007); D.add(z[0], z[1], 0.4 * (1 - j / 30)) }
    D.cell(q[0], q[1], Math.max(2.6, R * (0.85 + 0.35 * hash(i + 403))), Math.atan2(q[1] - b[1], q[0] - b[0]), Math.cos(t * 1.1 + i * 2), 1.3)
  }
  D.paint(scr, 1.1); footer(scr, t)
}

// ---------------------------------------------------------------- FLOW
// A current of fine strands parts round the letters, with wire-drawn cells in it.
function flow(scr, t) {
  scr.clear()
  const D = new Dots(scr.w, scr.h - 6), { W, H } = D, size = Math.min(W * 0.17, H * 0.4), gap = size * 0.34, chars = ['t', 'y', 'p', 'e']
  let x = 0; const at = chars.map(c => { const v = x; x += LETTERS[c][0] * size + gap; return v }), wide = x - gap, x0 = (W - wide) / 2, base = H * 0.5 + size * 0.48
  const sdf = lettering(chars, at.map(v => v + x0), base, size), show = smooth(0.6, 1.8, t), half = Math.max(1.3, size * 0.055)
  const bodies = Array.from({ length: 9 }, (_, i) => {
    const z = 0.35 + 0.65 * hash(i + 500), r = z * H * 0.17, span = W + r * 4
    return { z, r, i, x: (hash(i + 510) * span + t * (5 + 12 * z) + 60 * (1 - Math.exp(-t))) % span - r * 2, y: H * ((i % 2 ? 0.76 : 0.1) + 0.16 * hash(i + 520)) }
  }).sort((a, b) => a.z - b.z)
  const N = Math.round(H / 3.1), lines = []
  for (let i = 0; i < N; i++) {
    const y0 = (i + 0.5) / N * H, ys = new Float32Array(W + 1)
    for (let X = 0; X <= W; X++) {
      let y = y0 + (Math.sin(X * 0.019 + t * 0.5 + i * 0.13) * 0.075 + Math.sin(X * 0.043 - t * 0.35 + i * 0.21) * 0.028) * H
      for (const b of bodies) { const dx = (X - b.x) / b.r, dy = (y - b.y) / b.r, q = Math.exp(-(dx * dx + dy * dy) * 0.7); y += (dy >= 0 ? 1 : -1) * q * b.r * 0.55 }
      ys[X] = y
    }
    lines.push(ys); const lead = (t * 1.1 - hash(i + 540) * 0.7) * W
    D.curve(u => [u * W, ys[Math.floor(u * W)]], W * 1.5, u => u * W < lead ? 0.13 + 0.13 * Math.max(0, Math.sin(u * 7 - t * 0.9 + i * 0.4)) + 0.5 * Math.exp(-Math.pow((u * W - lead) / 14, 2)) : 0)
  }
  for (let i = 0; i < 46; i++) {                           // small cells riding the strands
    const ys = lines[Math.floor(hash(i + 600) * N)], X = (hash(i + 610) * W + t * (16 + 26 * hash(i + 620))) % W, r = 1.9 + 1.5 * hash(i + 630)
    if (t < 0.8) break
    for (let j = 1; j < 34; j++) if (X - j >= 0) D.add(X - j, ys[Math.floor(X - j)], 0.6 * (1 - j / 34))
    D.cell(X, ys[Math.floor(X)], r, 0.1, Math.cos(t * 1.3 + i), 1.08)
  }
  for (const b of bodies) {                                // large cells: rings of latitude on a biconcave disc
    const a = b.i * 1.3 + t * (0.25 + 0.2 * hash(b.i + 550)), c = b.i + t * 0.22, ca = Math.cos(a), sa = Math.sin(a), cc = Math.cos(c), sc = Math.sin(c), on = smooth(0.2, 1.1, t)
    for (let Y = Math.floor(b.y - b.r * 1.1); Y < b.y + b.r * 1.1; Y++) for (let X = Math.floor(b.x - b.r * 1.1); X < b.x + b.r * 1.1; X++) if (X >= 0 && Y >= 0 && X < W && Y < H && Math.hypot(X - b.x, Y - b.y) < b.r * 0.55) D.v[Y * W + X] *= 0.25
    for (let ring = 0; ring < 9; ring++) {
      const m = ring / 8 * Math.PI, rr = 0.3 + 0.7 * Math.sin(m), th = Math.cos(m) * (0.16 + 0.17 * smooth(0.25, 0.75, rr)) * 1.3, n = Math.ceil(b.r * 7)
      for (let k = 0; k < n; k++) {
        const f = k / n * 6.2832, px = Math.cos(f) * rr, pz = Math.sin(f) * rr, y1 = th * ca - pz * sa, z1 = th * sa + pz * ca, X = px * cc - y1 * sc, Y = px * sc + y1 * cc
        const X2 = Math.floor(b.x + X * b.r), Y2 = Math.floor(b.y + Y * b.r); if (X2 < 0 || Y2 < 0 || X2 >= W || Y2 >= H) continue
        const l = z1 > 0.12 ? 0.12 : clamp(0.42 + 0.55 * (-X * 0.5 - Y * 0.7) - z1 * 0.35) * (0.45 + 0.65 * b.z), j = Y2 * W + X2; if (on * l > D.v[j]) D.v[j] = on * l
      }
    }
  }
  D.letters(sdf, x0 - 12, base - size * 1.65, x0 + wide + 12, base + size * 0.7, half, size * 0.085, show)
  D.paint(scr, 0.9); footer(scr, t)
}

const SCREENS = { capillaries, vessel, flow, drip, stream, pulse, card, moon }
root.BloodStartup = { Screen, SCREENS, C }

// ---------------------------------------------------------------- terminal output
if (typeof module !== 'undefined' && typeof require !== 'undefined' && require.main === module) {
  const args = process.argv.slice(2), at = args.indexOf('--still'), still = at >= 0 ? Number(args[at + 1]) : null
  const names = Object.keys(SCREENS), pick = args.find(a => names.includes(a))
  if (!pick || (at >= 0 && !Number.isFinite(still))) { console.error(`usage: node startup.js <${names.join('|')}> [--still SECONDS]`); process.exit(1) }
  let which = names.indexOf(pick), start = Date.now(), timer
  const frame = t => {
    const w = Math.max(80, process.stdout.columns || 110), h = Math.max(24, process.stdout.rows || 36), s = new Screen(w, h)
    SCREENS[names[which]](s, t)
    const rgb = c => c.map(v => Math.round(clamp(v, 0, 255))).join(';'); let out = '\x1b[?2026h\x1b[H'
    for (let y = 0; y < h; y++) {
      let last = ''
      for (let x = 0; x < w; x++) { const c = s.cell(x, y), st = `\x1b[${c.bold ? 1 : 22};38;2;${rgb(c.fg)};48;2;${rgb(c.bg)}m`; if (st !== last) out += last = st; out += c.c }
      out += '\x1b[0m' + (y < h - 1 ? '\r\n' : '')
    }
    return out + '\x1b[?2026l'
  }
  if (still !== null) { process.stdout.write(frame(still) + '\n') } else {
    if (!process.stdin.isTTY) { console.error('needs a terminal; use --still SECONDS otherwise'); process.exit(1) }
    const quit = () => { clearInterval(timer); process.stdin.setRawMode(false); process.stdout.write('\x1b[0m\x1b[?25h\x1b[?1049l'); process.exit(0) }
    process.stdout.write('\x1b[?1049h\x1b[?25l'); process.stdin.setRawMode(true); process.stdin.resume()
    process.stdin.on('data', d => {
      const k = d.toString()
      if (k === 'q' || k === '\x03' || k === '\x1b') return quit()
      if (k >= '1' && k <= String(names.length)) which = +k - 1
      else if (k === '\x1b[C' || k === ' ') which = (which + 1) % names.length
      else if (k === '\x1b[D') which = (which + names.length - 1) % names.length
      start = Date.now()
    })
    process.on('SIGTERM', quit)
    timer = setInterval(() => process.stdout.write(frame((Date.now() - start) / 1000)), 40)
  }
}
})(typeof window !== 'undefined' ? window : globalThis)
