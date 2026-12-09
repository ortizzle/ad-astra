/* Physics 8 · Pre-Comp Review: three fresh practice tests and the review
   packet as a paper-entry guide (content/phys-pc-test1..3.json,
   content/phys-pc-review.json; built by tools/builders/build_pc_physics.py).

   Seeds the whole physics shelf plus the four new units and pins:
     * flags: classId physics, quarter 2, prep, precomp, libv 1, no status,
       round = question count on the tests, guide + book on the packet;
     * shape: four unique options, ans in range, answers in all four slots,
       no back-reference, no positional reference, no self-answering stem;
     * every numeric practice-test answer re-derived HERE from its stem's
       numbers, independently of the builder;
     * the packet: paper numbers (18, 20, 25, 27, 29, 39 absent), the key
       letter for letter, #23's C (
       re-derived from the graph's own points), a dozen answers
       and variants recomputed, the entry grid labelled by paper number, a
       paper pass, and a rescue round;
     * every graph renders as SVG with real extent, every table with its cells;
     * a full round on each test, every deck walks, and a privacy/mark sweep.
   Usage: node tools/test_pc_physics.js <port> */
const { chromium } = require('playwright');
const fs = require('fs');
const PORT = process.argv[2] || 8411;
const T = ['unit-phys-pc-t1', 'unit-phys-pc-t2', 'unit-phys-pc-t3'], GID = 'unit-phys-pc-guide';
const MINE = ['content/phys-pc-test1.json', 'content/phys-pc-test2.json', 'content/phys-pc-test3.json', 'content/phys-pc-review.json'];
const PHYS = fs.readdirSync(__dirname + '/../content').filter(f => /^phys.*\.json$/.test(f)).map(f => 'content/' + f);

