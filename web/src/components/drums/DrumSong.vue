<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Drums through a song: the sections as a strip that lights as the song plays,
// and the chosen section's bars on the grid, with what the drums do there.
import { computed, onMounted, ref } from 'vue'
import SwStrip from '../sw/SwStrip.vue'
import DrumGrid from './DrumGrid.vue'
import { fetchGroove, type DrumGroove } from './drumData'

const props = defineProps<{ grooveId: string; page: string }>()
const COLORS: Record<string, string> = { intro: '#30A46C', verse: '#3E63DD', prechorus: '#F76B15', chorus: '#E5484D', bridge: '#8E4EC6',
  outro: '#6B6B6B' }
const song = ref<DrumGroove | null>(null)
const asked = Number(new URLSearchParams(location.search).get('section') ?? 2) // ?section=4 (screenshots)
const chosen = ref(asked)
const owner = computed(() => `drum:${props.page}:song`)
onMounted(async () => { song.value = await fetchGroove(props.grooveId) })
const section = computed(() => song.value?.sections[chosen.value] ?? null)
const strip = computed(() => (song.value?.sections ?? []).map((s) => ({ start: s.bar, end: s.bar + s.bars, label: s.name,
  color: COLORS[s.kind] ?? '#3E63DD', darkText: false, kind: s.kind })))
</script>

<template>
  <div v-if="song" class="song">
    <div class="strip-wrap">
      <SwStrip :sections="strip" :length="song.bars" :owner="owner" :seconds="song.seconds" :height="38" />
      <div class="hits">
        <button v-for="(s, i) in song.sections" :key="s.name + i" class="pick" :class="{ on: i === chosen }"
          :style="{ left: `${(100 * s.bar) / song.bars}%`, width: `${(100 * s.bars) / song.bars}%` }" :title="`Show the ${s.name.toLowerCase()}`"
          @click="chosen = i" />
      </div>
    </div>
    <div v-if="section" class="about" :style="{ borderColor: COLORS[section.kind] }">
      <b :style="{ color: COLORS[section.kind] }">{{ section.name }}</b>
      <span class="bars">bars {{ section.bar + 1 }}–{{ section.bar + section.bars }}</span>
      <p>{{ section.text }}</p>
    </div>
    <DrumGrid :groove="song" :owner="owner" :window="section ? { bar: section.bar, bars: section.bars } : null" :loop="false" backing
      :editable="false" title="A made-up song" />
  </div>
</template>

<style scoped>
.song { margin-top: 18px; }
.strip-wrap { position: relative; margin-bottom: 12px; }
.hits { position: absolute; inset: 0; }
.pick { position: absolute; top: 0; bottom: 0; border: none; background: none; cursor: pointer; border-radius: 6px; }
.pick.on { box-shadow: 0 0 0 3px #1a1a1a; }
.pick:hover { background: rgba(255, 255, 255, 0.18); }
.about { border-left: 4px solid; padding: 4px 0 4px 12px; margin: 8px 0 4px; max-width: 900px; }
.about b { font-size: 15px; }
.bars { font-size: 12px; color: #8b8d98; margin-left: 8px; }
.about p { margin: 4px 0 0; font-size: 14px; color: #1a1a1a; line-height: 1.5; }
</style>
