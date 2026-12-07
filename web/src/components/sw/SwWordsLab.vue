<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The words-first lab: type a title, tap the syllables you lean on, and watch
// them land on the beat (songwriting_labs.set_words): stresses on strong beats,
// the rest tucked in before the next stress, a pickup before the first. Push one
// stress early; choose where the line lands, and how it gets there.
import { computed, onMounted, ref, watch } from 'vue'
import { postJSON } from '../../api'
import PlayButton from '../PlayButton.vue'
import SwKey from './SwKey.vue'
import SwRoll from './SwRoll.vue'
import { chordName, labKey, playMelody, printLab, stepPitch } from './swData'
import './swLab.css'

const props = defineProps<{ page: string }>()
interface Syl { text: string; stress: boolean }
interface Placed { syl: string; stress: boolean; slot: number; t: number; d: number; s: number }
const owner = 'sw:lab-words'
const text = ref('Carry the Lantern Home')
const sylls = ref<Syl[]>([])
const pace = ref<'auto' | 'slow' | 'quick'>('auto')
const sixteenths = ref(false)
const push = ref<number | null>(null)
const goal = ref(1)
const approach = ref<'down' | 'up' | 'leap'>('down')
const placed = ref<Placed[]>([])
const pushable = ref<number[]>([])
const messages = ref<string[]>([])

let timer = 0
async function split() {
  const r = await postJSON<{ syllables: Syl[] }>('/api/songwriting/words/syllables', { text: text.value })
  sylls.value = r.syllables
  push.value = null
}
watch(text, () => { clearTimeout(timer); timer = window.setTimeout(split, 350) })
onMounted(split)
async function set() {
  if (!sylls.value.length) { placed.value = []; return }
  const r = await postJSON<{ notes: Placed[]; pushable: number[]; messages: string[] }>('/api/songwriting/words/set', {
    syllables: sylls.value, pace: pace.value, sixteenths: sixteenths.value, push: push.value, goal: goal.value,
    approach: approach.value, tonic: labKey.tonic })
  placed.value = r.notes
  pushable.value = r.pushable
  messages.value = r.messages
}
watch([sylls, pace, sixteenths, push, goal, approach, () => labKey.tonic], set, { deep: true })

function toggle(i: number) {
  const s = [...sylls.value]
  s[i] = { ...s[i], stress: !s[i].stress }
  sylls.value = s
  push.value = null
}
const first = computed(() => Math.min(0, ...placed.value.map((n) => n.slot)))
const startSlot = computed(() => (first.value < 0 ? -4 : 0))
const endSlot = computed(() => Math.max(16, ...placed.value.map((n) => n.slot + 1)) > 16 ? 32 : 16)
const slots = computed(() => Array.from({ length: endSlot.value - startSlot.value }, (_, i) => i + startSlot.value))
const strength = (s: number) => { const m = ((s % 16) + 16) % 16; return m === 0 ? 4 : m === 8 ? 3 : m % 4 === 0 ? 2 : m % 2 === 0 ? 1 : 0 }
const count = (s: number) => { const m = ((s % 16) + 16) % 16; return m % 4 === 0 ? String(m / 4 + 1) : m % 4 === 2 ? '&' : m % 4 === 1 ? 'e' : 'a' }
const at = (slot: number) => placed.value.find((n) => n.slot === slot)

const offset = computed(() => -startSlot.value / 4)
const GOALS = [
  { d: 1, kind: 'closed' }, { d: 3, kind: 'resting' }, { d: 5, kind: 'resting' },
  { d: 2, kind: 'open' }, { d: 4, kind: 'open' }, { d: 6, kind: 'open' }, { d: 7, kind: 'open' },
]
const landing = computed(() => (goal.value === 1 ? 'I' : [2, 5, 7].includes(goal.value) ? 'V' : [4, 6].includes(goal.value) ? 'IV' : 'I'))
const length = computed(() => (endSlot.value - startSlot.value) / 4)
const lastStress = computed(() => [...placed.value].reverse().find((n) => n.stress))
const rollNotes = computed(() => placed.value.map((n, i) => ({ t: n.t + offset.value, d: n.d, pitch: stepPitch({ s: n.s }), id: `w${i}`, label: n.syl })))
const chords = computed((): [number, number, string][] => {
  const goalT = (lastStress.value?.t ?? 0) + offset.value
  const out: [number, number, string][] = []
  if (goalT > 0) out.push([0, goalT, chordName('I')])
  out.push([goalT, Math.max(length.value - goalT, 1), chordName(landing.value)])
  return out
})
function playIt() { playMelody(owner, rollNotes.value, chords.value, 96) }
function print() {
  printLab(props.page, [{ label: `“${text.value}”`, length: length.value,
    notes: rollNotes.value.map((n) => ({ pitch: n.pitch, t: n.t, d: n.d, syl: n.label })),
    chordNames: chords.value.map(([t, , name]) => [t, name] as [number, string]) }])
}
</script>

