<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The drum grid, like a DAW's: a row per drum with the limb that plays it, a
// square per step; click to add a hit and click again for accent, ghost, off.
// Tools give a hit a roll (x2, x3, x4), a flam or a choke; the loudness lane sets a
// hit's exact loudness; each row can be muted, soloed and moved early or late (ms).
// Build it up adds the drums one at a time; Try this changes one thing. While it
// plays, a playhead sweeps the bar and each hit lights as it sounds.
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { DRUM_KITS, drumKit, isNoteLit, setDrumKit, sounding, stop } from '../../audio/engine'
import PlayButton from '../PlayButton.vue'
import { kitFollowsGroove, LIMB_COLORS, LIMB_NAMES, playGroove, printGrid, shade, sortRows, type DrumGroove, type DrumHit,
  type DrumRow } from './drumData'

const props = withDefaults(defineProps<{
  groove: DrumGroove; owner: string; editable?: boolean; tools?: boolean; showOffsets?: boolean
  swing?: number | null; offsets?: Record<string, number>; humanize?: string; bpm?: number | null
  window?: { bar: number; bars: number } | null; backing?: boolean; loop?: boolean; title?: string
}>(), { editable: true, tools: false, showOffsets: false, swing: null, offsets: () => ({}), humanize: 'off', bpm: null,
  window: null, backing: false, loop: true, title: '' })

const base = ref<DrumGroove>(JSON.parse(JSON.stringify(props.groove)))
const active = ref<string[]>([]) // Try this toggles that are on
const g = computed<DrumGroove>(() => withTries(base.value, active.value))
const bpm = ref(props.bpm ?? props.groove.bpm)
const swing = ref(props.swing ?? props.groove.swing)
const offsets = ref<Record<string, number>>({ ...props.groove.offsets, ...props.offsets })
const humanize = ref(props.humanize)
const loop = ref(props.loop)
const backing = ref(props.backing)
const muted = ref<number[]>([])
const solo = ref<number[]>([])
const layer = ref(Number(new URLSearchParams(location.search).get('layer') ?? -1)) // Build it up: -1 = everything (?layer=1 for pictures)
const tool = ref<'hit' | 'x2' | 'x3' | 'x4' | 'flam' | 'choke'>('hit')
const laneRow = ref<number | null>(null)
let loopSeconds = props.groove.seconds

function withTries(src: DrumGroove, names: string[]): DrumGroove {
  const out: DrumGroove = JSON.parse(JSON.stringify(src))
  for (const name of names) {
    const t = src.tries.find((x) => x.name === name)
    if (!t) continue
    for (const r of t.rows) {
      out.hits = out.hits.filter((h) => h.note !== r.note).concat(r.hits.map((h) => ({ ...h })))
      if (!out.rows.some((x) => x.note === r.note) && r.hits.length) {
        out.rows.push({ note: r.note, name: rowName(r.note), short: rowName(r.note), limb: r.hits[0].limb })
      }
    }
    if (t.swing != null) out.swing = t.swing
    if (t.bpm != null) out.bpm = t.bpm
  }
  return out
}
const NAMES: Record<number, string> = { 33: 'Click', 35: 'Kick 2', 36: 'Kick', 37: 'Side stick', 38: 'Snare', 39: 'Clap', 40: 'Snare 2',
  41: 'Floor tom', 42: 'Hi-hat', 43: 'Floor tom 2', 44: 'Hat pedal', 45: 'Low tom', 46: 'Open hat', 47: 'Mid tom', 48: 'High-mid tom',
  49: 'Crash', 50: 'High tom', 51: 'Ride', 52: 'China', 53: 'Ride bell', 54: 'Tambourine', 55: 'Splash', 56: 'Cowbell', 57: 'Crash 2',
  59: 'Ride 2', 75: 'Claves' }
function rowName(n: number) { return NAMES[n] ?? `Drum ${n}` }

// a new example on the same grid: start again from it
watch(() => [props.groove, props.swing, props.offsets, props.humanize, props.bpm] as const, () => {
  base.value = JSON.parse(JSON.stringify(props.groove))
  active.value = []
  bpm.value = props.bpm ?? props.groove.bpm
  swing.value = props.swing ?? props.groove.swing
  offsets.value = { ...props.groove.offsets, ...props.offsets }
  humanize.value = props.humanize
  layer.value = -1
  loopSeconds = props.groove.seconds
})

