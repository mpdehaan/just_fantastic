// just_fantastic: learn music at the keyboard
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

// Playing notes: the browser's own General MIDI synth (spessasynth) with the
// same SoundFont the WAVs use, fetched from the local server. Everything is
// piano for now. Whatever is sounding is kept in `sounding`, tagged with the
// part of the page that asked for it, so only that part lights up.
import { reactive } from 'vue'
import { WorkletSynthesizer } from 'spessasynth_lib'

export interface NoteEvent {
  time: number // seconds from the start
  duration: number // seconds
  pitch: number
  velocity?: number
  id?: string // lights up the drawn note with this id while it sounds
}

export const sounding = reactive({
  keys: {} as Record<string, number[]>, // owner -> pitches sounding now
  ids: {} as Record<string, string[]>, // owner -> note ids sounding now
  playing: null as string | null, // the owner whose example is playing
  progress: 0, // seconds into it
  status: 'idle' as 'idle' | 'loading' | 'ready' | 'error',
  error: '',
})

let ctx: AudioContext | null = null
let synth: WorkletSynthesizer | null = null
let starting: Promise<void> | null = null

async function start(): Promise<void> {
  if (synth && ctx) {
    await ctx.resume()
    return
  }
  if (!starting) {
    starting = (async () => {
      sounding.status = 'loading'
      try {
        ctx = new AudioContext()
        await ctx.audioWorklet.addModule('/spessasynth_processor.min.js')
        const s = new WorkletSynthesizer(ctx)
        const font = await (await fetch('/api/soundfont')).arrayBuffer()
        await s.soundBankManager.addSoundBank(font, 'main')
        await s.isReady
        s.connect(ctx.destination)
        for (let ch = 0; ch < 16; ch++) if (ch !== 9) s.programChange(ch, 0) // piano everywhere
        synth = s
        sounding.status = 'ready'
      } catch (e) {
        sounding.status = 'error'
        sounding.error = String(e)
        starting = null
        throw e
      }
    })()
  }
  await starting
  await ctx!.resume()
}

function light(owner: string, pitch: number, id: string | undefined, on: boolean) {
  const keys = sounding.keys[owner] ?? (sounding.keys[owner] = [])
  if (on) keys.push(pitch)
  else {
    const i = keys.indexOf(pitch)
    if (i >= 0) keys.splice(i, 1)
  }
  if (id) {
    const ids = sounding.ids[owner] ?? (sounding.ids[owner] = [])
    if (on) ids.push(id)
    else {
      const i = ids.indexOf(id)
      if (i >= 0) ids.splice(i, 1)
    }
  }
}

/** One note, as when a key is pressed. */
export async function playNote(pitch: number, owner = 'keys', seconds = 0.9, velocity = 90) {
  await start()
  synth!.noteOn(0, pitch, velocity)
  light(owner, pitch, undefined, true)
  setTimeout(() => {
    synth?.noteOff(0, pitch)
    light(owner, pitch, undefined, false)
  }, seconds * 1000)
}

let timers: number[] = []
let frame = 0
let scheduler = 0
let token = 0 // each play() gets a number; an older one that's still starting gives up

/** Stop whatever example is playing, and anything queued for it. */
export function stop() {
  token++
  timers.forEach((t) => clearTimeout(t))
  timers = []
  clearInterval(scheduler)
  cancelAnimationFrame(frame)
  synth?.stopAll(true)
  const owner = sounding.playing
  if (owner) {
    sounding.keys[owner] = []
    sounding.ids[owner] = []
  }
  sounding.playing = null
  sounding.progress = 0
}

/** Play a list of notes for ``owner``, stopping anything else first. Notes are
 *  handed to the synth only a moment before they sound (a short look-ahead), so
 *  stopping silences everything at once, including what hasn't started yet. */
export async function play(owner: string, events: NoteEvent[]) {
  stop()
  const mine = token
  await start()
  if (mine !== token) return // something else was pressed while the sounds loaded
  sounding.playing = owner
  sounding.keys[owner] = []
  sounding.ids[owner] = []
  const queue = [...events].sort((a, b) => a.time - b.time)
  const t0 = ctx!.currentTime + 0.12
  const LOOKAHEAD = 0.25 // seconds of notes handed to the synth ahead of time
  const lead = 120 // ms: lights follow the clock, as the synth plays slightly after it's told
  let next = 0
  const pump = () => {
    if (mine !== token || !synth || !ctx) return
    const horizon = ctx.currentTime - t0 + LOOKAHEAD
    while (next < queue.length && queue[next].time <= horizon) {
      const e = queue[next++]
      synth.noteOn(0, e.pitch, e.velocity ?? 85, { time: t0 + e.time })
      synth.noteOff(0, e.pitch, { time: t0 + e.time + Math.max(0.03, e.duration - 0.02) })
    }
  }
  pump()
  scheduler = window.setInterval(pump, 40)
  let end = 0
  for (const e of queue) {
    timers.push(window.setTimeout(() => light(owner, e.pitch, e.id, true), e.time * 1000 + lead))
    timers.push(window.setTimeout(() => light(owner, e.pitch, e.id, false), (e.time + e.duration) * 1000 + lead - 15))
    end = Math.max(end, e.time + e.duration)
  }
  timers.push(window.setTimeout(() => { if (mine === token) stop() }, end * 1000 + lead + 80))
  const tick = () => {
    if (mine !== token || !ctx) return
    sounding.progress = Math.max(0, ctx.currentTime - t0)
    frame = requestAnimationFrame(tick)
  }
  frame = requestAnimationFrame(tick)
}

// ?light=owner~60,64,67~id1,id2 (repeatable, separated by |) shows those keys and notes
// lit, for checking how a page looks while it plays, and for screenshots.
const lightParam = new URLSearchParams(location.search).get('light')
if (lightParam) {
  for (const part of lightParam.split('|')) {
    const [owner, keys = '', ids = ''] = part.split('~')
    sounding.keys[owner] = keys.split(',').filter(Boolean).map(Number)
    sounding.ids[owner] = ids.split(',').filter(Boolean)
  }
}

export function isLit(owner: string, pitch: number): boolean {
  return (sounding.keys[owner] ?? []).includes(pitch)
}

export function isNoteLit(owner: string, id: string): boolean {
  return (sounding.ids[owner] ?? []).includes(id)
}
