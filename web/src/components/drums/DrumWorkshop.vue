<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The drum grid workshop: a blank grid of any size, or any groove loaded to change.
// Nothing is saved; Print grid keeps a copy on paper.
import { computed, onMounted, ref } from 'vue'
import { getJSON } from '../../api'
import DrumGrid from './DrumGrid.vue'
import { fetchGroove, type DrumGroove, type DrumRow } from './drumData'

const params = new URLSearchParams(location.search)
const list = ref<{ id: string; name: string; bars: number; steps: number }[]>([])
const bars = ref(Number(params.get('bars') ?? 2))
const grid = ref(params.get('grid') ?? '16') // 16 straight, 12 triplets, 24 sixteenth triplets, 3/4
const loaded = ref<DrumGroove | null>(null)
const which = ref(params.get('load') ?? '')
const n = ref(0) // a new grid each time, so the old one's edits go

const ROWS: [number, string, string][] = [[49, 'Crash', 'RH'], [51, 'Ride', 'RH'], [46, 'Open hat', 'RH'], [42, 'Hi-hat', 'RH'],
  [50, 'High tom', 'RH'], [47, 'Mid tom', 'RH'], [43, 'Floor tom 2', 'RH'], [41, 'Floor tom', 'RH'], [38, 'Snare', 'LH'],
  [37, 'Side stick', 'LH'], [44, 'Hat pedal', 'LF'], [36, 'Kick', 'RF']]

function counting(steps: number, beats: number): string[] {
  const per = steps / beats
  const sub: Record<number, string[]> = { 4: ['', 'e', '&', 'a'], 3: ['', '&', 'a'], 6: ['', 'e', '&', 'a', '&', 'a'], 2: ['', '&'] }
  return Array.from({ length: steps }, (_, i) => (i % per === 0 ? String(i / per + 1) : (sub[per] ?? [])[i % per] ?? ''))
}
const blank = computed<DrumGroove>(() => {
  const [steps, beats] = grid.value === '3/4' ? [12, 3] : [Number(grid.value), 4]
  const rows: DrumRow[] = ROWS.map(([note, short, limb]) => ({ note, name: short, short, limb }))
  return { id: 'workshop', name: 'My groove', summary: '', steps, beats, bars: bars.value, bpm: 100, tempo: [60, 180], swing: 50,
    swingUnit: 16, kit: 0, kitName: 'Standard', simplified: false, offsets: {}, rows, hits: [], counting: counting(steps, beats),
    layers: [], tries: [], sections: [], chords: [], tempoRamp: null, fade: null, seconds: (60 / 100) * beats * bars.value }
})
const current = computed(() => loaded.value ?? blank.value)

onMounted(async () => {
  list.value = (await getJSON<{ grooves: typeof list.value }>('/api/drums/grooves')).grooves
  if (which.value) await load()
})
async function load() {
  if (!which.value) { loaded.value = null; n.value++; return }
  const g = await fetchGroove(which.value)
  const have = new Set(g.rows.map((r) => r.note))
  g.rows = [...g.rows, ...ROWS.filter(([note]) => !have.has(note)).map(([note, short, limb]) => ({ note, name: short, short, limb }))]
  loaded.value = g
  n.value++
}
function fresh() { which.value = ''; loaded.value = null; n.value++ }
</script>

<template>
  <div class="workshop">
    <div class="setup">
      <div class="part">
        <span class="tag">New grid</span>
        <label>Bars <select v-model.number="bars" @change="fresh"><option v-for="b in [1, 2, 4]" :key="b" :value="b">{{ b }}</option></select></label>
        <label>Steps <select v-model="grid" @change="fresh">
          <option value="16">16 to a bar (sixteenths)</option><option value="12">12 to a bar (triplets)</option>
          <option value="24">24 to a bar (sixteenth triplets)</option><option value="3/4">3/4, 12 to a bar</option></select></label>
        <button class="chip" @click="fresh">Clear</button>
      </div>
      <div class="part">
        <span class="tag">Or load</span>
        <select v-model="which" class="load" @change="load">
          <option value="">a groove from these pages…</option>
          <option v-for="g in list" :key="g.id" :value="g.id">{{ g.name }}</option>
        </select>
      </div>
    </div>
    <DrumGrid :key="n" :groove="current" owner="drum:workshop" tools show-offsets :title="current.name" />
  </div>
</template>

<style scoped>
.workshop { margin-top: 18px; }
.setup { display: flex; flex-wrap: wrap; gap: 12px 30px; margin-bottom: 8px; padding: 12px 14px; background: #f6f8fc; border-radius: 10px; }
.part { display: flex; align-items: center; gap: 10px; font-size: 13px; color: #6b6b6b; }
.tag { font-size: 11px; font-weight: 700; color: #8b8d98; text-transform: uppercase; letter-spacing: 0.06em; }
select { font-size: 13px; border: 1px solid #d8d8d8; border-radius: 6px; padding: 3px 6px; background: #fff; }
.load { min-width: 260px; }
.chip { border: 1px solid #d8d8d8; background: #fff; border-radius: 999px; padding: 4px 12px; font-size: 12.5px; cursor: pointer; }
</style>