const rows = computed<DrumRow[]>(() => {
  const all = new Map<number, DrumRow>()
  for (const r of [...base.value.rows, ...g.value.rows]) all.set(r.note, r)
  for (const h of g.value.hits) if (!all.has(h.note)) all.set(h.note, { note: h.note, name: rowName(h.note), short: rowName(h.note), limb: h.limb })
  return sortRows([...all.values()])
})
function rowLimb(note: number): string {
  const limbs = [...new Set(g.value.hits.filter((h) => h.note === note).map((h) => h.limb))]
  const order = ['RH', 'LH', 'RF', 'LF', 'XP', '--']
  limbs.sort((a, b) => order.indexOf(a) - order.indexOf(b))
  return limbs.length ? limbs.join('/') : rows.value.find((r) => r.note === note)?.limb ?? 'RH'
}

// Build it up: the drums allowed so far (-1 in a layer brings in the ghost notes)
const allowed = computed<{ notes: Set<number> | null; ghosts: boolean }>(() => {
  const layers = g.value.layers
  if (layer.value < 0 || !layers.length) return { notes: null, ghosts: true }
  const notes = new Set<number>()
  let ghosts = !layers.some((l) => l.notes.includes(-1))
  for (const l of layers.slice(0, layer.value + 1)) for (const n of l.notes) n === -1 ? (ghosts = true) : notes.add(n)
  return { notes, ghosts }
})
function shown(h: DrumHit): boolean {
  const a = allowed.value
  if (a.notes && !a.notes.has(h.note)) return false
  if (!a.ghosts && h.velocity <= 45 && (h.note === 38 || h.note === 40)) return false
  return true
}
const playHits = computed(() => g.value.hits.filter(shown))

const total = computed(() => g.value.steps * g.value.bars)
const first = computed(() => (props.window ? props.window.bar * g.value.steps : 0))
const count = computed(() => (props.window ? props.window.bars * g.value.steps : total.value))
const perBeat = computed(() => g.value.steps / g.value.beats)
const stepMs = computed(() => 60000 / bpm.value / perBeat.value)
const cellPct = computed(() => 100 / count.value)
const visibleSteps = computed(() => Array.from({ length: count.value }, (_, i) => first.value + i))
const hitAt = computed(() => {
  const m = new Map<string, DrumHit>()
  for (const h of g.value.hits) m.set(`${h.note}:${h.step}`, h)
  return m
})
function left(step: number) { return `${(step - first.value) * cellPct.value}%` }
function hitStyle(h: DrumHit) {
  const off = (offsets.value[String(h.note)] ?? 0) / stepMs.value // in steps
  const color = LIMB_COLORS[h.limb] ?? '#6b6b6b'
  return { left: `calc(${(h.step - first.value + off) * cellPct.value}% + 1px)`, width: `calc(${cellPct.value}% - 2px)`,
    background: mix(color, shade(h.velocity)), '--c': color }
}
function mix(hex: string, amount: number): string {
  const n = parseInt(hex.slice(1), 16)
  const ch = (v: number) => Math.round(255 - (255 - v) * amount)
  return `rgb(${ch(n >> 16)}, ${ch((n >> 8) & 255)}, ${ch(n & 255)})`
}
const lineClass = (s: number) => (s % g.value.steps === 0 ? 'bar' : s % perBeat.value === 0 ? 'beat' : '')

// ---- playing
const playing = computed(() => sounding.playing === props.owner)
const effectiveMuted = computed(() => {
  if (solo.value.length) return rows.value.map((r) => r.note).filter((n) => !solo.value.includes(n))
  return muted.value
})
async function start() {
  const play = { ...g.value, hits: playHits.value }
  const loops = loop.value ? Math.max(1, Math.min(64, Math.ceil(90 / Math.max(g.value.seconds || 1, 0.5)))) : 1
  loopSeconds = await playGroove(props.owner, play, { bpm: bpm.value, swing: swing.value, offsets: offsets.value,
    humanize: humanize.value, muted: effectiveMuted.value, loops, backing: backing.value })
}
// change anything while it plays: hear it straight away
let again = 0
function replay() {
  if (!playing.value) return
  clearTimeout(again)
  again = window.setTimeout(start, 140)
}
watch([g, bpm, swing, offsets, humanize, muted, solo, layer, backing], replay, { deep: true })
watch(() => sounding.finished, (f) => { if (f === props.owner && loop.value) start() })
onBeforeUnmount(() => { if (playing.value) stop() })
defineExpose({ start, g })

