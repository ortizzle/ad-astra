/* Topic 7 — Trigonometric Functions (7-1 Angles and the Unit Circle, 7-2 Evaluating
   Trigonometric Functions, 7-3 Graphing Sine and Cosine Functions).

   These three ship LIVE (Chris, 12/2): no `status`, so they are seeded exactly as
   shipped and must reach her side through units() without an approval.

   Pins, by their reasoning rather than their current value:
     - classId is 'algeo' (the v136 orphan trap); the shelf is Topic 7, 7-1..7-3, beside
       Topics 1–4, with no `order` and nothing loose.
     - Answers use all four slots (the v181 _balance bug); no back-reference, no
       positional reference, no "graph shown" without a graph.
     - The unit is VISUAL: most cards carry a graph or table; every graph renders a real
       SVG, unit circles as a closed round loop, trig curves with real vertical extent,
       π-labelled ticks where xpi is set, and NO two text labels overlapping.
     - Each lesson's central trap, asserted by its teaching.
     - A full quiz round and the whole deck on every lesson.
   Usage: node tools/serve.js . 8416 &  node tools/test_alg_topic7.js 8416 */
const { chromium } = require('playwright');
const PORT = process.argv[2] || 8416;
const SHOTS = process.argv[3] || '/tmp/claude-0/-home-user/15393348-57b1-5159-b8d4-023cb11b7c52/scratchpad/t7';
const FILES = ['alg-topic7-01', 'alg-topic7-02', 'alg-topic7-03'];
const NEIGHBOURS = ['alg-topic1-01','alg-topic1-02','alg-topic1-03','alg-topic1-04',
  'alg-topic2-01','alg-topic2-02','alg-topic2-03','alg-topic2-04','alg-topic2-05','alg-topic2-06','alg-topic2-07',
  'alg-topic3-01','alg-topic3-02','alg-topic3-03','alg-topic3-04','alg-topic3-05','alg-topic3-06','alg-topic3-07',
  'alg-topic4-01','alg-topic4-02','alg-topic4-03','alg-topic4-04','alg-topic4-05'];

