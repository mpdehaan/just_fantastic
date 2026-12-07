// just_fantastic: music theory and song explorer
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

// The score roll's data: arrangements as the server gives them (arranging.arrangement_json),
// the Arrangement pages, and playing one. What's on screen travels as a small spec
// (an arrangement, a Try this, the workshop's instruments and octaves, what's muted);
// the notes it plays are worked out on the server (/api/ensemble/events).
import { postJSON } from '../../api'
import { playTracks, type NoteEvent, type Track } from '../../audio/engine'

export interface Instrument { id: string; name: string; short: string; family: string; familyName: string; color: string
  program: number; low: number; high: number; comfy: [number, number]; transpose: number; note: string }
export interface EnsemblePart { index: number; name: string; role: string; volume: number; instrument: Instrument; pan: number
  color: string; notes: [number, number, number, number][] }
export interface Seat { label: string; x: number; y: number; w: number; family: string; color: string; match: string[] }
export interface Stage { id: string; title: string; seats: Seat[] }
export interface EnsembleTry { name: string; text: string }
export interface Ensemble {
  id: string; name: string; summary: string; credit: string; bpm: number; beatsPerBar: number; beatUnit: number; lead: number
  beats: number; bars: number
  drums: string; layout: string; parts: EnsemblePart[]; layers: { label: string; parts: string[] }[]; tries: EnsembleTry[]
  sections: { name: string; bar: number; bars: number; text: string }[]; chords: [number, number, string][]
  problems: string[]; strained: string[]; stage?: Stage; zoom?: Zoom | null
}
export interface ZoomCell { step: number; len: number; velocity: number; pitch?: string; ids?: string[]; pitches?: number[]; names?: string[] }
export interface ZoomRow { name: string; kind: 'drum' | 'part'; color: string; cells: ZoomCell[]; lo?: number; hi?: number }
export interface Zoom { lead: number; unit: number; bar: number; bars: number; steps: number; perBeat: number; beatsPerBar: number; start: number
  rows: ZoomRow[]; together: number[]; summary: string; against: string; counted: string; counting: string[] }
export interface Spec { id: string; try?: number | null; instruments?: Record<string, string>; octaves?: Record<string, number>
  muted?: string[]; bpm?: number | null }
export interface ArrangeExample { label: string; arrangement: string; note: string }
export interface ArrangePage {
  id: string; chapter: string; chapterTitle: string; color: string; title: string; summary: string; body: string[]; listen: string[]
  research: string[]; kinds: { name: string; text: string }[]; kind: string; note: string; examples: ArrangeExample[]
  page: number; total: number; label: string; pdf: string; section: string; prev: string | null; next: string | null
  prevTitle: string | null; nextTitle: string | null
}
export interface ArrangeContents {
  title: string; heading: string; intro: string; total: number; colors: Record<string, string>; pdf: string; section: string
  demo: { id: string; title: string; heading: string }
  chapters: { key: string; title: string; blurb: string; pages: { id: string; title: string; summary: string; page: number }[] }[]
}
export interface WorkshopChoices { prefix: string; tunes: { id: string; title: string; credit: string }[]; bands: { id: string; title: string; text: string }[]
  instruments: Instrument[] }

export function fetchEnsemble(spec: Spec): Promise<Ensemble> {
  return postJSON<Ensemble>('/api/ensemble/arrangement', spec)
}

/** Play what's on screen for ``owner`` (from ``from`` seconds in); returns its length in seconds. */
export async function playEnsemble(owner: string, spec: Spec, loops = 1, from = 0): Promise<number> {
  const r = await postJSON<{ tracks: Track[]; events: NoteEvent[]; seconds: number }>('/api/ensemble/events', { ...spec, loops })
  const events = from > 0 ? r.events.filter((e) => e.time >= from - 1e-6).map((e) => ({ ...e, time: e.time - from })) : r.events
  await playTracks(owner, r.tracks, events)
  return r.seconds
}

/** Play only the bars ``from``..``to`` (in beats) of what's on screen, ``times`` over;
 *  returns the length of one time through, in seconds. */
export async function playEnsembleBars(owner: string, spec: Spec, bpm: number, from: number, to: number, times = 4,
  lead = 0, unit = 1): Promise<number> {
  const r = await postJSON<{ tracks: Track[]; events: NoteEvent[]; seconds: number }>('/api/ensemble/events', { ...spec, loops: 1 })
  const spb = (60 / bpm) * unit, t0 = (from - lead) * spb, len = (to - from) * spb
  const inside = r.events.filter((e) => e.time >= t0 - 1e-6 && e.time < t0 + len - 1e-6)
  const events: NoteEvent[] = []
  for (let k = 0; k < times; k++) for (const e of inside) events.push({ ...e, time: e.time - t0 + k * len })
  await playTracks(owner, r.tracks, events)
  return len
}

/** Open what's on screen as a PDF. */
export function printEnsemble(spec: Spec, title: string) {
  window.open(`/api/print/ensemble?spec=${encodeURIComponent(JSON.stringify(spec))}&title=${encodeURIComponent(title)}`, '_blank')
}

const NAMES = ['C', 'C♯', 'D', 'E♭', 'E', 'F', 'F♯', 'G', 'A♭', 'A', 'B♭', 'B']
export function pitchName(p: number): string { return `${NAMES[p % 12]}${Math.floor(p / 12) - 1}` }
