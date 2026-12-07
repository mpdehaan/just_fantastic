<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The close-up: two bars of an arrangement on a step grid, a column per sixteenth
// note, with the drum rows and the parts that lock with them, one under the other,
// so you can see which notes land on a drum (those columns are shaded). It plays
// just those bars, round and round, and a cursor walks the steps; while the whole
// example plays above, the cursor shows when it passes through these bars.
import { computed, onBeforeUnmount } from 'vue'
import { isNoteLit, sounding, stop } from '../../audio/engine'
import PlayButton from '../PlayButton.vue'
import { playEnsembleBars, type Spec, type Zoom, type ZoomRow } from './arrangeData'

const props = defineProps<{ zoom: Zoom; spec: Spec; owner: string; bpm: number; mainOwner: string; mainBeat: number | null }>()

const from = computed(() => props.zoom.start)
const to = computed(() => props.zoom.start + props.zoom.bars * props.zoom.beatsPerBar)
let loopSeconds = 0
const playing = computed(() => sounding.playing === props.owner)
async function play() {
  loopSeconds = await playEnsembleBars(props.owner, props.spec, props.bpm, from.value, to.value, 4, props.zoom.lead ?? 0, props.zoom.unit ?? 1)
}
onBeforeUnmount(() => { if (playing.value) stop() })

// the step under the cursor, whichever player is going
const step = computed<number | null>(() => {
  let beat: number | null = null
  if (playing.value && loopSeconds) beat = ((sounding.progress % loopSeconds) * props.bpm) / 60 / (props.zoom.unit ?? 1)
  else if (sounding.playing === props.mainOwner && props.mainBeat !== null) beat = props.mainBeat - from.value
  if (beat === null || beat < 0 || beat >= to.value - from.value) return null
  return Math.floor(beat * props.zoom.perBeat)
})
// part rows are a small piano roll: each note at its pitch, so a walking line walks
const NOTE_H = 11
const rowH = (r: ZoomRow) => (r.kind === 'drum' ? 30 : 16 + Math.min(14, Math.max(3, (r.hi ?? 0) - (r.lo ?? 0))) * 5 + NOTE_H)
const noteY = (r: ZoomRow, q: number) => {
  const span = Math.max(1, (r.hi ?? q) - (r.lo ?? q))
  return 8 + ((r.hi! - q) / span) * (rowH(r) - 16 - NOTE_H)
}
const pct = (s: number) => `${(s / props.zoom.steps) * 100}%`
const together = computed(() => new Set(props.zoom.together))
const cols = computed(() => Array.from({ length: props.zoom.steps }, (_, s) => s))
const kind = (s: number) => (s % (props.zoom.perBeat * props.zoom.beatsPerBar) === 0 ? 'bar' : s % props.zoom.perBeat === 0 ? 'beat' : '')
const lit = (s: number, ids?: string[]) =>
  (ids ?? []).some((id) => isNoteLit(props.mainOwner, id) || isNoteLit(props.owner, id)) ||
  (!ids && step.value !== null && step.value === s)
</script>

