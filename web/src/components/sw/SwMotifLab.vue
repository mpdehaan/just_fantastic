<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The motif lab: write a one-bar idea, then press operations; each makes a new
// row from the row above (songwriting_labs.MOTIF_OPS), so the hook is a visible
// history. Whole plans (sentence, period, a a a b) build every row at once.
import { computed, onMounted, ref } from 'vue'
import { postJSON, getJSON } from '../../api'
import { stop } from '../../audio/engine'
import PlayButton from '../PlayButton.vue'
import SwGrid from './SwGrid.vue'
import SwKey from './SwKey.vue'
import SwRoll from './SwRoll.vue'
import { chordName, labKey, playMelody, printLab, rowChords, stepPitch, type LabNote, type LabRow } from './swData'
import './swLab.css'

const props = defineProps<{ page: string }>()
const owner = 'sw:lab-motif'
const idea = ref<LabRow | null>(null)
const rows = ref<LabRow[]>([])
const history = ref<LabRow[][]>([])
const error = ref('')

const OPS: { group: string; color: string; light?: boolean; ops: { op: string; name: string; help: string }[] }[] = [
  { group: 'Say it again', color: '#3E63DD', ops: [
    { op: 'repeat', name: 'Repeat', help: 'Say it again, exactly. Caplin: exact repetition.' },
    { op: 'answer', name: 'Answer over V', help: 'The same idea over the V chord, moved by a step to fit it. Caplin: statement and response, by far the most common kind.' },
    { op: 'sequence-up', name: 'Sequence up', help: 'Everything a step higher, the chord too. Caplin: sequential repetition.' },
    { op: 'sequence-down', name: 'Sequence down', help: 'Everything a step lower, the chord too. Caplin: sequential repetition.' },
  ] },
  { group: 'Break it up', color: '#F76B15', ops: [
    { op: 'fragment-head', name: 'Fragment: head', help: 'The first half of the idea, said twice in the same time. Caplin: fragmentation.' },
    { op: 'fragment-tail', name: 'Fragment: tail', help: 'The second half, said twice. Caplin: fragmentation.' },
    { op: 'liquidate', name: 'Liquidate', help: 'Take away what makes it distinctive: the leap first, then notes, until one note is left. Schoenberg: liquidation.' },
  ] },
  { group: 'Change one thing', color: '#8E4EC6', ops: [
    { op: 'ending-open', name: 'Open ending', help: 'End on 2 or 5, over V: a question. Caplin: the period, a weak cadence first.' },
    { op: 'ending-closed', name: 'Closed ending', help: 'End on 1, over I: the answer. Caplin: the period, then a strong cadence.' },
    { op: 'decorate', name: 'Decorate', help: 'Fill each leap of a third with the note between. Open Music Theory: melodic embellishment.' },
    { op: 'rhythm', name: 'Long-short', help: 'The same notes, a dotted rhythm. Open Music Theory: rhythmic embellishment.' },
    { op: 'displace', name: 'Displace', help: 'Start half a beat later (common practice).' },
    { op: 'reharmonize', name: 'New chords', help: 'The same notes over different chords. Open Music Theory: a new harmonization.' },
  ] },
]
const PLANS = [
  { name: 'sentence', label: 'Sentence', help: 'Idea, answer, two fragments, close: short, short, long.' },
  { name: 'period', label: 'Period', help: 'Idea ending open, then the idea ending closed.' },
  { name: 'aaab', label: 'a a a b', help: 'The idea three times, then a new ending: a common chorus plan (Nobile).' },
]

onMounted(async () => {
  const r = await getJSON<{ row: LabRow }>('/api/songwriting/motif/start')
  idea.value = r.row
  rows.value = [r.row]
  const asked = new URLSearchParams(location.search).get('plan')  // ?plan=sentence shows a built hook (screenshots)
  if (asked) await plan(asked)
})
const last = computed(() => rows.value[rows.value.length - 1] ?? null)

