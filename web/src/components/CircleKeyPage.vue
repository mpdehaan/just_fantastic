<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// One key's page of circle.pdf (circle_of_fifths.key_page): the small circle
// with the key's six chords highlighted, its scale, the neighbouring keys, and
// the chords laid out in the circle's shape: IV I V on top, ii vi iii below,
// and the vii° beside them.
import { computed } from 'vue'
import { darkTextOn, degreeColor } from '../theme'
import CircleChordCell from './CircleChordCell.vue'
import CircleWheel, { type Wedge } from './CircleWheel.vue'
import ScaleBlock, { type ScaleBlockData } from './ScaleBlock.vue'

export interface KeyChord { name: string; roman: string; pitches: number[]; names: string[]; degree: number; row: number; col: number }
export interface KeyPage {
  i: number; key: string; title: string; caption: string; block: [number, number][]; scale: ScaleBlockData
  next: string[]; chords: KeyChord[]; lo: number; hi: number; printPage: number
}

const props = defineProps<{ page: KeyPage; wedges: Wedge[] }>()
const emit = defineEmits<{ select: [i: number] }>()

const highlight = computed(() => props.page.block.map(([i, ring]) => `${i}:${ring}`))
const grid = computed(() => {
  const cells: (KeyChord | null)[][] = [[null, null, null, null], [null, null, null, null]]
  for (const c of props.page.chords) cells[c.row][c.col] = c
  return cells
})
const fills = (c: KeyChord) => Object.fromEntries(c.pitches.map((p) => [p, degreeColor(c.degree)]))
const dark = (c: KeyChord) => (darkTextOn(c.degree) ? c.pitches : [])
</script>

<template>
  <div>
    <p class="caption">{{ page.caption }}</p>
    <div class="top">
      <div class="small">
        <CircleWheel :wedges="wedges" owner="circle:key-wheel" :highlight="highlight" :selected="page.i"
          @select="(i) => emit('select', i)" />
      </div>
      <div class="side">
        <ScaleBlock :block="page.scale" :owner="`circle:scale:${page.key}`" :height="170" />
        <p class="next">{{ page.next[0] }}<br />{{ page.next[1] }}</p>
        <p class="muted">Neighbouring keys share six of their seven notes.</p>
      </div>
    </div>
    <div class="grid">
      <template v-for="(row, r) in grid" :key="r">
        <template v-for="(c, col) in row" :key="`${r}-${col}`">
          <CircleChordCell v-if="c" :name="c.name" :roman="c.roman" :names="c.names" :pitches="c.pitches"
            :lo="page.lo" :hi="page.hi" :fills="fills(c)" :dark-text="dark(c)"
            :owner="`circle:key:${page.key}:${c.degree}`" />
          <div v-else class="explain">
            Top row: the key and its neighbours on the outside of the circle.<br />
            Bottom row: the minors inside them.<br /><br />
            Above: the vii°, the one chord that isn't on the circle.
          </div>
        </template>
      </template>
    </div>
  </div>
</template>

<style scoped>
.caption { font-size: 13px; color: #6b6b6b; margin: -4px 0 14px; }
.top { display: grid; grid-template-columns: 230px 1fr; gap: 36px; align-items: start; margin-bottom: 22px; }
.side { max-width: 420px; padding-top: 6px; }
.next { font-size: 13px; color: #1a1a1a; line-height: 1.55; margin: 10px 0 4px; }
.muted { font-size: 13px; color: #6b6b6b; margin: 0; }
.grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px 16px; }
.explain { font-size: 12px; color: #6b6b6b; line-height: 1.5; padding-top: 30px; }
</style>
