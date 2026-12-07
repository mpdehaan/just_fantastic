<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The stock figures lab: twelve bars of blues as six two-bar slots (call,
// answer, call, answer, call, answer). Pick a figure card, then a slot, to put it
// there; songwriting_labs.blues_melody fits the figures to the bars (a major 3rd
// turns flat over IV). Cards say where each figure comes from.
import { computed, onMounted, ref, watch } from 'vue'
import { getJSON, postJSON } from '../../api'
import PlayButton from '../PlayButton.vue'
import SwKey from './SwKey.vue'
import SwRoll from './SwRoll.vue'
import { labKey, playMelody, printLab } from './swData'
import './swLab.css'

const props = defineProps<{ page: string }>()
interface Figure { id: string; name: string; notes: [number, number, number][]; suits: string; source: string; status: string }
const owner = 'sw:lab-figures'
const figures = ref<Figure[]>([])
const start = ref<string[]>([])
const bars = ref<string[]>([])
const slots = ref<(string | null)[]>([null, null, null, null, null, null])
const picked = ref<string | null>(null)
const pickedSlot = ref<number | null>(null)
const flatThree = ref(true)
const turnaround = ref(false)
const melody = ref<{ pitch: number; t: number; d: number; slot: number; figure: string }[]>([])
const chords = ref<[number, string][]>([])

onMounted(async () => {
  const r = await getJSON<{ figures: Figure[]; start: string[]; bars: string[] }>('/api/songwriting/figures')
  figures.value = r.figures
  start.value = r.start
  bars.value = r.bars
  slots.value = [...r.start]
})
async function refresh() {
  const r = await postJSON<{ notes: typeof melody.value; chords: [number, string][] }>('/api/songwriting/figures/melody',
    { slots: slots.value, flatThree: flatThree.value, turnaround: turnaround.value, tonic: labKey.tonic })
  melody.value = r.notes
  chords.value = r.chords
}
watch([slots, flatThree, turnaround, () => labKey.tonic], refresh, { deep: true })

const DEG: Record<number, string> = { 0: '1', 2: '2', 3: 'b3', 4: '3', 5: '4', 7: '5', 9: '6', 10: 'b7', 12: '8' }
const degrees = (f: Figure) => f.notes.map(([s]) => DEG[((s % 12) + 12) % 12 === 0 && s === 12 ? 12 : ((s % 12) + 12) % 12] ?? '?').join('–')
const byId = computed(() => Object.fromEntries(figures.value.map((f) => [f.id, f])))

function pickCard(id: string) {
  if (pickedSlot.value !== null) { place(pickedSlot.value, id); return }
  picked.value = picked.value === id ? null : id
}
function pickSlot(k: number) {
  if (picked.value) { place(k, picked.value); return }
  pickedSlot.value = pickedSlot.value === k ? null : k
}
function place(k: number, id: string) {
  const s = [...slots.value]
  s[k] = id
  slots.value = s
  picked.value = null
  pickedSlot.value = null
}
function empty(k: number) { const s = [...slots.value]; s[k] = null; slots.value = s }
function chordAt(bar: number) { return chords.value[bar]?.[1] ?? '' }

const notes = computed(() => melody.value.map((n, i) => ({ t: n.t, d: n.d, pitch: n.pitch, id: `f${i}` })))
const marks = computed(() => chords.value.map(([t, name]) => ({ t, name })))
function playAll() {
  playMelody(owner, notes.value, chords.value.map(([t, name]) => [t, 4, name] as [number, number, string]), 84)
}
function preview(f: Figure) {
  const base = 60 + labKey.tonic
  playMelody(`${owner}:${f.id}`, f.notes.map(([s, t, d], i) => ({ t, d, pitch: base + s, id: `p${i}` })),
    [[0, 4, chords.value[0]?.[1] ?? 'C7']], 84)
}
function print() {
  printLab(props.page, [0, 1, 2].map((line) => ({ label: `Bars ${line * 4 + 1}–${line * 4 + 4}`, length: 16,
    notes: melody.value.filter((n) => n.t >= line * 16 && n.t < line * 16 + 16).map((n) => ({ pitch: n.pitch, t: n.t - line * 16, d: n.d })),
    chordNames: chords.value.filter(([t]) => t >= line * 16 && t < line * 16 + 16).map(([t, name]) => [t - line * 16, name] as [number, string]) })))
}
const lo = computed(() => Math.min(...melody.value.map((n) => n.pitch), 55 + labKey.tonic) - 1)
const hi = computed(() => Math.max(...melody.value.map((n) => n.pitch), 70 + labKey.tonic) + 1)
</script>

<template>
  <section class="lab">
    <div class="lab-head">
      <h2><span class="badge">Lab</span> A blues from stock figures</h2>
      <SwKey />
      <PlayButton :owner="owner" label="the twelve bars" :size="30" @play="playAll" />
      <button class="tool" @click="slots = [null, null, null, null, null, null]">Clear</button>
      <button class="tool" @click="slots = [...start]">The example</button>
      <button class="tool" @click="print">Print what I built</button>
    </div>
    <p class="hint">Pick a card, then a slot (or a slot, then a card). Calls are bars 1–2, 5–6 and 9–10; answers fill the two bars after each.</p>
    <div class="cards">
      <button v-for="f in figures" :key="f.id" class="card" :class="{ on: picked === f.id, common: f.status !== 'named' }" @click="pickCard(f.id)">
        <span class="card-top">
          <PlayButton :owner="`${owner}:${f.id}`" :label="f.name" :size="18" @click.stop @play="preview(f)" />
          <b>{{ f.name }}</b>
        </span>
        <span class="deg">{{ degrees(f) }}</span>
        <span class="src">{{ f.status === 'named' ? f.source : `common practice, after ${f.source}` }}</span>
        <span class="suits">over {{ f.suits }}</span>
      </button>
    </div>
    <div class="board">
      <div v-for="line in 3" :key="line" class="line">
        <span class="line-name">{{ ['a', 'a again', 'b'][line - 1] }}</span>
        <div v-for="half in 2" :key="half" class="slot" :class="{ call: half === 1, sel: pickedSlot === (line - 1) * 2 + half - 1,
          filled: slots[(line - 1) * 2 + half - 1] }" @click="pickSlot((line - 1) * 2 + half - 1)">
          <span class="role">{{ half === 1 ? 'Call' : 'Answer' }} · bars {{ (line - 1) * 4 + (half - 1) * 2 + 1 }}–{{ (line - 1) * 4 + (half - 1) * 2 + 2 }}</span>
          <b>{{ byId[slots[(line - 1) * 2 + half - 1] ?? '']?.name ?? 'empty' }}</b>
          <span class="bars-ch">{{ chordAt((line - 1) * 4 + (half - 1) * 2) }} · {{ chordAt((line - 1) * 4 + (half - 1) * 2 + 1) }}</span>
          <button v-if="slots[(line - 1) * 2 + half - 1]" class="x" title="Empty this slot" @click.stop="empty((line - 1) * 2 + half - 1)">×</button>
        </div>
      </div>
    </div>
    <div class="toggles">
      <label><input v-model="flatThree" type="checkbox"> Flat 3rd over the IV chord</label>
      <label><input v-model="turnaround" type="checkbox"> Turnaround: V in bar 12, to go round again</label>
    </div>
    <SwRoll :notes="notes" :chords="marks" :length="48" :owner="owner" :tonic="labKey.tonic" :lo="lo" :hi="hi" :lane-h="9" :width="1160" :bpm="84" />
  </section>
