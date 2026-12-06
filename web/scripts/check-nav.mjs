// just_fantastic: music theory and song explorer
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

// make check-nav: every node in the sidebar tree must be navigable. Starts the app
// on a fresh library, opens every branch, and clicks each node with a real mouse
// click (at a laptop and a full-screen window size), checking that the page
// changes to it and shows no error. Headless Chrome, a throwaway profile, the
// local app only. Exits 1 on any failure.
import { spawn } from 'node:child_process'
import { mkdtempSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
const PORT = Number(process.env.CHECK_PORT || 8796)
const BASE = `http://127.0.0.1:${PORT}`
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const work = mkdtempSync(join(tmpdir(), 'jf-check-nav-'))
const server = spawn('.venv/bin/python', ['-m', 'just_fantastic', 'serve', '--library', join(work, 'library'), '--port', String(PORT),
  '--no-browser', '--no-plugins'], { stdio: 'ignore' })
let failures = 0
try {
  for (let i = 0; i < 60; i++) { await sleep(250); try { if ((await fetch(BASE + '/api/nav')).ok) break } catch {} }
  for (const size of ['1440,900', '2560,1440']) failures += await check(size)
} finally {
  server.kill()
  rmSync(work, { recursive: true, force: true })
}
console.log(failures ? `check-nav: ${failures} failures` : 'check-nav: every node in the tree is navigable')
process.exit(failures ? 1 : 0)

async function check(size) {
  const profile = mkdtempSync(join(tmpdir(), 'jf-chrome-'))
  const chrome = spawn(CHROME, ['--headless=new', `--user-data-dir=${profile}`, '--no-first-run', '--no-default-browser-check',
    '--disable-extensions', '--disable-sync', '--remote-debugging-port=9336', `--window-size=${size}`, 'about:blank'])
  try {
    let targets
    for (let i = 0; i < 40 && !targets; i++) { await sleep(250); try { targets = await (await fetch('http://127.0.0.1:9336/json')).json() } catch {} }
    const ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl)
    await new Promise((r) => (ws.onopen = r))
    let id = 0; const pending = {}
    ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pending[d.id]) { pending[d.id](d); delete pending[d.id] } }
    const send = (method, params = {}) => new Promise((r) => { pending[++id] = r; ws.send(JSON.stringify({ id, method, params })) })
    const ev = async (e) => (await send('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true })).result.result.value

    const nav = await (await fetch(BASE + '/api/nav')).json()
    const library = await (await fetch(BASE + '/api/library')).json()
    const links = []
    const walk = (nodes, trail) => nodes.forEach((n) => {
      links.push({ to: n.to, trail: [...trail, n.title] })
      if (n.children) walk(n.children, [...trail, n.title])
    })
    nav.sections.forEach((s) => { links.push({ to: s.to, trail: [s.title] }); walk(s.children, [s.title]) })
    const libWalk = (cat, trail) => {
      cat.categories.forEach((c) => { links.push({ to: '/library/' + c.path, trail: [...trail, c.name] }); libWalk(c, [...trail, c.name]) })
      cat.songs.forEach((s) => links.push({ to: '/library/' + s.path, trail: [...trail, s.title] }))
    }
    links.push({ to: '/library', trail: ['Song Library'] })
    libWalk(library, ['Song Library'])

    await send('Page.navigate', { url: BASE + '/scales' }); await sleep(2500)
    await ev(`[...document.querySelectorAll('.tree-tools button')].find(b => b.textContent.includes('Expand'))?.click()`); await sleep(600)
    const bad = []
    for (const l of links) {
      if (!l.to) { bad.push(`${l.trail.join(' > ')}: no page`); continue }
      const want = decodeURIComponent(l.to)
      const pos = await ev(`(() => {
        const a = [...document.querySelectorAll('nav.tree a')].find(x => decodeURIComponent(new URL(x.href).pathname) === ${JSON.stringify(want)})
        if (!a) return null
        a.scrollIntoView({ block: 'center' })
        const r = a.getBoundingClientRect()
        const x = r.left + Math.min(30, r.width / 2), y = r.top + r.height / 2
        const top = document.elementFromPoint(x, y)
        return { x, y, covered: top && !a.contains(top) ? top.tagName : '' }
      })()`)
      if (!pos) { bad.push(`${l.trail.join(' > ')}: not in the sidebar`); continue }
      if (pos.covered) { bad.push(`${l.trail.join(' > ')}: covered by <${pos.covered}>`); continue }
      for (const type of ['mouseMoved', 'mousePressed', 'mouseReleased'])
        await send('Input.dispatchMouseEvent', { type, x: pos.x, y: pos.y, button: 'left', clickCount: 1 })
      const r = await ev(`(async () => {
        await new Promise(r => setTimeout(r, 400))
        const here = decodeURIComponent(location.pathname)
        if (here !== ${JSON.stringify(want)}) return 'went to ' + here
        const err = document.querySelector('.error')?.textContent?.trim()
        if (err) return 'error: ' + err
        if (document.body.textContent.includes('This section is on its way')) return 'a placeholder page'
        return 'ok'
      })()`)
      if (r !== 'ok') bad.push(`${l.trail.join(' > ')} (${l.to}): ${r}`)
    }
    console.log(`window ${size}: ${links.length} nodes, ${bad.length} not navigable`)
    bad.slice(0, 30).forEach((b) => console.log('  ' + b))
    ws.close()
    return bad.length
  } finally {
    chrome.kill()
    await sleep(300)
    rmSync(profile, { recursive: true, force: true })
  }
}
