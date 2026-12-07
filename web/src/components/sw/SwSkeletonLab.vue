<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The skeleton lab: choose a skeleton (a few notes on strong beats over four
// chords), then press decorations; each adds one decoration and makes a new row,
// the skeleton notes outlined. "Back to the skeleton" takes the decoration away.
import { computed, onMounted, ref } from 'vue'
import { getJSON, postJSON } from '../../api'
import PlayButton from '../PlayButton.vue'
import SwKey from './SwKey.vue'
import SwRoll from './SwRoll.vue'
import { chordName, labKey, playMelody, printLab, rowChords, stepPitch, type LabRow } from './swData'
import './swLab.css'

const props = defineProps<{ page: string }>()
const owner = 'sw:lab-skeleton'
const skeletons = ref<{ id: string; label: string }[]>([])
const chosen = ref('')
const rows = ref<LabRow[]>([])
const history = ref<LabRow[][]>([])
const message = ref('')

const DECOS = [
  { op: 'repetition', name: 'Repetition', help: 'Say a long skeleton note twice.' },
  { op: 'passing', name: 'Passing note', help: 'Step through the note between two skeleton notes a third (or fourth) apart.' },
  { op: 'upper', name: 'Upper neighbor', help: 'Step up from a note and back to it.' },
  { op: 'lower', name: 'Lower neighbor', help: 'Step down from a note and back to it.' },
  { op: 'arpeggio', name: 'Arpeggiation', help: 'Leap to another note of the chord: both ends belong to it.' },
  { op: 'anticipation', name: 'Anticipation', help: 'A skeleton note arrives half a beat early and is held across the beat.' },
  { op: 'appoggiatura', name: 'Appoggiatura', help: 'Lean on the note above, on the beat, then settle.' },
]

async function start(name: string) {
  chosen.value = name
  const r = await getJSON<{ row: LabRow }>(`/api/songwriting/skeleton/${name}`)
  history.value = []
  rows.value = [r.row]
  message.value = ''
}
onMounted(async () => {
  const r = await getJSON<{ skeletons: { id: string; label: string }[]; start: string }>('/api/songwriting/skeleton')
  skeletons.value = r.skeletons
  await start(r.start)
  // ?decorate=passing,upper adds those decorations in turn (screenshots)
  for (const op of (new URLSearchParams(location.search).get('decorate') ?? '').split(',').filter(Boolean)) await decorate(op)
})
const last = computed(() => rows.value[rows.value.length - 1] ?? null)
async function decorate(op: string) {
  if (!last.value || rows.value.length >= 12) return
  const r = await postJSON<{ row: LabRow }>('/api/songwriting/skeleton/decorate', { row: last.value, op, tonic: labKey.tonic })
  if (r.row.nothing) { message.value = r.row.nothing; return }
  message.value = ''
  history.value.push(rows.value)
  rows.value = [...rows.value, r.row]
}
async function bare() {
  if (!last.value) return
  const r = await postJSON<{ row: LabRow }>('/api/songwriting/skeleton/strip', { row: last.value, tonic: labKey.tonic })
  history.value.push(rows.value)
  rows.value = [...rows.value, { ...r.row, label: 'Back to the skeleton' }]
}
function undo() { const h = history.value.pop(); if (h) { rows.value = h; message.value = '' } }

const allPitches = computed(() => rows.value.flatMap((r) => r.notes.map((n) => stepPitch(n))))
const lo = computed(() => Math.min(...allPitches.value, 60 + labKey.tonic) - 1)
const hi = computed(() => Math.max(...allPitches.value, 67 + labKey.tonic) + 1)
const rollNotes = (r: LabRow, i: number) => r.notes.map((n, j) => ({ t: n.t, d: n.d, pitch: stepPitch(n), id: `r${i}n${j}`, ring: !!n.sk }))
const rollChords = (r: LabRow) => r.chords.map(([t, roman]) => ({ t, name: chordName(roman) }))
function playRow(i: number) {
  const r = rows.value[i]
  playMelody(`${owner}:${i}`, rollNotes(r, i), rowChords(r), 88)
}
function print() {
  printLab(props.page, rows.value.map((r, i) => ({ label: `${i + 1}. ${r.label}`, length: r.length,
    notes: r.notes.map((n) => ({ pitch: stepPitch(n), t: n.t, d: n.d })),
    chordNames: r.chords.map(([t, roman]) => [t, chordName(roman)] as [number, string]) })))
}
</script>

<template>
  <section class="lab">
    <div class="lab-head">
      <h2><span class="badge">Lab</span> Decorate a skeleton</h2>
      <SwKey />
      <PlayButton :owner="`${owner}:${rows.length - 1}`" label="the newest row" :size="30" @play="playRow(rows.length - 1)" />
      <button class="tool" :disabled="!history.length" @click="undo">↶ Undo</button>
      <button class="tool" @click="bare">Back to the skeleton</button>
      <button class="tool" @click="print">Print what I built</button>
    </div>
    <div class="op-group pick">
      <b>Skeleton</b>
      <div class="chips">
        <button v-for="s in skeletons" :key="s.id" class="chip" :class="{ on: s.id === chosen }" @click="start(s.id)">{{ s.label }}</button>
      </div>
    </div>
    <div class="ops">
      <div class="op-group">
        <b>Decorate</b>
        <button v-for="d in DECOS" :key="d.op" class="op" style="background:#30A46C" :title="d.help" @click="decorate(d.op)">{{ d.name }}</button>
      </div>
    </div>
    <p class="hint">Each press adds one decoration where it fits first, and makes a new row. Outlined notes are the skeleton.</p>
    <p v-if="message" class="msg">{{ message }}</p>
    <div class="rows">
      <div v-for="(r, i) in rows" :key="i" class="lab-row" :class="{ newest: i === rows.length - 1 && i > 0 }">
        <span class="num">{{ i + 1 }}</span>
        <span class="what">
          <PlayButton :owner="`${owner}:${i}`" :label="r.label" :size="20" @play="playRow(i)" />
          {{ r.label }}<small>{{ DECOS.find((d) => d.op === r.op)?.help ?? (i === 0 ? 'The skeleton: one note per strong beat' : '') }}</small>
        </span>
        <SwRoll :notes="rollNotes(r, i)" :chords="rollChords(r)" :length="r.length" :owner="`${owner}:${i}`" :tonic="labKey.tonic"
          :lo="lo" :hi="hi" :lane-h="12" :width="760" :names="false" :bpm="88" in-key />
      </div>
    </div>
  </section>
</template>

<style scoped>
.pick { display: flex; gap: 7px; align-items: center; }
.pick > b { font-size: 12px; color: #6b6b6b; width: 128px; flex: none; text-transform: uppercase; letter-spacing: 0.04em; }
.what { display: flex; flex-direction: column; align-items: flex-start; gap: 4px; }
</style>
