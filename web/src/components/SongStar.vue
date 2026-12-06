<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The favorite star beside a song: filled when it's a favorite; pressing it
// marks or unmarks the song (saved in its song.json).
import { ref, watch } from 'vue'
import { postJSON } from '../api'
import { libraryVersion } from '../nav'

const props = defineProps<{ path: string; favorite: boolean; size?: number }>()
const emit = defineEmits<{ changed: [favorite: boolean] }>()
const on = ref(props.favorite)
watch(() => props.favorite, (v) => { on.value = v })

async function toggle() {
  const next = !on.value
  on.value = next
  try {
    await postJSON('/api/library/favorite', { path: props.path, favorite: next })
    libraryVersion.value++
    emit('changed', next)
  } catch {
    on.value = !next
  }
}
</script>

<template>
  <button class="star" :class="{ on }" :style="{ '--s': (size ?? 20) + 'px' }"
    :title="on ? 'Remove from favorites' : 'Add to favorites'" :aria-label="on ? 'Remove from favorites' : 'Add to favorites'"
    :aria-pressed="on" @click.stop.prevent="toggle">
    <svg viewBox="0 0 24 24"><path d="M12 3.4l2.6 5.5 6 .8-4.4 4.1 1.1 5.9L12 16.8l-5.3 2.9 1.1-5.9L3.4 9.7l6-.8z" /></svg>
  </button>
</template>

<style scoped>
.star { width: calc(var(--s) + 10px); height: calc(var(--s) + 10px); border: none; background: none; border-radius: 7px; cursor: pointer;
  display: inline-grid; place-items: center; padding: 0; flex: none; }
.star:hover { background: #fdf6e3; }
.star svg { width: var(--s); height: var(--s); fill: none; stroke: #b5b5b0; stroke-width: 1.6; stroke-linejoin: round; transition: fill 120ms, stroke 120ms; }
.star:hover svg { stroke: #e2a203; }
.star.on svg { fill: #f5b800; stroke: #e2a203; }
</style>
