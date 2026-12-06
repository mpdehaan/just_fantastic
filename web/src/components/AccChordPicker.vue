<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The chord picker on every Accompaniment page (beside the print icon): the
// chord the styles are shown and played over, one of 12 roots, major or minor.
// One choice for all the pages, remembered and kept in the address (?chord=Dm).
import { onBeforeUnmount, ref, watch } from 'vue'
import { MAJOR_ROOTS, MINOR_ROOTS, accChord, chordSymbol, setChord } from '../accChord'

const open = ref(new URLSearchParams(location.search).has('chords')) // ?chords=1 opens it (screenshots)
const root = ref<HTMLElement | null>(null)
function onDoc(e: MouseEvent) { if (open.value && root.value && !root.value.contains(e.target as Node)) open.value = false }
function onKey(e: KeyboardEvent) { if (e.key === 'Escape') open.value = false }
watch(open, (o) => {
  if (o) { document.addEventListener('mousedown', onDoc); document.addEventListener('keydown', onKey) }
  else { document.removeEventListener('mousedown', onDoc); document.removeEventListener('keydown', onKey) }
}, { immediate: true })
onBeforeUnmount(() => { document.removeEventListener('mousedown', onDoc); document.removeEventListener('keydown', onKey) })
</script>

<template>
  <div ref="root" class="picker">
    <button class="chip" :class="{ on: open }" :aria-expanded="open" aria-label="Choose the chord"
      :title="`The chord every style is shown and played over: ${chordSymbol()}`" @click="open = !open">
      <span class="lbl">Chord</span><b>{{ chordSymbol() }}</b>
      <svg viewBox="0 0 10 10" aria-hidden="true"><path d="M2 3.5 5 6.5 8 3.5" /></svg>
    </button>
    <div v-if="open" class="panel" role="dialog" aria-label="Chord">
      <div class="title">Play the styles over</div>
      <div class="seg">
        <button :class="{ on: !accChord.minor }" @click="setChord(accChord.pc, false)">Major</button>
        <button :class="{ on: accChord.minor }" @click="setChord(accChord.pc, true)">Minor</button>
      </div>
      <div class="roots">
        <button v-for="(r, pc) in (accChord.minor ? MINOR_ROOTS : MAJOR_ROOTS)" :key="r" :class="{ on: accChord.pc === pc }"
          @click="setChord(pc, accChord.minor)">{{ r }}{{ accChord.minor ? 'm' : '' }}</button>
      </div>
      <p class="note">Every accompaniment page follows this chord. The printed PDFs stay in C.</p>
    </div>
  </div>
</template>

<style scoped>
.picker { position: relative; }
.chip { height: 38px; display: inline-flex; align-items: center; gap: 7px; padding: 0 11px; border-radius: 8px; border: 1px solid #d8d8d8;
  background: #fff; cursor: pointer; font-size: 14px; color: #1a1a1a; transition: border-color 120ms, background 120ms; }
.chip:hover, .chip.on { border-color: #3d63dd; background: #f6f8fc; }
.chip .lbl { color: #6b6b6b; font-size: 12.5px; }
.chip b { font-size: 15px; min-width: 2.1em; text-align: left; }
.chip svg { width: 10px; height: 10px; fill: none; stroke: #6b6b6b; stroke-width: 1.6; }
.panel { position: absolute; right: 0; top: 46px; width: 300px; background: #fff; border: 1px solid #e4e4e0; border-radius: 12px;
  box-shadow: 0 14px 40px rgba(0, 0, 0, 0.16); z-index: 30; padding: 14px 16px; text-align: left; }
.title { font-weight: 700; font-size: 15px; margin-bottom: 10px; }
.seg { display: inline-flex; background: #f2f2ef; border-radius: 8px; padding: 3px; margin-bottom: 12px; }
.seg button { border: none; background: none; padding: 6px 14px; border-radius: 6px; font-size: 13.5px; cursor: pointer; color: #1a1a1a; }
.seg button.on { background: #fff; box-shadow: 0 1px 2px rgba(0, 0, 0, 0.12); font-weight: 700; }
.roots { display: grid; grid-template-columns: repeat(6, 1fr); gap: 6px; }
.roots button { border: 1px solid #e0e0dc; background: #fff; border-radius: 999px; padding: 6px 0; font-size: 13.5px; cursor: pointer; color: #1a1a1a; }
.roots button:hover { border-color: #3d63dd; }
.roots button.on { background: #3d63dd; border-color: #3d63dd; color: #fff; font-weight: 700; }
.note { font-size: 12px; color: #6b6b6b; margin: 12px 0 0; line-height: 1.4; }
</style>
