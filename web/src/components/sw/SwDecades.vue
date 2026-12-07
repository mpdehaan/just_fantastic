<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Song shapes by decade: the share of hit songs that are verse–chorus songs (or
// have a chorus), one bar per period, as songwriting._decades_chart prints it.
defineProps<{ decades: { years: string; share: number; measure: string }[]; note: string }>()
const color = (m: string) => (m === 'verse–chorus' ? '#E5484D' : '#3E63DD')
</script>

<template>
  <div class="chart">
    <div v-for="d in decades" :key="d.years" class="col">
      <div class="track">
        <div class="bar" :style="{ height: `${d.share}%`, background: color(d.measure) }">
          <span class="share">{{ d.share }}%</span>
        </div>
      </div>
      <b>{{ d.years }}</b>
      <span class="measure">{{ d.measure }}</span>
    </div>
  </div>
  <div class="legend">
    <span><i style="background:#E5484D" />verse–chorus songs among the year-end top 20 (Summach)</span>
    <span><i style="background:#3E63DD" />songs with a chorus, same method (Ensign)</span>
  </div>
  <p class="note">{{ note }}</p>
</template>

<style scoped>
.chart { display: grid; grid-template-columns: repeat(6, 1fr); gap: 18px; height: 300px; margin-top: 8px; }
.col { display: flex; flex-direction: column; align-items: center; gap: 4px; }
.track { flex: 1; width: 100%; background: #f4f4f2; border-radius: 8px; display: flex; align-items: flex-end; overflow: hidden; }
.bar { width: 100%; border-radius: 8px 8px 0 0; display: flex; justify-content: center; align-items: flex-start;
  transition: height 600ms cubic-bezier(.2, .8, .2, 1); }
.share { color: #fff; font-size: 20px; font-weight: 800; margin-top: 8px; }
.col b { font-size: 14px; margin-top: 4px; }
.measure { font-size: 12px; color: #6b6b6b; }
.legend { display: flex; gap: 24px; margin: 14px 0 4px; font-size: 12.5px; }
.legend i { display: inline-block; width: 14px; height: 14px; border-radius: 3px; margin-right: 6px; vertical-align: -2px; }
.note { font-size: 12px; color: #6b6b6b; margin: 4px 0 0; }
</style>
