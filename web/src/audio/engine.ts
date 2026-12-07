// just_fantastic: music theory and song explorer
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

// Playing notes: the browser's own General MIDI synth (spessasynth) with the
// same SoundFont the WAVs use, fetched from the local server. Everything is
// piano for now. Whatever is sounding is kept in `sounding`, tagged with the
// part of the page that asked for it, so only that part lights up.
import { reactive } from 'vue'
import { WorkletSynthesizer } from 'spessasynth_lib'

/** A song's melody, or its chords (chords, progressions, accompaniment): each has
 *  its own General MIDI instrument, on its own channel. Drums are General MIDI's
 *  channel 10 (9 counting from 0), where each note is a different drum. */
export type Part = 'melody' | 'chords' | 'drums'
const CHANNEL: Record<Part, number> = { melody: 0, chords: 1, drums: 9 }

/** The chosen General MIDI instrument (program 0-127) of each part, remembered. */
export const instruments = reactive<Record<'melody' | 'chords', number>>({ melody: 0, chords: 0,
  ...JSON.parse(localStorage.getItem('instruments') ?? '{}') })

/** The drum kits (GS programs on the drum channel; the SoundFont has them all). */
export const DRUM_KITS = [
  { program: 0, name: 'Standard' }, { program: 8, name: 'Room' }, { program: 16, name: 'Power' },
  { program: 24, name: 'Electronic' }, { program: 25, name: '808/909' }, { program: 32, name: 'Jazz' },
  { program: 40, name: 'Brush' },
]
/** The chosen drum kit, remembered. */
export const drumKit = reactive({ program: Number(localStorage.getItem('drumKit') ?? 0) })
export function drumKitName(program = drumKit.program): string {
  return DRUM_KITS.find((k) => k.program === program)?.name ?? 'Standard'
}

export interface NoteEvent {
  time: number // seconds from the start
  duration: number // seconds
  pitch: number
  velocity?: number
  id?: string | null // lights up the drawn note with this id while it sounds
  part?: Part // which instrument plays it (default: the play() call's)
  ring?: number // seconds the sound is let ring, when longer or shorter than the light (drums)
  track?: number // playTracks: which of its tracks (instruments) plays it
}

/** One instrument of an ensemble (playTracks): its General MIDI program, its place
 *  left (-1) to right (+1), and its volume (0-127). */
export interface Track { program: number; pan: number; volume: number }

/** The channels an ensemble's tracks use, in order: every channel but the drums'. */
const TRACK_CHANNELS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15]
let tracksSet = false // channels were given ensemble instruments; put the chosen ones back before other playback

