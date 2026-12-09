/* Physics 8 · Pre-Comp Review: Practice Exam 1, Reworked
   (content/phys-pc-exam1.json, built by tools/builders/build_pc_physics_pe1.py).

   Pins:
     * flags: physics, quarter 2, prep + precomp, libv 1, no status, round = 36;
     * the shelf: it sits on the physics Pre-Comp Review book beside the three
       practice tests and the packet, and joins the Pre-Comp renewal pool;
     * shape: 36 questions, four unique options, answers in all four slots, no
       back-reference or positional reference, 16 cards with bold leads;
     * EVERY numeric answer re-derived here from its stem's own numbers,
       independently of the builder (g = 9.8);
     * the walkthrough's own numbers absent from every stem and option;
     * the graphs: the v-t graph's flat piece and the d-t graph's labelled
       points render, and the turnaround is at C (after the stop), not B;
     * a full round and the deck; a privacy sweep.
   Usage: node tools/test_pc_physics_pe1.js <port> */
const { chromium } = require('playwright');
const fs = require('fs');
const PORT = process.argv[2] || 8420;
const UID = 'unit-phys-pc-pe1';
const PHYS = fs.readdirSync(__dirname + '/../content').filter(f => /^phys.*\.json$/.test(f)).map(f => 'content/' + f);

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({viewport:{width:390,height:844}, deviceScaleFactor:1});
  const errs=[]; p.on('pageerror',e=>errs.push(String(e.message)));
  await p.goto(`http://localhost:${PORT}/index.html`,{waitUntil:'domcontentloaded'});
  await p.waitForFunction(()=>typeof DATA!=='undefined' && DATA && DATA.records, null, {timeout:15000});
  const out=[]; const ck=(n,ok,got)=>out.push({n,ok:!!ok,got});

  await p.evaluate(async (FILES)=>{
    AZ.today = () => '2026-12-10';
    for(const f of FILES){
      const j = await (await fetch(f,{cache:'no-store'})).json();
      Object.values(j.records).forEach(r=>{ if(!r || !r.type) return;
        if(r.id==='unit-phys-pc-pe1') window.__u = JSON.parse(JSON.stringify(r)); else r.status='approved';
        delete r.releaseOn; put(r); });
    }
    saveLocal();
  }, PHYS);

  const f = await p.evaluate((UID)=>{ const u=window.__u;
    return {cls:u.classId, q2:u.quarter, prep:u.prep, pc:u.precomp, libv:u.libv, status:'status' in u, round:u.round,
      n:u.questions.length, nc:u.cards.length, title:u.title, past:u.updatedAt < Date.now(),
      live: units().some(x=>x.id===UID), inLib: CONTENT_LIBRARY.includes('content/phys-pc-exam1.json'),
      note: typeof u.parentNote==='object' && /not in Drive/.test(u.parentNote.text)}; }, UID);
  ck('physics, quarter 2, prep + precomp, libv 1, no status, stamped in the past, live, in the library',
     f.cls==='physics'&&f.q2===2&&f.prep&&f.pc&&f.libv===1&&!f.status&&f.past&&f.live&&f.inLib, f);
  ck('36 questions in one sitting, 16 cards', f.n===36 && f.round===36 && f.nc===16, f);
  ck('the parent note says the exam paper is not in Drive', f.note, f);

  const shelf = await p.evaluate((UID)=>{ const s=shelvesFor('physics'); const book=s.shelves.find(x=>x.name==='Pre-Comp Review');
    return {has: !!book && book.units.some(u=>u.id===UID), parts: book && book.units.map(u=>u.title),
      pool: (typeof pcUnits==='function') ? pcUnits('physics').some(u=>u.id===UID) : null}; }, UID);
  ck('it shelves on the physics Pre-Comp Review book', shelf.has, shelf.parts);
  ck('it joins the Pre-Comp renewal pool', shelf.pool===true, shelf.pool);

  const shape = await p.evaluate(()=>{ const u=window.__u; const bad=[]; const slots=new Set();
    u.questions.forEach(q=>{ if(q.opts.length!==4 || new Set(q.opts).size!==4) bad.push(q.id+' opts');
      if(!(q.ans>=0&&q.ans<4)) bad.push(q.id+' ans'); slots.add(q.ans);
      if(/^\s*(the same|that same|using the same)/i.test(q.q)) bad.push(q.id+' backref');
      if(/\b(first|second|third|last|fourth) (option|choice|answer)|all of the above|none of the above/i.test(q.q+' '+q.opts.join(' '))) bad.push(q.id+' posref'); });
    u.cards.forEach(c=>{ if(!/^\*\*/.test(c.def)) bad.push(c.id+' lead'); });
    return {bad, slots:[...slots].sort()}; });
  ck('four unique options, answers in range, no back- or positional reference, bold card leads', !shape.bad.length, shape.bad);
  ck('answers spread over all four slots', shape.slots.length===4, shape.slots);

  // ---- every numeric answer re-derived here, from the stem's own numbers
  const G = 9.8, rad = d => d*Math.PI/180;
  const W = [
    [/car speeding up steadily from rest to (\d+) m\/s in (\d+) s.*steady (\d+) m\/s/, m => 0.5*m[1]*m[2] - m[3]*m[2], 'm'],
    [/speeds up from (\d+) m\/s to (\d+) m\/s in (\d+) s/, m => (m[2]-m[1])/m[3], 'm/s²'],
    [/starts from rest and accelerates at (\d+) m\/s² for (\d+) s/, m => 0.5*m[1]*m[2]*m[2], 'm'],
    [/constant (\d+) m\/s for (\d+) s/, m => m[1]*m[2], 'm'],
    [/dropped from a (\d+) m bridge/, m => Math.sqrt(2*m[1]/G), 's'],
    [/slows from (\d+) m\/s to (\d+) m\/s in (\d+) s/, m => (m[2]-m[1])/m[3], 'm/s²'],
    [/kicked at (\d+) m\/s at (\d+)° above/, m => m[1]*Math.sin(rad(m[2])), 'm/s'],
    [/straight up at ([\d.]+) m\/s/, m => m[1]/G, 's'],
    [/net force of (\d+) N acts on an (\d+) kg/, m => m[1]/m[2], 'm/s²'],
    [/(\d+) kg crate sits on a level floor/, m => m[1]*G, 'N'],
    [/(\d+) kg sled is pulled with (\d+) N, and friction pushes back with (\d+) N/, m => (m[2]-m[3])/m[1], 'm/s²'],
    [/(\d+) kg box slides on a level floor with a coefficient of kinetic friction of ([\d.]+)/, m => m[2]*m[1]*G, 'N'],
    [/frictionless ramp tilted at (\d+)°/, m => G*Math.sin(rad(m[1])), 'm/s²'],
    [/(\d+) kg sign hangs at rest from two equal ropes, each at (\d+)° from the vertical/, m => m[1]*G/(2*Math.cos(rad(m[2]))), 'N'],
    [/(\d+) kg lamp hangs still from one vertical cord/, m => m[1]*G, 'N'],
    [/pull on each other with (\d+) N\. If the distance between them is tripled/, m => m[1]/9, 'N'],
    [/stretches ([\d.]+) m when a (\d+) N force/, m => m[2]/m[1], 'N/m'],
    [/a (\d+) N push to the right, (\d+) N of friction.*a ([\d.]+) N weight down\.\] What is its acceleration/, m => (m[1]-m[2])/(m[3]/G), 'm/s²'],
    [/(\d+) N of friction to the left, a ([\d.]+) N normal force.*coefficient of friction/, m => m[1]/m[2], ''],
  ];
  const num = s => parseFloat(String(s).replace('−','-').replace(/,/g,''));
  const re = await p.evaluate(()=>window.__u.questions.map(q=>({id:q.id, q:q.q, a:q.opts[q.ans]})));
  const miss=[], hit=new Set();
  re.forEach(x=>{ W.forEach(([rx, fn], i)=>{ const m = x.q.match(rx); if(!m) return; hit.add(i);
    const want = fn(m.map((v,k)=>k?num(v):v)); const got = num(x.a);
    const dp = (String(x.a).split(' ')[0].split('.')[1]||'').length;
    if(Math.abs(got - want) > 0.5*Math.pow(10,-dp)+1e-9) miss.push({id:x.id, want, got:x.a}); }); });
  ck('every numeric answer re-derived from its own stem', !miss.length && hit.size===W.length, {miss, matched:hit.size, of:W.length});

  const byStem = (rx) => re.find(x=>rx.test(x.q));
  ck('the hiker ends 160 m north (250 − 160 + 70)', byStem(/hiker walks/).a==='160 m north', byStem(/hiker walks/).a);
  ck('the force components: cos for east, sin for north', byStem(/80 N force points 25°/).a==='72.5 N east and 33.8 N north', byStem(/80 N force/).a);
  ck('the car beats the truck in the first graph', /car speeding/.test(byStem(/car speeding/).q) && byStem(/car speeding/).a==='18 m');

  // ---- graphs
  const g = await p.evaluate(()=>{ const u=window.__u;
    const vt = u.questions.find(q=>/skateboarder's velocity/.test(q.q)).graph.series[0].pts;
    const dt = u.questions.find(q=>/dog walker/.test(q.q)).graph;
    const turn = u.questions.find(q=>/turn around/.test(q.q));
    const box = document.createElement('div'); box.appendChild(graphNode(dt)); document.body.appendChild(box);
    const labels=[...box.querySelectorAll('text')].map(t=>t.textContent); box.remove();
    return {vt, pts:dt.series[0].pts, labels, turn:turn.opts[turn.ans]}; });
  ck('the v–t graph has a flat 6 m/s piece from 3 s to 6 s', JSON.stringify(g.vt)==='[[0,0],[3,6],[6,6],[10,0]]', g.vt);
  ck('the d–t graph draws A to E', ['A','B','C','D','E'].every(l=>g.labels.includes(l)), g.labels);
  ck('the walker turns around at C, after the stop, not at B', g.turn==='Point C' && g.pts[1][1]===g.pts[2][1], {turn:g.turn, pts:g.pts});

  // ---- the walkthrough's own numbers are absent
  const forbid = /(?<![\d.])(8 m\/s|32 m\/s|45 m|3\.03|29\.4|196 N|24\.45|125\.55|25\.11|150 N\/m|43\.3|23\.1|Marie)/;
  const leak = re.filter(x=>forbid.test(x.q+' '+x.a));
  ck('none of the walkthrough\'s own numbers is reused', !leak.length, leak.map(x=>x.id));

  // ---- a privacy sweep
  const blob = await p.evaluate(()=>JSON.stringify(window.__u));
  ck('no email, name, school or mark in the shipped record', !/@|\.edu|BASIS|Sedona|she got|you got|\b\d+\s*\/\s*36\b/i.test(blob));

  // ---- a full round and the deck
  const run = await p.evaluate(async (UID)=>{
    go('quiz',{unitId:UID, classId:'physics'}); await new Promise(r=>setTimeout(r,250));
    const ready=[...document.querySelectorAll('#screen button')].find(b=>/ready/i.test(b.textContent)||b.closest('.scale-big'));
    if(document.querySelector('.scale-big button')) { document.querySelector('.scale-big button').click(); await new Promise(r=>setTimeout(r,600)); }
    let n=0, graphs=0;
    for(let i=0;i<40 && quizState && !quizState.logged;i++){
      if(document.querySelector('#screen .graph-wrap svg')) graphs++;
      const o=document.querySelector('#screen .opt:not([disabled])'); if(!o) break; o.click(); n++;
      await new Promise(r=>setTimeout(r,60));
      const nx=[...document.querySelectorAll('#screen button')].find(b=>/^(Next|See|Finish)/i.test(b.textContent.trim()));
      if(nx) nx.click(); await new Promise(r=>setTimeout(r,60));
    }
    const lg = all('log').filter(l=>l.unitId===UID);
    return {n, graphs, logged: lg.length, total: lg[0] && lg[0].total}; }, UID);
  ck('a full round of 36 plays and logs, with graphs on screen', run.n===36 && run.logged===1 && run.total===36 && run.graphs>=7, run);
  const deck = await p.evaluate(async (UID)=>{ document.querySelector('.modal-back') && document.querySelector('.modal-back').click();
    go('cards',{unitId:UID, classId:'physics'}); await new Promise(r=>setTimeout(r,200));
    return {deck: cardState && cardState.order.length}; }, UID);
  ck('the 16-card deck opens', deck.deck===16, deck);

  ck('no page errors', !errs.length, errs);
  await b.close();
  let fails=0; out.forEach(o=>{ console.log((o.ok?'PASS ':'FAIL ')+o.n+(o.ok?'':'  → '+JSON.stringify(o.got))); if(!o.ok) fails++; });
  console.log(fails ? fails+' FAILED' : 'ALL PASS'); process.exit(fails?1:0);
})();
