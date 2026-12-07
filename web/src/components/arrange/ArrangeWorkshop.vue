<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The arrangement workshop: pick a tune and a band, and the score roll shows a
// starting arrangement whose instruments and octaves can be changed (arranging.workshop).
import { computed, onMounted, ref } from 'vue'
import { getJSON } from '../../api'
import ScoreRoll from './ScoreRoll.vue'
import type { WorkshopChoices } from './arrangeData'

const params = new URLSearchParams(location.search)
const choices = ref<WorkshopChoices | null>(null)
const tune = ref(params.get('tune') ?? 'simple-gifts')
const band = ref(params.get('band') ?? 'acoustic')
const id = computed(() => `workshop:${tune.value}:${band.value}`)
onMounted(async () => { choices.value = await getJSON<WorkshopChoices>('/api/arrangement/workshop') })
</script>

<template>
  <div v-if="choices" class="workshop">
    <div class="pick">
      <div class="group">
        <span class="tag">Tune</span>
        <button v-for="t in choices.tunes" :key="t.id" class="chip" :class="{ on: tune === t.id }" :title="t.credit" @click="tune = t.id">{{ t.title }}</button>
      </div>
      <div class="group">
        <span class="tag">Band</span>
        <button v-for="b in choices.bands" :key="b.id" class="chip" :class="{ on: band === b.id }" :title="b.text" @click="band = b.id">{{ b.title }}</button>
      </div>
    </div>
    <ScoreRoll :id="id" owner="arr:workshop" editable stage :instruments="choices.instruments" />
  </div>
</template>

<style scoped>
.workshop { margin-top: 22px; }
.pick { display: flex; flex-direction: column; gap: 6px; margin-bottom: 8px; }
.group { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
.tag { font-size: 11px; font-weight: 700; color: #8b8d98; text-transform: uppercase; letter-spacing: 0.06em; width: 86px; }
.chip { border: 1px solid #d8d8d8; background: #fff; border-radius: 999px; padding: 4px 12px; font-size: 12.5px; cursor: pointer; color: #1a1a1a; }
.chip:hover { border-color: #3d63dd; }
.chip.on { background: #1a1a1a; border-color: #1a1a1a; color: #fff; font-weight: 600; }
</style>
