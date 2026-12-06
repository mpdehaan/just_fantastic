<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The learn packet's piano-roll pages, one at a time (piano_roll.draw_learn_pages):
// split as the PDF splits them, a page per section when the song has sections,
// each labelled as the PDF labels it ("Chorus (1 of 2)"), with the page's scale
// keyboards at the top, its rows, and its chords (or chord changes) at the bottom.
// The play triangle plays just this page; Loop repeats it for practice.
import { computed, ref, watch } from 'vue'
import { play, sounding } from '../audio/engine'
import PlayButton from './PlayButton.vue'
import SongRoll from './SongRoll.vue'
import SongScaleKeys from './SongScaleKeys.vue'
import SongStrip from './SongStrip.vue'
import { secondsAt, type LearnData } from './libraryTypes'
import { accompaniedEvents } from '../accompany'

const props = defineProps<{ learn: LearnData; owner: string; page: number; path: string; simple: boolean }>()
const emit = defineEmits<{ page: [n: number] }>()
const loop = ref(false)
const current = computed(() => props.learn.pages[Math.min(props.page, props.learn.pages.length - 1)])
const pageOwner = computed(() => `${props.owner}:page${props.page}`)
const startSeconds = computed(() => secondsAt(props.learn.printed.tempos, current.value.start))
const endSeconds = computed(() => secondsAt(props.learn.printed.tempos, current.value.end))

async function playPage() {
  const from = startSeconds.value
  const to = endSeconds.value
  const events = (await accompaniedEvents(props.learn.printed, props.path, props.simple, true))
    .filter((e) => e.time >= from - 1e-6 && e.time < to - 1e-6)
    .map((e) => ({ ...e, time: e.time - from, duration: Math.min(e.duration, to - e.time) }))
  play(pageOwner.value, events)
}
// Loop: when the page plays to its end (not stopped), it starts again
watch(() => sounding.finished, (who) => { if (loop.value && who === pageOwner.value) playPage() })
</script>

<template>
  <div class="pages">
    <nav class="picker" aria-label="Pages">
      <button v-for="(p, i) in learn.pages" :key="i" :class="{ on: i === page }" @click="emit('page', i)">{{ p.label }}</button>
    </nav>
    <div class="page-head">
      <PlayButton :owner="pageOwner" :label="current.label" :size="34" @play="playPage" />
      <div class="page-name">{{ current.label }}</div>
      <label class="loop"><input v-model="loop" type="checkbox" /> Loop</label>
    </div>
    <SongScaleKeys :keys="current.keys" :owner="`${owner}:keys`" />
    <SongRoll :view="learn.printed" :owner="pageOwner" :rows="current.rows" :play-offset="startSeconds" />
    <SongStrip :items="current.strip" :kind="current.stripKind" :owner="`${owner}:strip`" />
  </div>
</template>

<style scoped>
.picker { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 14px; }
.picker button { border: 1px solid #d8d8d4; background: #fff; border-radius: 999px; padding: 5px 12px; font-size: 13px; cursor: pointer; color: #1a1a1a; }
.picker button:hover { border-color: #3d63dd; }
.picker button.on { background: #1a1a1a; border-color: #1a1a1a; color: #fff; }
.page-head { display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }
.page-name { font-size: 18px; font-weight: 700; }
.loop { font-size: 13px; color: #4a4a4a; display: flex; align-items: center; gap: 6px; cursor: pointer; }
</style>
