/* "Check the library" says which new units are live and which wait for
   approval (Wayfinder v215 / Ad Astra v227, same file in both apps). Units
   built from class material ship with no status and are live on arrival, so
   the old "— in the review queue" toast sent a parent looking in the wrong
   place. Pins, on a fresh install: the counts in the toast match the live and
   draft units that actually arrived, and a second check says nothing new. */
const { chromium } = require('playwright');
const PORT = process.argv[2] || 8427;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  const errs = []; p.on('pageerror', e => errs.push(String(e.message)));
  await p.goto(`http://localhost:${PORT}/index.html`, {waitUntil:'networkidle'});
  await p.evaluate(() => (typeof booted !== 'undefined' ? booted : null));
  const out = []; const ck = (n, ok, got) => out.push({n, ok: !!ok, got});
  const run = () => p.evaluate(async () => {
    const before = new Set(Object.keys(DATA.records));
    const btn = document.createElement('button'); document.body.appendChild(btn);
    const seen = [];
    const orig = window.toast; window.toast = m => { seen.push(m); return orig && orig(m); };
    try { await fetchLibrary(btn); } finally { window.toast = orig; }
    const fresh = Object.keys(DATA.records).filter(id => !before.has(id)).map(id => DATA.records[id]).filter(r => r && r.type === 'unit' && !r.deleted);
    return {msg: seen.join('|'), live: fresh.filter(liveUnit).length, draft: fresh.filter(u => !liveUnit(u)).length};
  });
  const r1 = await run();
  const m = r1.msg.match(/(\d+) new units? live now/), d = r1.msg.match(/(\d+) new units? in the review queue/);
  ck('the toast counts the live units that arrived', r1.live > 0 && m && +m[1] === r1.live, r1);
  ck('drafts are counted separately, and only when there are any',
     r1.draft ? (d && +d[1] === r1.draft) : !d, r1);
  ck('a live-only arrival never says "in the review queue" for live units',
     !/live now[^·]*review queue/.test(r1.msg), r1.msg);
  const r2 = await run();
  ck('a second check says the library is already in sync', /already in sync/.test(r2.msg), r2.msg);
  out.forEach(r => console.log((r.ok ? ' ok ' : 'FAIL ') + r.n + (r.ok ? '' : ' -> ' + JSON.stringify(r.got).slice(0, 300))));
  console.log(out.every(r => r.ok) ? 'ALL PASS' : 'FAILURES');
  console.log('page errors:', errs.length ? errs.slice(0, 10) : 'none');
  await b.close();
  if (!out.every(r => r.ok) || errs.length) process.exit(1);
})();