function setIdea(notes: LabNote[]) {
  if (!idea.value) return
  stop()
  history.value.push(rows.value)
  idea.value = { ...idea.value, notes }
  rows.value = [idea.value]
}
async function apply(op: string) {
  if (!last.value || !last.value.notes.length || rows.value.length >= 12) return
  try {
    const r = await postJSON<{ row: LabRow }>('/api/songwriting/motif', { row: last.value, op, tonic: labKey.tonic })
    history.value.push(rows.value)
    rows.value = [...rows.value, r.row]
    error.value = ''
  } catch (e) { error.value = String(e) }
}
async function plan(name: string) {
  if (!idea.value?.notes.length) return
  const r = await postJSON<{ rows: LabRow[] }>('/api/songwriting/motif/recipe', { row: idea.value, name, tonic: labKey.tonic })
  history.value.push(rows.value)
  rows.value = r.rows
}
function undo() { const h = history.value.pop(); if (h) rows.value = h }
function clear() { if (!idea.value) return; history.value.push(rows.value); rows.value = [idea.value] }

const offsets = computed(() => { let t = 0; return rows.value.map((r) => { const o = t; t += r.length; return o }) })
function rollNotes(r: LabRow, i: number) {
  return r.notes.map((n, j) => ({ t: n.t, d: n.d, pitch: stepPitch(n), id: `r${i}n${j}` }))
}
function rollChords(r: LabRow) { return r.chords.map(([t, roman]) => ({ t, name: chordName(roman) })) }
function playAll() {
  const mel = rows.value.flatMap((r, i) => r.notes.map((n, j) => ({ t: offsets.value[i] + n.t, d: n.d, pitch: stepPitch(n), id: `r${i}n${j}` })))
  const chords = rows.value.flatMap((r, i) => rowChords(r, offsets.value[i]))
  playMelody(owner, mel, chords, 92)
}
function print() {
  printLab(props.page, rows.value.map((r, i) => ({ label: `${i + 1}. ${r.label}`, length: r.length,
    notes: r.notes.map((n) => ({ pitch: stepPitch(n), t: n.t, d: n.d })),
    chordNames: r.chords.map(([t, roman]) => [t, chordName(roman)] as [number, string]) })))
}
const ideaChords = computed(() => (idea.value ? rollChords(idea.value) : []))
const lo = computed(() => Math.min(...rows.value.flatMap((r) => r.notes.map((n) => stepPitch(n))), 64 + labKey.tonic) - 1)
const hi = computed(() => Math.max(...rows.value.flatMap((r) => r.notes.map((n) => stepPitch(n))), 67 + labKey.tonic) + 1)
</script>

<template>
  <section class="lab">
    <div class="lab-head">
      <h2><span class="badge">Lab</span> Build a hook from one idea</h2>
      <SwKey />
      <PlayButton :owner="owner" label="the whole hook" :size="30" @play="playAll" />
      <button class="tool" :disabled="!history.length" @click="undo">↶ Undo</button>
      <button class="tool" @click="clear">Start again from the idea</button>
      <button class="tool" title="Print the rows you built" @click="print">Print what I built</button>
    </div>
    <p class="hint">Write the idea: click a cell to place an eighth note, click just after a note to make it longer, click a
      note to take it away. Then press an operation: it makes a new row from the row above.</p>
    <SwGrid v-if="idea" :notes="idea.notes" :length="idea.length" :owner="owner" :chords="ideaChords" :cell="64"
      id-prefix="r0n" @update:notes="setIdea" />
    <div class="ops">
      <div v-for="g in OPS" :key="g.group" class="op-group">
        <b>{{ g.group }}</b>
        <button v-for="o in g.ops" :key="o.op" class="op" :class="{ light: g.light }" :style="{ background: g.color }" :title="o.help"
          @click="apply(o.op)">{{ o.name }}</button>
      </div>
      <div class="op-group">
        <b>Whole plans</b>
        <button v-for="p in PLANS" :key="p.name" class="op" style="background:#1a1a1a" :title="p.help" @click="plan(p.name)">{{ p.label }}</button>
      </div>
    </div>
    <p v-if="error" class="msg">{{ error }}</p>
    <div class="rows">
      <div v-for="(r, i) in rows" :key="i" class="lab-row" :class="{ newest: i === rows.length - 1 && i > 0 }">
        <span class="num">{{ i + 1 }}</span>
        <span class="what">{{ r.label }}<small>{{ OPS.flatMap((g) => g.ops).find((o) => o.op === r.op)?.help.split('.')[0] ?? (i === 0 ? 'Your idea' : '') }}</small></span>
        <SwRoll :notes="rollNotes(r, i)" :chords="rollChords(r)" :length="r.length" :owner="owner" :tonic="labKey.tonic"
          :lo="lo" :hi="hi" :lane-h="12" :width="760" :names="false" :bpm="92" in-key />
      </div>
    </div>
  </section>
</template>
