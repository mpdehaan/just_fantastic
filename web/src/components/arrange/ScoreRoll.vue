<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The score roll: every part of an arrangement on one pitch axis, each in its own
// color, so you can see who is high, who is low and where parts collide. A legend
// per part (mute, solo; in the workshop also the instrument and octave), Build it
// up and Try this as on the drum grid, the chords and sections above, and the
// stage. Click a part's name to shade its instrument's range (pale: every note it
// can play; darker: where it sounds best). While it plays, a playhead sweeps the
// roll and each note lights as it sounds.
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { isNoteLit, playTracks, sounding, stop } from '../../audio/engine'
import PlayButton from '../PlayButton.vue'
import StageMap from './StageMap.vue'
import ZoomGrid from './ZoomGrid.vue'
import { fetchEnsemble, pitchName, playEnsemble, printEnsemble, type Ensemble, type EnsemblePart, type Instrument,
  type Spec } from './arrangeData'

const props = withDefaults(defineProps<{ id: string; owner: string; title?: string; editable?: boolean; stage?: boolean
  instruments?: Instrument[] }>(), { title: '', editable: false, stage: false, instruments: () => [] })

const params = new URLSearchParams(location.search) // ?layer=1, ?try=0, ?part=Bass for pictures
const ens = ref<Ensemble | null>(null)
const error = ref('')
const tryIdx = ref<number | null>(params.get('try') !== null ? Number(params.get('try')) : null)
const layer = ref(Number(params.get('layer') ?? -1))
const muted = ref<string[]>([])
const solo = ref<string[]>([])
const chosen = ref<Record<string, string>>({}) // workshop: part -> instrument
const octaves = ref<Record<string, number>>({})
const selected = ref<string>(params.get('part') ?? '')
const loop = ref(false)
let seconds = 0

const spec = computed<Spec>(() => ({ id: props.id, try: tryIdx.value, instruments: chosen.value, octaves: octaves.value }))

async function load() {
  try {
    ens.value = await fetchEnsemble(spec.value)
    error.value = ''
  } catch (e) { error.value = String(e) }
}
watch(() => props.id, () => { tryIdx.value = null; layer.value = -1; muted.value = []; solo.value = []; chosen.value = {}
  octaves.value = {}; load() })
watch(spec, load, { deep: true, immediate: true })

const names = computed(() => [...(ens.value?.parts.map((p) => p.name) ?? []), ...(ens.value?.drums ? ['Drums'] : [])])
const effectiveMuted = computed<string[]>(() => {
  const e = ens.value
  if (!e) return []
  let off = new Set(muted.value)
  if (layer.value >= 0 && e.layers.length) {
    const on = new Set(e.layers.slice(0, layer.value + 1).flatMap((l) => l.parts))
    names.value.forEach((n) => { if (!on.has(n)) off.add(n) })
  }
  if (solo.value.length) off = new Set(names.value.filter((n) => !solo.value.includes(n)))
  return [...off]
})

// ---- drawing
const W = 1000
const H = computed(() => Math.max(220, Math.min(380, span.value * 6.2)))
const range = computed(() => {
  const ps = ens.value?.parts.flatMap((p) => p.notes.map((n) => n[2])) ?? [60]
  return { lo: Math.min(...ps) - 2, hi: Math.max(...ps) + 2 }
})
const span = computed(() => Math.max(14, range.value.hi - range.value.lo + 1))
const row = computed(() => H.value / span.value)
const beatW = computed(() => W / (ens.value?.beats || 4))
const y = (p: number) => (range.value.lo + span.value - 1 - p) * row.value
const bars = computed(() => Array.from({ length: (ens.value?.bars ?? 0) + 1 }, (_, i) => i * (ens.value?.beatsPerBar ?? 4)))
const cLines = computed(() => Array.from({ length: span.value }, (_, i) => range.value.lo + i).filter((p) => p % 12 === 0))
const chordLabels = computed(() => {
  const out: { x: number; text: string }[] = []
  let last = '', lastX = -99
  for (const [s, , sym] of ens.value?.chords ?? []) {
    const x = s * beatW.value
    if (sym !== last && x - lastX > last.length * 7 + 6) { out.push({ x, text: sym.replace(/^([A-G])b/, '$1♭').replace(/\/([A-G])b/, '/$1♭') }); lastX = x }
    last = sym
  }
  return out
})
const sel = computed<EnsemblePart | null>(() => ens.value?.parts.find((p) => p.name === selected.value) ?? null)
function band(lo: number, hi: number) {
  const top = Math.max(0, y(Math.min(hi, range.value.hi + 30)))
  const bottom = Math.min(H.value, y(Math.max(lo, range.value.lo - 30)) + row.value)
  return { y: top, h: Math.max(0, bottom - top) }
}
const isMuted = (name: string) => effectiveMuted.value.includes(name)

