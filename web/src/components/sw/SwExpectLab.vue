<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The expectation lab: a tune one quarter note at a time on a chromatic grid.
// The next column is shaded by how expected each note is (Temperley 2008: range
// x proximity x key, as songwriting_labs.expectation works it out); point at a
// cell to see the three reasons; each placed note shows its surprise in bits.
// "Break one expectation" swaps the last note for one that breaks a single reason.
import { computed, onMounted, ref, watch } from 'vue'
import { postJSON } from '../../api'
import { isNoteLit, playNote } from '../../audio/engine'
import { theme } from '../../theme'
import PlayButton from '../PlayButton.vue'
import SwKey from './SwKey.vue'
import { labKey, pitchColor, pitchDegree, pitchName, playMelody, printLab } from './swData'
import './swLab.css'

const props = defineProps<{ page: string; note: string }>()
interface Cand { pitch: number; prob: number; shade: number; bits: number; R: number; P: number; K: number }
const owner = 'sw:lab-expectation'
const COLS = 12
const tune = ref<number[]>([])
const cands = ref<Cand[]>([])
const bits = ref<number[]>([])
const hint = ref('')
const hover = ref<Cand | null>(null)
const broke = ref('')
const history = ref<number[][]>([])

const lo = computed(() => 60 + labKey.tonic)
const hi = computed(() => lo.value + 16)
const rows = computed(() => Array.from({ length: hi.value - lo.value + 1 }, (_, i) => hi.value - i))
const START = [0, 2, 4, 7]

async function score() {
  const r = await postJSON<{ candidates: Cand[]; bits: number[]; hint: string }>('/api/songwriting/expectation',
    { tune: tune.value, tonic: labKey.tonic, lo: lo.value, hi: hi.value })
  cands.value = r.candidates
  bits.value = r.bits
  hint.value = r.hint
}
onMounted(async () => {
  tune.value = START.map((s) => s + lo.value)
  await score()
  const asked = new URLSearchParams(location.search).get('break')  // ?break=key shows a broken expectation (screenshots)
  if (asked) await breakOne(asked)
})
watch(() => labKey.tonic, (t, old) => { tune.value = tune.value.map((p) => p + t - old); score() })

const byPitch = computed(() => Object.fromEntries(cands.value.map((c) => [c.pitch, c])))
const kMax = computed(() => Math.max(...cands.value.map((c) => c.K), 0.001))
const best = computed(() => cands.value.reduce<Cand | null>((a, c) => (!a || c.prob > a.prob ? c : a), null))

function setNote(col: number, p: number) {
  if (col > tune.value.length || col >= COLS) return
  history.value.push([...tune.value])
  const t = [...tune.value]
  t[col] = p
  tune.value = col === tune.value.length ? t : t.slice(0, Math.max(col + 1, t.length))
  broke.value = ''
  playNote(p, owner, 0.5)
  score()
}
function undo() { const h = history.value.pop(); if (h) { tune.value = h; broke.value = ''; score() } }
function clear() { history.value.push([...tune.value]); tune.value = []; broke.value = ''; score() }
function example() { history.value.push([...tune.value]); tune.value = START.map((s) => s + lo.value); broke.value = ''; score() }
async function breakOne(kind: string) {
  try {
    const r = await postJSON<{ tune: number[]; why: string; was: number; now: number; replaced: number; pitch: number }>(
      '/api/songwriting/expectation/break', { tune: tune.value, kind, tonic: labKey.tonic, lo: lo.value, hi: hi.value })
    history.value.push([...tune.value])
    tune.value = r.tune
    broke.value = `The last note, ${pitchName(r.replaced)}, became ${pitchName(r.pitch)}: ${r.why}. Its surprise went from `
      + `${r.was.toFixed(1)} to ${r.now.toFixed(1)} bits.`
    await score()
  } catch (e) { broke.value = String(e).replace(/^Error: /, '') }
}
function playIt() {
  playMelody(owner, tune.value.map((p, i) => ({ t: i, d: 0.95, pitch: p, id: `e${i}` })), [], 96)
}
function print() {
  printLab(props.page, [{ label: 'My tune (numbers: surprise in bits)', length: Math.max(tune.value.length, 4),
    notes: tune.value.map((p, i) => ({ pitch: p, t: i, d: 1, syl: bits.value[i] !== undefined ? bits.value[i].toFixed(1) : '' })) }])
}
const cell = 52
const rowH = 20
const labelW = 54
const width = labelW + COLS * cell
const height = computed(() => rows.value.length * rowH + 26)
const ry = (p: number) => (hi.value - p) * rowH
const cx = (c: number) => labelW + c * cell
const shadeFill = (c: Cand | undefined) => (c ? `rgba(61, 99, 221, ${0.08 + 0.82 * Math.pow(c.shade, 0.7)})` : 'transparent')
</script>

