<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Nine drawbars pulled out to a setting (accompaniment_organ.draw_drawbars).
defineProps<{ setting: string; colors: string[]; feet: string[] }>()
const BAR = 9
const FULL = 40
</script>

<template>
  <svg class="drawbars" :viewBox="`0 -8 ${9 * (BAR + 3)} ${FULL + 22}`">
    <g v-for="(d, i) in setting.split('')" :key="i" :transform="`translate(${i * (BAR + 3)} 0)`">
      <line :x1="BAR / 2" :x2="BAR / 2" y1="0" :y2="FULL" stroke="#cfcfcf" stroke-width="0.5" stroke-dasharray="1 2" />
      <rect x="0" y="0" :width="BAR" :height="6 + (FULL - 6) * Number(d) / 8" rx="2" :fill="colors[i]" stroke="#1a1a1a" stroke-width="0.6" />
      <text :x="BAR / 2" :y="FULL + 10" text-anchor="middle" font-size="8" font-weight="700" fill="#1a1a1a">{{ d }}</text>
      <text :x="BAR / 2" y="-3" text-anchor="middle" font-size="4.6" fill="#6b6b6b">{{ feet[i] }}</text>
    </g>
  </svg>
</template>

<style scoped>
.drawbars { width: 150px; flex: none; font-family: Helvetica, Arial, sans-serif; }
</style>
