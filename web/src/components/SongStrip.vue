<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Along the bottom of a learn page (piano_roll._draw_chord_strip and
// _draw_change_strip): the chords played on the page, each on a small keyboard
// with its symbol and notes; in the simplified packet, the chord changes in the
// order played, blue keys staying from the chord before and red keys moving.
// Each chord plays when clicked.
import { playCell } from '../audio/engine'
import Keyboard from './Keyboard.vue'
import { fillsOf, type StripChord } from './libraryTypes'

const props = defineProps<{ items: StripChord[]; kind: 'chords' | 'changes'; owner: string }>()
const lo = (c: StripChord) => (Math.min(...c.pitches) < 60 ? 48 : 60)
function sound(e: PointerEvent, c: StripChord, i: number) {
  if ((e.target as Element).closest('.key')) return // a key plays its own note
  playCell(props.owner, c.pitches, c.pitches.map(() => `strip${i}`), 'chords', 1.4)
}
</script>

<template>
  <div v-if="items.length" class="strip">
    <div class="what">
      <template v-if="kind === 'chords'">Chords on<br />this page</template>
      <template v-else>Chord changes<br />on this page<small>blue stays, red moves</small></template>
    </div>
    <div class="cells">
      <template v-for="(c, i) in items" :key="i">
        <span v-if="kind === 'changes' && i" class="arrow">{{ c.change ? '→' : '' }}</span>
        <div class="cell" :title="`Play ${c.label}`" @pointerdown.prevent="sound($event, c, i)">
          <Keyboard :lo="lo(c)" :hi="lo(c) + 23" :fills="fillsOf(c.fills)" :owner="owner" :height="150" />
          <div class="label">{{ c.label }}</div>
          <div class="notes">{{ c.names.filter(Boolean).join(' ') }}</div>
        </div>
      </template>
    </div>
  </div>
</template>

<style scoped>
.strip { display: flex; gap: 16px; border-top: 1px solid #e4e4e4; padding-top: 10px; margin-top: 12px; align-items: flex-start; }
.what { font-size: 11px; font-weight: 700; color: #6b6b6b; width: 92px; flex: none; line-height: 1.35; }
.what small { display: block; font-weight: 400; font-size: 9.5px; margin-top: 2px; }
.cells { display: flex; flex-wrap: wrap; gap: 10px; align-items: flex-start; }
.cell { width: 128px; cursor: pointer; text-align: center; }
.label { font-weight: 700; font-size: 15px; margin-top: 4px; }
.notes { font-size: 10.5px; color: #6b6b6b; letter-spacing: 0.04em; }
.arrow { font-weight: 700; color: #6b6b6b; align-self: center; margin-top: -26px; }
</style>
