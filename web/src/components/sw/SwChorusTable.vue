<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// "What makes a chorus a chorus": each measured difference, what was found, and who found it.
defineProps<{ rows: { what: string; finding: string; source: string }[] }>()
const tone = (what: string) => (what.includes('disputed') ? 'disputed' : what.includes('not counted') ? 'open' : '')
</script>

<template>
  <div class="table">
    <div v-for="r in rows" :key="r.what" class="row" :class="tone(r.what)">
      <b>{{ r.what }}</b>
      <span>{{ r.finding }}</span>
      <em>{{ r.source }}</em>
    </div>
  </div>
</template>

<style scoped>
.table { border-top: 2px solid #1a1a1a; margin-bottom: 22px; }
.row { display: grid; grid-template-columns: 220px 1fr 220px; gap: 16px; padding: 10px 6px; border-bottom: 1px solid #ececea;
  font-size: 13.5px; line-height: 1.45; align-items: baseline; }
.row b { color: #e5484d; }
.row.disputed b { color: #f76b15; }
.row.open b { color: #8b8d98; }
.row em { font-style: normal; font-size: 12px; color: #6b6b6b; text-align: right; }
</style>
