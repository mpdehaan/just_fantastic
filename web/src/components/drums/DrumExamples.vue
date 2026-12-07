<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// A page's examples: a button per example (each plays it, or stops it), and the
// chosen one on the drum grid to change and hear.
import { computed, onMounted, ref, watch } from 'vue'
import { sounding, stop } from '../../audio/engine'
import PlayButton from '../PlayButton.vue'
import DrumGrid from './DrumGrid.vue'
import { fetchGroove, type DrumExample, type DrumGroove } from './drumData'

const props = withDefaults(defineProps<{ examples: DrumExample[]; page: string; tools?: boolean; showOffsets?: boolean;
  backing?: boolean }>(), { tools: false, showOffsets: false, backing: false })
const asked = Number(new URLSearchParams(location.search).get('example') ?? 0) // ?example=2 picks the third (screenshots)
const chosen = ref(Math.min(Math.max(0, asked), Math.max(0, props.examples.length - 1)))
const grooves = ref<Record<string, DrumGroove>>({})
const ex = computed(() => props.examples[chosen.value])
const groove = computed(() => (ex.value ? grooves.value[ex.value.groove] : null))
const grid = ref<InstanceType<typeof DrumGrid> | null>(null)
const owner = computed(() => `drum:${props.page}:${chosen.value}`)

async function load() {
  for (const e of props.examples) if (!grooves.value[e.groove]) grooves.value[e.groove] = await fetchGroove(e.groove)
}
onMounted(load)
watch(() => props.examples, () => { chosen.value = 0; load() })

async function playIt(i: number) {
  if (sounding.playing === `drum:${props.page}:${i}`) { stop(); return }
  chosen.value = i
  await new Promise((r) => setTimeout(r, 0))
  grid.value?.start()
}
defineExpose({ playFirst: () => playIt(chosen.value) })
</script>

<template>
  <div class="examples">
    <div v-if="examples.length > 1" class="choices">
      <button v-for="(e, i) in examples" :key="e.label + i" class="choice" :class="{ on: i === chosen }" @click="playIt(i)">
        <PlayButton :owner="`drum:${page}:${i}`" :label="e.label" :size="22" @click.stop @play="playIt(i)" />
        <span>{{ e.label }}</span>
      </button>
    </div>
    <p v-if="ex?.note" class="note">{{ ex.note }}</p>
    <DrumGrid v-if="groove && ex" ref="grid" :key="owner" :groove="groove" :owner="owner" :swing="ex.swing" :offsets="ex.offsets"
      :humanize="ex.humanize" :bpm="ex.bpm" :tools="tools" :show-offsets="showOffsets || Object.keys(ex.offsets).length > 0"
      :backing="backing" :title="ex.label" />
  </div>
</template>

<style scoped>
.examples { margin-top: 18px; }
.choices { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; }
.choice { display: flex; align-items: center; gap: 8px; border: 1px solid #e4e4e4; background: #fff; border-radius: 999px;
  padding: 4px 14px 4px 5px; font-size: 13.5px; font-weight: 600; cursor: pointer; color: #1a1a1a; }
.choice.on { border-color: #3d63dd; background: #f6f8fc; }
.note { font-size: 12.5px; color: #6b6b6b; margin: 0 0 6px; }
</style>
