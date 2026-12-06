<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The circle of fifths, drawn like circle_of_fifths.draw_circle: twelve wedges of
// major keys outside, their relative minors inside, sharp keys orange and flat
// keys blue. Every wedge plays its chord when pressed (and selects it); wedges
// light up while their chord sounds. With ``path``, numbered arrows show a
// progression's chords in order, as on circle_progressions.pdf.
import { computed } from 'vue'
import { play, sounding } from '../audio/engine'

export interface Wedge {
  i: number; major: string; minor: string; sharps: number; majorName: string; minorName: string
  signature: string; short: string; outer: string; inner: string; majorChord: number[]; minorChord: number[]
}

const props = withDefaults(defineProps<{
  wedges: Wedge[]
  owner: string
  highlight?: string[] | null // "i:ring" kept in color; the rest dimmed
  signatures?: boolean // the sharps/flats outside, and the words in the middle (the large circle)
  path?: [number, number][] // [position, ring] of a progression's chords, in order
  lit?: string[] // "i:ring" lit up from outside (a progression playing)
  selected?: number | null // the major key whose page is showing
}>(), { highlight: null, signatures: false, path: () => [], lit: () => [], selected: null })
const emit = defineEmits<{ select: [i: number, ring: number] }>()

const R = 200
const R_IN = R * 0.68
const R_HOLE = R * 0.4
const BIG = R / 7.5
const M = computed(() => (props.signatures ? 50 : 6))
const INK = '#1a1a1a'
const MUTED = '#6b6b6b'
const DIM = '#F1F1F4'

const angle = (i: number) => ((90 - 30 * i) * Math.PI) / 180
const pt = (r: number, a: number): [number, number] => [Math.cos(a) * r, -Math.sin(a) * r]

function wedgePath(i: number, outer: number, inner: number): string {
  const a0 = angle(i) - Math.PI / 12
  const a1 = angle(i) + Math.PI / 12
  const [x1, y1] = pt(outer, a1)
  const [x2, y2] = pt(outer, a0)
  const [x3, y3] = pt(inner, a0)
  const [x4, y4] = pt(inner, a1)
  return `M${x1} ${y1} A${outer} ${outer} 0 0 1 ${x2} ${y2} L${x3} ${y3} A${inner} ${inner} 0 0 0 ${x4} ${y4} Z`
}

const litSet = computed(() => {
  const own = (sounding.ids[props.owner] ?? []).filter((id) => id.startsWith('w:')).map((id) => id.slice(2))
  return new Set([...own, ...props.lit])
})
const keep = (i: number, ring: number) => !props.highlight || props.highlight.includes(`${i}:${ring}`)

const cells = computed(() =>
  props.wedges.flatMap((w) => [0, 1].map((ring) => ({
    w, ring, key: `${w.i}:${ring}`,
    d: ring === 0 ? wedgePath(w.i, R, R_IN) : wedgePath(w.i, R_IN, R_HOLE),
    fill: keep(w.i, ring) ? (ring === 0 ? w.outer : w.inner) : DIM,
    label: ring === 0 ? w.majorName : w.minorName,
    at: pt(ring === 0 ? R * 0.84 : R * 0.54, angle(w.i)),
    size: ring === 0 ? BIG * (w.majorName.includes('/') ? 0.75 : 1) : BIG * (w.minorName.includes('/') ? 0.48 : 0.7),
    color: !props.highlight || props.highlight.includes(`${w.i}:${ring}`) ? INK : MUTED,
  }))),
)

function press(w: Wedge, ring: number) {
  const id = `w:${w.i}:${ring}`
  const chord = ring === 0 ? w.majorChord : w.minorChord
  play(props.owner, chord.map((pitch) => ({ time: 0, duration: 1.4, pitch, id })))
  emit('select', w.i, ring)
}

