<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The labs' key: one choice for every Songwriting lab, remembered (C to begin with).
import { stop } from '../../audio/engine'
import { KEYS, labKey, setLabKey } from './swData'

function change(e: Event) {
  stop()
  setLabKey(Number((e.target as HTMLSelectElement).value))
}
</script>

<template>
  <label class="key" title="The key the lab writes in">
    <span>Key</span>
    <select :value="labKey.tonic" @change="change">
      <option v-for="(k, i) in KEYS" :key="k" :value="i">{{ k }} major</option>
    </select>
  </label>
</template>

<style scoped>
.key { display: inline-flex; align-items: center; gap: 6px; font-size: 12.5px; color: #6b6b6b; }
select { font: inherit; font-size: 13px; color: #1a1a1a; border: 1px solid #d8d8d8; border-radius: 7px; padding: 4px 6px; background: #fff; }
</style>