</template>

<style scoped>
.cards { display: grid; grid-template-columns: repeat(6, 1fr); gap: 8px; margin-bottom: 14px; }
.card { font: inherit; text-align: left; border: 1px solid #e4e4e4; border-radius: 10px; padding: 8px 10px; background: #fff; cursor: pointer;
  display: grid; gap: 3px; border-top: 4px solid #8E4EC6; transition: transform 80ms, box-shadow 120ms; }
.card.common { border-top-color: #c9b3e6; }
.card:hover { transform: translateY(-1px); box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08); }
.card.on { border-color: #8E4EC6; box-shadow: 0 0 0 2px #8E4EC6; }
.card-top { display: flex; align-items: center; gap: 6px; }
.card-top b { font-size: 12.5px; }
.deg { font-size: 13px; font-weight: 700; color: #8E4EC6; letter-spacing: 0.02em; }
.src, .suits { font-size: 10.5px; color: #6b6b6b; line-height: 1.3; }
.board { display: grid; gap: 8px; margin-bottom: 10px; }
.line { display: grid; grid-template-columns: 70px 1fr 1fr; gap: 8px; align-items: stretch; }
.line-name { font-weight: 700; color: #6b6b6b; font-size: 13px; align-self: center; }
.slot { position: relative; border: 2px dashed #d8d8d8; border-radius: 10px; padding: 8px 12px; cursor: pointer; display: grid; gap: 2px;
  background: #fff; }
.slot.filled { border-style: solid; border-color: #e4e4e4; background: #fbf9fe; }
.slot.call.filled { background: #f6f8fc; }
.slot.sel { border-color: #8E4EC6; box-shadow: 0 0 0 2px #e7dcf6; }
.role { font-size: 11px; color: #6b6b6b; text-transform: uppercase; letter-spacing: 0.04em; }
.slot b { font-size: 14px; }
.bars-ch { font-size: 12px; color: #3d63dd; font-weight: 700; }
.x { position: absolute; top: 6px; right: 8px; border: none; background: none; font-size: 16px; color: #8b8d98; cursor: pointer; }
.toggles { display: flex; gap: 22px; font-size: 13px; margin: 6px 0 12px; }
</style>