<template>
  <div class="zoom">
    <div class="head">
      <PlayButton :owner="owner" :label="`Bars ${zoom.bar}–${zoom.bar + zoom.bars - 1}, close up`" :size="26" @play="play" />
      <b>Close up: bars {{ zoom.bar }}–{{ zoom.bar + zoom.bars - 1 }}</b>
      <span class="sum">{{ zoom.summary }}</span>
    </div>
    <div class="grid">
      <div class="row count">
        <span class="name" />
        <div class="cells">
          <span v-for="s in cols" :key="s" class="c" :class="[kind(s), { now: step === s }]" :style="{ left: pct(s), width: pct(1) }">{{ zoom.counting[s] }}</span>
        </div>
      </div>
      <div v-for="(r, i) in zoom.rows" :key="r.name" class="row" :class="[r.kind, { odd: i % 2 }]" :style="{ height: `${rowH(r)}px` }">
        <span class="name"><i :style="{ background: r.color }" />{{ r.name }}</span>
        <div class="cells">
          <span v-for="s in cols" :key="s" class="cell" :class="[kind(s), { both: together.has(s), now: step === s }]" :style="{ left: pct(s), width: pct(1) }" />
          <template v-if="r.kind === 'drum'">
            <span v-for="c in r.cells" :key="c.step" class="hit" :class="{ lit: lit(c.step) }"
              :style="{ left: `calc(${pct(c.step)} + 2px)`, width: `calc(${pct(c.len)} - 4px)`, '--c': r.color, opacity: 0.55 + c.velocity / 280 }" :title="r.name" />
          </template>
          <template v-else>
            <template v-for="c in r.cells" :key="c.step">
              <span v-for="(q, k) in c.pitches" :key="q" class="note" :class="{ lit: lit(c.step, c.ids) }"
                :style="{ left: `calc(${pct(c.step)} + 2px)`, width: `calc(${pct(c.len)} - 4px)`, top: `${noteY(r, q)}px`, '--c': r.color }"
                :title="`${r.name}: ${c.names?.[k]}`"><small v-if="c.pitches?.length === 1">{{ c.names?.[0] }}</small></span>
            </template>
          </template>
        </div>
      </div>
    </div>
    <p v-if="zoom.together.length || zoom.summary" class="key"><span class="sw" /> a column where a {{ zoom.counted.toLowerCase() }} note lands on the {{ zoom.against }}</p>
  </div>
</template>

<style scoped>
.zoom { margin: 14px 0 0 238px; padding: 10px 12px 8px; border: 1px solid #e4e4df; border-radius: 10px; background: #fff; }
.head { display: flex; align-items: center; gap: 10px; margin-bottom: 8px; }
.head b { font-size: 14px; }
.sum { font-size: 13px; color: #4a4a4a; }
.grid { display: flex; flex-direction: column; gap: 2px; }
.row { display: flex; align-items: stretch; height: 30px; }
.row.part .name { align-items: flex-start; padding-top: 8px; }
.row.count { height: 18px; }
.name { width: 70px; flex: none; font-size: 12.5px; font-weight: 700; display: flex; align-items: center; gap: 6px; }
.name i { width: 10px; height: 10px; border-radius: 2px; }
.row.drum .name i { background: #6b6b6b !important; }
.cells { position: relative; flex: 1; background: #fbfbf9; border-top: 1px solid #f0f0ec; }
.row.odd .cells { background: #f6f6f3; }
.row.count .cells { background: none; border: 0; }
.cell { position: absolute; top: 0; bottom: 0; border-left: 1px solid #ececea; }
.cell.beat { border-left-color: #c8c8c4; }
.cell.bar { border-left: 2px solid #1a1a1a; }
.cell.both { background: rgba(255, 179, 32, 0.16); }
.cell.now { background: rgba(61, 99, 221, 0.12); }
.c { position: absolute; top: 0; text-align: center; font-size: 10.5px; color: #9a9a96; }
.c.beat, .c.bar { color: #1a1a1a; font-weight: 700; }
.c.now { color: #3e63dd; }
.hit { position: absolute; top: 5px; bottom: 5px; border-radius: 5px; background: var(--c); display: flex; align-items: center;
  justify-content: center; transition: transform 90ms, box-shadow 90ms; }
.note { position: absolute; height: 11px; border-radius: 3px; background: var(--c); transition: transform 90ms, box-shadow 90ms; }
.note small { position: absolute; left: 2px; top: -1px; color: #fff; font-size: 9px; font-weight: 800; line-height: 12px; white-space: nowrap; }
.note.lit { transform: scale(1.12); box-shadow: 0 0 0 2px #fff, 0 0 0 4px #ffb320, 0 0 12px 3px rgba(255, 179, 32, 0.7); z-index: 2; }
.hit.lit { transform: scale(1.15); box-shadow: 0 0 0 2px #fff, 0 0 0 4px #ffb320, 0 0 12px 3px rgba(255, 179, 32, 0.7); z-index: 2; }
.key { margin: 6px 0 0 70px; font-size: 12px; color: #6b6b6b; display: flex; align-items: center; gap: 6px; }
.sw { width: 14px; height: 12px; background: rgba(255, 179, 32, 0.3); border: 1px solid #f0c060; display: inline-block; }
</style>
