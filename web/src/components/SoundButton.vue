<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The music icon beside the print icon: choose the General MIDI instrument for
// the melody and for the chords, and the drum kit (all remembered). Picking one
// lets it be heard.
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { DRUM_KITS, drumKit, drumKitName, instruments, setDrumKit, setInstrument } from '../audio/engine'
import { GM_FAMILIES, instrumentName } from '../gmInstruments'

const params = new URLSearchParams(location.search)
const open = ref(params.has('sounds')) // ?sounds=1 opens it (screenshots); ?sounds=drums on the Drums tab
type Tab = 'melody' | 'chords' | 'drums'
const part = ref<Tab>(params.get('sounds') === 'drums' ? 'drums' : 'melody')
const family = ref(Math.floor(instruments.melody / 8)) // the open family
watch(part, (p) => { if (p !== 'drums') family.value = Math.floor(instruments[p] / 8) })
const current = computed(() => (part.value === 'drums' ? drumKit.program : instruments[part.value]))
const root = ref<HTMLElement | null>(null)

function choose(program: number) { if (part.value !== 'drums') setInstrument(part.value, program) }
function onDoc(e: MouseEvent) { if (open.value && root.value && !root.value.contains(e.target as Node)) open.value = false }
function onKey(e: KeyboardEvent) { if (e.key === 'Escape') open.value = false }
watch(open, (o) => {
  if (o) { if (part.value !== 'drums') family.value = Math.floor(instruments[part.value] / 8); document.addEventListener('mousedown', onDoc); document.addEventListener('keydown', onKey) }
  else { document.removeEventListener('mousedown', onDoc); document.removeEventListener('keydown', onKey) }
})
onBeforeUnmount(() => { document.removeEventListener('mousedown', onDoc); document.removeEventListener('keydown', onKey) })
</script>

<template>
  <div ref="root" class="sound">
    <button class="icon" :class="{ on: open }" :title="`Sounds: melody ${instrumentName(instruments.melody)}, chords ${instrumentName(instruments.chords)}, drums ${drumKitName()}`"
      aria-label="Choose the sounds" :aria-expanded="open" @click="open = !open">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 18V5l11-2v13" /><circle cx="6" cy="18" r="3" /><circle cx="17" cy="16" r="3" /></svg>
    </button>
    <div v-if="open" class="panel" role="dialog" aria-label="Sounds">
      <div class="head">
        <div class="title">Sounds</div>
        <div class="seg">
          <button :class="{ on: part === 'melody' }" @click="part = 'melody'">Melody</button>
          <button :class="{ on: part === 'chords' }" @click="part = 'chords'">Chords</button>
          <button :class="{ on: part === 'drums' }" @click="part = 'drums'">Drums</button>
        </div>
        <div v-if="part === 'drums'" class="now">Drum kit: <b>{{ drumKitName() }}</b></div>
        <div v-else class="now">{{ part === 'melody' ? 'Melody and single notes' : 'Chords and accompaniment' }}: <b>{{ instrumentName(current) }}</b></div>
      </div>
      <div v-if="part === 'drums'" class="list">
        <div class="items kits">
          <button v-for="k in DRUM_KITS" :key="k.program" class="item" :class="{ on: drumKit.program === k.program }"
            @click="setDrumKit(k.program)">{{ k.name }}</button>
        </div>
        <p class="hint">The same drum notes in another kit. Every drum page plays with this kit.</p>
      </div>
      <div v-else class="list">
        <div v-for="(f, fi) in GM_FAMILIES" :key="f.name" class="family">
          <button class="fam" :class="{ open: family === fi, holds: Math.floor(current / 8) === fi }" @click="family = family === fi ? -1 : fi">
            <svg viewBox="0 0 10 10"><path d="M3 1.5 7 5 3 8.5" /></svg>{{ f.name }}
          </button>
          <div v-if="family === fi" class="items">
            <button v-for="(name, k) in f.instruments" :key="name" class="item" :class="{ on: current === fi * 8 + k }" @click="choose(fi * 8 + k)">
              {{ name }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.sound { position: relative; }
.icon { width: 38px; height: 38px; border-radius: 8px; border: 1px solid #d8d8d8; background: #fff; cursor: pointer; display: grid;
  place-items: center; padding: 0; transition: border-color 120ms, background 120ms; }
.icon:hover, .icon.on { border-color: #3d63dd; background: #f6f8fc; }
.icon svg { width: 20px; height: 20px; fill: none; stroke: #1a1a1a; stroke-width: 1.6; stroke-linejoin: round; stroke-linecap: round; }
.panel { position: absolute; right: 0; top: 46px; width: 330px; max-height: min(70vh, 560px); display: flex; flex-direction: column;
  background: #fff; border: 1px solid #e4e4e0; border-radius: 12px; box-shadow: 0 14px 40px rgba(0, 0, 0, 0.16); z-index: 30; text-align: left; }
.head { padding: 14px 16px 10px; border-bottom: 1px solid #ececea; }
.title { font-weight: 700; font-size: 15px; margin-bottom: 10px; }
.seg { display: inline-flex; background: #f2f2ef; border-radius: 8px; padding: 3px; }
.seg button { border: none; background: none; padding: 6px 14px; border-radius: 6px; font-size: 13.5px; cursor: pointer; color: #1a1a1a; }
.seg button.on { background: #fff; box-shadow: 0 1px 2px rgba(0, 0, 0, 0.12); font-weight: 700; }
.now { font-size: 12.5px; color: #6b6b6b; margin-top: 10px; }
.now b { color: #1a1a1a; }
.list { overflow-y: auto; padding: 6px 8px 10px; }
.fam { width: 100%; display: flex; align-items: center; gap: 8px; border: none; background: none; padding: 7px 8px; border-radius: 7px;
  font-size: 13.5px; cursor: pointer; color: #1a1a1a; text-align: left; }
.fam:hover { background: #f4f4f1; }
.fam.holds { font-weight: 700; }
.fam svg { width: 9px; height: 9px; fill: none; stroke: #8a8a86; stroke-width: 1.6; transition: transform 120ms; flex: none; }
.fam.open svg { transform: rotate(90deg); }
.items { display: flex; flex-direction: column; padding: 2px 0 6px 25px; }
.item { border: none; background: none; text-align: left; padding: 5px 10px; border-radius: 6px; font-size: 13px; cursor: pointer; color: #4a4a4a; }
.item:hover { background: #f4f4f1; color: #1a1a1a; }
.item.on { background: #eef2fd; color: #2b4fc7; font-weight: 700; }
.kits { padding: 6px 4px; }
.hint { font-size: 12px; color: #8b8d98; margin: 4px 10px 6px; }
</style>
