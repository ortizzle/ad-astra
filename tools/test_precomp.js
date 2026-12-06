/* Pre-Comp (v224): its own renewal ladder, rounds that interleave everything
   since August, a mock exam with a lesson-by-lesson breakdown, and the doors
   on Today, Study and the Growth Zone. Run: node tools/test_precomp.js <port> */
const { chromium } = require('playwright');
const PORT = process.argv[2] || 8420;
(async () => {
  const b = await chromium.launch({executablePath: process.env.CHROMIUM_PATH || '/opt/pw-browsers/chromium'});
  const p = await b.newPage({viewport:{width:390,height:844}});
  const errs = []; p.on('pageerror', e => errs.push(String(e.message)));
  await p.goto(`http://localhost:${PORT}/index.html`, {waitUntil:'networkidle'});
  await p.waitForFunction(() => typeof DATA !== 'undefined' && DATA.records);
  const out = []; const ck = (n, ok, got) => out.push({n, ok: !!ok, got});

  /* Seed the whole shipped library as approved, and pin the clock inside the
     Pre-Comp window so the test never rots with the calendar. */
  const seed = await p.evaluate(async () => {
    AZ.today = () => '2026-12-08';
    for (const f of CONTENT_LIBRARY) {
      try {
        const j = await (await fetch(f, {cache:'no-store'})).json();
        Object.values(j.records||{}).forEach(r => { if (r.type==='unit' && !r.deleted){ delete r.status; delete r.releaseOn; DATA.records[r.id]=r; } });
      } catch(e){}
    }
    saveLocal();
    const per = {};
    pcCids().forEach(c => per[c] = { units: pcUnits(c).length, qs: pcQuestions(c).length });
    const leaks = pcCids().flatMap(c => pcUnits(c)).filter(u => u.guide || u.own || u.bee).length;
    const spell = pcCids().flatMap(c => pcQuestions(c)).filter(x => x.q.kind==='spell').length;
    return { per, leaks, spell, types: PROGRESS_TYPES.includes('pcq') };
  });
  ck('every exam subject has lessons in the pool', Object.values(seed.per).every(v => v.qs > 0), seed.per);
  ck('guides, own decks, the Bee and spelling stay out of the pool', seed.leaks===0 && seed.spell===0, seed);
  ck('Fresh start clears the Pre-Comp ladder', seed.types, seed.types);

  /* Scope: what each school review says is NOT on its Pre-Comp stays out of
     the pool, and the new Pre-Comp Review practice tests are in it. */
  const scope = await p.evaluate(() => {
    const ids = c => pcUnits(c).map(u => u.id);
    const eng = ids('english'), alg = ids('algeo'), phy = ids('physics');
    return {
      engOut: !eng.some(i => /^unit-ww9-|^unit-tkam|^unit-eng-t1-(plot|tkam)$/.test(i)),
      engIn: eng.includes('unit-eng-pc1') && eng.includes('unit-eng-gram-commas'),
      algOut: !alg.some(i => /^unit-alg-t[24]-|^unit-a2r1$/.test(i)),
      algIn: alg.includes('unit-pc-alg-1') && alg.includes('unit-alg-t3-01') && alg.includes('unit-alg-t7-03'),
      phyOut: !phy.includes('unit-phys-dyn1-circle') && !phy.includes('unit-phys-pc-guide'),
      phyIn: phy.includes('unit-phys-pc-t1') && phy.includes('unit-phys-dyn1-momentum'),
      bioIn: ids('bio').includes('unit-bio-pc4'),
      shelf: !!(DATA.records['unit-eng-gram-commas'] && units('english').some(u => u.id==='unit-ww9-01')) };
  });
  ck('each subject leaves out what its review says is not on Pre-Comp', scope.engOut && scope.algOut && scope.phyOut, scope);
  ck('the Pre-Comp practice tests and the covered lessons are in the pool', scope.engIn && scope.algIn && scope.phyIn && scope.bioIn, scope);
  ck('a skipped lesson is still on its shelf', scope.shelf, scope.shelf);

  /* A Growth Zone miss in Biology should come up early in a Biology round. */
  const round = await p.evaluate(() => {
    const qs = pcQuestions('bio');
    const x = qs.find(z => !z.q.kind || z.q.kind==='mc');
    put({ id:'miss_'+x.key, type:'miss', unitId:x.un.id, classId:'bio', qid:x.q.id, q:x.q.q, opts:x.q.opts, ans:x.q.ans,
          right:x.q.opts[x.q.ans], chose:x.q.opts[(x.q.ans+1)%4], why:'', on:AZ.shift(AZ.today(),-20), box:1, due:AZ.shift(AZ.today(),3) });
    const u = buildPrecompUnit('bio','round');
    return { n: u.questions.length, id: u.id, units: new Set(u.questions.map(q=>q._srcUnit)).size,
      hasGz: u.questions.some(q => q._srcUnit===x.un.id && q._srcQid===x.q.id),
      ns: u.questions.every(q => q.id === q._srcUnit+'~'+q._srcQid && q._pcFrom),
      gzKey: x.key, round: u.round };
  });
  ck('a renewal round is ten questions, namespaced to their real lessons', round.n===10 && round.round===10 && round.ns && round.id==='__precomp__', round);
  ck('it interleaves at least four lessons', round.units >= 4, round.units);
  ck('a Growth Zone question in the subject comes up early', round.hasGz, round);

  /* The doors. */
  const doors = await p.evaluate(() => {
    const get = v => { go(v); const d = document.querySelector('#screen .pcdoor'); return d ? { t: d.textContent, h: d.getBoundingClientRect().height } : null; };
    const today = get('today'), study = get('study');
    go('growth');
    const gz = [...document.querySelectorAll('#screen .cardbtn')].some(n => /Pre-Comp has its own ladder/.test(n.textContent));
    return { today, study, gz };
  });
  ck('Today carries the Pre-Comp door, counting down', doors.today && /Pre-Comp in 7 days/.test(doors.today.t) && doors.today.h >= 44, doors.today);
  ck('Study carries it too', !!doors.study, doors.study);
  ck('the Growth Zone points at the Pre-Comp ladder', doors.gz, doors.gz);

  /* The screen. */
  const scr = await p.evaluate(() => {
    go('precomp');
    const sc = document.getElementById('screen');
    const subj = [...sc.querySelectorAll('.pc-subj')];
    const plan = [...sc.querySelectorAll('.card.ac')].find(c => /^Today/.test(c.textContent));
    const btns = [...sc.querySelectorAll('button.btn')].map(b => b.getBoundingClientRect().height);
    return { subj: subj.length, days: sc.querySelectorAll('.pc-days .row').length,
      plan: plan ? [...plan.querySelectorAll('button')].map(b => b.textContent) : null,
      pips: sc.querySelectorAll('.pcmap .pcpip').length, minBtn: Math.min(...btns),
      named: [...sc.querySelectorAll('.pc-named')].map(n => n.textContent),
      overflow: document.documentElement.scrollWidth > 390 };
  });
  ck('one card per exam subject, and both exam days', scr.subj===5 && scr.days===2, scr);
  ck("today's plan offers two subjects", scr.plan && scr.plan.length===2, scr.plan);
  ck('the renewal map draws a square per lesson and names the least renewed', scr.pips > 20 && scr.named.every(t => /Least renewed|Every lesson/.test(t)), scr);
  ck('every button is a real tap target, and nothing scrolls sideways', scr.minBtn >= 44 && !scr.overflow, scr);

  /* Play a Biology round through the app: one wrong on purpose, the rest right. */
  const play = await p.evaluate((gzKey) => {
    startPrecomp('bio','round');
    const u = unitFor(quizState.unitId);
    const beforeFrom = !!document.querySelector('#screen .pc-from');
    let wrongKey = null, fromTxt = null;
    for (let i = 0; i < quizState.order.length; i++){
      quizState.i = i; quizState.answered = null;
      const q = u.questions[quizState.order[i]];
      const mc = !q.kind || q.kind==='mc' || q.kind==='analogy';
      const wrong = !wrongKey && mc && (q._srcUnit+'_'+q._srcQid) !== gzKey;
      if (wrong) wrongKey = q._srcUnit+'_'+q._srcQid;
      answer(u, q, wrong ? (q.ans+1)%q.opts.length : q.ans);
      if (i === 0) fromTxt = (document.querySelector('#screen .pc-from')||{}).textContent || null;
    }
    finishQuiz(u);
    const modal = (document.querySelector('.modal')||document.body).textContent;
    const w = DATA.records['pcq_'+wrongKey];
    const renewed = all('pcq').filter(r => r.renewed).length;
    const gz = DATA.records['miss_'+gzKey];
    return { beforeFrom, fromTxt, wrong: w && { box:w.box, due:w.due, renewed:w.renewed },
      noGzMiss: !DATA.records['miss_'+wrongKey], renewed, gzBox: gz && gz.box,
      modal: /Pre-Comp ladder/.test(modal), view, wrongKey,
      log: (l => l && {total:l.total, label:modeLabel(l)})(logs().find(l => l.unitId==='__precomp__')) };
  }, round.gzKey);
  ck('the lesson is named only after she answers', !play.beforeFrom && /^From /.test(play.fromTxt||''), play);
  ck('a Pre-Comp miss lands on the Pre-Comp ladder, back tomorrow', play.wrong && play.wrong.box===0 && play.wrong.due==='2026-12-09' && !play.wrong.renewed, play.wrong);
  ck('... and NOT on the Growth Zone', play.noGzMiss, play.noGzMiss);
  ck('nine right answers renew nine questions', play.renewed===9, play.renewed);
  ck('a right answer moves her Growth Zone question along too', play.gzBox===2, play.gzBox);
  ck('the results say where the miss went, and return to Pre-Comp', play.modal && play.view==='precomp', play);
  ck('the session logs and has its own name', play.log && play.log.label==='Pre-Comp renewal round', play.log);

  /* The short ladder: three right after a miss renews it, on 1-2-3 day gaps. */
  const lad = await p.evaluate((key) => {
    const [unitId, ...rest] = key.split('_'); const r0 = DATA.records['pcq_'+key];
    const steps = [];
    for (let i = 0; i < 3; i++){ pcCredit(r0.unitId, 'bio', r0.qid, true, null); const r = DATA.records['pcq_'+key]; steps.push([r.box, r.due, r.renewed]); }
    pcCredit(r0.unitId, 'bio', r0.qid, false, 'x'); const back = DATA.records['pcq_'+key];
    return { steps, back: [back.box, back.renewed] };
  }, play.wrongKey);
  ck('three right after a miss: due in 2, then 3, then renewed', JSON.stringify(lad.steps)===JSON.stringify([[1,'2026-12-10',false],[2,'2026-12-11',false],[3,null,true]]), lad.steps);
  ck('a later miss puts a renewed question back on the ladder', lad.back[0]===0 && lad.back[1]===false, lad.back);

  /* The mock exam samples the whole semester and breaks the result down. */
  const mock = await p.evaluate(() => {
    if (document.querySelector('.modal')) document.querySelectorAll('.modal-wrap,.modal-bg,.modal').forEach(n=>n.remove());
    startPrecomp('physics','mock');
    const u = unitFor(quizState.unitId);
    const nUnits = pcUnits('physics').length;
    const spread = new Set(u.questions.map(q => q._srcUnit)).size;
    for (let i = 0; i < quizState.order.length; i++){
      quizState.i = i; quizState.answered = null;
      const q = u.questions[quizState.order[i]];
      answer(u, q, i % 4 === 0 && (!q.kind || q.kind==='mc') ? (q.ans+1)%q.opts.length : q.ans);
    }
    finishQuiz(u);
    const modal = document.body.textContent;
    const log = logs().find(l => l.unitId==='__pcmock__');
    go('precomp');
    const last = [...document.querySelectorAll('#screen .pc-line')].some(n => /Last mock exam/.test(n.textContent));
    return { n: u.questions.length, spread, nUnits, id: u.id, brk: log && log.pcBreak && log.pcBreak.length,
      sum: log && log.pcBreak.reduce((a,b)=>a+b.t,0), total: log && log.total, where: /Where tomorrow goes/.test(modal), last,
      label: log && modeLabel(log) };
  });
  ck('a mock exam is 25 questions spread across the lessons', mock.n===25 && mock.id==='__pcmock__' && mock.spread >= Math.min(20, mock.nUnits), mock);
  ck('its log keeps a lesson-by-lesson breakdown that adds up', mock.brk > 0 && mock.sum===mock.total, mock);
  ck('the results name where tomorrow goes, and Pre-Comp shows the last mock', mock.where && mock.last && mock.label==='Pre-Comp mock exam', mock);

  /* After the last exam, the doors go away. */
  const after = await p.evaluate(() => {
    AZ.today = () => '2026-12-17';
    go('today'); const t = !!document.querySelector('#screen .pcdoor');
    go('growth'); const g = [...document.querySelectorAll('#screen .cardbtn')].some(n => /Pre-Comp/.test(n.textContent));
    return { t, g };
  });
  ck('after 12/16 the Pre-Comp doors are gone', !after.t && !after.g, after);
  ck('no page errors', errs.length===0, errs);

  await b.close();
  const bad = out.filter(o => !o.ok);
  out.forEach(o => console.log((o.ok?'PASS':'FAIL')+'  '+o.n+(o.ok?'':'  → '+JSON.stringify(o.got))));
  console.log(bad.length ? `${bad.length} FAILED` : `ALL PASS (${out.length})`);
  process.exit(bad.length ? 1 : 0);
})();