// ---- the note under the mouse, named under the roll's right edge (only the C rows are labelled)
const hover = ref('')
function onHover(e: MouseEvent) {
  if (!ens.value) return
  const r = (e.currentTarget as SVGSVGElement).getBoundingClientRect()
  const vy = ((e.clientY - r.top) / r.height) * (H.value + 16) - 16
  if (vy < 0 || vy >= H.value) { hover.value = ''; return }
  const p = range.value.lo + span.value - 1 - Math.floor(vy / row.value)
  const beat = ((e.clientX - r.left) / r.width) * W / beatW.value
  const who = ens.value.parts.filter((pt) => pt.notes.some((n) => n[2] === p && n[0] <= beat && beat < n[0] + n[1])).map((pt) => pt.name)
  hover.value = pitchName(p) + (who.length ? ` · ${who.join(', ')}` : '')
}

// ---- playing
const playing = computed(() => sounding.playing === props.owner)
const spb = computed(() => (ens.value ? (60 / (spec.value.bpm ?? ens.value.bpm)) * (ens.value.beatUnit === 8 ? 0.5 : 1) : 0.5))
const playheadX = computed(() => {
  if (!playing.value || !ens.value || !seconds) return null
  const t = (sounding.progress + offset) % seconds
  return (t / spb.value + (ens.value.lead ?? 0)) * beatW.value
})
const playBeat = computed(() => (playheadX.value === null ? null : playheadX.value / beatW.value))
let offset = 0 // seconds into the piece where playing began (switching examples mid-way)
async function start(fromBeat?: unknown) {
  if (!ens.value) return
  const from = typeof fromBeat === 'number' ? Math.max(0, (fromBeat - (ens.value.lead ?? 0)) * spb.value) : 0
  const loops = loop.value ? 4 : 1
  const total = await playEnsemble(props.owner, { ...spec.value, muted: effectiveMuted.value }, loops, from)
  seconds = total / loops
  offset = from
}
let restart = 0
watch(() => [effectiveMuted.value, ens.value] as const, () => {
  if (!playing.value) return
  clearTimeout(restart)
  restart = window.setTimeout(start, 120)
}, { deep: true })
onBeforeUnmount(() => { if (playing.value) stop() })

// a part on its own instrument, its first few bars (clicking a seat on the stage)
async function audition(p: EnsemblePart) {
  if (!ens.value || !p.notes.length) return
  const t0 = p.notes[0][0]
  const events = p.notes.filter((n) => n[0] < t0 + 8).map((n, j) => ({ time: (n[0] - t0) * spb.value, duration: n[1] * spb.value * 0.95,
    pitch: n[2], velocity: n[3], track: 0, id: `p${p.index}n${j}` }))
  await playTracks(props.owner, [{ program: p.instrument.program, pan: p.pan, volume: p.volume }], events)
  selected.value = p.name
}

function toggle(which: 'muted' | 'solo', name: string) {
  const list = which === 'muted' ? muted : solo
  list.value = list.value.includes(name) ? list.value.filter((n) => n !== name) : [...list.value, name]
}
function moveOctave(name: string, by: number) {
  octaves.value = { ...octaves.value, [name]: Math.max(-3, Math.min(3, (octaves.value[name] ?? 0) + by)) }
}
function setInstrument(name: string, id: string) { chosen.value = { ...chosen.value, [name]: id } }
const families = computed(() => {
  const out: Record<string, Instrument[]> = {}
  for (const i of props.instruments) (out[i.familyName] ??= []).push(i)
  return out
})
const tryText = computed(() => (tryIdx.value !== null ? ens.value?.tries[tryIdx.value]?.text ?? '' : ''))
defineExpose({ start, beat: () => playBeat.value, ready: () => !!ens.value })
</script>

