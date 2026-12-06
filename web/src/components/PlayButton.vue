<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The play triangle beside anything that can be heard (a square while it plays).
import { computed } from 'vue'
import { sounding, stop } from '../audio/engine'

const props = defineProps<{ owner: string; label?: string; size?: number }>()
const emit = defineEmits<{ play: [] }>()
const playing = computed(() => sounding.playing === props.owner)
const loading = computed(() => sounding.status === 'loading' && !playing.value)

function toggle() {
  if (playing.value) stop()
  else emit('play')
}
</script>

<template>
  <button class="play" :class="{ playing }" :style="{ '--s': (size ?? 26) + 'px' }"
    :title="playing ? 'Stop' : label ? `Play ${label}` : 'Play'" :aria-label="playing ? 'Stop' : 'Play'" @click="toggle">
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <circle cx="12" cy="12" r="11" class="ring" />
      <rect v-if="playing" x="8" y="8" width="8" height="8" rx="1" />
      <path v-else d="M9.5 7.2 L17.5 12 L9.5 16.8 Z" :class="{ pulse: loading }" />
    </svg>
  </button>
</template>

<style scoped>
.play { width: var(--s); height: var(--s); padding: 0; border: none; background: none; cursor: pointer; flex: none; }
.play svg { width: 100%; height: 100%; display: block; }
.ring { fill: #1a1a1a; transition: fill 120ms; }
.play:hover .ring { fill: #3d63dd; }
.play.playing .ring { fill: #3d63dd; }
path, rect { fill: #fff; }
.pulse { animation: pulse 0.8s ease-in-out infinite alternate; }
@keyframes pulse { from { opacity: 1 } to { opacity: 0.35 } }
</style>
