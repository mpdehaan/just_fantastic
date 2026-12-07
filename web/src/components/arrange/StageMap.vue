<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Where the players stand, seen from the audience (stages.py): a seat per player
// or section, colored like its part in the roll when it plays in this
// arrangement. Clicking a seat plays that part alone on its instrument.
import { computed } from 'vue'
import type { EnsemblePart, Stage } from './arrangeData'

const props = defineProps<{ stage: Stage; parts: EnsemblePart[]; drums: boolean; muted: string[]; selected: string }>()
const emit = defineEmits<{ seat: [part: EnsemblePart] }>()

const who = computed(() => props.stage.seats.map((s) => {
  const part = props.parts.find((p) => s.match.includes(p.name)) ?? props.parts.find((p) => s.match.includes(p.instrument.id)) ?? null
  const isDrums = s.label === 'Drums' && props.drums
  return { seat: s, part, isDrums, color: part?.color ?? (isDrums ? '#6b6b6b' : '') }
}))
</script>

<template>
  <div class="stage" :class="{ big: stage.seats.length >= 16 }" :aria-label="stage.title">
    <div class="floor">
      <button v-for="w in who" :key="w.seat.label" class="seat" :class="{ empty: !w.color, off: (w.part && muted.includes(w.part.name)) ||
        (w.isDrums && muted.includes('Drums')), sel: w.part && selected === w.part.name }"
        :style="{ left: `${w.seat.x * 100}%`, top: `${8 + (1 - w.seat.y) * 82}%`, width: `${w.seat.w * 100}%`, '--c': w.color || '#c8c8c4' }"
        :disabled="!w.part" :title="w.part ? `${w.part.name}: ${w.part.instrument.name} (click to hear it alone)` : w.seat.label"
        @click="w.part && emit('seat', w.part)">{{ w.seat.label }}</button>
    </div>
    <div class="audience">the audience</div>
  </div>
</template>

<style scoped>
.stage { padding-top: 16px; }
.floor { position: relative; height: 210px; background: #f6efe8; border-radius: 14px 14px 40px 40px; }
.seat { position: absolute; transform: translate(-50%, -50%); min-width: 44px; height: 22px; border: none; border-radius: 7px;
  background: var(--c); color: #fff; font-size: 10.5px; font-weight: 700; cursor: pointer; white-space: nowrap; padding: 0 7px; width: auto !important;
  transition: transform 90ms, opacity 120ms; }
.seat:hover:not(:disabled) { transform: translate(-50%, -50%) scale(1.06); }
.seat.empty { background: #e6e1da; color: #a09a92; cursor: default; }
.seat.off { opacity: 0.35; }
.seat.sel { box-shadow: 0 0 0 2px #fff, 0 0 0 4px var(--c); }
.stage.big .floor { height: 290px; }
.stage.big .seat { font-size: 10px; padding: 0 5px; min-width: 0; height: 20px; }
.audience { text-align: center; font-size: 11px; color: #8b8d98; margin-top: 4px; }
</style>
