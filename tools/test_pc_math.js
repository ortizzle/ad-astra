/* Pre-Comp Review · Practice Tests 1–3 (Algebra & Geometry II).

   These ship LIVE (no status) and carry prep + precomp, so they are seeded exactly as
   shipped and must reach her side through units() without an approval.

   Pins, by their reasoning rather than their current value:
     - classId 'algeo' (the v136 orphan trap); one "Pre-Comp Review" shelf of three parts.
     - Each is one sitting: round equals its question count; levels 8/8/8.
     - Answers use all four slots; no back-reference, positional reference, self-answering
       stem, or picture named but not attached.
     - Every topic family the study guide lists appears in every test.
     - Numeric and algebraic answers RE-DERIVED here, independently of the builder.
     - Every graph renders a real SVG with real extent and no overlapping labels.
     - A full quiz round and the whole deck on every test; a privacy and mark sweep.
   Usage: node tools/serve.js . 8413 &  node tools/test_pc_math.js 8413 */
const { chromium } = require('playwright');
const PORT = process.argv[2] || 8413;
const FILES = ['pc-math-1', 'pc-math-2', 'pc-math-3'];

/* Display string -> JS number or polynomial function, for independent re-derivation. */
const jsExpr = s => s.replace(/^[a-zA-Z]+\(x\)\s*=\s*|^y\s*=\s*/, '')
  .replace(/−/g, '-').replace(/√(\d+)/g, 'Math.sqrt($1)').replace(/½/g, '(1/2)')
  .replace(/π/g, '(Math.PI)').replace(/²/g, '**2').replace(/³/g, '**3').replace(/⁴/g, '**4')
  .replace(/(\d|\))\s*(?=[xy(M])/g, '$1*').replace(/(\d)\s*\(Math/g, '$1*(Math').replace(/x\s*\(/g, 'x*(')
  .replace(/\)\s*\(/g, ')*(').replace(/xy/g, 'x*y');
const val = s => Function('return ' + jsExpr(s))();
const poly = s => Function('x', 'y', 'return ' + jsExpr(s));
const samePoly = (s, f) => [-2.5, -1, 0.5, 1.7, 3].every(v => Math.abs(poly(s)(v, 0.7 * v - 1) - f(v, 0.7 * v - 1)) < 1e-6);

(async () => {
  const b = await chromium.launch({executablePath: process.env.CHROMIUM_PATH || '/opt/pw-browsers/chromium'});
  const p = await b.newPage({viewport: {width: 390, height: 844}, deviceScaleFactor: 1});
  const errs = []; p.on('pageerror', e => errs.push(String(e.message)));
  await p.goto(`http://localhost:${PORT}/index.html`, {waitUntil: 'networkidle'});
  await p.waitForFunction(() => typeof DATA !== 'undefined' && DATA && DATA.records, null, {timeout: 15000});
  await p.waitForTimeout(300);
  const out = [];
  const ck = (n, ok, got) => out.push({n, ok: !!ok, got});

  const seed = await p.evaluate(async files => {
    const ids = [], raw = [];
    for (const f of files) {
      const u = Object.values((await (await fetch(`./content/${f}.json`, {cache: 'no-store'})).json()).records)[0];
      raw.push({id: u.id, status: u.status, prep: u.prep, precomp: u.precomp, libv: u.libv, quarter: u.quarter,
                ua: u.updatedAt, round: u.round, n: u.questions.length, order: u.order, title: u.title});
      DATA.records[u.id] = u; ids.push(u.id);
    }
    saveLocal();
    return {ids, raw};
  }, FILES);
  const U = await p.evaluate(ids => ids.map(id => JSON.parse(JSON.stringify(DATA.records[id]))), seed.ids);
  ck('three Practice Tests seeded', seed.ids.length === 3, seed.ids);
  ck('they ship live: no status, prep + precomp, libv 1, quarter 2, updatedAt in the past, no order',
     seed.raw.every(r => r.status === undefined && r.prep === true && r.precomp === true && r.libv === 1 &&
                         r.quarter === 2 && r.ua < Date.now() && r.ua > Date.now() - 86400000 && r.order === undefined), seed.raw);
  ck('each is one sitting: round equals its question count (18–25)', seed.raw.every(r => r.round === r.n && r.n >= 18 && r.n <= 25), seed.raw);
  const live = await p.evaluate(ids => ids.map(id => units().some(u => u.id === id)), seed.ids);
  ck('all three reach her side through units()', live.every(Boolean), live);
  const cls = await p.evaluate(ids => ids.map(id => ({c: DATA.records[id].classId, known: !!CLASS_BY_ID[DATA.records[id].classId]})), seed.ids);
  ck('classId algeo, which the app recognises', cls.every(c => c.c === 'algeo' && c.known), cls);
  const shelf = await p.evaluate(() => {
    const sh = shelvesFor('algeo'), s = sh.shelves.find(x => x.name === 'Pre-Comp Review');
    return s ? (s.lessons || s.units).map(u => u.title) : null;
  });
  ck('one Pre-Comp Review shelf, Practice Test 1, 2, 3 in order',
     shelf && shelf.length === 3 && shelf.every((t, i) => t === 'Pre-Comp Review · Practice Test ' + (i + 1)), shelf);

  /* ---- structure and language */
  const bad = [];
  U.forEach(u => {
    const lv = {1: 0, 2: 0, 3: 0}; u.questions.forEach(q => lv[q.lv]++);
    if (!(lv[1] === 8 && lv[2] === 8 && lv[3] === 8)) bad.push(u.id + ': levels ' + JSON.stringify(lv));
    if (u.cards.length < 12 || u.cards.length > 30) bad.push(u.id + ': cards ' + u.cards.length);
    u.cards.forEach(c => { if (!/^\*\*/.test(c.def)) bad.push(u.id + '/' + c.id + ': def'); });
    u.questions.forEach(q => {
      if (q.opts.length !== 4 || new Set(q.opts).size !== 4) bad.push(u.id + '/' + q.id + ': options');
      if (!(q.ans >= 0 && q.ans <= 3)) bad.push(u.id + '/' + q.id + ': ans');
      if (q.kind === 'order' && q.ans !== 0) bad.push(u.id + '/' + q.id + ': order ans');
      if (q.steps.length < 3 || q.steps.length > 6) bad.push(u.id + '/' + q.id + ': steps');
      if (!/^\*\*/.test(q.ex.main)) bad.push(u.id + '/' + q.id + ': ex.main');
      const esc = q.opts[q.ans].replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      if (q.opts[q.ans].length > 1 && new RegExp('(^|[^0-9A-Za-z])' + esc + '($|[^0-9A-Za-z])').test(q.q)) bad.push(u.id + '/' + q.id + ': stem contains answer');
    });
  });
  ck('structure: 4 unique options, ans in range, 3–6 steps, bold leads, levels 8/8/8, no self-answering stem', bad.length === 0, bad);
  const slots = U.map(u => { const t = [0, 0, 0, 0]; u.questions.filter(q => q.kind !== 'order').forEach(q => t[q.ans]++); return t; });
  ck('answers use all four slots in every test', slots.every(t => t.every(n => n >= 4)), slots);
  const lang = [];
  const BACK = /^(the same|that same|for (that|the) same|using the same|in the same|with the same)\b/i;
  const BACK2 = /\b(that same|as (above|before)|in the previous|from the previous|the worksheet|study guide #|example \d|exercise \d)\b/i;
  const POS = /\b(all|none) of the above\b|\boptions? [a-d]\b|\b(first|second|third|fourth|last) (option|choice|answer)\b/i;
  U.forEach(u => u.questions.forEach(q => {
    if (BACK.test(q.q.trim()) || BACK2.test(q.q)) lang.push(u.id + '/' + q.id + ': back-reference');
    if (POS.test([q.q, ...q.opts, ...q.steps, q.ex.main].join(' '))) lang.push(u.id + '/' + q.id + ': positional');
    if (/\b(graphed|graph shown|marked point|is given by the table)\b/i.test(q.q) && !q.graph) lang.push(u.id + '/' + q.id + ': names a picture it lacks');
    if (/!/.test([q.q, q.hint, ...q.steps, q.ex.main, q.ex.tip].join(' '))) lang.push(u.id + '/' + q.id + ': exclamation');
  }));
  ck('no back-references, positional references, phantom pictures or exclamation marks', lang.length === 0, lang);

  /* ---- every Pre-Comp topic family in every test */
  const fam = {
    'A2 Topic 1 (functions, sequences, systems)': /range|domain|transform|translated|aₙ|arithmetic|system|piecewise|charges|rate of change|tickets|g\(x\)/i,
    'Geometry 1-7/1-8 (proofs)': /vertical angles|linear pair|indirect|contrapositive|proof/i,
    'Geometry 7 (similarity)': /dilat|similar|altitude|parallel to|shadow|mirror/i,
    'Geometry 8 (right triangles)': /hypotenuse|legs?|angle of elevation|ladder|right triangle|sin A|right △XYZ|right angle at Z/i,
    'A2 Topic 7 (trig functions)': /radian|coterminal|cos\(|sin x|cos x|arc|reference angle|csc|Ferris/i,
    'A2 Topic 8-1 (inverse trig)': /tan⁻¹|sin x \+|tan x \+|Solve 4 sin/i,
    'A2 Topic 3 (polynomials)': /x³|x⁴|x⁵|polynomial|binomial|zeros|roots|cubic/i};
  const cover = U.map(u => Object.entries(fam).map(([k, re]) => [k, u.questions.filter(q => re.test(q.q)).length]));
  ck('every topic family on the study guide appears in every test', cover.every(c => c.every(([, n]) => n >= 1)), cover);
  ck('no question tests Topic 2 or Topic 4 content (not on Pre-Comp)',
     U.every(u => u.questions.every(q => !/complex number|completing the square|discriminant|rational (expression|function)|asymptote/i.test(q.q))), '');

  /* ---- independent re-derivation */
  const R = {};
  U.forEach((u, i) => u.questions.forEach(q => { R[(i + 1) + ':' + q.q.slice(0, 40)] = q; }));
  const find = (t, re) => U[t - 1].questions.find(q => re.test(q.q));
  const right = q => q.opts[q.ans];
  const rd = [];
  const chk = (name, ok) => rd.push([name, !!ok]);
  const deg = d => d * Math.PI / 180;
  // Test 1
  { let lo = 1e9, hi = -1e9; for (let v = -3; v <= 5; v += 0.01) { const y = -Math.abs(v - 1) + 3; lo = Math.min(lo, y); hi = Math.max(hi, y); }
    chk('T1 range of −|x−1|+3 on [−3,5]', right(find(1, /−\|x − 1\| \+ 3/)) === `−${Math.round(-lo)} ≤ y ≤ ${Math.round(hi)}`); }
  { const q = find(1, /g is f reflected/); chk('T1 transformation', samePoly(right(q), v => -0.5 * (v - 3) ** 2 + 4) &&
      q.opts.filter(o => o !== right(q)).every(o => !samePoly(o, v => -0.5 * (v - 3) ** 2 + 4))); }
  { const f = v => v < -1 ? 2 * v + 5 : v <= 2 ? v * v - 3 : 7 - v; chk('T1 piecewise', +val(right(find(1, /f\(−1\) \+ f\(3\)/))) === f(-1) + f(3)); }
  { let s = 0; for (let k = 0; k < 20; k++) s += -4 + 3 * k; chk('T1 series sum', right(find(1, /first 20 terms/)) === String(s)); }
  { const q = find(1, /\|x − 2\| > ½x \+ 1/); const test = v => Math.abs(v - 2) > v / 2 + 1;
    chk('T1 inequality region', test(0) && !test(1) && !test(5.9) && test(6.1) && /x < 2\/3 or x > 6/.test(right(q))); }
  { const [X, Y] = right(find(1, /3x − 2y = 16/)).replace(/[()]/g, '').split(',').map(val); chk('T1 system', 3 * X - 2 * Y === 16 && X + 4 * Y === -4); }
  { const xv = (22 + 18) / 2; chk('T1 vertical angles', right(find(1, /\(5x − 18\)/)) === (5 * xv - 18) + '°'); }
  { chk('T1 dilation about C', right(find(1, /A\(−2, 6\)/)) === `(${1 + 3 * (-3)}, ${2 + 3 * 4})`.replace(/-/g, '−')); }
  { chk('T1 altitude geometric mean', +right(find(1, /AD = 4 and DB = 16/)) === Math.sqrt(64)); }
  { chk('T1 flagpole', parseFloat(right(find(1, /flagpole/))) === +(1.6 * 12 / 3).toFixed(1)); }
  { chk('T1 hypotenuse 9 & 40', parseInt(right(find(1, /legs 9 cm and 40 cm/))) === Math.hypot(9, 40)); }
  { chk('T1 building height', parseInt(right(find(1, /angle of elevation to the top is 35°/))) === Math.round(60 * Math.tan(deg(35)))); }
  { chk('T1 225° in radians', Math.abs(val(right(find(1, /225° in radians/)).replace('π', 'π/1')) - deg(225)) < 1e-9); }
  { chk('T1 cos 5π/6', Math.abs(val(right(find(1, /cos\(5π\/6\)/))) - Math.cos(5 * Math.PI / 6)) < 1e-9); }
  { const q = find(1, /4 sin x \+ 1 = 2 sin x \+ 2/); const xs = right(q).match(/\d*π\/\d+/g).map(val);
    chk('T1 trig equation roots', xs.length === 2 && xs.every(v => Math.abs(4 * Math.sin(v) + 1 - 2 * Math.sin(v) - 2) < 1e-9)); }
  { const f = v => v ** 4 - 3 * v ** 3 + 2 * v - 5; chk('T1 remainder', +val(right(find(1, /divided by x \+ 2/))) === f(-2)); }
  { // coefficient of x² in (2x − 3)⁴ by repeated multiplication
    let c = [1]; for (let k = 0; k < 4; k++) { const n = Array(c.length + 1).fill(0); c.forEach((a, i) => { n[i] += -3 * a; n[i + 1] += 2 * a; }); c = n; }
    chk('T1 binomial coefficient', +right(find(1, /coefficient of x²/)) === c[2]); }
  { const f = v => v ** 3 - 2 * v ** 2 - 5 * v + 6; const z = right(find(1, /has a zero at x = 1/)).split(' and ').map(val);
    chk('T1 other zeros', z.every(v => f(v) === 0)); }
  { chk('T1 sum of cubes', samePoly(right(find(1, /27x³ \+ 8/)), v => 27 * v ** 3 + 8)); }
  // Test 2
  { const f = n => val(right(find(2, /17, 11, 5, −1/)).replace('aₙ =', '').replace('n', '*' + n)); chk('T2 explicit formula', [1, 2, 3, 4].map(f).join() === '17,11,5,-1'); }
  { chk('T2 garage', right(find(2, /garage/)) === '$' + (4 + 2.5 * 3).toFixed(2)); }
  { const s = (3660 - 12 * 380) / (7 - 12); chk('T2 student tickets', +right(find(2, /theater sold 380/)) === s); }
  { const ok = v => -v * v + 4 >= v + 2; chk('T2 inequality', ok(-2) && ok(1) && ok(0) && !ok(-2.1) && !ok(1.1) && right(find(2, /−x² \+ 4 ≥/)) === '−2 ≤ x ≤ 1'); }
  { const xv = (180 - 6) / 6; chk('T2 linear pair', right(find(2, /linear pair/)) === (2 * xv - 6) + '°'); }
  { chk('T2 side-splitter', +right(find(2, /PS = 8, SQ = 6/)) === 12 * 6 / 8); }
  { chk('T2 leg geometric mean', +right(find(2, /AD = 5 and DB = 15/)) === Math.sqrt(5 * 20)); }
  { chk('T2 sin A', right(find(2, /BC = 7, AC = 24/)) === '7/25'); }
  { chk('T2 ladder angle', parseInt(right(find(2, /ladder/))) === Math.round(Math.asin(5.2 / 6) * 180 / Math.PI)); }
  { chk('T2 coterminal', (parseInt(right(find(2, /coterminal with −110/))) + 110) % 360 === 0); }
  { chk('T2 arc length', Math.abs(val(right(find(2, /radius 9 in/)).replace(' in.', '')) - 9 * deg(140)) < 1e-9); }
  { chk('T2 tan⁻¹(−√3)', Math.abs(val(right(find(2, /tan⁻¹\(−√3\)/))) - Math.atan(-Math.sqrt(3))) < 1e-9); }
  { chk('T2 product', samePoly(right(find(2, /\(2x − 3\)\(x² \+ 4x − 1\)/)), v => (2 * v - 3) * (v * v + 4 * v - 1))); }
  { const r = 3 * 8 - 5 * 4 + 2 + 7; chk('T2 synthetic division remainder', right(find(2, /Divide 3x³/)).endsWith('remainder ' + r)); }
  { chk('T2 cubic from zeros', samePoly(right(find(2, /crosses the x-axis at −1/)).replace('y = ', ''), v => (v + 1) * (v - 2) ** 2)); }
  // Test 3
  { const f = v => v * v - 3 * v; chk('T3 rate of change', +right(find(3, /average rate of change/)) === (f(4) - f(1)) / 3); }
  { let s = 0; for (let k = 0; k < 25; k++) s += 18 + 3 * k; chk('T3 seats', +right(find(3, /auditorium/)).replace(',', '') === s); }
  { const g = v => v * v - 4 * v + 1 - Math.abs(v - 2); const xs = right(find(3, /x² − 4x \+ 1 = \|x − 2\|/)).match(/−?\d+\.\d+/g).map(val);
    chk('T3 graph solutions', xs.length === 2 && xs.every(v => Math.abs(g(v)) < 0.02)); }
  { chk('T3 similar triangle side', +right(find(3, /sides 6, 9 and 12/)) === 12 * 10 / 6); }
  { chk('T3 mirror', parseFloat(right(find(3, /mirror lies/))) === 1.5 * 15 / 2.5); }
  { chk('T3 hypotenuse piece', +right(find(3, /altitude to the hypotenuse is 6/)) === 36 / 4); }
  { const [a, c, e] = right(find(3, /forms a right triangle/)).split(', ').map(Number); chk('T3 triple', a * a + c * c === e * e); }
  { chk('T3 YZ', +right(find(3, /XZ = 24/)) === +(24 * Math.tan(deg(32))).toFixed(1)); }
  { chk('T3 reference angle', Math.abs(val(right(find(3, /reference angle of 4π\/3/))) - Math.PI / 3) < 1e-9); }
  { const s = 5 / 13, c = Math.sqrt(1 - s * s); chk('T3 sec from csc', Math.abs(val(right(find(3, /csc θ = 13\/5/))) - 1 / c) < 1e-9); }
  { chk('T3 Ferris wheel', right(find(3, /Ferris/)) === `${20 + 25} m; ${2 * Math.PI / (Math.PI / 4)} min`); }
  { chk('T3 trig equation order', /3π\/4 or 7π\/4/.test(find(3, /3 tan x \+ 3 = 0/).opts[3]) &&
      [3 * Math.PI / 4, 7 * Math.PI / 4].every(v => Math.abs(3 * Math.tan(v) + 3) < 1e-9)); }
  { chk('T3 square of binomial', samePoly(right(find(3, /\(4x − 5y\)²/)), (v, w) => (4 * v - 5 * w) ** 2)); }
  { const f = v => v ** 3 + 2 * v * v - 5 * v - 6; chk('T3 factor theorem', f(-3) === 0 && /Yes/.test(right(find(3, /Is x \+ 3 a factor/)))); }
  { const d = right(find(3, /volume is 84/)).match(/\d+/g).map(Number); chk('T3 box', d[0] * d[1] * d[2] === 84 && d[1] === d[0] + 1 && d[2] === d[0] + 4); }
  { const z = right(find(3, /g\(x\) = f\(x − 3\)/)).match(/\d+/g).map(Number); chk('T3 shifted zeros', z.every(v => (v - 3) ** 3 - 4 * (v - 3) === 0)); }
  ck('numeric and algebraic answers re-derived independently (' + rd.length + ' checks)', rd.length >= 45 && rd.every(r => r[1]), rd.filter(r => !r[1]));

  /* ---- order questions stored in order */
  const ord = U.flatMap(u => u.questions.filter(q => q.kind === 'order').map(q => q.opts));
  ck('both order questions stored in order', ord.length === 2 && /^Assume x = 4/.test(ord[0][0]) && /So the assumption is false/.test(ord[0][3]) &&
     /^Isolate/.test(ord[1][0]) && /7π\/4/.test(ord[1][3]), ord);

  /* ---- pictures */
  const pics = await p.evaluate(ids => {
    const host = document.createElement('div');
    host.style.cssText = 'position:absolute;left:0;top:0;width:330px;background:#fff';
    document.body.appendChild(host);
    const res = []; let cardPics = 0, qPics = 0;
    const overlap = (a, b) => a.left < b.right - 0.5 && b.left < a.right - 0.5 && a.top < b.bottom - 0.5 && b.top < a.bottom - 0.5;
    ids.forEach(id => {
      const u = DATA.records[id];
      [...u.cards.map(c => ['card', c]), ...u.questions.map(q => ['q', q])].forEach(([kind, o]) => {
        if (!o.graph) return;
        if (kind === 'card') cardPics++; else qPics++;
        host.innerHTML = '';
        const node = graphNode(o.graph);
        const r = {at: id + '/' + o.id, ok: !!node};
        if (!node) { res.push(r); return; }
        host.appendChild(node);
        if (o.graph.table) { r.table = true; r.ok = node.querySelectorAll('tr').length >= 2; res.push(r); return; }
        const lines = [...node.querySelectorAll('polyline')];
        const parse = el => (el.getAttribute('points') || '').trim().split(/\s+/).map(s => s.split(',').map(Number));
        const allPts = lines.flatMap(parse);
        const xs = allPts.map(q => q[0]), ys = allPts.map(q => q[1]);
        r.w = Math.max(...xs) - Math.min(...xs); r.h = Math.max(...ys) - Math.min(...ys);
        const texts = [...node.querySelectorAll('text')].map(t => ({t: t.textContent, b: t.getBoundingClientRect()}));
        const hits = [];
        for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++) if (overlap(texts[i].b, texts[j].b)) hits.push(texts[i].t + ' × ' + texts[j].t);
        const svgB = node.querySelector('svg').getBoundingClientRect();
        r.outside = texts.filter(x => x.b.left < svgB.left - 1 || x.b.right > svgB.right + 1).map(x => x.t);
        r.overlaps = hits;
        r.ok = lines.length >= 1 && r.w > 40 && r.h > 25 && !hits.length && !r.outside.length;
        res.push(r);
      });
    });
    host.remove();
    return {res, cardPics, qPics};
  }, seed.ids);
  ck('cards and questions carry pictures', pics.cardPics >= 10 && pics.qPics >= 20, {cardPics: pics.cardPics, qPics: pics.qPics});
  ck('every picture renders: real SVG with real extent, tables with rows, no overlapping or escaping labels',
     pics.res.every(r => r.ok), pics.res.filter(r => !r.ok));

  /* ---- privacy and mark sweep (patterns only: the sweep names nobody) */
  const blob = JSON.stringify(U);
  const priv = [/\b(Mr|Mrs|Ms|Dr)\.\s+[A-Z]/, /@/, /\b[A-Za-z0-9_-]{28,}\b/, /\bshe (got|scored|missed)\b/i,
                /\b\d+\s*(out of|\/)\s*\d+\s*(points|pts|correct)\b/i, /\bscored\b/i, /\bName:/, /\bDepartment\b/];
  ck('privacy and mark sweep: no titled names, emails, Drive ids, scores or header lines', priv.every(re => !re.test(blob)),
     priv.filter(re => re.test(blob)).map(String));

  /* ---- deck and full round */
  const deck = await p.evaluate(async ids => {
    const res = [];
    for (const id of ids) {
      go('cards', {unitId: id, classId: 'algeo'});
      let steps = 0;
      while (cardState.unitId === id && steps++ < 60) {
        const k = [...document.querySelectorAll('button')].find(b => /Knew it/.test(b.textContent));
        if (!k) break; k.click(); await new Promise(r => setTimeout(r, 5));
      }
      res.push({id, steps});
    }
    return res;
  }, seed.ids);
  ck('every deck walks to the end', deck.every(r => r.steps >= 12 && r.steps < 60), deck);

  const quiz = await p.evaluate(async ids => {
    const res = [];
    for (const id of ids) {
      document.querySelectorAll('.modal-overlay').forEach(n => n.remove());
      go('quiz', {unitId: id, classId: 'algeo'});
      let guard = 0, asked = 0, sawGraph = false;
      while (view === 'quiz' && guard++ < 120) {
        if (document.querySelector('#screen .graph-wrap svg, #screen .gtable')) sawGraph = true;
        const q = quizState && DATA.records[id].questions[quizState.order[quizState.i]];
        if (q && q.kind === 'order' && quizState.answered === null) {
          /* tap the unpicked tiles until all four are placed, then lock it in */
          for (let k = 0; k < 4; k++) {
            const t = [...document.querySelectorAll('#screen .opt')].find(b => !b.classList.contains('picked'));
            if (t) { t.click(); await new Promise(r => setTimeout(r, 5)); }
          }
          const lock = [...document.querySelectorAll('#screen button')].find(b => /Lock it in/.test(b.textContent));
          if (lock) { lock.click(); asked++; await new Promise(r => setTimeout(r, 10)); }
        } else {
          const opts = [...document.querySelectorAll('#screen .opt:not([disabled])')];
          if (opts.length && quizState.answered === null) { opts[0].click(); asked++; await new Promise(r => setTimeout(r, 10)); }
        }
        const next = document.querySelector('#screen .btn-primary, #screen .explain .go-on');
        if (next && quizState && quizState.answered !== null) next.click();
        await new Promise(r => setTimeout(r, 10));
      }
      const lg = all('log').filter(l => l.unitId === id).sort((a, b) => (b.updatedAt || 0) - (a.updatedAt || 0))[0];
      res.push({id, asked, logged: !!lg, total: lg && lg.total, sawGraph});
    }
    return res;
  }, seed.ids);
  ck('a full round plays and logs on every test, with a graph met on the way', quiz.every(r => r.logged && r.sawGraph && r.asked === 24 && r.total === 24), quiz);

  out.forEach(r => console.log((r.ok ? ' ok ' : 'FAIL ') + r.n + (r.ok ? '' : ' -> ' + JSON.stringify(r.got).slice(0, 900))));
  console.log(out.every(r => r.ok) ? 'ALL PASS' : 'FAILURES');
  console.log('page errors:', errs.length ? errs.slice(0, 10) : 'none');
  await b.close();
  if (!out.every(r => r.ok) || errs.length) process.exit(1);
})();
