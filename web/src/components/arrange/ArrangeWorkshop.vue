<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The workshop of Arrangement (a tune and a band) or Orchestration (a piece and an
// ensemble): the score roll shows a starting arrangement whose instruments and
// octaves can be changed (arranging.workshop, orchestration.workshop).
import { computed, onMounted, ref } from 'vue'
import { getJSON } from '../../api'
import ScoreRoll from './ScoreRoll.vue'
import type { WorkshopChoices } from './arrangeData'

const props = withDefaults(defineProps<{ section?: string }>(), { section: 'arrangement' })
const orch = computed(() => props.section === 'orchestration')
const params = new URLSearchParams(location.search)
const choices = ref<WorkshopChoices | null>(null)
const tune = ref(params.get('tune') ?? '')
const band = ref(params.get('band') ?? '')
const id = computed(() => `${choices.value?.prefix ?? 'workshop'}:${tune.value}:${band.value}`)
onMounted(async () => {
  const c = await getJSON<WorkshopChoices>(`/api/${props.section}/workshop`)
  if (!c.tunes.some((t) => t.id === tune.value)) tune.value = orch.value ? c.tunes[0].id : 'saints'
  if (!c.bands.some((b) => b.id === band.value)) band.value = orch.value ? 'strings' : 'acoustic'
  choices.value = c
})
</script>

<template>
  <div v-if="choices" class="workshop">
    <div class="pick">
      <div class="group">
        <span class="tag">{{ orch ? 'Piece' : 'Tune' }}</span>
        <button v-for="t in choices.tunes" :key="t.id" class="chip" :class="{ on: tune === t.id }" :title="t.credit" @click="tune = t.id">{{ t.title }}</button>
      </div>
      <div class="group">
        <span class="tag">{{ orch ? 'Ensemble' : 'Band' }}</span>
        <button v-for="b in choices.bands" :key="b.id" class="chip" :class="{ on: band === b.id }" :title="b.text" @click="band = b.id">{{ b.title }}</button>
      </div>
    </div>
    <ScoreRoll :id="id" :owner="`${section}:workshop`" editable stage :instruments="choices.instruments" />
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
