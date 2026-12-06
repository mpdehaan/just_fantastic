<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The learn packet's Chord Sequence page (key_guide.draw_chord_timeline): one
// block per chord change running across the bars, eight bars a line and a new
// line for each section, each block in its scale degree's color (grey when
// borrowed), a small scale keyboard wherever a key begins, and blue brackets
// over repeated bars. Clicking a block plays it; the play triangle plays them all.
import { computed } from 'vue'
import { isNoteLit, play, playCell } from '../audio/engine'
import { degreeColor } from '../theme'
import Keyboard from './Keyboard.vue'
import PlayButton from './PlayButton.vue'
import { secondsAt, type SequenceBlock, type SequenceLine } from './libraryTypes'

const props = defineProps<{ sequence: { lines: SequenceLine[]; estimated: boolean }; tempos: { beat: number; bpm: number }[]; owner: string }>()
const PER_LINE = 8
function xOf(line: SequenceLine, beat: number): number {
  for (let col = 0; col < line.bars.length; col++) {
    const b = line.bars[col]
    if (beat <= b.end + 1e-6) return ((col + (Math.max(beat, b.start) - b.start) / (b.end - b.start)) / PER_LINE) * 100
  }
  return (line.bars.length / PER_LINE) * 100
}
const blockId = (li: number, bi: number) => `seq${li}-${bi}`
const all = computed(() => {
  const seen = new Set<number>()
  const out: { block: SequenceBlock; id: string }[] = []
  props.sequence.lines.forEach((line, li) => line.blocks.forEach((b, bi) => {
    if (!seen.has(b.playStart)) { seen.add(b.playStart); out.push({ block: b, id: blockId(li, bi) }) }
  }))
  return out
})
function playAll() {
  play(`${props.owner}:sequence`, all.value.flatMap(({ block, id }) => {
    const t = secondsAt(props.tempos, block.playStart)
    const d = secondsAt(props.tempos, block.playEnd) - t
    return block.pitches.map((pitch) => ({ time: t, duration: d, pitch, id }))
  }))
}
const lit = (id: string) => isNoteLit(`${props.owner}:sequence`, id)
const clickBlock = (b: SequenceBlock, id: string) => playCell(`${props.owner}:sequence`, b.pitches, b.pitches.map(() => id), 'chords', 1.4)
function scaleFills(k: SequenceLine['keys'][number]) { return Object.fromEntries(k.notes.map((n) => [n.pitch, degreeColor(n.degree)])) }
function scaleLabels(k: SequenceLine['keys'][number]) { return Object.fromEntries(k.notes.map((n) => [n.pitch, n.name])) }
const tonic = (k: SequenceLine['keys'][number]) => k.notes.find((n) => n.degree === 1)?.pitch ?? 60
const BLACK = [1, 3, 6, 8, 10]
function range(k: SequenceLine['keys'][number]) {
  let lo = tonic(k), hi = tonic(k) + 11
  while (BLACK.includes(lo % 12)) lo--
  while (BLACK.includes(hi % 12)) hi++
  return { lo, hi }
}
</script>

<template>
  <div>
    <div class="head">
      <PlayButton :owner="`${owner}:sequence`" label="the chord sequence" :size="28" @play="playAll" />
      <p class="caption">{{ sequence.estimated ? 'Chords estimated from the notes. ' : '' }}Colors are scale degrees of the current key.
        Grey indicates borrowed chords. Blue brackets repeat.</p>
    </div>
    <div v-for="(line, li) in sequence.lines" :key="li" class="line" :class="{ section: line.name }">
      <div v-if="line.name" class="sname">{{ line.name }}</div>
      <div class="band" :class="{ tall: line.keys.length || line.repeats.length }">
        <div v-for="k in line.keys" :key="k.beat" class="mini" :style="{ left: xOf(line, k.beat) + '%' }">
          <div class="mini-kb"><Keyboard :lo="range(k).lo" :hi="range(k).hi" :visible="[tonic(k), tonic(k) + 11]" :fills="scaleFills(k)"
            :labels="scaleLabels(k)" :owner="`${owner}:mini`" :height="200" :label-size="60" /></div>
          <b>{{ k.tonic }} {{ k.scale }}</b>
        </div>
        <div v-for="(r, ri) in line.repeats" :key="'r' + ri" class="repeat"
          :style="{ left: (r.from / 8) * 100 + '%', width: ((r.to - r.from + 1) / 8) * 100 + '%' }">play {{ r.times }}×</div>
      </div>
      <div class="bars">
        <div v-for="(bar, col) in line.bars" :key="bar.number" class="bar" :class="{ empty: bar.empty }"
          :style="{ left: (col / 8) * 100 + '%', width: 100 / 8 + '%' }"><span>{{ bar.number }}</span></div>
        <div v-for="(b, bi) in line.blocks" :key="bi" class="block" :class="{ lit: lit(blockId(li, bi)) }"
          :style="{ left: xOf(line, b.start) + '%', width: xOf(line, b.end) - xOf(line, b.start) + '%', background: b.fill,
                    color: b.dark ? '#1a1a1a' : '#ffffff' }"
          :title="`Play ${b.label}`" @pointerdown.prevent="clickBlock(b, blockId(li, bi))">
          <span class="bl">{{ b.continued ? `(${b.label})` : b.label }}</span><span class="br">{{ b.roman }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.head { display: flex; align-items: center; gap: 12px; margin-bottom: 14px; }
.caption { font-size: 12.5px; color: #6b6b6b; margin: 0; }
.line { margin-bottom: 10px; }
.line.section { margin-top: 18px; }
.sname { font-weight: 700; font-size: 14px; margin-bottom: 2px; }
.band { position: relative; height: 8px; }
.band.tall { height: 58px; }
.mini { position: absolute; bottom: 16px; display: flex; align-items: center; gap: 6px; font-size: 12px; }
.mini-kb { width: 96px; }
.repeat { position: absolute; bottom: 16px; border: 1.5px solid #3d63dd; border-bottom: none; height: 7px; color: #3d63dd;
  font-size: 11px; font-weight: 700; padding-left: 4px; line-height: 0; }
.bars { position: relative; height: 44px; }
.bar { position: absolute; top: 0; height: 44px; border-left: 1px solid #c8c8c4; }
.bar span { position: absolute; top: -14px; left: 3px; font-size: 9.5px; color: #6b6b6b; }
.bar.empty { border: 1px dashed #c9c9cf; border-radius: 4px; }
.block { position: absolute; top: 0; height: 44px; border-radius: 4px; margin: 0 1.5px; padding: 4px 6px; box-sizing: border-box; cursor: pointer;
  display: flex; flex-direction: column; overflow: hidden; transition: filter 60ms; }
.block.lit { filter: brightness(1.3) saturate(1.2) drop-shadow(0 0 4px #ffe9a8) drop-shadow(0 0 12px #ffb320); }
.bl { font-weight: 700; font-size: 14.5px; white-space: nowrap; }
.br { font-family: Times, 'Times New Roman', serif; font-size: 11px; opacity: 0.9; }
</style>
