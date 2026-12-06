// just_fantastic: music theory and song explorer
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

// Shapes of what /api/library returns.
export interface SongSummary {
  path: string; kind: 'song'; title: string; artist: string; key: string; bpm: number | null
  beats: number; seconds: number; imported: string; source: string; favorite: boolean
}
export interface CategoryNode {
  path: string; kind: 'category'; name: string; categories: CategoryNode[]; songs: SongSummary[]; songCount: number
}
export interface TrailStep { path: string; name: string }
export type LibraryItem = (CategoryNode | SongSummary) & { trail: TrailStep[] }
export interface PluginInfo { name: string; builtIn: boolean; questions: unknown[] }

export interface ViewNote {
  id: string; start: number; duration: number; pitch: number; name: string; lane: number
  degree: number | null; t: number; dur: number; velocity: number
}
export interface ViewChord {
  id: string; start: number; duration: number; name: string; label: string; roman: string
  pitches: number[]; names: string[]; degree: number | null; t: number; dur: number; velocity: number
}
export interface ViewRow {
  start: number; end: number; bars: { start: number; beats: number }[]; barNumber: number; lo: number; hi: number
  lanes: { lane: number; letter: string; degree: number }[]; key: { tonic: string; scale: string }
}
export interface SongView {
  title: string; artist: string; tempo: string; estimated: boolean; key: { tonic: string; scale: string }
  keys: { beat: number; tonic: string; scale: string }[]; sections: { beat: number; name: string }[]
  tempos: { beat: number; bpm: number }[]; rows: ViewRow[]; melody: ViewNote[]; chords: ViewChord[]
  uniqueChords: Omit<ViewChord, 'id' | 'start' | 'duration' | 't' | 'dur' | 'velocity'>[]
  length: number; summary: SongSummary; trail: TrailStep[]
}

export function libraryLink(path: string): string {
  return '/library' + (path ? '/' + path.split('/').map(encodeURIComponent).join('/') : '')
}

export function clock(seconds: number): string {
  const s = Math.round(seconds)
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`
}

/** The notes of a song for the player: melody and chords, each lighting its drawn note. */
export function songEvents(view: SongView) {
  return [
    ...view.chords.flatMap((c) => c.pitches.map((pitch) => ({ time: c.t, duration: c.dur, pitch, velocity: Math.min(c.velocity, 62),
      id: c.id, part: 'chords' as const }))),
    ...view.melody.map((n) => ({ time: n.t, duration: n.dur, pitch: n.pitch, velocity: Math.max(n.velocity, 84), id: n.id,
      part: 'melody' as const })),
  ]
}

// ---- the learn packet, for the song page's views (/api/library/song/learn)

export interface ScaleKeys { tonic: string; scale: string; notes: { pitch: number; name: string; degree: number | null }[] }
export interface LearnChord { label: string; roman: string; name: string; key: string; pitches: number[]; names: string[] }
export interface StripChord extends LearnChord { fills: Record<string, string>; change: boolean }
export interface LearnPage {
  label: string; first: boolean; keys: ScaleKeys[]; rows: ViewRow[]; start: number; end: number
  strip: StripChord[]; stripKind: 'chords' | 'changes'
}
export interface ChartChord extends LearnChord { notes: string }
export interface ChangeItem {
  from: LearnChord; to: LearnChord; times: number; lo: number; hi: number; stay: number[]
  fromFills: Record<string, string>; toFills: Record<string, string>; kept: string; moves: string
}
export interface SequenceBlock extends LearnChord {
  start: number; end: number; continued: boolean; fill: string; dark: boolean; playStart: number; playEnd: number
}
export interface SequenceLine {
  name: string; bars: { number: number; start: number; end: number; empty: boolean }[]
  blocks: SequenceBlock[]; repeats: { from: number; to: number; times: number }[]; keys: (ScaleKeys & { beat: number })[]
}
export interface KeyChord { roman: string; label: string; names: string[]; pitches: number[]; count: number; fills: Record<string, string> }
export interface ScaleView extends ScaleKeys { triads: KeyChord[]; borrowed: KeyChord[] }
export interface LearnData {
  simple: boolean; printed: SongView; pages: LearnPage[]
  chart: { lo: number; hi: number; showKey: boolean; chords: ChartChord[] }
  changes: ChangeItem[]; sequence: { lines: SequenceLine[]; estimated: boolean } | null; scales: ScaleView[]
}

/** Seconds from the start of a song to ``beat``, through its tempo changes. */
export function secondsAt(tempos: { beat: number; bpm: number }[], beat: number): number {
  let t = 0
  for (let i = 0; i < tempos.length; i++) {
    const next = tempos[i + 1]
    if (!next || next.beat >= beat) return t + (beat - tempos[i].beat) * 60 / tempos[i].bpm
    t += (next.beat - tempos[i].beat) * 60 / tempos[i].bpm
  }
  return beat * 0.5
}

/** A keyboard's fills from the server's {pitch: color} (keys arrive as strings). */
export function fillsOf(fills: Record<string, string>): Record<number, string> {
  return Object.fromEntries(Object.entries(fills).map(([p, c]) => [Number(p), c]))
}