(async () => {
  const b = await chromium.launch({executablePath: process.env.CHROMIUM_PATH || '/opt/pw-browsers/chromium'});
  const p = await b.newPage({viewport:{width:390,height:844}, deviceScaleFactor:1});
  const errs = []; p.on('pageerror', e => errs.push(String(e.message)));
  await p.goto(`http://localhost:${PORT}/index.html`, {waitUntil:'networkidle'});
  await p.waitForFunction(() => typeof DATA !== 'undefined' && DATA && DATA.records, null, {timeout: 15000});
  await p.waitForTimeout(300);
  const out = [];
  const ck = (n, ok, got) => out.push({n, ok: !!ok, got});

  /* Seeded EXACTLY as shipped — no status forced — so "ships live" is tested, not assumed. */
  const seed = await p.evaluate(async files => {
    const ids = [], raw = [];
    for (const f of files) {
      const u = Object.values((await (await fetch(`./content/${f}.json`, {cache:'no-store'})).json()).records)[0];
      raw.push({id: u.id, status: u.status, libv: u.libv, quarter: u.quarter, ua: u.updatedAt, order: u.order, prep: u.prep});
      DATA.records[u.id] = u; ids.push(u.id);
    }
    saveLocal();
    return {ids, raw};
  }, FILES);
  ck('all 3 Topic 7 units seeded', seed.ids.length === 3, seed.ids);
  ck('they ship live: no status, libv ≥ 1, quarter 2, updatedAt in the past, no order or prep',
     seed.raw.every(r => r.status === undefined && r.libv >= 1 && r.quarter === 2 && r.ua < Date.now() &&
                         r.order === undefined && !r.prep), seed.raw);
  const live = await p.evaluate(ids => ids.map(id => units().some(u => u.id === id)), seed.ids);
  ck('all three reach her side through units() without approval', live.every(Boolean), live);

  const neighbours = await p.evaluate(async files => {
    let n = 0;
    for (const f of files) {
      try {
        const u = Object.values((await (await fetch(`./content/${f}.json`, {cache:'no-store'})).json()).records)[0];
        u.status = 'approved'; u.updatedAt = Date.now() - 2000; DATA.records[u.id] = u; n++;
      } catch (e) {}
    }
    saveLocal(); return n;
  }, NEIGHBOURS);
  ck('Topics 1–4 seeded alongside', neighbours >= 22, neighbours);

  const cls = await p.evaluate(ids => ids.map(id => ({id, c: DATA.records[id].classId, known: !!CLASS_BY_ID[DATA.records[id].classId]})), seed.ids);
  ck('every unit carries classId algeo, which the app recognises', cls.every(c => c.c === 'algeo' && c.known), cls);

  const struct = await p.evaluate(ids => {
    const bad = [], counts = [];
    ids.forEach(id => {
      const u = DATA.records[id];
      const lv = {1:0,2:0,3:0}; u.questions.forEach(q => lv[q.lv]++);
      counts.push({id, cards: u.cards.length, q: u.questions.length, lv});
      if (u.cards.length < 12 || u.cards.length > 14) bad.push(id + ': cards ' + u.cards.length);
      if (u.questions.length < 20) bad.push(id + ': questions ' + u.questions.length);
      u.cards.forEach(c => { if (!/^\*\*/.test(c.def)) bad.push(id + '/' + c.id + ': def not bold-first'); });
      u.questions.forEach(q => {
        if (q.opts.length !== 4 || new Set(q.opts).size !== 4) bad.push(id + '/' + q.id + ': options');
        if (!(q.ans >= 0 && q.ans <= 3)) bad.push(id + '/' + q.id + ': ans');
        if (q.steps.length < 3 || q.steps.length > 6) bad.push(id + '/' + q.id + ': steps');
        if (!/^\*\*/.test(q.ex.main)) bad.push(id + '/' + q.id + ': ex.main');
        /* A stem may never contain its own answer. */
        const esc = q.opts[q.ans].replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
        if (q.opts[q.ans].length > 1 && new RegExp('(^|[^0-9A-Za-z])' + esc + '($|[^0-9A-Za-z])').test(q.q))
          bad.push(id + '/' + q.id + ': stem contains answer');
      });
    });
    return {bad, counts};
  }, seed.ids);
  ck('structure: 12–14 cards, 20+ questions, 4 unique options, bold leads, no self-answering stem',
     struct.bad.length === 0, struct);
  ck('all three levels at least 6 deep on every lesson', struct.counts.every(c => c.lv[1] >= 6 && c.lv[2] >= 6 && c.lv[3] >= 6), struct.counts);

  const slots = await p.evaluate(ids => { const t = [0,0,0,0];
    ids.forEach(id => DATA.records[id].questions.forEach(q => t[q.ans]++)); return t; }, seed.ids);
  ck('answers use all four slots', slots.every(n => n >= 10), slots);

  const lang = await p.evaluate(ids => {
    const bad = [];
    const BACK = /^(the same|that same|for (that|the) same|using the same|in the same|with the same)\b/i;
    const BACK2 = /\b(that same|as (above|before)|in the previous|from the previous|the textbook|the worksheet|example \d)\b/i;
    const POS = /\b(all|none) of the above\b|\boptions? [a-d]\b|\b(first|second|third|last) (option|choice|answer)\b/i;
    ids.forEach(id => DATA.records[id].questions.forEach(q => {
      if (BACK.test(q.q.trim()) || BACK2.test(q.q)) bad.push(id + '/' + q.id + ': back-reference');
      if (POS.test([q.q, ...q.opts, ...q.steps, q.ex.main].join(' '))) bad.push(id + '/' + q.id + ': positional');
      if (/\b(graph|graphed|marked point|table shows)\b/i.test(q.q) && !q.graph) bad.push(id + '/' + q.id + ': names a picture it lacks');
    }));
    return bad;
  }, seed.ids);
  ck('no back-references, no positional references, no phantom pictures', lang.length === 0, lang);

  const shelf = await p.evaluate(() => {
    const sh = shelvesFor('algeo');
    const t7 = sh.shelves.find(s => /^Topic 7/.test(s.name));
    return {names: sh.shelves.map(s => s.name), t7: t7 ? (t7.lessons || t7.units).map(u => u.title) : null,
            loose: sh.loose.map(u => u.title)};
  });
  ck('Topic 7 is its own shelf beside Topics 1–4',
     ['1','2','3','4','7'].every(n => shelf.names.some(s => new RegExp('^Topic ' + n + '$').test(s))), shelf.names);
  ck('the shelf runs 7-1, 7-2, 7-3 in numbered form, nothing loose',
     shelf.t7 && shelf.t7.length === 3 && shelf.t7.every((t, i) => t.startsWith('Topic 7 · 7-' + (i + 1) + ' ')) &&
     !shelf.loose.some(t => /Topic 7/.test(t)), shelf);

  /* ---- the pictures */
  const pics = await p.evaluate(ids => {
    const host = document.createElement('div');
    host.style.cssText = 'position:absolute;left:0;top:0;width:330px;background:#fff';
    document.body.appendChild(host);
    const res = [];
    let cards = 0, cardPics = 0, qPics = 0, tables = 0;
    const overlap = (a, b) => a.left < b.right - 0.5 && b.left < a.right - 0.5 && a.top < b.bottom - 0.5 && b.top < a.bottom - 0.5;
    ids.forEach(id => {
      const u = DATA.records[id];
      cards += u.cards.length;
      [...u.cards.map(c => ['card', c]), ...u.questions.map(q => ['q', q])].forEach(([kind, o]) => {
        if (!o.graph) return;
        if (kind === 'card') cardPics++; else qPics++;
        host.innerHTML = '';
        const node = graphNode(o.graph);
        const r = {at: id + '/' + o.id, ok: !!node};
        if (!node) { res.push(r); return; }
        host.appendChild(node);
        if (o.graph.table) {
          tables++;
          r.table = true;
          r.rows = node.querySelectorAll('tr').length;
          r.ok = r.rows >= 2 && node.querySelectorAll('td,th').length >= 4;
          res.push(r); return;
        }
        const lines = [...node.querySelectorAll('polyline')];
        const parse = el => (el.getAttribute('points') || '').trim().split(/\s+/).map(s => s.split(',').map(Number));
        r.polylines = lines.length;
        r.hasSvg = !!node.querySelector('svg');
        const types = (o.graph.series || []).map(s => s.type);
        if (types.includes('circle')) {
          r.closedCircle = lines.some(l => { const ps = parse(l); if (ps.length < 100) return false;
            const [a, z] = [ps[0], ps[ps.length - 1]];
            const xs = ps.map(q => q[0]), ys = ps.map(q => q[1]);
            const w = Math.max(...xs) - Math.min(...xs), h = Math.max(...ys) - Math.min(...ys);
            return Math.hypot(a[0] - z[0], a[1] - z[1]) < 0.5 && Math.abs(w / h - 1) < 0.04; });
        }
        if (types.includes('trig')) {
          r.trigSpread = Math.max(...lines.map(l => { const ys = parse(l).map(q => q[1]);
            return ys.length > 100 ? Math.max(...ys) - Math.min(...ys) : 0; }));
        }
        const texts = [...node.querySelectorAll('text')];
        if (o.graph.xpi) r.piTicks = texts.some(t => /π/.test(t.textContent));
        const boxes = texts.map(t => ({t: t.textContent, b: t.getBoundingClientRect()}));
        const hits = [];
        for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++)
          if (overlap(boxes[i].b, boxes[j].b)) hits.push(boxes[i].t + ' × ' + boxes[j].t);
        const svgB = node.querySelector('svg').getBoundingClientRect();
        const outside = boxes.filter(x => x.b.left < svgB.left - 1 || x.b.right > svgB.right + 1).map(x => x.t);
        r.overlaps = hits; r.outside = outside;
        r.ok = r.hasSvg && r.polylines >= 1 && hits.length === 0 && outside.length === 0 &&
               (r.closedCircle !== false) && (r.trigSpread === undefined || r.trigSpread > 40) &&
               (r.piTicks !== false);
        res.push(r);
      });
    });
    host.remove();
    return {res, cards, cardPics, qPics, tables};
  }, seed.ids);
  ck('most cards carry a picture (graph or table)', pics.cardPics >= 30, {cardPics: pics.cardPics, of: pics.cards});
  ck('questions carry pictures to READ in every lesson', pics.qPics >= 12 &&
     seed.ids.every(id => pics.res.some(r => r.at.startsWith(id + '/q'))), pics.qPics);
  ck('tables render with rows and cells', pics.tables >= 8 && pics.res.filter(r => r.table).every(r => r.ok),
     pics.res.filter(r => r.table && !r.ok));
  ck('every unit circle draws as one closed, round loop',
     pics.res.filter(r => r.closedCircle !== undefined).length >= 20 && pics.res.every(r => r.closedCircle !== false),
     pics.res.filter(r => r.closedCircle === false).map(r => r.at));
  ck('every trig curve renders with real vertical extent',
     pics.res.filter(r => r.trigSpread !== undefined).length >= 15 && pics.res.every(r => r.trigSpread === undefined || r.trigSpread > 40),
     pics.res.filter(r => r.trigSpread !== undefined && r.trigSpread <= 40));
  ck('xpi graphs label their ticks in π', pics.res.every(r => r.piTicks !== false),
     pics.res.filter(r => r.piTicks === false).map(r => r.at));
  ck('no two text labels overlap and none leaves the frame, on any graph',
     pics.res.every(r => !r.overlaps || (r.overlaps.length === 0 && r.outside.length === 0)),
     pics.res.filter(r => r.overlaps && (r.overlaps.length || r.outside.length)).map(r => ({at: r.at, o: r.overlaps, out: r.outside})));
  ck('every picture renders', pics.res.every(r => r.ok), pics.res.filter(r => !r.ok));

  /* ---- each lesson's central trap, by its teaching */
  const teach = await p.evaluate(() => {
    const U = id => DATA.records[id], right = q => q.opts[q.ans];
    const t1 = U('unit-alg-t7-01'), t2 = U('unit-alg-t7-02'), t3 = U('unit-alg-t7-03');
    return {
      convertWay:   t1.questions.some(q => /π\/180/.test(q.q) && /180\/π/.test(right(q))),
      arcNeedsRad:  t1.questions.some(q => /105°/.test(q.q) && /21π\/2/.test(right(q)) && q.opts.some(o => /1,890/.test(o))),
      clockwiseNeg: t1.questions.some(q => /minute hand/.test(q.q) && /^−/.test(right(q))),
      refToXAxis:   t2.questions.some(q => /158°/.test(q.q) && right(q) === '22°' && q.opts.includes('68°')),
      signFromQuad: t2.questions.some(q => /Quadrant III/.test(q.q) && /sin θ = −7\/25/.test(q.q) && right(q) === '−24/25'),
      secPairsCos:  t2.questions.some(q => /secant/i.test(q.q) && right(q) === 'cos θ'),
      radianMode:   t2.questions.some(q => /sin 2θ/.test(q.q) && q.opts.some(o => /−15/.test(o))),
      periodDivide: t3.questions.some(q => /12π/.test(q.q) && right(q) === 'π/3'),
      bUnderOne:    t3.questions.some(q => /x\/4/.test(q.q) && /^Stretched/.test(right(q)) && /8π/.test(right(q))),
      negAPattern:  t3.questions.some(q => /−3 sin 2x/.test(q.q) && /\(π\/4, −3\)/.test(right(q))),
      bookSlips:    /period is increased/.test(t3.parentNote.text) && /295°/.test(t2.parentNote.text)
    };
  });
  Object.entries(teach).forEach(([k, v]) => ck('teaches: ' + k, v, teach));

  /* ---- every deck walks to the end, and a full round on every lesson */
  const deck = await p.evaluate(async ids => {
    const res = [];
    for (const id of ids) {
      go('cards', {unitId:id, classId:'algeo'});
      let steps = 0;
      while (cardState.unitId === id && steps++ < 80) {
        const k = [...document.querySelectorAll('button')].find(b => /Knew it/.test(b.textContent));
        if (!k) break; k.click(); await new Promise(r => setTimeout(r, 5));
      }
      res.push({id, steps});
    }
    return res;
  }, seed.ids);
  ck('every deck completes cleanly', deck.every(r => r.steps > 10 && r.steps < 80), deck);

  const quiz = await p.evaluate(async ids => {
    const res = [];
    for (const id of ids) {
      go('quiz', {unitId:id, classId:'algeo'});
      let guard = 0, sawGraph = false;
      while (view === 'quiz' && guard++ < 30) {
        if (document.querySelector('#screen .graph-wrap svg, #screen .gtable')) sawGraph = true;
        const opts = [...document.querySelectorAll('#screen .opt')];
        if (!opts.length) break;
        opts[0].click(); await new Promise(r => setTimeout(r, 12));
        const next = document.querySelector('#screen .btn-primary, #screen .explain .go-on');
        if (next) next.click(); await new Promise(r => setTimeout(r, 12));
      }
      res.push({id, logged: all('log').some(l => l.unitId === id), sawGraph});
    }
    return res;
  }, seed.ids);
  ck('a full quiz round on every lesson completes and logs', quiz.every(r => r.logged), quiz);

  /* ---- screenshots, to LOOK at: a unit-circle flashcard (back) and a sine-graph question */
  try {
    await p.evaluate(() => {
      document.querySelectorAll('.modal-overlay').forEach(n => n.remove());
      const id = 'unit-alg-t7-02', u = DATA.records[id];
      const ci = u.cards.findIndex(c => /π\/6 point/.test(c.term));
      go('cards', {unitId:id, classId:'algeo'});
      cardState.order = [ci, ...cardState.order.filter(i => i !== ci)]; cardState.i = 0; render();
    });
    await p.waitForTimeout(400);
    await p.screenshot({path: SHOTS + '/t7_card_front.png', fullPage: true});
    await p.evaluate(() => document.querySelector('.flip').click()); await p.waitForTimeout(900);
    await p.screenshot({path: SHOTS + '/t7_card_back.png', fullPage: true});
    await p.evaluate(() => {
      const id = 'unit-alg-t7-03', u = DATA.records[id];
      const qi = u.questions.findIndex(q => /Which equation matches the graph/.test(q.q));
      go('quiz', {unitId:id, classId:'algeo'});
      quizState.order = [qi, ...quizState.order.filter(i => i !== qi)]; quizState.i = 0; render();
    });
    await p.waitForTimeout(400);
    await p.screenshot({path: SHOTS + '/t7_sine_question.png', fullPage: true});
    await p.evaluate(() => {
      const id = 'unit-alg-t7-01', u = DATA.records[id];
      const qi = u.questions.findIndex(q => /marked point P/.test(q.q));
      go('quiz', {unitId:id, classId:'algeo'});
      quizState.order = [qi, ...quizState.order.filter(i => i !== qi)]; quizState.i = 0; render();
    });
    await p.waitForTimeout(400);
    await p.screenshot({path: SHOTS + '/t7_unitcircle_question.png', fullPage: true});
    ck('screenshots written', true, SHOTS);
  } catch (e) { ck('screenshots written', false, String(e)); }

  out.forEach(r => console.log((r.ok ? ' ok ' : 'FAIL ') + r.n + (r.ok ? '' : ' -> ' + JSON.stringify(r.got).slice(0, 700))));
  console.log(out.every(r => r.ok) ? 'ALL PASS' : 'FAILURES');
  console.log('page errors:', errs.length ? errs.slice(0, 10) : 'none');
  await b.close();
  if (!out.every(r => r.ok) || errs.length) process.exit(1);
})();