<template>
  <section class="lab">
    <div class="lab-head">
      <h2><span class="badge">Lab</span> Set a title to music</h2>
      <SwKey />
      <PlayButton :owner="owner" label="the line" :size="30" @play="playIt" />
      <button class="tool" @click="print">Print what I built</button>
    </div>
    <div class="entry">
      <input v-model="text" maxlength="60" placeholder="Type a title of your own" aria-label="title" />
      <span class="hint">Type hyphens to split syllables your own way: Pa-per Lan-terns.</span>
    </div>
    <div class="sylls">
      <span class="label">Tap the stressed syllables</span>
      <span v-for="(s, i) in sylls" :key="i" class="syl-wrap">
        <button class="syl" :class="{ stress: s.stress }" :title="s.stress ? 'Stressed: tap to make it unstressed' : 'Unstressed: tap to stress it'"
          @click="toggle(i)">{{ s.stress ? s.text.toUpperCase() : s.text.toLowerCase() }}</button>
        <button v-if="pushable.includes(i) || push === i" class="push" :class="{ on: push === i }" :title="push === i ? 'Back on the beat' : 'Push it: arrive early'"
          @click="push = push === i ? null : i">{{ push === i ? 'pushed' : 'push' }}</button>
      </span>
    </div>
    <div class="controls">
      <div class="op-group"><b>Pace</b>
        <div class="chips">
          <button class="chip" :class="{ on: pace === 'auto' }" @click="pace = 'auto'">Let it choose</button>
          <button class="chip" :class="{ on: pace === 'slow' }" @click="pace = 'slow'">A stress every two beats</button>
          <button class="chip" :class="{ on: pace === 'quick' }" @click="pace = 'quick'">A stress every beat</button>
          <label class="sixteen"><input v-model="sixteenths" type="checkbox"> sixteenths allowed</label>
        </div>
      </div>
      <div class="op-group"><b>Land on</b>
        <div class="chips">
          <button v-for="g in GOALS" :key="g.d" class="chip goal" :class="[{ on: goal === g.d }, g.kind]" @click="goal = g.d">{{ g.d }}
            <small>{{ g.kind }}</small></button>
        </div>
      </div>
      <div class="op-group"><b>Arrive by</b>
        <div class="chips">
          <button class="chip" :class="{ on: approach === 'down' }" @click="approach = 'down'">Stepping down</button>
          <button class="chip" :class="{ on: approach === 'up' }" @click="approach = 'up'">Stepping up</button>
          <button class="chip" :class="{ on: approach === 'leap' }" @click="approach = 'leap'">A leap up</button>
        </div>
      </div>
    </div>
    <p v-for="m in messages" :key="m" class="msg">{{ m }}</p>
    <div class="beats" :style="{ gridTemplateColumns: `repeat(${slots.length}, 1fr)` }">
      <div v-for="s in slots" :key="s" class="slot" :class="[`str${strength(s)}`, { bar: ((s % 16) + 16) % 16 === 0 }]">
        <span class="count">{{ count(s) }}</span>
        <i class="dot" />
        <span v-if="at(s)" class="word" :class="{ stress: at(s)!.stress }">{{ at(s)!.syl }}</span>
      </div>
    </div>
    <SwRoll :notes="rollNotes" :chords="chords.map(([t, , name]) => ({ t, name }))" :length="length" :owner="owner"
      :tonic="labKey.tonic" :lane-h="11" :width="1160" :bpm="96" />
  </section>
</template>

<style scoped>
.entry { display: flex; align-items: center; gap: 14px; margin-bottom: 12px; }
.entry input { font: inherit; font-size: 20px; font-weight: 700; padding: 8px 12px; border: 2px solid #d8d8d8; border-radius: 10px; width: 420px; }
.entry input:focus { outline: none; border-color: #3d63dd; }
.sylls { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-bottom: 12px; }
.sylls .label { font-size: 12px; color: #6b6b6b; text-transform: uppercase; letter-spacing: 0.04em; margin-right: 6px; }
.syl-wrap { display: inline-flex; flex-direction: column; align-items: center; gap: 3px; }
.syl { font: inherit; font-size: 16px; border: 1px solid #d8d8d8; background: #fff; border-radius: 8px; padding: 6px 10px; cursor: pointer; color: #6b6b6b; }
.syl.stress { background: #E5484D; border-color: #E5484D; color: #fff; font-weight: 800; }
.push { font: inherit; font-size: 10.5px; border: 1px dashed #F76B15; color: #c2620a; background: #fff; border-radius: 999px; padding: 1px 8px; cursor: pointer; }
.push.on { background: #F76B15; color: #fff; border-style: solid; }
.controls { display: grid; gap: 8px; margin-bottom: 12px; }
.op-group > b { font-size: 12px; color: #6b6b6b; width: 128px; flex: none; text-transform: uppercase; letter-spacing: 0.04em; }
.goal { display: inline-flex; gap: 5px; align-items: baseline; font-weight: 700; }
.goal small { font-weight: 400; font-size: 10.5px; color: #8b8d98; }
.goal.on small { color: #ddd; }
.sixteen { font-size: 12.5px; color: #4a4a4a; display: inline-flex; align-items: center; gap: 4px; margin-left: 8px; }
.beats { display: grid; border: 1px solid #ececea; border-radius: 10px; overflow: hidden; margin-bottom: 10px; }
.slot { position: relative; height: 74px; border-left: 1px solid #f0f0ee; display: flex; flex-direction: column; align-items: center; padding-top: 4px; }
.slot.bar { border-left: 2px solid #9a9a9a; }
.count { font-size: 10px; color: #8b8d98; }
.str4 .count, .str3 .count, .str2 .count { color: #1a1a1a; font-weight: 700; }
.dot { display: block; border-radius: 50%; background: #d8d8d8; margin: 3px 0; }
.str4 .dot { width: 12px; height: 12px; background: #1a1a1a; }
.str3 .dot { width: 10px; height: 10px; background: #4a4a4a; }
.str2 .dot { width: 8px; height: 8px; background: #8b8d98; }
.str1 .dot { width: 5px; height: 5px; }
.str0 .dot { width: 3px; height: 3px; }
.word { position: absolute; bottom: 8px; left: 3px; font-size: 13px; color: #4a4a4a; white-space: nowrap; z-index: 1; }
.word.stress { color: #E5484D; font-weight: 800; font-size: 15px; text-transform: uppercase; }
</style>