const head = computed(() => {
  if (!playing.value || !loopSeconds) return -1
  const at = (sounding.progress % loopSeconds) / loopSeconds * total.value
  return at >= first.value && at < first.value + count.value ? at : -1
})
const lit = (h: DrumHit) => isNoteLit(props.owner, `r${h.note}s${h.step}`) // lit while it sounds (or by ?light=, for pictures)

// ---- editing
function defaultLimb(note: number): string {
  const r = rows.value.find((x) => x.note === note)
  const lb = r ? rowLimb(note).split('/')[0] : ''
  if (lb) return lb
  return [35, 36].includes(note) ? 'RF' : note === 44 ? 'LF' : [38, 40, 37].includes(note) ? 'LH' : 'RH'
}
function edit(fn: (hits: DrumHit[]) => DrumHit[]) {
  if (!active.value.length) {
    base.value.hits = fn(base.value.hits)
    return
  }
  // with Try this on, edit what's on screen: it becomes the grid, the toggles turn off
  const derived = withTries(base.value, active.value)
  base.value = { ...base.value, hits: fn(derived.hits), rows: derived.rows, swing: derived.swing, bpm: derived.bpm }
  active.value = []
}
function click(note: number, step: number) {
  if (!props.editable) return
  laneRow.value = note
  const key = `${note}:${step}`
  const h = hitAt.value.get(key)
  if (!h) {
    if (tool.value !== 'hit') return
    edit((hits) => [...hits, { note, step, velocity: 85, limb: defaultLimb(note), repeat: 1, flam: false, choke: false }])
    return
  }
  edit((hits) => hits.flatMap((x) => {
    if (x.note !== note || x.step !== step) return [x]
    if (tool.value === 'hit') {
      if (x.velocity > 45 && x.velocity <= 100) return [{ ...x, velocity: 112 }]
      if (x.velocity > 100) return [{ ...x, velocity: 30 }]
      return []
    }
    if (tool.value === 'flam') return [{ ...x, flam: !x.flam }]
    if (tool.value === 'choke') return [{ ...x, choke: !x.choke }]
    const n = Number(tool.value.slice(1))
    return [{ ...x, repeat: x.repeat === n ? 1 : n }]
  }))
}
function toggleTry(name: string) {
  active.value = active.value.includes(name) ? active.value.filter((n) => n !== name) : [...active.value, name]
  const t = base.value.tries.find((x) => x.name === name)
  if (t && Object.keys(t.offsets).length) offsets.value = { ...offsets.value, ...t.offsets }
}
function toggle(which: 'muted' | 'solo', note: number) {
  const list = which === 'muted' ? muted : solo
  list.value = list.value.includes(note) ? list.value.filter((n) => n !== note) : [...list.value, note]
}
function setOffset(note: number, v: string) {
  const ms = Math.max(-80, Math.min(80, Number(v) || 0))
  offsets.value = { ...offsets.value, [String(note)]: ms }
}
function chooseKit(program: number) {
  kitFollowsGroove.on = false
  setDrumKit(program, !playing.value)
}

// ---- the loudness lane: drag a hit's bar up or down
const laneHits = computed(() => (laneRow.value == null ? [] : g.value.hits.filter((h) => h.note === laneRow.value && h.step >= first.value
  && h.step < first.value + count.value)))
const laneEl = ref<HTMLElement | null>(null)
let dragging: DrumHit | null = null
function laneDown(e: PointerEvent, h: DrumHit) {
  if (!props.editable) return
  dragging = h
  ;(e.target as HTMLElement).setPointerCapture(e.pointerId)
  laneMove(e)
}
function laneMove(e: PointerEvent) {
  if (!dragging || !laneEl.value) return
  const r = laneEl.value.getBoundingClientRect()
  const v = Math.max(1, Math.min(127, Math.round(127 * (1 - (e.clientY - r.top) / r.height))))
  const target = dragging
  edit((hits) => hits.map((x) => (x.note === target.note && x.step === target.step ? { ...x, velocity: v } : x)))
  dragging = { ...target, velocity: v }
}
function laneUp() { dragging = null }

const swingable = computed(() => perBeat.value === 2 || perBeat.value === 4)
const tempoRange = computed(() => [Math.max(30, Math.round(g.value.tempo[0] * 0.6)), Math.min(300, Math.round(g.value.tempo[1] * 1.3))])
const activeText = computed(() => base.value.tries.filter((t) => active.value.includes(t.name)).map((t) => t.text))
function print() { printGrid({ ...g.value, hits: playHits.value, bpm: bpm.value, swing: swing.value, offsets: offsets.value, kit: drumKit.program },
  props.title || g.value.name) }
