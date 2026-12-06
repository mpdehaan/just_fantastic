<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The circle in the middle and a keyboard for each key down both sides, with a
// line from each keyboard to its wedge: circle_poster.pdf and circle_chords.pdf
// (circle_of_fifths._around_circle). Laid out in the PDF's own coordinates
// (points, below the page header) and scaled to the page's width.
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { play } from '../audio/engine'
import CircleWheel, { type Wedge } from './CircleWheel.vue'
import Keyboard from './Keyboard.vue'
import PlayButton from './PlayButton.vue'

export interface AroundItem {
  i: number // circle position
  label: string
  notes?: string // muted, after the label
  right?: string // muted, right-aligned
  lo: number; hi: number; visible?: [number, number] | null
  fills: Record<number, string>; labels: Record<number, string>; dark: number[]; flags?: number[]
  sequence: boolean // play the notes one after another (a scale) or together (a chord)
  pitches: number[]
}

const props = defineProps<{
  wedges: Wedge[]
  items: AroundItem[]
  ownerPrefix: string
  highlight?: string[] | null
  keyboardOffset: number // points from a block's top to its keyboard (22 for scales, 18 for chords)
}>()

// the PDF's geometry (landscape letter, 0.6" margins, below the header)
const W = 792 - 2 * 43.2
const BODY_TOP = 612 - 43.2 - 34
const H = BODY_TOP - 43.2
const R = 150
const CX = 792 / 2 - 43.2
const CY = BODY_TOP - (43.2 + (BODY_TOP - 43.2) / 2 - 6)
const KB_W = 150
const ROW_H = (BODY_TOP - 14 - 43.2) / 6
const KB_H = ROW_H - 34
const RIGHT = [0, 1, 2, 3, 4, 5]
const LEFT = [11, 10, 9, 8, 7, 6]

const box = ref<HTMLElement | null>(null)
const s = ref(1.4)
let observer: ResizeObserver | null = null
onMounted(() => {
  observer = new ResizeObserver(([e]) => { s.value = e.contentRect.width / W })
  if (box.value) observer.observe(box.value)
})
onBeforeUnmount(() => observer?.disconnect())

const angle = (i: number) => ((90 - 30 * i) * Math.PI) / 180
const blocks = computed(() => props.items.map((item) => {
  const right = RIGHT.includes(item.i)
  const row = right ? RIGHT.indexOf(item.i) : LEFT.indexOf(item.i)
  const x = right ? W - KB_W : 0
  const top = 10 + row * ROW_H
  const a = angle(item.i)
  const wedge = props.wedges[item.i]
  const color = wedge.outer
  return {
    item, x, top, color,
    line: { x1: right ? x - 4 : x + KB_W + 4, y1: top + props.keyboardOffset + KB_H / 2,
            x2: CX + Math.cos(a) * (R + 3), y2: CY - Math.sin(a) * (R + 3) },
  }
}))
// the circle: its viewBox spans r + 50 on each side, r = 200 there and 150 here
const wheelSide = ((200 + 50) * 2 * R) / 200

function playItem(item: AroundItem) {
  const events = item.sequence
    ? [...item.pitches, item.pitches[0] + 12].map((pitch, k) => ({ time: k * 0.3, duration: k === item.pitches.length ? 0.8 : 0.28, pitch }))
    : item.pitches.map((pitch) => ({ time: 0, duration: 1.5, pitch }))
  play(`${props.ownerPrefix}:${item.i}`, events, item.sequence ? 'melody' : 'chords')  // a scale is a melody
}
const px = (v: number) => `${v * s.value}px`
</script>

<template>
  <div ref="box" class="around" :style="{ height: px(H) }">
    <svg class="lines" :viewBox="`0 0 ${W} ${H}`" preserveAspectRatio="none" aria-hidden="true">
      <g v-for="b in blocks" :key="'l' + b.item.i">
        <line :x1="b.line.x1" :y1="b.line.y1" :x2="b.line.x2" :y2="b.line.y2" :stroke="b.color" stroke-width="1" />
        <circle :cx="b.line.x2" :cy="b.line.y2" r="2.5" :fill="b.color" />
      </g>
    </svg>
    <div class="wheel" :style="{ left: px(CX - wheelSide / 2), top: px(CY - wheelSide / 2), width: px(wheelSide) }">
      <CircleWheel :wedges="wedges" :owner="`${ownerPrefix}:wheel`" :highlight="highlight ?? null" signatures />
    </div>
    <template v-for="b in blocks" :key="'b' + b.item.i">
      <div class="label" :style="{ left: px(b.x), top: px(b.top), width: px(KB_W), fontSize: px(11), height: px(props.keyboardOffset - 3) }">
        <PlayButton :owner="`${ownerPrefix}:${b.item.i}`" :label="b.item.label" :size="Math.max(16, 15 * s)"
          @play="playItem(b.item)" />
        <span class="name">{{ b.item.label }}</span>
        <span v-if="b.item.notes" class="notes" :style="{ fontSize: px(8) }">{{ b.item.notes }}</span>
        <span v-if="b.item.right" class="right" :style="{ fontSize: px(7.5) }">{{ b.item.right }}</span>
      </div>
      <div class="kb" :style="{ left: px(b.x), top: px(b.top + props.keyboardOffset), width: px(KB_W) }">
        <Keyboard :lo="b.item.lo" :hi="b.item.hi" :visible="b.item.visible ?? null" :fills="b.item.fills"
          :labels="b.item.labels" :dark-text="b.item.dark" :flags="b.item.flags ?? []"
          :owner="`${ownerPrefix}:${b.item.i}`" :height="(KB_H / KB_W) * 1000" :label-size="52" />
      </div>
    </template>
  </div>
</template>

<style scoped>
.around { position: relative; width: 100%; }
.lines { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; }
.wheel, .label, .kb { position: absolute; }
.label { display: flex; align-items: center; gap: 0.4em; white-space: nowrap; }
.name { font-weight: 700; color: #1a1a1a; }
.notes { color: #6b6b6b; }
.right { margin-left: auto; color: #6b6b6b; }
</style>