<template>
  <div class="roll-wrap">
    <p v-if="error" class="error">{{ error }}</p>
    <template v-if="ens">
      <div class="controls">
        <PlayButton :owner="owner" :label="title || ens.name" :size="30" @play="start" />
        <b class="name">{{ title || ens.name }}</b>
        <span class="credit">{{ ens.credit }} · {{ ens.bpm }} bpm</span>
        <label class="ctl"><input v-model="loop" type="checkbox" /> Loop</label>
        <button class="chip print" title="Print what's on screen (opens a PDF)"
          @click="printEnsemble({ ...spec, muted: effectiveMuted }, title || ens.name)">Print</button>
      </div>
      <div v-if="ens.layers.length" class="layers">
        <span class="tag">Build it up</span>
        <button v-for="(l, i) in ens.layers" :key="l.label" class="chip" :class="{ on: layer === i }"
          @click="layer = layer === i ? -1 : i">{{ l.label }}</button>
        <button class="chip" :class="{ on: layer < 0 }" @click="layer = -1">Everything</button>
      </div>
      <div v-if="ens.tries.length" class="tries">
        <span class="tag">Try this</span>
        <button v-for="(t, i) in ens.tries" :key="t.name" class="chip try" :class="{ on: tryIdx === i }"
          @click="tryIdx = tryIdx === i ? null : i">{{ t.name }}</button>
      </div>
      <p v-if="tryText" class="try-text">{{ tryText }}</p>
      <div class="main" :class="{ staged: stage && ens.stage, big: stage && (ens.stage?.seats.length ?? 0) >= 16 }">
        <div class="legend">
          <div v-for="p in ens.parts" :key="p.name" class="part" :class="{ off: isMuted(p.name), sel: selected === p.name }">
            <i :style="{ background: p.color }" />
            <button class="pname" :title="`Show the ${p.instrument.name}'s range`" @click="selected = selected === p.name ? '' : p.name">
              <b>{{ p.name }}</b><small v-if="!editable && p.instrument.short !== p.name">{{ p.instrument.short }}</small>
            </button>
            <button class="ms" :class="{ on: muted.includes(p.name) }" title="Mute" @click="toggle('muted', p.name)">M</button>
            <button class="ms" :class="{ on: solo.includes(p.name) }" title="Solo" @click="toggle('solo', p.name)">S</button>
            <div v-if="editable" class="edit">
              <select :value="p.instrument.id" :aria-label="`${p.name}'s instrument`" @change="setInstrument(p.name, ($event.target as HTMLSelectElement).value)">
                <optgroup v-for="(list, fam) in families" :key="fam" :label="String(fam)">
                  <option v-for="i in list" :key="i.id" :value="i.id">{{ i.name }}</option>
                </optgroup>
              </select>
              <button class="ms" title="An octave down" @click="moveOctave(p.name, -1)">−</button>
              <span class="oct">{{ (octaves[p.name] ?? 0) > 0 ? '+' : '' }}{{ octaves[p.name] ?? 0 }}</span>
              <button class="ms" title="An octave up" @click="moveOctave(p.name, 1)">+</button>
            </div>
          </div>
          <div v-if="ens.drums" class="part" :class="{ off: isMuted('Drums') }">
            <i class="drums" />
            <span class="pname"><b>Drums</b></span>
            <button class="ms" :class="{ on: muted.includes('Drums') }" title="Mute" @click="toggle('muted', 'Drums')">M</button>
            <button class="ms" :class="{ on: solo.includes('Drums') }" title="Solo" @click="toggle('solo', 'Drums')">S</button>
          </div>
        </div>
        <div class="roll">
          <div v-if="ens.sections.length" class="sections">
            <span v-for="s in ens.sections" :key="s.name" :style="{ left: `${((s.bar - 1) * ens.beatsPerBar / ens.beats) * 100}%`,
              width: `${(s.bars * ens.beatsPerBar / ens.beats) * 100}%` }" :title="s.text">{{ s.name }}</span>
          </div>
          <svg :viewBox="`0 -16 ${W} ${H + 16}`" preserveAspectRatio="none" class="svg" :style="{ height: `${H + 16}px` }"
            @mousemove="onHover" @mouseleave="hover = ''">
            <rect x="0" y="0" :width="W" :height="H" class="bg" />
            <template v-if="sel">
              <rect x="0" :width="W" v-bind="band(sel.instrument.low, sel.instrument.high)" :fill="sel.color" opacity="0.08" />
              <rect x="0" :width="W" v-bind="band(sel.instrument.comfy[0], sel.instrument.comfy[1])" :fill="sel.color" opacity="0.2" />
            </template>
            <g v-for="p in cLines" :key="p">
              <line x1="0" :x2="W" :y1="y(p) + row / 2" :y2="y(p) + row / 2" class="cline" />
            </g>
            <line v-for="b in bars" :key="b" :x1="b * beatW" :x2="b * beatW" y1="0" :y2="H" class="bar" />
            <text v-for="c in chordLabels" :key="c.x" :x="c.x + 2" y="-4" class="chord">{{ c.text }}</text>
            <g v-for="p in ens.parts" :key="p.name" :opacity="isMuted(p.name) ? 0.18 : 1">
              <rect v-for="(n, j) in p.notes" :key="j" :x="n[0] * beatW + 0.5" :y="y(n[2]) + row * 0.08"
                :width="Math.max(1.5, n[1] * beatW - 1)" :height="Math.max(1.5, row * 0.84)" rx="1.5" :fill="p.color"
                :class="{ lit: isNoteLit(owner, `p${p.index}n${j}`), strained: selected === p.name && (n[2] < p.instrument.comfy[0] || n[2] > p.instrument.comfy[1]) }" />
            </g>
            <line v-if="playheadX !== null" :x1="playheadX" :x2="playheadX" y1="-16" :y2="H" class="playhead" />
          </svg>
          <div class="hover-note" aria-live="off">{{ hover }}</div>
          <div class="axis"><span v-for="p in cLines" :key="p" :style="{ top: `${(ens.sections.length ? 34 : 16) + y(p) + row / 2}px` }">{{ pitchName(p) }}</span></div>
        </div>
        <StageMap v-if="stage && ens.stage" :stage="ens.stage" :parts="ens.parts" :drums="!!ens.drums" :muted="effectiveMuted"
          :selected="selected" @seat="audition" />
      </div>
      <ZoomGrid v-if="ens.zoom" :zoom="ens.zoom" :spec="{ ...spec, muted: effectiveMuted }" :owner="`${owner}:zoom`"
        :bpm="spec.bpm ?? ens.bpm" :main-owner="owner" :main-beat="playBeat" />
      <p v-if="sel" class="range-note">
        <b :style="{ color: sel.color }">{{ sel.instrument.name }}</b>: plays {{ pitchName(sel.instrument.low) }}–{{ pitchName(sel.instrument.high) }},
        sounds best {{ pitchName(sel.instrument.comfy[0]) }}–{{ pitchName(sel.instrument.comfy[1]) }} (the darker band).
        <template v-if="sel.instrument.transpose"> Written {{ Math.abs(sel.instrument.transpose) }} semitones {{ sel.instrument.transpose < 0 ? 'higher' : 'lower' }} than it sounds; the roll shows the sound.</template>
        <template v-if="sel.instrument.note"> {{ sel.instrument.note }}</template>
      </p>
      <p v-for="pr in ens.problems" :key="pr" class="problem">Out of range: {{ pr }}</p>
      <p v-for="pr in ens.strained" :key="pr" class="strained-note">Outside its best range: {{ pr }}</p>
    </template>
  </div>
