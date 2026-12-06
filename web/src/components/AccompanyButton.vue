<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The accompaniment icon beside the sounds icon on song pages: hear the song's
// chords as written, as block chords, or in any accompaniment style (grouped by
// sheet, as in the Accompaniment section). One choice for every song, remembered.
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { accompany, setAccompany, styleGroups, type StyleGroup } from '../accompany'

const emit = defineEmits<{ changed: [] }>()
// ?accompany=1 opens it; ?accompany=<sheet>:<slug> also chooses that style (screenshots)
const asked = new URLSearchParams(location.search).get('accompany')
if (asked?.includes(':')) setAccompany(asked, '')
const open = ref(asked !== null)
const groups = ref<StyleGroup[]>([])
const sheet = ref('')
const root = ref<HTMLElement | null>(null)

const currentName = computed(() => {
  if (accompany.style === 'written') return 'As written'
  if (accompany.style === 'block') return 'Block chords'
  for (const g of groups.value) for (const s of g.styles) if (s.id === accompany.style) return `${s.name} (${g.tab})`
  return accompany.name || accompany.style
})
onMounted(async () => {
  groups.value = await styleGroups()
  sheet.value = accompany.style.includes(':') ? accompany.style.split(':')[0] : ''
})
function choose(id: string, name = '') { setAccompany(id, name); emit('changed') }
function onDoc(e: MouseEvent) { if (open.value && root.value && !root.value.contains(e.target as Node)) open.value = false }
function onKey(e: KeyboardEvent) { if (e.key === 'Escape') open.value = false }
watch(open, (o) => {
  if (o) { document.addEventListener('mousedown', onDoc); document.addEventListener('keydown', onKey) }
  else { document.removeEventListener('mousedown', onDoc); document.removeEventListener('keydown', onKey) }
}, { immediate: true })
onBeforeUnmount(() => { document.removeEventListener('mousedown', onDoc); document.removeEventListener('keydown', onKey) })
</script>

<template>
  <div ref="root" class="acc">
    <button class="icon" :class="{ on: open, set: accompany.style !== 'written' }" :title="`Accompaniment: ${currentName}`"
      aria-label="Choose how the chords play" :aria-expanded="open" @click="open = !open">
      <!-- a left hand's pattern: a low note, then a chord, then the chord again -->
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <rect x="3" y="15" width="5" height="4" rx="1" /><rect x="10" y="5" width="4" height="3" rx="1" /><rect x="10" y="10" width="4" height="3" rx="1" />
        <rect x="17" y="5" width="4" height="3" rx="1" /><rect x="17" y="10" width="4" height="3" rx="1" />
      </svg>
    </button>
    <div v-if="open" class="panel" role="dialog" aria-label="Accompaniment">
      <div class="head">
        <div class="title">Accompaniment</div>
        <div class="now">Chords play: <b>{{ currentName }}</b></div>
        <div class="fixed">
          <button :class="{ on: accompany.style === 'written' }" @click="choose('written')">As written</button>
          <button :class="{ on: accompany.style === 'block' }" @click="choose('block')">Block chords</button>
        </div>
      </div>
      <div class="list">
        <div v-for="g in groups" :key="g.key" class="family">
          <button class="fam" :class="{ open: sheet === g.key, holds: accompany.style.startsWith(g.key + ':') }"
            @click="sheet = sheet === g.key ? '' : g.key">
            <svg viewBox="0 0 10 10"><path d="M3 1.5 7 5 3 8.5" /></svg>{{ g.tab }}
          </button>
          <div v-if="sheet === g.key" class="items">
            <button v-for="s in g.styles" :key="s.id" class="item" :class="{ on: accompany.style === s.id }" :title="s.summary"
              @click="choose(s.id, s.name)">{{ s.name }}</button>
          </div>
        </div>
      </div>
      <p class="note">The melody plays as written. Each chord takes the style's pattern, fitted to that chord.</p>
    </div>
  </div>
</template>

<style scoped>
.acc { position: relative; }
.icon { width: 38px; height: 38px; border-radius: 8px; border: 1px solid #d8d8d8; background: #fff; cursor: pointer; display: grid;
  place-items: center; padding: 0; transition: border-color 120ms, background 120ms; }
.icon:hover, .icon.on { border-color: #3d63dd; background: #f6f8fc; }
.icon svg { width: 20px; height: 20px; fill: none; stroke: #1a1a1a; stroke-width: 1.5; }
.icon.set svg { stroke: #3d63dd; fill: #e6ecfc; }
.panel { position: absolute; right: 0; top: 46px; width: 330px; max-height: min(70vh, 560px); display: flex; flex-direction: column;
  background: #fff; border: 1px solid #e4e4e0; border-radius: 12px; box-shadow: 0 14px 40px rgba(0, 0, 0, 0.16); z-index: 30; text-align: left; }
.head { padding: 14px 16px 10px; border-bottom: 1px solid #ececea; }
.title { font-weight: 700; font-size: 15px; margin-bottom: 6px; }
.now { font-size: 12.5px; color: #6b6b6b; margin-bottom: 10px; }
.now b { color: #1a1a1a; }
.fixed { display: flex; gap: 6px; }
.fixed button { flex: 1; border: 1px solid #e0e0dc; background: #fff; border-radius: 8px; padding: 7px 0; font-size: 13.5px; cursor: pointer; color: #1a1a1a; }
.fixed button:hover { border-color: #3d63dd; }
.fixed button.on { background: #3d63dd; border-color: #3d63dd; color: #fff; font-weight: 700; }
.list { overflow-y: auto; padding: 6px 8px 6px; }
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
.note { font-size: 12px; color: #6b6b6b; margin: 0; padding: 8px 16px 12px; border-top: 1px solid #ececea; line-height: 1.4; }
</style>