<template>
  <section class="lab">
    <div class="lab-head">
      <h2><span class="badge">Lab</span> Expected, or a surprise?</h2>
      <SwKey />
      <PlayButton :owner="owner" label="the tune" :size="30" @play="playIt" />
      <button class="tool" :disabled="!history.length" @click="undo">↶ Undo</button>
      <button class="tool" @click="clear">Clear</button>
      <button class="tool" @click="example">The example</button>
      <button class="tool" @click="print">Print what I built</button>
    </div>
    <p class="hint">Click in the shaded column to add the next note. The deeper the blue, the more expected that note is; point at
      a cell to see why. The number under each note is how surprising it was, in bits: about 1–3 is expected, 6 and up is a surprise.</p>
    <div class="board">
      <svg class="grid" :viewBox="`0 0 ${width} ${height}`" role="grid" aria-label="tune grid">
        <g v-for="p in rows" :key="p">
          <rect :x="labelW" :y="ry(p)" :width="COLS * cell" :height="rowH"
            :fill="pitchDegree(p, labKey.tonic) === 1 ? '#fbeaea' : pitchDegree(p, labKey.tonic) ? '#fff' : '#f6f6f4'" />
          <text :x="labelW - 6" :y="ry(p) + 14" text-anchor="end" font-size="10.5" :font-weight="pitchDegree(p, labKey.tonic) === 1 ? 700 : 400"
            :fill="pitchDegree(p, labKey.tonic) ? theme.ink : theme.muted">{{ pitchName(p) }}</text>
        </g>
        <line v-for="c in COLS + 1" :key="`c${c}`" :x1="cx(c - 1)" :x2="cx(c - 1)" :y1="0" :y2="rows.length * rowH" stroke="#e6e6e4" />
        <g v-if="tune.length < COLS">
          <rect v-for="p in rows" :key="`s${p}`" class="cand" :x="cx(tune.length) + 2" :y="ry(p) + 1" :width="cell - 4" :height="rowH - 2"
            rx="4" :fill="shadeFill(byPitch[p])" @pointerenter="hover = byPitch[p] ?? null" @pointerdown.prevent="setNote(tune.length, p)" />
          <text :x="cx(tune.length) + cell / 2" :y="rows.length * rowH + 16" text-anchor="middle" font-size="10" font-weight="700"
            fill="#3d63dd">next</text>
        </g>
        <g v-for="(p, i) in tune" :key="`t${i}`">
          <rect v-for="q in rows" :key="`h${i}-${q}`" class="hit" :x="cx(i)" :y="ry(q)" :width="cell" :height="rowH"
            @pointerdown.prevent="setNote(i, q)" />
          <rect :x="cx(i) + 3" :y="ry(p) + 2" :width="cell - 6" :height="rowH - 4" rx="5" :fill="pitchColor(p, labKey.tonic)"
            :class="{ lit: isNoteLit(owner, `e${i}`) }" class="placed" />
          <text :x="cx(i) + cell / 2" :y="rows.length * rowH + 16" text-anchor="middle" font-size="11" font-weight="700"
            :fill="(bits[i] ?? 0) >= 6 ? '#e5484d' : (bits[i] ?? 0) >= 4 ? '#c2620a' : theme.ink">{{ bits[i] !== undefined ? bits[i].toFixed(1) : '' }}</text>
        </g>
      </svg>
      <aside class="why">
        <h3>Why this note?</h3>
        <template v-if="hover">
          <p class="cand-name">{{ pitchName(hover.pitch) }}: {{ (hover.prob * 100).toFixed(1) }}% likely, {{ hover.bits.toFixed(1) }} bits</p>
          <div class="bar"><span>Near the last note</span><i><b :style="{ width: `${hover.P * 100}%`, background: '#3E63DD' }" /></i></div>
          <div class="bar"><span>In the middle of the range</span><i><b :style="{ width: `${hover.R * 100}%`, background: '#30A46C' }" /></i></div>
          <div class="bar"><span>Fits the key</span><i><b :style="{ width: `${(hover.K / kMax) * 100}%`, background: '#E5484D' }" /></i></div>
          <p class="small">The three are multiplied: one low reason is enough to make a note a surprise.</p>
        </template>
        <p v-else class="small">Point at a shaded cell.</p>
        <p v-if="best" class="small">Most expected next: <b>{{ pitchName(best.pitch) }}</b>.</p>
        <p v-if="hint" class="leap">{{ hint }}</p>
      </aside>
    </div>
    <div class="ops">
      <div class="op-group">
        <b>Break one</b>
        <button class="op" style="background:#3E63DD" title="Make the last note a leap where a step was expected (Meyer's gap)" @click="breakOne('near')">Leap, don't step</button>
        <button class="op" style="background:#E5484D" title="Make the last note a near note from outside the key" @click="breakOne('key')">Step outside the key</button>
        <button class="op" style="background:#30A46C" title="Make the last note go past where the tune has been living" @click="breakOne('range')">Leave the range</button>
      </div>
    </div>
    <p v-if="broke" class="msg">{{ broke }}</p>
    <p class="hint">{{ note }}</p>
  </section>
</template>

<style scoped>
.board { display: grid; grid-template-columns: 1fr 260px; gap: 18px; align-items: start; }
.grid { width: 100%; display: block; font-family: Helvetica, Arial, sans-serif; user-select: none; }
.cand { cursor: pointer; stroke: transparent; }
.cand:hover { stroke: #1a1a1a; stroke-width: 1.5; }
.hit { fill: transparent; cursor: pointer; }
.placed { pointer-events: none; transition: filter 80ms; }
.placed.lit { filter: brightness(1.25) saturate(1.2) drop-shadow(0 0 4px #ffe9a8) drop-shadow(0 0 10px #ffb320); }
.why { background: #f6f8fc; border-radius: 12px; padding: 12px 14px; }
.why h3 { margin: 0 0 8px; font-size: 13.5px; color: #3d63dd; }
.cand-name { font-weight: 700; font-size: 14px; margin: 0 0 10px; }
.bar { display: grid; gap: 3px; margin-bottom: 8px; font-size: 12px; }
.bar i { display: block; height: 10px; background: #e6e9f2; border-radius: 5px; overflow: hidden; }
.bar b { display: block; height: 100%; border-radius: 5px; transition: width 160ms; }
.small { font-size: 12px; color: #6b6b6b; margin: 6px 0; }
.leap { font-size: 12.5px; color: #8e4ec6; font-weight: 700; margin: 8px 0 0; }
</style>
