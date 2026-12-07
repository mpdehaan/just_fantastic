<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The Drum Styles overview, like drum_styles.overview_page: a card per style,
// each with a play button for its first groove.
import { ref } from 'vue'
import { sounding, stop } from '../../audio/engine'
import AccompanyButton from '../AccompanyButton.vue'
import PageFrame from '../PageFrame.vue'
import PlayButton from '../PlayButton.vue'
import { fetchGroove, playGroove, type DrumStylesOverview } from './drumData'

const props = defineProps<{ data: DrumStylesOverview }>()
const emit = defineEmits<{ go: [id: string | null] }>()
const busy = ref('')

async function playFirst(id: string, groove: string) {
  const owner = `drum-styles:${id}`
  if (sounding.playing === owner) { stop(); return }
  busy.value = id
  try { await playGroove(owner, await fetchGroove(groove), { loops: 2 }) } finally { busy.value = '' }
}
const pageOf = (i: number) => 2 + props.data.sheets.slice(0, i).reduce((n, s) => n + s.pages + 1, 0)
</script>

<template>
  <PageFrame landscape :title="data.title" :detail="`Drum Styles (1 of ${pageOf(data.sheets.length) - 1})`"
    print-href="/api/print/study/drum-styles#page=1" print-label="Print every drum style (opens the PDF)">
    <template #tools><AccompanyButton /></template>
    <h1>{{ data.heading }}</h1>
    <p class="intro">{{ data.intro }}</p>
    <div class="sheets">
      <a v-for="(s, i) in data.sheets" :key="s.id" href="#" class="sheet" :style="{ '--c': s.color }" @click.prevent="emit('go', s.id)">
        <div class="bar" />
        <div class="head">
          <PlayButton :owner="`drum-styles:${s.id}`" :label="`Play the first ${s.title} groove`" :size="24"
            @click.stop.prevent @play="playFirst(s.id, s.first)" />
          <b>{{ s.title }}</b><em>page {{ pageOf(i) }}</em>
        </div>
        <span>{{ s.blurb }}</span>
        <small>{{ s.grooves }} {{ s.grooves === 1 ? 'groove' : 'grooves' }}</small>
      </a>
    </div>
  </PageFrame>
</template>

<style scoped>
h1 { font-size: 34px; margin: 0 0 10px; }
.intro { font-size: 15.5px; color: #6b6b6b; line-height: 1.5; max-width: 860px; margin: 0 0 22px; }
.sheets { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }
.sheet { display: flex; flex-direction: column; gap: 6px; color: #1a1a1a; text-decoration: none; border-radius: 10px; padding: 0 0 8px;
  transition: transform 80ms; }
.sheet:hover { transform: translateY(-1px); }
.bar { height: 6px; border-radius: 3px; background: var(--c); }
.head { display: flex; align-items: center; gap: 8px; }
.head b { font-size: 16px; color: var(--c); flex: 1; }
.head em { font-style: normal; font-size: 11px; color: #8b8d98; }
.sheet span { font-size: 12.5px; color: #6b6b6b; line-height: 1.4; }
.sheet small { font-size: 11px; color: #8b8d98; }
</style>