export const sounding = reactive({
  keys: {} as Record<string, number[]>, // owner -> pitches sounding now
  ids: {} as Record<string, string[]>, // owner -> note ids sounding now
  playing: null as string | null, // the owner whose example is playing
  progress: 0, // seconds into it
  finished: null as string | null, // the owner whose playback just ran to its end (not stopped): loops restart on it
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
        synth = s
        applyInstruments()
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

function light(owner: string, pitch: number, id: string | null | undefined, on: boolean) {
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

function applyInstruments() {
  if (!synth) return
  if (tracksSet) {
    for (const ch of TRACK_CHANNELS) { synth.controllerChange(ch, 10, 64); synth.controllerChange(ch, 7, 100) }
    tracksSet = false
  }
  synth.programChange(CHANNEL.melody, instruments.melody)
  for (let ch = 0; ch < 16; ch++) if (ch !== 9 && ch !== CHANNEL.melody) synth.programChange(ch, instruments.chords)
  synth.programChange(CHANNEL.drums, drumKit.program)
}

/** Choose the drum kit (remembered), and let it be heard. */
export async function setDrumKit(program: number, preview = true) {
  drumKit.program = program
  localStorage.setItem('drumKit', String(program))
  applyInstruments()
  if (!preview) return
  const beat = 0.24
  const notes = [36, 42, 38, 42, 36, 36, 38, 46].map((pitch, i) => ({ time: i * beat, duration: 0.1, pitch, ring: 0.6,
    velocity: pitch === 38 ? 110 : 85 }))
  await play('preview:drums', notes, 'drums')
}

/** One drum, as when a pad is clicked. */
export async function playDrum(note: number, owner = 'pads', velocity = 100) {
  await start()
  synth!.noteOn(CHANNEL.drums, note, velocity)
  light(owner, note, undefined, true)
  setTimeout(() => light(owner, note, undefined, false), 180)
  setTimeout(() => synth?.noteOff(CHANNEL.drums, note), 3000)
}

/** Choose a part's instrument (remembered), and let it be heard. */
export async function setInstrument(part: 'melody' | 'chords', program: number) {
  instruments[part] = program
  localStorage.setItem('instruments', JSON.stringify(instruments))
  applyInstruments()
  const notes = part === 'melody' ? [60, 64, 67, 72].map((pitch, i) => ({ time: i * 0.22, duration: 0.3, pitch }))
    : [48, 55, 60, 64].map((pitch) => ({ time: 0, duration: 1.2, pitch }))
  await play(`preview:${part}`, notes, part)
}

/** One note, as when a key is pressed (the melody's instrument). */
// A clicked note sounds and stays lit for half its written length (half a second for a
// key), so a scale can be played quickly with the mouse.
const CLICK = 0.5

export async function playNote(pitch: number, owner = 'keys', seconds = 0.9, velocity = 90, part: Part = 'melody') {
  await start()
  seconds *= CLICK
  if (tracksSet) applyInstruments()
  const ch = CHANNEL[part]
  synth!.noteOn(ch, pitch, velocity)
  light(owner, pitch, undefined, true)
  setTimeout(() => {
    synth?.noteOff(ch, pitch)
    light(owner, pitch, undefined, false)
  }, seconds * 1000)
}

/** Sound one cell of a piano roll (a note, or a chord's notes) when it is
 *  clicked: it lights the keys and the drawn cell (``ids``) while it sounds,
 *  without stopping anything else. */
export async function playCell(owner: string, pitches: number[], ids: string[], part: Part, seconds = 0.9) {
  await start()
  if (tracksSet) applyInstruments()
  const ch = CHANNEL[part]
  const length = Math.min(Math.max(seconds * CLICK, 0.18), 1.25)
  for (const p of pitches) synth!.noteOn(ch, p, part === 'melody' ? 90 : 75)
  pitches.forEach((p, i) => light(owner, p, ids[i] ?? ids[0], true))
  setTimeout(() => {
    for (const p of pitches) synth?.noteOff(ch, p)
    pitches.forEach((p, i) => light(owner, p, ids[i] ?? ids[0], false))
  }, length * 1000)
}

let timers: number[] = []
let frame = 0
let scheduler = 0
let token = 0 // each play() gets a number; an older one that's still starting gives up

/** Stop whatever example is playing, and anything queued for it. */
export function stop() {
  sounding.finished = null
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
export async function play(owner: string, events: NoteEvent[], part: Part = 'chords', tracks: Track[] | null = null) {
  stop()
  const mine = token
  await start()
  if (mine !== token) return // something else was pressed while the sounds loaded
  if (tracks) {
    tracks.slice(0, TRACK_CHANNELS.length).forEach((t, i) => {
      const ch = TRACK_CHANNELS[i]
      synth!.programChange(ch, t.program)
      synth!.controllerChange(ch, 10, Math.round(64 + Math.max(-1, Math.min(1, t.pan)) * 63))
      synth!.controllerChange(ch, 7, Math.max(0, Math.min(127, t.volume)))
    })
    tracksSet = true
  } else if (tracksSet) applyInstruments()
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
      const ch = tracks && e.track !== undefined && e.part !== 'drums' ? TRACK_CHANNELS[e.track] : CHANNEL[e.part ?? part]
      synth.noteOn(ch, e.pitch, e.velocity ?? 85, { time: t0 + e.time })
      synth.noteOff(ch, e.pitch, { time: t0 + e.time + Math.max(0.03, (e.ring ?? e.duration) - 0.02) })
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
  timers.push(window.setTimeout(() => {
    if (mine !== token) return
    stop()
    sounding.finished = owner // ran to its end
  }, end * 1000 + lead + 80))
  const tick = () => {
    if (mine !== token || !ctx) return
    sounding.progress = Math.max(0, ctx.currentTime - t0)
    frame = requestAnimationFrame(tick)
  }
  frame = requestAnimationFrame(tick)
}

/** Play an ensemble for ``owner``: each track an instrument on its own channel with
 *  its pan and volume; events name their track (drums: part "drums"). */
export async function playTracks(owner: string, tracks: Track[], events: NoteEvent[]) {
  await play(owner, events, 'chords', tracks)
}

/** Sound one note on an instrument (clicking a note in a roll, or a seat). */
export async function playTrackNote(owner: string, track: Track, pitch: number, seconds = 0.8, velocity = 90) {
  await play(owner, [{ time: 0, duration: seconds, pitch, velocity, track: 0 }], 'chords', [track])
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
