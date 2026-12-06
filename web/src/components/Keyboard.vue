<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// A piano keyboard drawn like the PDFs' (chord_chart._draw_keyboard): white keys
// with black keys 0.6 as wide and 0.62 as tall, pressed keys filled in their
// color with a label. Every key plays its note when pressed; keys light up while
// their note sounds (for this keyboard's ``owner``).
import { computed, useId } from 'vue'
import { isLit, playNote } from '../audio/engine'

const props = withDefaults(defineProps<{
  lo: number
  hi: number
  fills?: Record<number, string>
  labels?: Record<number, string>
  darkText?: number[]
  visible?: [number, number] | null
  owner: string
  octaveLabels?: boolean
  labelSize?: number
  flags?: number[] // red dots above these keys (notes that differ)
  height?: number // in the viewBox's units; the width is 1000
  octaveLabelSize?: number // default: in step with the key width, so it stays readable
}>(), { fills: () => ({}), labels: () => ({}), darkText: () => [], visible: null, octaveLabels: false, flags: () => [], height: 120 })

const BLACK = [1, 3, 6, 8, 10]
const W = 1000
const isBlack = (p: number) => BLACK.includes(((p % 12) + 12) % 12)
const shown = (p: number) => !props.visible || (p >= props.visible[0] && p <= props.visible[1])

const whites = computed(() => {
  const out: number[] = []
  for (let p = props.lo; p <= props.hi; p++) if (!isBlack(p)) out.push(p)
  return out
})
const ww = computed(() => W / whites.value.length)
const top = computed(() => (props.flags.length ? 10 : 1))
const octaveSize = computed(() => props.octaveLabelSize ?? Math.max(11, Math.min(15, (W / Math.max(1, whites.value.length)) * 0.3)))
const keyH = computed(() => props.height - top.value - (props.octaveLabels ? octaveSize.value + 4 : 1))
const whiteKeys = computed(() => whites.value.map((p, i) => ({ p, x: i * ww.value })).filter((k) => shown(k.p)))
const blackKeys = computed(() => {
  const out: { p: number; x: number }[] = []
  whites.value.forEach((p, i) => {
    if (isBlack(p + 1) && p + 1 <= props.hi && shown(p + 1)) out.push({ p: p + 1, x: (i + 1) * ww.value - (ww.value * 0.6) / 2 })
  })
  return out
})
const size = computed(() => props.labelSize ?? Math.min(15, ww.value * 0.5))

function fill(p: number, black: boolean): string {
  return props.fills[p] ?? (black ? '#1a1a1a' : '#ffffff')
}

// A sounding key glows as if lit from beneath: the whole key fills with a
// luminous version of its color, brightest at the bottom, with a halo around
// it. Keys with no color of their own glow warm amber.
const AMBER = '#ffb320'
const uid = useId()
const glowColor = (p: number) => props.fills[p] ?? AMBER
const glowId = (color: string) => `glow-${uid}-${color.replace(/[^a-zA-Z0-9]/g, '')}`
const litColors = computed(() => {
  const out = new Set<string>()
  for (let p = props.lo; p <= props.hi; p++) if (isLit(props.owner, p)) out.add(glowColor(p))
  return [...out]
})
function tint(color: string, amount: number): string {
  const n = parseInt(color.slice(1), 16)
  const ch = [n >> 16, (n >> 8) & 255, n & 255].map((c) => Math.round(c + (255 - c) * amount))
  return `rgb(${ch.join(',')})`
}
function halo(p: number): string {
  const c = glowColor(p)
  return `drop-shadow(0 0 6px ${c}) drop-shadow(0 0 16px ${c})`
}
function lines(p: number): string[] {
  return (props.labels[p] ?? '').split('\n').filter(Boolean)
}
function flagX(p: number): number {
  const i = whites.value.indexOf(isBlack(p) ? p - 1 : p)
  return isBlack(p) ? (i + 1) * ww.value : (i + 0.5) * ww.value
}
</script>

<template>
  <svg class="keyboard" :viewBox="`0 0 ${W} ${height}`" preserveAspectRatio="none" role="img">
    <defs>
      <linearGradient v-for="c in litColors" :id="glowId(c)" :key="c" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" :stop-color="c" />
        <stop offset="0.5" :stop-color="tint(c, 0.38)" />
        <stop offset="0.86" :stop-color="tint(c, 0.78)" />
        <stop offset="1" stop-color="#fffbe8" />
      </linearGradient>
    </defs>
    <g v-for="k in whiteKeys" :key="'w' + k.p" class="key" @pointerdown.prevent="playNote(k.p, owner)">
      <rect :x="k.x" :y="top" :width="ww" :height="keyH" :fill="fill(k.p, false)" stroke="#1a1a1a" stroke-width="1.2" />
      <rect v-if="isLit(owner, k.p)" class="glow" :x="k.x + 1" :y="top + 1" :width="ww - 2" :height="keyH - 2" rx="2"
        :fill="`url(#${glowId(glowColor(k.p))})`" :style="{ filter: halo(k.p) }" />
      <text v-for="(line, i) in lines(k.p)" :key="i" :x="k.x + ww / 2" :y="top + keyH - 8 - (lines(k.p).length - 1 - i) * (size + 2)"
        :font-size="size" text-anchor="middle" :fill="darkText.includes(k.p) || isLit(owner, k.p) ? '#1a1a1a' : '#ffffff'"
        font-family="Helvetica, Arial, sans-serif">{{ line }}</text>
      <text v-if="octaveLabels && k.p % 12 === 0" :x="k.x + ww / 2" :y="height - 2" :font-size="octaveSize" text-anchor="middle"
        fill="#6b6b6b" font-family="Helvetica, Arial, sans-serif">C{{ Math.floor(k.p / 12) - 1 }}</text>
    </g>
    <g v-for="k in blackKeys" :key="'b' + k.p" class="key" @pointerdown.prevent="playNote(k.p, owner)">
      <rect :x="k.x" :y="top" :width="ww * 0.6" :height="keyH * 0.62" :fill="fill(k.p, true)" stroke="#1a1a1a"
        stroke-width="1.2" />
      <rect v-if="isLit(owner, k.p)" class="glow" :x="k.x + 1" :y="top + 1" :width="ww * 0.6 - 2" :height="keyH * 0.62 - 2" rx="2"
        :fill="`url(#${glowId(glowColor(k.p))})`" :style="{ filter: halo(k.p) }" />
      <text v-for="(line, i) in lines(k.p)" :key="i" :x="k.x + ww * 0.3" :y="top + keyH * 0.62 - 7 - (lines(k.p).length - 1 - i) * (size * 0.85 + 2)"
        :font-size="size * 0.85" text-anchor="middle" :fill="darkText.includes(k.p) || isLit(owner, k.p) ? '#1a1a1a' : '#ffffff'"
        font-family="Helvetica, Arial, sans-serif">{{ line }}</text>
    </g>
    <circle v-for="p in flags" :key="'f' + p" :cx="flagX(p)" :cy="5" r="4" fill="#E5484D" />
  </svg>
</template>

<style scoped>
.keyboard { width: 100%; display: block; overflow: visible; user-select: none; }
.key { cursor: pointer; }
.glow { pointer-events: none; animation: light-up 70ms ease-out; }
@keyframes light-up { from { opacity: 0.2 } to { opacity: 1 } }
</style>