</script>

<template>
  <div class="drumgrid">
    <div class="controls">
      <PlayButton :owner="owner" :label="title || g.name" :size="32" @play="start" />
      <label class="ctl"><span>Tempo</span>
        <input v-model.number="bpm" type="range" :min="tempoRange[0]" :max="tempoRange[1]" step="1" />
        <b>{{ bpm }}</b></label>
      <label v-if="swingable" class="ctl"><span>Swing</span>
        <select v-model.number="swing"><option v-for="s in [50, 54, 58, 62, 66]" :key="s" :value="s">{{ s }}%</option>
          <option v-if="![50, 54, 58, 62, 66].includes(swing)" :value="swing">{{ swing }}%</option></select></label>
      <label class="ctl"><span>Kit</span>
        <select :value="drumKit.program" @change="chooseKit(Number(($event.target as HTMLSelectElement).value))">
          <option v-for="k in DRUM_KITS" :key="k.program" :value="k.program">{{ k.name }}</option></select></label>
      <label class="ctl"><span>Humanize</span>
        <select v-model="humanize"><option v-for="h in ['off', 'light', 'medium', 'heavy']" :key="h" :value="h">{{ h }}</option></select></label>
      <button class="chip" :class="{ on: loop }" title="Play it round and round" @click="loop = !loop">Loop</button>
      <button class="chip" :class="{ on: backing }" title="Chords in the chosen accompaniment style (the icon above)"
        @click="backing = !backing">Chords</button>
      <button class="chip print" title="Print this grid as it is (opens a PDF)" @click="print">Print grid</button>
    </div>
    <p v-if="g.kit !== drumKit.program" class="kit-hint">Suggested kit: {{ DRUM_KITS.find((k) => k.program === g.kit)?.name }}</p>
    <p v-if="g.simplified" class="simplified">Simplified: check with a teacher or a recording.</p>

    <div v-if="g.layers.length" class="layers">
      <span class="tag">Build it up</span>
      <button v-for="(l, i) in g.layers" :key="l.label" class="chip" :class="{ on: layer >= i && layer >= 0 }" @click="layer = i">{{ l.label }}</button>
      <button class="chip" :class="{ on: layer < 0 }" @click="layer = -1">All</button>
    </div>
    <div v-if="g.tries.length || active.length" class="tries">
      <span class="tag">Try this</span>
      <button v-for="t in base.tries" :key="t.name" class="chip try" :class="{ on: active.includes(t.name) }" :title="t.text"
        @click="toggleTry(t.name)">{{ t.name }}</button>
    </div>
    <p v-for="t in activeText" :key="t" class="try-text">{{ t }}</p>

    <div v-if="tools && editable" class="tools">
      <span class="tag">Tool</span>
      <button v-for="t in (['hit', 'x2', 'x3', 'x4', 'flam', 'choke'] as const)" :key="t" class="chip" :class="{ on: tool === t }"
        :title="{ hit: 'Add a hit; click again: accent, ghost, off', x2: 'A roll of 2 in the step', x3: 'A roll of 3', x4: 'A roll of 4',
          flam: 'A soft grace note just before', choke: 'Cut the sound off at the end of the step' }[t]"
        @click="tool = t">{{ { hit: 'Hit', x2: '×2', x3: '×3', x4: '×4', flam: 'Flam', choke: 'Choke' }[t] }}</button>
    </div>

    <div class="grid" :class="{ editable, offsets: showOffsets }">
      <div v-if="g.bars > 1 || window" class="barnums">
        <div class="head-cell" />
        <div class="cells">
          <span v-for="s in visibleSteps.filter((s) => s % g.steps === 0)" :key="s" :style="{ left: left(s) }">bar {{ s / g.steps + 1 }}</span>
        </div>
      </div>
      <div v-for="(r, ri) in rows" :key="r.note" class="row" :class="{ odd: ri % 2, muted: effectiveMuted.includes(r.note), sel: laneRow === r.note }">
        <div class="head-cell">
          <span class="limb" :style="{ background: LIMB_COLORS[rowLimb(r.note).split('/')[0]] ?? '#6b6b6b' }"
            :title="rowLimb(r.note).split('/').map((l) => LIMB_NAMES[l] ?? l).join(' and ')">{{ rowLimb(r.note) }}</span>
          <button class="name" :title="`${r.name}: show its loudness below`" @click="laneRow = r.note">{{ r.short }}</button>
          <button class="ms" :class="{ on: muted.includes(r.note) }" title="Mute" @click="toggle('muted', r.note)">M</button>
          <button class="ms" :class="{ on: solo.includes(r.note) }" title="Solo" @click="toggle('solo', r.note)">S</button>
          <input v-if="showOffsets" class="off" type="number" step="1" :value="offsets[String(r.note)] ?? 0"
            title="Milliseconds early (−) or late (+)" @change="setOffset(r.note, ($event.target as HTMLInputElement).value)" /><span v-if="showOffsets" class="ms-unit">ms</span>
        </div>
        <div class="cells">
          <i v-for="s in visibleSteps" :key="s" class="cell" :class="lineClass(s)" :style="{ left: left(s), width: `${cellPct}%` }"
            @click="click(r.note, s)" />
          <template v-for="h in g.hits" :key="`${h.note}:${h.step}`">
            <b v-if="h.note === r.note && h.step >= first && h.step < first + count" class="hit"
              :class="{ hidden: !shown(h), lit: lit(h), accent: h.velocity > 100 }" :style="hitStyle(h)"
              :title="`${r.name}, ${LIMB_NAMES[h.limb] ?? h.limb}, loudness ${h.velocity}${h.repeat > 1 ? `, a roll of ${h.repeat}` : ''}${h.flam ? ', flam' : ''}${h.choke ? ', choked' : ''}`"
              @click.stop="click(r.note, h.step)">
              <em v-for="k in h.repeat - 1" :key="k" class="rep" :style="{ left: `${(100 * k) / h.repeat}%` }" />
              <small v-if="h.flam">f</small><small v-if="h.choke">×</small>
            </b>
          </template>
          <div v-if="head >= 0" class="playhead" :style="{ left: `${(head - first) * cellPct}%` }" />
        </div>
      </div>
      <div class="count">
        <div class="head-cell" />
        <div class="cells">
          <span v-for="s in visibleSteps" :key="s" :class="{ beat: s % perBeat === 0 }" :style="{ left: left(s), width: `${cellPct}%` }">
            {{ count > 64 && s % perBeat !== 0 ? '' : g.counting[s % g.steps] }}</span>
        </div>
      </div>
      <div v-if="laneRow != null && editable" class="lane-row">
        <div class="head-cell lane-label">Loudness: {{ rowName(laneRow) }}</div>
        <div ref="laneEl" class="cells lane" @pointermove="laneMove" @pointerup="laneUp">
          <i v-for="s in visibleSteps.filter((s) => s % perBeat === 0)" :key="s" class="lane-beat" :style="{ left: left(s) }" />
          <b v-for="h in laneHits" :key="h.step" class="bar" :style="{ left: `calc(${(h.step - first) * cellPct}% + 2px)`, width: `calc(${cellPct}% - 4px)`,
            height: `${(100 * h.velocity) / 127}%`, background: LIMB_COLORS[h.limb] ?? '#6b6b6b' }"
            :title="`loudness ${h.velocity}: drag up or down`" @pointerdown="laneDown($event, h)" />
        </div>
      </div>
    </div>
    <p v-if="editable" class="help">Click a square to add a hit; click again for an accent, again for a ghost note, again to clear it.
      Click a drum's name to show its loudness lane, then drag the bars.</p>
  </div>