</template>

<style scoped>
.roll-wrap { margin-top: 10px; }
.error { color: #e5484d; }
.controls { display: flex; flex-wrap: wrap; align-items: center; gap: 10px 14px; margin-bottom: 8px; }
.name { font-size: 15px; }
.credit { font-size: 12.5px; color: #8b8d98; }
.ctl { display: flex; align-items: center; gap: 5px; font-size: 12.5px; color: #6b6b6b; }
.chip { border: 1px solid #d8d8d8; background: #fff; border-radius: 999px; padding: 4px 12px; font-size: 12.5px; cursor: pointer; color: #1a1a1a; }
.chip:hover { border-color: #3d63dd; }
.chip.on { background: #3d63dd; border-color: #3d63dd; color: #fff; font-weight: 600; }
.chip.try.on { background: #e5484d; border-color: #e5484d; }
.chip.print { margin-left: auto; }
.layers, .tries { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin: 6px 0; }
.tag { font-size: 11px; font-weight: 700; color: #8b8d98; text-transform: uppercase; letter-spacing: 0.06em; width: 86px; }
.try-text { margin: 2px 0 6px 92px; font-size: 13px; color: #c62a2f; }
.main { display: grid; grid-template-columns: 200px 1fr; gap: 10px 38px; align-items: start; margin-top: 10px; }
.main.staged { grid-template-columns: 200px 1fr 260px; }
.main.staged.big { grid-template-columns: 200px 1fr 380px; }
.legend { display: flex; flex-direction: column; gap: 4px; padding-top: 16px; }
.part { display: flex; flex-wrap: wrap; align-items: center; gap: 5px; padding: 3px 4px; border-radius: 6px; }
.part.sel { background: #f2f5fd; }
.part.off { opacity: 0.45; }
.part i { width: 11px; height: 11px; border-radius: 3px; flex: none; }
.part i.drums { background: repeating-linear-gradient(90deg, #6b6b6b 0 2px, transparent 2px 4px); }
.pname { flex: 1; min-width: 0; border: none; background: none; padding: 0; text-align: left; cursor: pointer; display: flex; flex-direction: column; }
.pname b { font-size: 13px; color: #1a1a1a; }
.pname small { font-size: 11px; color: #8b8d98; }
.ms { width: 22px; height: 20px; border: 1px solid #d8d8d8; background: #fff; border-radius: 5px; font-size: 10.5px; font-weight: 700; cursor: pointer;
  color: #8b8d98; padding: 0; }
.ms.on { background: #1a1a1a; color: #fff; border-color: #1a1a1a; }
.edit { display: flex; align-items: center; gap: 4px; width: 100%; padding-left: 16px; }
.edit select { flex: 1; min-width: 0; font-size: 12px; border: 1px solid #d8d8d8; border-radius: 6px; padding: 2px 4px; background: #fff; }
.oct { font-size: 11.5px; color: #6b6b6b; min-width: 18px; text-align: center; }
.roll { position: relative; min-width: 0; }
.sections { position: relative; height: 18px; }
.sections span { position: absolute; top: 0; font-size: 11px; font-weight: 700; color: #d6409f; border-left: 2px solid #d6409f; padding-left: 4px;
  text-transform: uppercase; letter-spacing: 0.05em; }
.svg { width: 100%; display: block; overflow: visible; }
.bg { fill: #fbfbf9; stroke: #ececea; }
.cline { stroke: #d9d9d4; stroke-width: 1; vector-effect: non-scaling-stroke; }
.bar { stroke: #c8c8c4; stroke-width: 1; vector-effect: non-scaling-stroke; }
.chord { font-size: 11px; font-weight: 700; fill: #1a1a1a; }
.svg rect.lit { stroke: #ffb320; stroke-width: 3px; vector-effect: non-scaling-stroke; filter: drop-shadow(0 0 4px rgba(255, 179, 32, 0.9)); }
.svg rect.strained { stroke: #1a1a1a; stroke-width: 1.5px; stroke-dasharray: 3 2; vector-effect: non-scaling-stroke; }
.playhead { stroke: #1a1a1a; stroke-width: 2; vector-effect: non-scaling-stroke; }
.hover-note { height: 16px; line-height: 16px; text-align: right; font-size: 11.5px; font-weight: 700; color: #1a1a1a;
  font-variant-numeric: tabular-nums; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.axis { position: absolute; left: -34px; top: 0; width: 30px; }
.axis span { position: absolute; right: 0; font-size: 10px; color: #8b8d98; transform: translateY(-50%); }
.range-note { font-size: 12.5px; color: #4a4a4a; margin: 8px 0 0 238px; }
.problem { font-size: 12.5px; color: #e5484d; margin: 4px 0 0 238px; }
.strained-note { font-size: 12px; color: #ad5700; margin: 2px 0 0 238px; }
</style>
