<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// A page's examples: a button per example (each with its play triangle); the
// chosen one's sections as a strip and its melody as a roll, both lighting up
// as it plays, over the chords in the chosen accompaniment.
import { computed, onMounted, ref, watch } from 'vue'
import PlayButton from '../PlayButton.vue'
import SwRoll from './SwRoll.vue'
import SwStrip from './SwStrip.vue'
import { fetchDemo, playDemo, type SwDemo } from './swData'
import { sounding, stop } from '../../audio/engine'

const props = defineProps<{ demos: { id: string; label: string }[]; first?: string }>()
const chosen = ref(props.first || props.demos[0]?.id || '')
const data = ref<Record<string, SwDemo>>({})
const demo = computed(() => data.value[chosen.value])
const owner = (id: string) => `sw:${id}`
const seconds = computed(() => (demo.value ? (demo.value.length * 60) / demo.value.bpm : 0))
const wide = 1160

async function load(id: string) {
  if (!data.value[id]) data.value[id] = await fetchDemo(id)
}
onMounted(() => Promise.all(props.demos.map((d) => load(d.id))))
watch(() => props.demos, () => { chosen.value = props.first || props.demos[0]?.id || '' })
function playIt(id: string) {
  chosen.value = id
  playDemo(owner(id), id)
}
/** The whole button plays its example (or stops it while it plays), not only its triangle. */
function toggle(id: string) {
  if (sounding.playing === owner(id)) stop()
  else playIt(id)
}
</script>

<template>
  <div class="example">
    <div class="choices">
      <button v-for="d in demos" :key="d.id" class="choice" :class="{ on: d.id === chosen }" @click="toggle(d.id)">
        <PlayButton :owner="owner(d.id)" :label="d.label" :size="22" @click.stop @play="playIt(d.id)" />
        <span>{{ d.label }}</span>
      </button>
      <span v-if="demo" class="tune">{{ demo.tune }}</span>
    </div>
    <template v-if="demo">
      <SwStrip :sections="demo.sections" :length="demo.length" :owner="owner(demo.id)" :seconds="seconds" />
      <div class="roll">
        <SwRoll :notes="demo.melody" :chords="demo.chords" :length="demo.length" :beats-per-bar="demo.beatsPerBar"
          :owner="owner(demo.id)" :mode="demo.mode" :width="wide" :bpm="demo.bpm" :lane-h="demo.length > 90 ? 8 : 10" />
      </div>
      <p class="how">time runs left to right; each note's color is its degree in C<span v-if="demo.mode === 'minor'"> minor</span>;
        the pale red lane is C, home. Click a note to hear it.</p>
    </template>
  </div>
</template>

<style scoped>
.example { margin-top: 6px; }
.choices { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 10px; }
.choice { display: flex; align-items: center; gap: 8px; border: 1px solid #e4e4e4; background: #fff; border-radius: 999px;
  padding: 4px 14px 4px 5px; font-size: 13.5px; font-weight: 600; cursor: pointer; color: #1a1a1a; }
.choice.on { border-color: #3d63dd; background: #f6f8fc; }
.tune { font-size: 12px; color: #6b6b6b; margin-left: 6px; }
.roll { margin-top: 12px; overflow-x: auto; }
.how { font-size: 11.5px; color: #6b6b6b; margin: 6px 0 0; }
</style>