</template>

<style scoped>
.drumgrid { margin-top: 8px; }
.controls { display: flex; flex-wrap: wrap; align-items: center; gap: 10px 14px; margin-bottom: 10px; }
.ctl { display: flex; align-items: center; gap: 6px; font-size: 12.5px; color: #6b6b6b; }
.ctl b { color: #1a1a1a; min-width: 28px; font-size: 13px; }
.ctl input[type=range] { width: 110px; accent-color: #3d63dd; }
.ctl select { font-size: 13px; border: 1px solid #d8d8d8; border-radius: 6px; padding: 3px 6px; background: #fff; }
.chip { border: 1px solid #d8d8d8; background: #fff; border-radius: 999px; padding: 4px 12px; font-size: 12.5px; cursor: pointer; color: #1a1a1a; }
.chip:hover { border-color: #3d63dd; }
.chip.on { background: #3d63dd; border-color: #3d63dd; color: #fff; font-weight: 600; }
.chip.try.on { background: #e5484d; border-color: #e5484d; }
.chip.print { margin-left: auto; }
.layers, .tries, .tools { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin: 6px 0; }
.tag { font-size: 11px; font-weight: 700; color: #8b8d98; text-transform: uppercase; letter-spacing: 0.06em; width: 86px; }
.try-text { margin: 2px 0 6px 92px; font-size: 13px; color: #c62a2f; }
.kit-hint { margin: -4px 0 6px; font-size: 12px; color: #8b8d98; }
.simplified { display: inline-block; margin: 0 0 8px; font-size: 12px; background: #fff4e5; color: #ad5700; border-radius: 6px; padding: 3px 9px; }
.grid { margin-top: 10px; user-select: none; }
.row, .count, .barnums, .lane-row { display: flex; align-items: stretch; }
.grid.offsets .head-cell { width: 290px; }
.head-cell { width: 216px; flex: none; display: flex; align-items: center; gap: 6px; padding-right: 8px; }
.cells { position: relative; flex: 1; min-width: 0; }
.row { height: 30px; }
.row .cells { background: #fbfbf9; border-top: 1px solid #f0f0ec; }
.row.odd .cells { background: #f6f6f3; }
.row.muted .cells { opacity: 0.35; }
.row.sel .head-cell .name { color: #3d63dd; }
.limb { font-size: 10.5px; font-weight: 800; color: #fff; border-radius: 5px; padding: 3px 0; min-width: 34px; text-align: center; letter-spacing: 0.02em; }
.name { border: none; background: none; font-size: 13.5px; font-weight: 600; color: #1a1a1a; cursor: pointer; padding: 0; text-align: left; flex: 1;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ms { width: 22px; height: 20px; border: 1px solid #d8d8d8; background: #fff; border-radius: 5px; font-size: 10.5px; font-weight: 700; cursor: pointer;
  color: #8b8d98; padding: 0; }
.ms.on { background: #1a1a1a; color: #fff; border-color: #1a1a1a; }
.off { width: 44px; font-size: 12px; border: 1px solid #d8d8d8; border-radius: 5px; padding: 1px 3px; }
.ms-unit { font-size: 11px; color: #8b8d98; margin-left: -3px; }
.cell { position: absolute; top: 0; bottom: 0; border-left: 1px solid #ececea; }
.cell.beat { border-left-color: #c8c8c4; }
.cell.bar { border-left: 2px solid #1a1a1a; }
.grid.editable .cell { cursor: pointer; }
.grid.editable .cell:hover { background: rgba(61, 99, 221, 0.08); }
.hit { position: absolute; top: 4px; bottom: 4px; border-radius: 5px; cursor: pointer; transition: transform 90ms, box-shadow 90ms, opacity 120ms;
  box-shadow: inset 0 -2px 0 rgba(0, 0, 0, 0.1); display: flex; align-items: center; justify-content: center; }
.hit.accent { box-shadow: inset 0 -2px 0 rgba(0, 0, 0, 0.18), 0 0 0 1px var(--c); }
.hit.hidden { opacity: 0.12; }
.hit.lit { transform: scale(1.18); box-shadow: 0 0 0 2px #fff, 0 0 0 4px #ffb320, 0 0 14px 4px rgba(255, 179, 32, 0.7); z-index: 2; }
.rep { position: absolute; top: 3px; bottom: 3px; width: 2px; background: rgba(255, 255, 255, 0.85); }
.hit small { color: #fff; font-size: 10px; font-weight: 800; }
.playhead { position: absolute; top: -2px; bottom: -2px; width: 2px; background: #1a1a1a; z-index: 3; pointer-events: none; }
.count { height: 18px; }
.count span { position: absolute; text-align: center; font-size: 11px; color: #8b8d98; top: 2px; }
.count span.beat { color: #1a1a1a; font-weight: 700; }
.barnums { height: 16px; }
.barnums span { position: absolute; font-size: 11px; color: #8b8d98; padding-left: 4px; }
.lane-row { height: 64px; margin-top: 6px; }
.lane-label { font-size: 12px; color: #6b6b6b; align-items: flex-end; padding-bottom: 4px; }
.lane { background: #fbfbf9; border: 1px solid #ececea; border-radius: 6px; touch-action: none; }
.lane-beat { position: absolute; top: 0; bottom: 0; border-left: 1px solid #ececea; }
.lane .bar { position: absolute; bottom: 0; border-radius: 3px 3px 0 0; cursor: ns-resize; opacity: 0.85; }
.help { font-size: 11.5px; color: #8b8d98; margin: 8px 0 0; }
</style>