(async () => {
  const b = await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/opt/pw-browsers/chromium'});
  const p = await b.newPage({viewport:{width:390,height:844}, deviceScaleFactor:1});
  const errs=[]; p.on('pageerror',e=>errs.push(String(e.message)));
  await p.goto(`http://localhost:${PORT}/index.html`,{waitUntil:'domcontentloaded'});
  await p.addScriptTag({path:__dirname+'/seed.js'}); await p.waitForTimeout(300);
  const out=[]; const ck=(n,ok,got)=>out.push({n,ok:!!ok,got});

  const seeded = await p.evaluate(async ({FILES, MINE})=>{
    const shipped = {};
    for(const f of FILES){
      const j = await (await fetch(f,{cache:'no-store'})).json();
      Object.values(j.records).forEach(r=>{ if(!r || !r.type) return;
        if(MINE.includes(f)) shipped[r.id] = JSON.parse(JSON.stringify(r)); else r.status='approved';
        delete r.releaseOn; put(r); });
    }
    saveLocal(); window.__shipped = shipped; return Object.keys(shipped);
  }, {FILES:PHYS, MINE});
  ck('all four units are in the seeded store', [...T, GID].every(id=>seeded.includes(id)), seeded);

  // ---- flags
  const flags = await p.evaluate(({T,GID})=>[...T,GID].map(id=>{ const u=window.__shipped[id];
    return {id, classId:u.classId, quarter:u.quarter, prep:u.prep, precomp:u.precomp, libv:u.libv, status:('status' in u),
      round:u.round, n:u.questions.length, nc:u.cards.length, guide:!!u.guide, book:!!u.book, order:u.order, title:u.title,
      past: u.updatedAt < Date.now()-3600e3, live: units().some(x=>x.id===id),
      noteObj: typeof u.parentNote==='object' && !!u.parentNote.text}; }), {T,GID});
  ck('classId physics, quarter 2, prep + precomp, libv 1, no status, stamped 1-6 h in the past, live, parentNote an object',
     flags.every(f=>f.classId==='physics'&&f.quarter===2&&f.prep===true&&f.precomp===true&&f.libv===1&&!f.status&&f.past&&f.live&&f.noteObj), flags);
  ck('the practice tests are one sitting (round = question count, 18-25 questions, 12-30 cards), no order field',
     flags.slice(0,3).every(f=>f.round===f.n && f.n>=18 && f.n<=25 && f.nc>=12 && f.nc<=30 && f.order===undefined && !f.guide), flags);
  ck('titles shelve as one Pre-Comp Review book; the packet is guide + book',
     flags.every(f=>/^Pre-Comp Review · /.test(f.title)) && flags[3].guide && flags[3].book && flags[3].title==='Pre-Comp Review · Review Packet', flags.map(f=>f.title));

  // ---- shape
  const shape = await p.evaluate(({T,GID})=>{
    const bad=[], slots={};
    const POS=/\b(the (first|second|third|fourth|last) (option|answer|choice))|\b(all|none|both) of the above\b|\boption [A-D]\b/i;
    const BACK=/^\s*(Review #\d+ — )?(the same|that same|for (that|the) same|from the same|using the same|in the same|with the same|on the preceding)\b/i;
    [...T,GID].forEach(id=>{ const u=window.__shipped[id]; slots[id]=[0,0,0,0];
      u.questions.forEach(q=>{
        const tag=id+' '+q.id;
        if(q.opts.length!==4 || new Set(q.opts).size!==4) bad.push(tag+' opts');
        if(!(q.ans>=0&&q.ans<4)) bad.push(tag+' ans');
        if(q.kind==='order' && q.ans!==0) bad.push(tag+' order ans');
        if(q.kind!=='order') slots[id][q.ans]++;
        if(BACK.test(q.q)) bad.push(tag+' backref');
        if(!u.guide && POS.test([q.q,q.hint,q.ex.main,q.ex.tip,...q.steps,...q.opts].join(' '))) bad.push(tag+' positional');
        const a=q.opts[q.ans]; if(q.kind==='mc' && a.length>=5 && q.q.includes(a)) bad.push(tag+' self-answer');
        if(/\b(graph|diagram|table) (shown|above|below)\b/i.test(q.q) && !q.graph && !/\[/.test(q.q)) bad.push(tag+' shown-without-graph');
        if(q.variant){ const v=q.variant; if(v.opts.length!==4||new Set(v.opts).size!==4||!(v.ans>=0&&v.ans<4)||POS.test(JSON.stringify(v))) bad.push(tag+' variant');
          if(BACK.test(v.q)) bad.push(tag+' variant backref'); }
      }); });
    return {bad, slots};
  }, {T,GID});
  ck('four unique options, ans in range, no back-reference, positional reference or self-answering stem', !shape.bad.length, shape.bad);
  ck('answers spread over all four slots on every practice test', T.every(id=>shape.slots[id].every(n=>n>=3)), shape.slots);

  // ---- every numeric practice-test answer, re-derived here
  const nums = await p.evaluate(({T})=>{
    const g=9.8, rad=d=>d*Math.PI/180, S=d=>Math.sin(rad(d)), C=d=>Math.cos(rad(d)), Tn=d=>Math.tan(rad(d));
    const f=(v,d)=>v.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d}).replace('-','−');
    const all=[].concat(...T.map(id=>window.__shipped[id].questions));
    const sup=s=>s.replace(/-/g,'⁻').replace(/\d/g,c=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[c]);
    const sci=v=>{ const e=Math.floor(Math.log10(Math.abs(v))); return (v/10**e).toFixed(1)+' × 10'+sup(String(e))+' N'; };
    const W=[
      [/runner jogs 120 m east/, f(70/34,1)+' m/s east'],
      [/skateboarder moving at 2\.0/, f(Math.sqrt(4+2*1.5*18),1)+' m/s'],
      [/velocity from 0 s to 4 s/, f((14-2)/4,1)+' m/s'],
      [/displacement from 0 s to 14 s/, f(0.5*4*12+6*12+0.5*4*12,0)+' m'],
      [/acceleration from 10 s to 14 s/, f(-12/4,1)+' m/s²'],
      [/ramp is 6\.0 m long/, f(6*S(22),1)+' m'],
      [/hiker walks 9 km/, f(Math.hypot(9,12),0)+' km'],
      [/drone flies/, f(Math.atan(8/5)*180/Math.PI,0)+'° north of east'],
      [/marble rolls off/, f(3.5*Math.sqrt(2*1.8/g),1)+' m'],
      [/kicked at 18 m\/s/, f(18*C(40),1)+' m/s, horizontal'],
      [/launched at 26 m\/s/, f(26*C(50)*4.06,1)+' m'],
      [/20 kg crate/, f(0.35*20*g,1)+' N'],
      [/what is its spring constant/, f(3.6/0.08,0)+' N/m'],
      [/45 kg skater/, f(90/45,1)+' m/s²'],
      [/30 kg sled/, f((120-45)/30,1)+' m/s²'],
      [/10 kg cart/, f(Math.hypot(40,30)/10,1)+' m/s²'],
      [/bus slows from 22/, f((22-6)/2.5,1)+' s'],
      [/off a bridge/, f(0.5*g*2.4**2,1)+' m'],
      [/displacement from 0 s to 8 s/, f(5*4-3*4,0)+' m'],
      [/change in velocity from 0 s to 8 s/, f(2*5,1)+' m/s'],
      [/ladder leans/, f(4.5/S(70),1)+' m'],
      [/240 km\/h/, f(240*C(28),0)+' km/h'],
      [/horizontally off a cliff at 9\.0/, f(Math.hypot(9,g*1.5),1)+' m/s'],
      [/30 m\/s, 55°/, f((30*S(55))**2/(2*g),1)+' m'],
      [/6\.0 kg box/, f(6*g+15.5,1)+' N'],
      [/2\.5 kg lamp/, f(2.5*g,1)+' N'],
      [/15 kg rock weighs 55\.5/, f(55.5/15,1)+' N/kg'],
      [/2,400 N/, f(2400-1500,0)+' N'],
      [/8\.0 kg cart/, f(50*C(25)/8,1)+' m/s²'],
      [/400 m track/, '0 m/s'],
      [/cyclist starts from rest/, f(0.5*1.2*81,1)+' m'],
      [/24 m\/s brakes/, f(24**2/12,1)+' m'],
      [/displacement from 0 s to 10 s/, '−16 m'],
      [/7 N east and 24 N north/, f(Math.hypot(7,24),0)+' N'],
      [/in the air for 0\.65/, f(14*0.65,1)+' m'],
      [/25 m\/s, 38°/, f(2*25*S(38)/g,2)+' s'],
      [/k = 250/, f(2*g/250,3)+' m'],
      [/60 kg and 80 kg/, sci(6.67e-11*60*80/0.25)],
      [/55 kg crate/, f((650-55*g)/55,1)+' m/s²'],
      [/12 N east and 16 N north/, f(Math.hypot(12,16),0)+' N'],
      [/frictionless ramp tilted 25°/, f(g*S(25),1)+' m/s²'],
    ];
    const res=W.map(([re,want])=>{ const qs=all.filter(q=>re.test(q.q)); const got=qs.length===1?qs[0].opts[qs[0].ans]:'found '+qs.length;
      return {re:String(re), want, got, ok:got===want}; });
    const bowl=all.find(q=>/7\.0 kg bowling/.test(q.q));
    res.push({re:'bowling ratio', want:(7/1.5).toFixed(1), got:bowl.opts[bowl.ans], ok:bowl.opts[bowl.ans].includes((7/1.5).toFixed(1))});
    const moons=all.find(q=>/mass of one moon doubled/.test(q.q));
    res.push({re:'moons', want:'2F/9', got:moons.opts[moons.ans], ok:moons.opts[moons.ans]==='2F/9' && 2/3**2===2/9});
    // the ranking stored strongest first: 3F, 2F, F, F/4
    const rk=all.find(q=>/Rank these pairs/.test(q.q)); const F=o=>{ const m=+((o.match(/Masses (\d?)m/)||[])[1]||1); const r=/2r/.test(o)?2:1; return m/r/r; };
    const vals=rk.opts.map(F); res.push({re:'gravity ranking', want:'descending', got:vals, ok:vals.every((v,i)=>!i||v<vals[i-1])});
    return res;
  }, {T});
  const badN = nums.filter(n=>!n.ok);
  ck(`every numeric practice-test answer re-derived here (${nums.length} items)`, !badN.length && nums.length>=40, badN);

  // ---- the review packet: paper numbers, the key, #23
  const key = await p.evaluate((GID)=>{
    const u=window.__shipped[GID];
    const nos=u.questions.map(q=>q.paperNo);
    const letters={}; u.questions.forEach(q=>letters[q.paperNo]='ABCD'[q.ans]);
    const q23=u.questions.find(q=>q.paperNo===23);
    const pts=q23.graph.series[0].pts; const flat=[]; for(let i=1;i<pts.length;i++) if(pts[i][1]===pts[i-1][1]) flat.push(pts[i-1][0]+'-'+pts[i][0]);
    const q53=u.questions.find(q=>q.paperNo===53);
    return {nos, letters, flat, q23ans:q23.opts[q23.ans], q53:q53.opts, stems:u.questions.every(q=>q.q.startsWith('Review #'+q.paperNo+' — ')),
            note:u.parentNote.text};
  }, GID);
  // printed key for 1..53 (from the paper): A B C D repeating, except 40=B, 41=D … 53=D
  const KEYP={}; 'ABCDABCDABCDABCDABCDABCDABCDABCDABCDABCDABCDABCDABCDA'.split('').forEach((l,i)=>KEYP[i+1]=l);
  Object.assign(KEYP,{40:'B',41:'D',42:'A',43:'B',44:'C',45:'D',46:'A',47:'B',48:'C',49:'D',50:'A',51:'B',52:'C',53:'D'});
  const missing=[18,20,25,27,29,39];
  const expectNos=[...Array(53)].map((_,i)=>i+1).filter(n=>!missing.includes(n));
  ck('47 paper items, numbered as printed, with 18, 20, 25, 27, 29 and 39 absent; every stem carries its number',
     JSON.stringify(key.nos)===JSON.stringify(expectNos) && key.stems, key.nos);
  const keyDiff=expectNos.filter(n=>key.letters[n]!==KEYP[n]);
  ck('the key matches the printed key letter for letter, all 47', keyDiff.length===0 && Object.keys(key.letters).length===47, keyDiff);
  ck('#23 (velocity zero on a position graph) is C, 8–10 s, re-derived from its own graph\'s flat stretch',
     key.letters[23]==='C' && key.q23ans==='8–10 s' && JSON.stringify(key.flat)==='["8-9","9-10"]', key.flat);
  ck('#53 gains the missing option D = F/9, flagged in the note', key.q53[3]==='F/9' && /#53 prints only options A–C/.test(key.note), key.q53);

  const gnum = await p.evaluate((GID)=>{
    const u=window.__shipped[GID], g=9.8, by=n=>u.questions.find(q=>q.paperNo===n);
    const num=s=>parseFloat(s.replace('−','-').replace(/,/g,''));
    const C=d=>Math.cos(d*Math.PI/180);
    const area=(pts,t0,t1)=>{ let s=0; for(let i=1;i<pts.length;i++){ const [xa,ya]=pts[i-1],[xb,yb]=pts[i]; const lo=Math.max(xa,t0),hi=Math.min(xb,t1);
      if(hi<=lo||xb===xa) continue; const f=x=>ya+(yb-ya)*(x-xa)/(xb-xa); s+=(f(lo)+f(hi))/2*(hi-lo);} return s; };
    const W=[[10,(625-100)/(2*14.7),1],[13,area(by(13).graph.series[0].pts,0,7),0],[16,52*52/(2*g),0],[17,8/1.44,2],[21,88.3**2/2730,2],
      [24,area(by(24).graph.series[0].pts,20,40),0],[35,(70-40)/98,2],[36,50*g/2,1],[43,150*C(35),0],[45,1650/12.5*g,1],[46,3*g/20,2],[50,60*g/300,2],[51,15/g,2]];
    const res=W.map(([n,v,d])=>{ const q=by(n); return {n, want:v.toFixed(d), got:q.opts[q.ans], ok:Math.abs(num(q.opts[q.ans])-v)<0.51*10**-d}; });
    const V=[[10,(900-144)/9,0],[13,area(by(13).variant.graph.series[0].pts,0,5),0],[17,18/6.25,2],[21,72*72/1920,2],[24,area(by(24).variant.graph.series[0].pts,0,14),0],
      [35,(60-30)/(15*g),2],[43,90*C(40),0],[45,540/4.5*g,0],[50,18*g/450,2],[51,80*0.12/g,2]];
    V.forEach(([n,v,d])=>{ const x=by(n).variant; res.push({n:n+'v', want:v.toFixed(d), got:x.opts[x.ans], ok:Math.abs(num(x.opts[x.ans])-v)<0.51*10**-d}); });
    return res;
  }, GID);
  ck(`packet answers and rescue variants re-derived here (${gnum.length})`, gnum.every(r=>r.ok), gnum.filter(r=>!r.ok));

  // ---- the entry grid, a paper pass and the rescue round
  const grid = await p.evaluate((GID)=>{
    go('guideentry', {unitId:GID, classId:'physics'});
    const rows=[...document.querySelectorAll('#screen .grow')];
    const labels=rows.map(r=>r.querySelector('.gn').textContent);
    const tall=[...document.querySelectorAll('#screen .gopt button')].every(x=>x.getBoundingClientRect().height>=44);
    const r19=rows.find(r=>r.querySelector('.gn').textContent==='19'); r19.querySelectorAll('.gopt button')[2].click();
    const a=guidePass(GID).answers||{};
    return {labels, tall, set19:a['q19']===2};
  }, GID);
  ck('the entry grid is labelled by paper number (…17, 19, 21…), 44px letters, and a tap on row 19 lands on #19',
     grid.labels.join(',')===expectNos.join(',') && grid.tall && grid.set19, grid.labels.slice(15,20));
  const pass = await p.evaluate((GID)=>{
    const u=DATA.records[GID]; const wrong=['q5','q23','q41','q52'];
    u.questions.forEach(q=>guideSet(u.id,q.id,wrong.includes(q.id)?(q.ans+1)%4:q.ans));
    gradeGuide(u);
    const lg=logs().filter(l=>l.unitId===u.id)[0];
    const misses=all('miss').filter(m=>m.unitId===u.id).map(m=>m.qid).sort();
    const rq=buildRescueUnit(u.id);
    return {correct:lg&&lg.correct,total:lg&&lg.total,paper:!!(lg&&lg.paper),misses,rescue:rq?rq.questions.length:0,
            graphs:rq?rq.questions.filter(x=>x.graph).length:0};
  }, GID);
  ck('a paper pass with four misses grades 43 of 47, lands four misses, and the rescue round asks four variants (graphs included)',
     pass.correct===43 && pass.total===47 && pass.paper && pass.misses.length===4 && pass.rescue===4 && pass.graphs>=3, pass);

  // ---- graphs and tables
  const gr = await p.evaluate(({T,GID})=>{
    const items=[]; [...T,GID].forEach(id=>{ const u=window.__shipped[id];
      u.cards.forEach(c=>c.graph&&items.push({w:id+' '+c.id,g:c.graph}));
      u.questions.forEach(q=>{ if(q.graph) items.push({w:id+' '+q.id,g:q.graph}); if(q.variant&&q.variant.graph) items.push({w:id+' '+q.id+'v',g:q.variant.graph}); }); });
    const host=document.getElementById('screen'); host.innerHTML='';
    return items.map(it=>{ const n=graphNode(it.g); if(!n) return {w:it.w,ok:false}; host.appendChild(n);
      if(it.g.table){ const t=it.g.table; const want=(t.head?t.head.length:0)+t.rows.reduce((s,r)=>s+r.length,0);
        return {w:it.w,table:true,ok:n.querySelectorAll('th,td').length===want}; }
      const pl=[...n.querySelectorAll('svg polyline')]; const ys=[].concat(...pl.map(l=>l.getAttribute('points').trim().split(/\s+/).map(s=>+s.split(',')[1])));
      const r=n.getBoundingClientRect();
      return {w:it.w,ok:pl.length>=1 && Math.max(...ys)-Math.min(...ys)>10 && r.width>200 && r.width<=392,lines:pl.length}; });
  }, {T,GID});
  const charts=gr.filter(x=>!x.table), tables=gr.filter(x=>x.table);
  ck(`every chart renders real SVG with height and fits the phone, every table its cells (${charts.length} charts, ${tables.length} tables)`,
     gr.every(x=>x.ok) && charts.length>=25 && tables.length>=6, gr.filter(x=>!x.ok));
  const c52 = await p.evaluate((GID)=>{ const q=window.__shipped[GID].questions.find(q=>q.paperNo===52); const n=graphNode(q.graph);
    return n.querySelectorAll('polyline').length; }, GID);
  ck('#52 redraws four force–extension curves', c52===4, c52);

  // ---- a full round on each test, by tapping (order questions answered in their stored order)
  const rounds = await p.evaluate(async ({T})=>{
    const sleep=ms=>new Promise(r=>setTimeout(r,ms)); const res={};
    for(const id of T){
      quizState=null; ctx.pre=null; go('quiz',{unitId:id,classId:'physics'}); await sleep(20);
      if(!quizState){ res[id]={built:false}; continue; }
      const u=unitFor(id), n=quizState.order.length; let right=0, steps=0, graphs=0;
      while(view==='quiz' && steps++<40){
        const q=u.questions[quizState.order[quizState.i]];
        if(document.querySelector('#screen .graph-wrap')) graphs++;
        if(q.kind==='order'){ answer(u,q,0); }
        else { const bt=[...document.querySelectorAll('#screen .opt:not([disabled])')].find(x=>x.lastChild&&x.lastChild.textContent===q.opts[q.ans]);
          if(!bt){ res[id]={stuck:q.id}; break; } bt.click(); }
        await sleep(5); if(quizState.answered===q.ans) right++;
        const next=document.getElementById('qnext'); if(!next){ res[id]={stuck:'next '+q.id}; break; }
        const last=quizState.i===n-1; next.click(); await sleep(10); if(last) break;
      }
      const lg=Object.values(DATA.records).filter(r=>r.type==='log'&&r.unitId===id&&!r.deleted);
      res[id]=Object.assign({built:true,n,right,logged:lg.length,graphs},res[id]||{});
      quizState=null; go('today');
    }
    return res;
  }, {T});
  ck('a full round plays on each practice test, every answer scores, every round logs, graphs on screen',
     T.every(id=>{ const r=rounds[id]; return r.built && !r.stuck && r.right===r.n && r.n>=24 && r.logged>=1 && r.graphs>=3; }), rounds);

  // ---- decks
  const deck = await p.evaluate(async ({T,GID})=>{
    const res={};
    for(const id of [...T,GID]){ go('cards',{unitId:id,classId:'physics'}); const total=DATA.records[id].cards.length; let seen=0, over=0;
      for(let k=0;k<total;k++){ cardState.i=k; cardState.flipped=false; render(); await new Promise(r=>setTimeout(r,4));
        const faces=[...document.querySelectorAll('#screen .face')]; if(faces.length) seen++;
        faces.forEach(f=>f.querySelectorAll('.graph-wrap').forEach(w=>{ const t=w.querySelector('table')||w.querySelector('svg');
          if(t && t.getBoundingClientRect().right>w.getBoundingClientRect().right+1) over++; })); }
      res[id]={total,seen,over}; }
    return res;
  }, {T,GID});
  ck('every deck walks to the end and nothing runs past its paper', Object.values(deck).every(d=>d.seen===d.total&&!d.over), deck);

  // ---- the shelf
  const shelf = await p.evaluate(({T,GID})=>{ const sh=shelvesFor('physics'); const book=sh.shelves.find(s=>s.name==='Pre-Comp Review');
    return {ids:book?book.units.map(u=>u.id):[], loose:sh.loose.map(u=>u.id)}; }, {T,GID});
  ck('one Pre-Comp Review shelf: Practice Tests 1-3, then the Review Packet (other parts may join)', JSON.stringify(shelf.ids.filter(id=>[...T,GID].includes(id)))===JSON.stringify([...T,GID]), shelf);

  // ---- privacy and marks
  const priv = await p.evaluate(({T,GID})=>{ const whole=[...T,GID].map(id=>JSON.stringify(window.__shipped[id])).join(' ');
    return {names:/\b(Mr|Mrs|Ms|Dr)\.\s|@|\broom \d|\bcharter school\b|\bschool name\b/i.test(whole),
            marks:/\b(she|her) (got|scored|missed|answered)\b|\bscored\b|\b\d+ (of|out of) \d+ (right|correct)\b|\bgrade[ds]? (was|of)\b/i.test(whole),
            british:/\b(colour|favourite|practise|organise|grey|metre|centre)\b/i.test(whole), bang:/!/.test(whole),
            readOnly:/read for what they ask only/.test(window.__shipped[GID].parentNote.text),
            driveId:/[A-Za-z0-9_-]{28,}/.test(whole)}; }, {T,GID});
  ck('no name, title, school, Drive id, mark or score; American spelling; no exclamation marks; the packet note says read for what it asks',
     !priv.names && !priv.marks && !priv.british && !priv.bang && priv.readOnly && !priv.driveId, priv);

  let bad=0;
  out.forEach(r=>{ if(!r.ok){ bad++; console.log('FAIL', r.n, '→', JSON.stringify(r.got).slice(0,600)); } else console.log('  ok', r.n); });
  console.log(`${out.length} assertions`); console.log(bad?`${bad} FAILURES`:'ALL PASS'); console.log('errors:', errs.length?errs:'none');
  await b.close(); process.exit(bad?1:0);
})();
