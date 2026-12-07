<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Every General MIDI drum as a pad, by group: click one to hear it in the chosen kit.
import { DRUM_KITS, drumKit, isLit, playDrum, setDrumKit } from '../../audio/engine'
import type { DrumPage } from './drumData'

defineProps<{ groups: NonNullable<DrumPage['pieces']> }>()
const COLORS: Record<string, string> = { kick: '#30A46C', snare: '#F76B15', hat: '#3E63DD', tom: '#8E4EC6', cymbal: '#E2B203',
  perc: '#12A594', other: '#8B8D98' }
</script>

<template>
  <div class="kit">
    <div class="kits">
      <span class="tag">Kit</span>
      <button v-for="k in DRUM_KITS" :key="k.program" class="chip" :class="{ on: drumKit.program === k.program }"
        @click="setDrumKit(k.program)">{{ k.name }}</button>
    </div>
    <div class="groups">
      <div v-for="gr in groups" :key="gr.family" class="group" :style="{ '--c': COLORS[gr.family] }">
        <h3>{{ gr.title }}</h3>
        <div class="pads">
          <button v-for="p in gr.pieces" :key="p.note" class="pad" :class="{ lit: isLit('pads', p.note) }" :title="`${p.name}: General MIDI note ${p.note}`"
            @click="playDrum(p.note)">
            <b>{{ p.short }}</b><span>{{ p.note }}</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.kit { margin-top: 20px; }
.kits { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin-bottom: 14px; }
.tag { font-size: 11px; font-weight: 700; color: #8b8d98; text-transform: uppercase; letter-spacing: 0.06em; margin-right: 6px; }
.chip { border: 1px solid #d8d8d8; background: #fff; border-radius: 999px; padding: 4px 12px; font-size: 12.5px; cursor: pointer; }
.chip.on { background: #3d63dd; border-color: #3d63dd; color: #fff; font-weight: 600; }
.groups { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px 22px; }
.group h3 { font-size: 13px; margin: 0 0 8px; color: var(--c); text-transform: uppercase; letter-spacing: 0.05em; }
.pads { display: flex; flex-wrap: wrap; gap: 7px; }
.pad { display: flex; flex-direction: column; align-items: flex-start; gap: 2px; min-width: 92px; padding: 8px 10px 7px; border-radius: 10px;
  border: 1px solid color-mix(in srgb, var(--c) 35%, #fff); background: color-mix(in srgb, var(--c) 9%, #fff); cursor: pointer;
  transition: transform 80ms, box-shadow 120ms, background 120ms; text-align: left; }
.pad:hover { background: color-mix(in srgb, var(--c) 18%, #fff); }
.pad b { font-size: 13px; color: #1a1a1a; }
.pad span { font-size: 11px; color: #8b8d98; }
.pad.lit { background: var(--c); transform: scale(1.05); box-shadow: 0 0 0 2px #fff, 0 0 0 4px #ffb320, 0 0 16px 4px rgba(255, 179, 32, 0.6); }
.pad.lit b, .pad.lit span { color: #fff; }
</style>
