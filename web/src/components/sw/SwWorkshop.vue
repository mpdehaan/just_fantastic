<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The chorus workshop: a verse and a chorus, eight bars each, on melody grids
// with a chord per bar (click a chord to change it); arrange them on a strip and
// play the song. The readouts (songwriting_labs.readouts) measure, never judge.
import { computed, onMounted, ref, watch } from 'vue'
import { getJSON, postJSON } from '../../api'
import { stop } from '../../audio/engine'
import PlayButton from '../PlayButton.vue'
import SwGrid from './SwGrid.vue'
import SwKey from './SwKey.vue'
import SwStrip from './SwStrip.vue'
import { chordName, labKey, playMelody, stepPitch, type LabNote, type SwSection } from './swData'
import './swLab.css'

type Name = 'verse' | 'chorus'
interface Sec { notes: LabNote[]; chords: string[] }
const owner = 'sw:workshop'
const sections = ref<Record<Name, Sec>>({ verse: { notes: [], chords: [] }, chorus: { notes: [], chords: [] } })
const order = ref<Name[]>([])
const romans = ref<string[]>([])
const bpm = ref(132)
const readouts = ref<string[]>([])
let start: { sections: Record<Name, Sec>; order: Name[] } | null = null

onMounted(async () => {
  const r = await getJSON<{ sections: Record<Name, Sec>; order: Name[]; romans: string[]; bpm: number }>('/api/songwriting/workshop')
  start = JSON.parse(JSON.stringify({ sections: r.sections, order: r.order }))
  sections.value = r.sections
  order.value = r.order
  romans.value = r.romans
  bpm.value = r.bpm
})
let timer = 0
watch([sections, order, () => labKey.tonic], () => {
  clearTimeout(timer)
  timer = window.setTimeout(async () => {
    const r = await postJSON<{ readouts: string[] }>('/api/songwriting/workshop/readouts',
      { sections: sections.value, order: order.value, bpm: bpm.value, tonic: labKey.tonic })
    readouts.value = r.readouts
  }, 250)
}, { deep: true })

function setNotes(name: Name, notes: LabNote[]) { stop(); sections.value[name] = { ...sections.value[name], notes } }
function cycle(name: Name, bar: number) {
  const ch = [...sections.value[name].chords]
  ch[bar] = romans.value[(romans.value.indexOf(ch[bar]) + 1) % romans.value.length]
  sections.value[name] = { ...sections.value[name], chords: ch }
}
function clearAll() { for (const n of ['verse', 'chorus'] as Name[]) sections.value[n] = { ...sections.value[n], notes: [] } }
function again() { if (start) { const s = JSON.parse(JSON.stringify(start)); sections.value = s.sections; order.value = s.order } }
function add(name: Name) { if (order.value.length < 10) order.value = [...order.value, name] }
function remove(i: number) { order.value = order.value.filter((_, j) => j !== i) }
function move(i: number, k: number) {
  const o = [...order.value]
  const j = i + k
  if (j < 0 || j >= o.length) return
  ;[o[i], o[j]] = [o[j], o[i]]
  order.value = o
}

const COLORS: Record<Name, string> = { verse: '#3E63DD', chorus: '#E5484D' }
const strip = computed((): SwSection[] => order.value.map((n, i) => ({ label: n === 'verse' ? 'Verse' : 'Chorus', kind: n,
  start: i * 32, end: (i + 1) * 32, color: COLORS[n], darkText: false })))
const gridChords = (name: Name) => sections.value[name].chords.map((r, b) => ({ t: b * 4, name: chordName(r) }))
function playSong() {
  const mel = order.value.flatMap((name, i) => sections.value[name].notes.map((n, j) => ({ t: i * 32 + n.t, d: n.d, pitch: stepPitch(n),
    id: `${name}${j}` })))
  const chords = order.value.flatMap((name, i) => sections.value[name].chords.map((r, b) => [i * 32 + b * 4, 4, chordName(r)] as [number, number, string]))
  playMelody(owner, mel, chords, bpm.value)
}
function playOne(name: Name) {
  const mel = sections.value[name].notes.map((n, j) => ({ t: n.t, d: n.d, pitch: stepPitch(n), id: `${name}${j}` }))
  playMelody(`${owner}:${name}`, mel, sections.value[name].chords.map((r, b) => [b * 4, 4, chordName(r)] as [number, number, string]), bpm.value)
}
const seconds = computed(() => (order.value.length * 32 * 60) / bpm.value)
</script>

