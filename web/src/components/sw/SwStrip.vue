<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// A song's sections in order, as colored blocks as long as they last; while it
// plays, the block being heard lights up and a playhead runs along.
import { computed } from 'vue'
import { sounding } from '../../audio/engine'
import type { SwSection } from './swData'

const props = withDefaults(defineProps<{ sections: SwSection[]; length: number; owner: string; seconds?: number; height?: number }>(),
  { seconds: 0, height: 34 })
const playing = computed(() => sounding.playing === props.owner)
const at = computed(() => (playing.value && props.seconds ? (sounding.progress / props.seconds) * props.length : -1))
const pct = (b: number) => `${(100 * b) / Math.max(props.length, 1)}%`
</script>

<template>
  <div class="strip" :style="{ height: `${height}px` }">
    <div v-for="(s, i) in sections" :key="i" class="block" :class="{ now: at >= s.start && at < s.end, dark: s.darkText }"
      :style="{ left: pct(s.start), width: pct(s.end - s.start), background: s.color }" :title="s.label">
      <span>{{ s.label }}</span>
    </div>
    <div v-if="at >= 0" class="head" :style="{ left: pct(at) }" />
  </div>
</template>

<style scoped>
.strip { position: relative; width: 100%; }
.block { position: absolute; top: 0; bottom: 0; border-radius: 6px; margin: 0 1px; color: #fff; font-size: 12px; font-weight: 700;
  display: flex; align-items: center; overflow: hidden; transition: transform 120ms, box-shadow 120ms, filter 120ms;
  box-shadow: inset 0 -2px 0 rgba(0, 0, 0, 0.12); }
.block span { padding: 0 9px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.block.dark { color: #1a1a1a; }
.block.now { transform: translateY(-2px); filter: brightness(1.12) saturate(1.15);
  box-shadow: 0 0 0 2px #fff, 0 0 0 4px #ffb320, 0 6px 16px rgba(255, 179, 32, 0.45); z-index: 1; }
.head { position: absolute; top: -4px; bottom: -4px; width: 2px; background: #1a1a1a; border-radius: 1px; z-index: 2; }
</style>