// the progression's numbered dots and arrows (circle_of_fifths._draw_path, scaled)
const K = R / 105
const where = ([i, ring]: [number, number]) => pt(R * (ring === 0 ? 0.84 : 0.54), angle(i))
const arrows = computed(() => {
  const out: { x1: number; y1: number; x2: number; y2: number; head: string }[] = []
  props.path.forEach((p, n) => {
    if (n === 0) return
    const [x1, y1] = where(props.path[n - 1])
    const [x2, y2] = where(p)
    if (x1 === x2 && y1 === y2) return
    const a = Math.atan2(y2 - y1, x2 - x1)
    const ex = x2 - Math.cos(a) * 12 * K
    const ey = y2 - Math.sin(a) * 12 * K
    const h = 7 * K
    out.push({
      x1: x1 + Math.cos(a) * 11 * K, y1: y1 + Math.sin(a) * 11 * K, x2: ex, y2: ey,
      head: `M${ex} ${ey} L${ex - Math.cos(a - 0.4) * h} ${ey - Math.sin(a - 0.4) * h} L${ex - Math.cos(a + 0.4) * h} ${ey - Math.sin(a + 0.4) * h} Z`,
    })
  })
  return out
})
const dots = computed(() => {
  const at = new Map<string, { x: number; y: number; nums: string[] }>()
  props.path.forEach((p, n) => {
    const [x, y] = where(p)
    const k = `${x.toFixed(2)},${y.toFixed(2)}`
    if (!at.has(k)) at.set(k, { x, y, nums: [] })
    at.get(k)!.nums.push(String(n + 1))
  })
  return [...at.values()]
})
</script>

<template>
  <svg class="wheel" :viewBox="`${-R - M} ${-R - M} ${2 * (R + M)} ${2 * (R + M)}`" role="img"
    aria-label="The circle of fifths">
    <g v-for="c in cells" :key="c.key" class="wedge" :class="{ lit: litSet.has(c.key) }" @pointerdown.prevent="press(c.w, c.ring)">
      <path :d="c.d" :fill="c.fill" stroke="#fff" stroke-width="2" />
      <text :x="c.at[0]" :y="c.at[1] + c.size * 0.35" :font-size="c.size" :font-weight="c.ring === 0 ? 700 : 400"
        :fill="c.color" text-anchor="middle">{{ c.label }}</text>
    </g>
    <path v-if="selected !== null" :d="wedgePath(selected, R, R_IN)" fill="none" stroke="#1a1a1a" stroke-width="2.5"
      pointer-events="none" />
    <template v-if="signatures">
      <text v-for="w in wedges" :key="'s' + w.i" :x="pt(R + BIG * 0.9, angle(w.i))[0]"
        :y="pt(R + BIG * 0.9, angle(w.i))[1] + BIG * 0.18" :font-size="BIG * 0.5" :fill="MUTED" text-anchor="middle">{{ w.short }}</text>
      <text x="0" :y="-BIG * 0.25" :font-size="BIG * 0.45" :fill="MUTED" text-anchor="middle">major keys outside</text>
      <text x="0" :y="BIG * 0.45" :font-size="BIG * 0.45" :fill="MUTED" text-anchor="middle">relative minors inside</text>
    </template>
    <g v-if="path.length" pointer-events="none">
      <g v-for="(a, n) in arrows" :key="'a' + n">
        <line :x1="a.x1" :y1="a.y1" :x2="a.x2" :y2="a.y2" :stroke="INK" :stroke-width="1.6 * K" />
        <path :d="a.head" :fill="INK" />
      </g>
      <g v-for="(d, n) in dots" :key="'d' + n">
        <circle :cx="d.x" :cy="d.y" :r="9 * K" :fill="INK" />
        <text :x="d.x" :y="d.y + (d.nums.length === 1 ? 2.9 : 2.4) * K" :font-size="(d.nums.length === 1 ? 8 : 6.5) * K"
          font-weight="700" fill="#fff" text-anchor="middle">{{ d.nums.join(',') }}</text>
      </g>
    </g>
  </svg>
</template>

<style scoped>
.wheel { width: 100%; display: block; overflow: visible; user-select: none; font-family: Helvetica, Arial, sans-serif; }
.wedge { cursor: pointer; }
.wedge path { transition: filter 80ms; }
.wedge:hover path { filter: brightness(1.05); }
.wedge.lit path { filter: brightness(1.28) saturate(1.15) drop-shadow(0 0 6px #fff6d6) drop-shadow(0 0 18px #ffb320); }
</style>
