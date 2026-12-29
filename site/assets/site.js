// Copy buttons, the platform tabs and the documentation search.
for (const b of document.querySelectorAll('[data-copy]')) b.onclick = async () => {
  const pre = [...b.parentElement.querySelectorAll('pre')].find(p => !p.hidden)
  try { await navigator.clipboard.writeText(pre.innerText.trim()); b.textContent = 'Copied' }
  catch { getSelection().selectAllChildren(pre); b.textContent = 'Press Ctrl+C' }
  setTimeout(() => b.textContent = 'Copy', 1600)
}
const tabs = [...document.querySelectorAll('[role=tab]')]
const pick = t => { for (const x of tabs) { const on = x === t; x.ariaSelected = String(on); x.tabIndex = on ? 0 : -1
  for (const id of x.getAttribute('aria-controls').split(' ')) document.getElementById(id).hidden = !on } }
for (const t of tabs) { t.onclick = () => pick(t)
  t.onkeydown = e => { if (/Arrow(Left|Right)/.test(e.key)) { const n = tabs[(tabs.indexOf(t) + 1) % tabs.length]; pick(n); n.focus() } } }
if (tabs.length && /Linux/.test(navigator.userAgent) && !/Android/.test(navigator.userAgent)) pick(tabs[1])

const menu = document.querySelector('.side details')
if (menu) { const narrow = matchMedia('(max-width:860px)'); const fit = () => menu.open = !narrow.matches; fit(); narrow.onchange = fit }
const box = document.getElementById('find'), hits = document.getElementById('hits')
if (box) {
  let index
  box.oninput = async () => {
    index ??= fetch('../assets/search.json').then(r => r.json())
    const words = box.value.toLowerCase().split(/\s+/).filter(Boolean), rows = await index
    hits.replaceChildren()
    if (!words.length) return
    const found = rows.map(r => { const head = `${r[1]} ${r[3]}`.toLowerCase(), all = `${head} ${r[4].toLowerCase()}`
      return words.every(w => all.includes(w)) ? [words.filter(w => head.includes(w)).length, r] : null }).filter(Boolean).sort((a, b) => b[0] - a[0]).slice(0, 12)
    if (!found.length) { hits.textContent = 'Nothing found.'; return }
    for (const [, [page, title, id, head]] of found) {
      const a = document.createElement('a'), b = document.createElement('b'), s = document.createElement('small')
      a.href = `${page}.html${id ? '#' + id : ''}`; b.textContent = head; s.textContent = title; a.append(b, s); hits.append(a)
    }
  }
  addEventListener('keydown', e => { if (e.key === '/' && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) { e.preventDefault(); if (menu) menu.open = true; box.focus() } })
}