<template>
  <section class="lab">
    <div class="lab-head">
      <h2><span class="badge">Workshop</span> Your verse and chorus</h2>
      <SwKey />
      <PlayButton :owner="owner" label="the song" :size="30" @play="playSong" />
      <button class="tool" @click="clearAll">Clear the notes</button>
      <button class="tool" @click="again">Start again with Jingle Bells</button>
    </div>
    <div class="arrange">
      <SwStrip :sections="strip" :length="Math.max(order.length * 32, 32)" :owner="owner" :seconds="seconds" :height="38" />
      <div class="arrange-tools">
        <span v-for="(n, i) in order" :key="i" class="slot-tools">
          <button title="Earlier" @click="move(i, -1)">‹</button><b :style="{ color: COLORS[n] }">{{ i + 1 }}</b>
          <button title="Later" @click="move(i, 1)">›</button><button title="Take it out" @click="remove(i)">×</button>
        </span>
        <button class="tool" @click="add('verse')">+ Verse</button>
        <button class="tool" @click="add('chorus')">+ Chorus</button>
      </div>
    </div>
    <div class="readouts">
      <h3>Readouts</h3>
      <ul><li v-for="r in readouts" :key="r">{{ r }}</li></ul>
    </div>
    <div v-for="name in (['verse', 'chorus'] as Name[])" :key="name" class="editor">
      <div class="editor-head">
        <PlayButton :owner="`${owner}:${name}`" :label="name" :size="24" @play="playOne(name)" />
        <h3 :style="{ color: COLORS[name] }">{{ name === 'verse' ? 'Verse' : 'Chorus' }}</h3>
        <span class="chords">
          <button v-for="(r, b) in sections[name].chords" :key="b" class="chord" title="Click to change the chord" @click="cycle(name, b)">
            <small>bar {{ b + 1 }}</small>{{ chordName(r) }}</button>
        </span>
        <button class="tool" @click="setNotes(name, [])">Clear</button>
      </div>
      <SwGrid :notes="sections[name].notes" :length="32" :owner="owner" :chords="gridChords(name)" :cell="16" :id-prefix="name"
        @update:notes="(n) => setNotes(name, n)" />
    </div>
  </section>
</template>

<style scoped>
.arrange { margin-bottom: 12px; }
.arrange-tools { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-top: 8px; }
.slot-tools { display: inline-flex; align-items: center; gap: 2px; border: 1px solid #e4e4e4; border-radius: 8px; padding: 2px 4px; font-size: 12.5px; }
.slot-tools button { border: none; background: none; cursor: pointer; font-size: 14px; color: #6b6b6b; padding: 0 4px; }
.readouts { background: #f6f8fc; border-radius: 10px; padding: 10px 16px; margin-bottom: 14px; }
.readouts h3 { margin: 0 0 4px; font-size: 13px; color: #3d63dd; }
.readouts ul { margin: 0; padding-left: 18px; font-size: 13px; line-height: 1.5; }
.editor { margin-bottom: 16px; }
.editor-head { display: flex; align-items: center; gap: 10px; margin-bottom: 6px; }
.editor-head h3 { margin: 0; font-size: 16px; width: 70px; }
.chords { display: flex; gap: 4px; flex: 1; flex-wrap: wrap; }
.chord { font: inherit; font-size: 13px; font-weight: 700; border: 1px solid #d8d8d8; background: #fff; border-radius: 7px; padding: 2px 8px;
  cursor: pointer; display: inline-flex; flex-direction: column; align-items: center; min-width: 46px; }
.chord small { font-size: 9.5px; font-weight: 400; color: #8b8d98; }
.chord:hover { border-color: #3d63dd; }
</style>
