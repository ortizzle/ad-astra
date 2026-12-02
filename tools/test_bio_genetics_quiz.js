/* Biology 8 · Unit 7 Genetics Quiz Review (guide) and Unit 7-2: Punnett
   Square Practice (content/bio-unit-7-quiz.json, content/bio-unit-7b-punnett.json).

   Seeds the whole Biology shelf (every content/bio-*.json) and pins:
     * classId 'bio' (the v136 orphan trap), quarter 2, libv, NO status (these
       ship live at Chris's instruction, 12/2);
     * the quiz key letter for letter, options in the paper's order;
     * every cross re-derived HERE by crossing alleles, independently of the
       builder: the quiz's own crosses, every rescue variant's, and 7-2's;
     * the paper-entry grid, gradeGuide, the misses on the ladder and a fresh
       rescue variant for each;
     * tables: every table renders through graphNode with the right cell count
       and highlighted cells, a card's square shows on BOTH faces, and no
       question's or variant's table fills in a single box;
     * the shelf: numbered lessons (7-1 then 7-2), then the quiz review in the
       order:1 bucket with the other study guides;
     * a full round on 7-2, both decks, and a privacy/mark sweep.
   It also writes one screenshot of a Punnett-square card.

   Usage: node tools/test_bio_genetics_quiz.js <port> [screenshot.png] */
const { chromium } = require('playwright');
const fs = require('fs');
const PORT = process.argv[2] || 8417;
const SHOT = process.argv[3] || null;
const QID = 'unit-bio-u7-quiz', BID = 'unit-bio-u7b';
const MINE = ['content/bio-unit-7-quiz.json', 'content/bio-unit-7b-punnett.json'];
const BIO = fs.readdirSync(__dirname + '/../content').filter(f => /^bio-.*\.json$/.test(f)).map(f => 'content/' + f);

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
        if(MINE.includes(f)) shipped[r.id] = JSON.parse(JSON.stringify(r));
        else r.status='approved';
        delete r.releaseOn; put(r); });
    }
    saveLocal();
    window.__shipped = shipped;
    return Object.keys(shipped);
  }, {FILES:BIO, MINE});
  ck('both units are in the seeded store', seeded.includes(QID) && seeded.includes(BID), seeded);

  // ---- flags
  const flags = await p.evaluate(({QID,BID})=>{
    const f = id => { const u = window.__shipped[id]; return {classId:u.classId, quarter:u.quarter, libv:u.libv,
      status:('status' in u), guide:!!u.guide, book:!!u.book, order:u.order, title:u.title,
      live: units().some(x=>x.id===id), fresh: u.updatedAt < Date.now() - 3600e3}; };
    return {q:f(QID), b:f(BID)};
  }, {QID,BID});
  ck('classId bio and quarter 2 on both', flags.q.classId==='bio' && flags.b.classId==='bio' && flags.q.quarter===2 && flags.b.quarter===2, flags);
  ck('both ship live: no status field, libv 1, updatedAt stamped in the past, visible to her',
     !flags.q.status && !flags.b.status && flags.q.libv===1 && flags.b.libv===1 && flags.q.fresh && flags.b.fresh && flags.q.live && flags.b.live, flags);
  ck('the quiz review is a guide (book, order 1); 7-2 is an ordinary numbered lesson',
     flags.q.guide && flags.q.book && flags.q.order===1 && !flags.b.guide && !flags.b.order
     && flags.q.title==='Biology 8 · Unit 7 Genetics Quiz Review' && /^Biology 8 · Unit 7-2: /.test(flags.b.title), flags);

  // ---- the key, letter for letter, and the paper's option order
  const key = await p.evaluate((QID)=>{
    const u = window.__shipped[QID];
    return {letters: u.questions.map(q=>'ABCD'[q.ans]).join(''), n:u.questions.length,
            q3d: u.questions[2].opts[3], q8: u.questions[7].opts,
            stems: u.questions.map(q=>q.q.slice(0,8))};
  }, QID);
  ck('the answer key is BBCBDACCCBCDBCA, all 15 questions', key.letters==='BBCBDACCCBCDBCA' && key.n===15, key.letters);
  ck('options are the paper\'s: Q3 still ends on "All of the above are true." and Q8 keeps its four rows in order',
     key.q3d==='All of the above are true.' && /^Females with and without/.test(key.q8[0]) && /^Females without hemophilia, males with hemophilia$/.test(key.q8[3]), key);
  ck('every stem carries its paper number', key.stems.every((s,i)=>s.startsWith('Q'+(i+1)+' — ')), key.stems);

  // ---- every cross, re-derived here
  const crosses = await p.evaluate(({QID,BID})=>{
    const cap = c => c !== c.toLowerCase();
    // one gene: two-letter genotypes; dominant look if any capital
    const mono = (a,b) => { const r=[]; for(const x of a) for(const y of b) r.push(x+y); return r; };
    const pct = (n,t) => (100*n/t) + '%';
    const domPct = (a,b) => { const bx=mono(a,b); return pct(bx.filter(z=>[...z].some(cap)).length, bx.length); };
    const recPct = (a,b) => { const bx=mono(a,b); return pct(bx.filter(z=>![...z].some(cap)).length, bx.length); };
    const hetPct = (a,b) => { const bx=mono(a,b); return pct(bx.filter(z=>z[0]!==z[1]).length, bx.length); };
    const homRecPct = (a,b,r) => { const bx=mono(a,b); return pct(bx.filter(z=>z===r+r).length, bx.length); };
    const type = z => { const s=new Set(z); return s.has('A')&&s.has('B')?'AB':s.has('A')?'A':s.has('B')?'B':'O'; };
    const blood = (a,b) => { const c={}; mono(a,b).forEach(z=>{ const t=type(z); c[t]=(c[t]||0)+25; }); return c; };
    // X-linked: mother ['N','n'] alleles, father allele or 'Y'
    const xl = (mom, dad) => { const bx=[]; for(const m of mom) for(const d of dad) bx.push([m,d]);
      const sons=bx.filter(z=>z[1]==='Y'), daus=bx.filter(z=>z[1]!=='Y');
      const aff = z => z.filter(a=>a!=='Y').every(a=>!cap(a));
      const car = z => !aff(z) && z.some(a=>a!=='Y' && !cap(a));
      return {all:pct(bx.filter(aff).length,4), sons:pct(sons.filter(aff).length,sons.length),
              daus:pct(daus.filter(aff).length,daus.length), dausCar:pct(daus.filter(car).length,daus.length)}; };
    // two genes
    const gam = g => { const out=[]; for(const a of g.slice(0,2)) for(const b of g.slice(2,4)) out.push(a+b); return out; };
    const look = (g1,g2) => { const res=[]; for(const s of gam(g1)) for(const t of gam(g2))
      res.push((cap(s[0])||cap(t[0])?'D':'r')+(cap(s[1])||cap(t[1])?'D':'r')); return res; };
    const di = (g1,g2) => { const L=look(g1,g2), c=k=>L.filter(x=>x===k).length; return [c('DD'),c('Dr'),c('rD'),c('rr')]; };
    const ratio = a => { const g=a.reduce((x,y)=>{ const h=(p,q)=>q?h(q,p%q):p; return h(x,y); }); return a.map(x=>x/g).join(' : '); };

    const Q = window.__shipped[QID].questions, B = window.__shipped[BID].questions;
    const ansOf = q => q.opts[q.ans];
    const vAns = q => q.variant.opts[q.variant.ans];
    const find = (arr, re) => arr.find(q=>re.test(q.q));
    const bl = c => ['A','AB','B','O'].filter(t=>c[t]).map(t=>t);
    const res = [];
    const push = (name, got, want) => res.push({name, got, want, ok: got===want});
    // the paper's crosses
    push('Q2 Aa × Aa recessive', ansOf(Q[1]), recPct('Aa','Aa'));
    push('Q4 OO × AB types', ansOf(Q[3]), 'Types ' + bl(blood('OO','AB')).join(' and '));
    push('Q7 XnXn × XNY colorblind child', ansOf(Q[6]), xl(['n','n'],['N','Y']).all);
    const q8 = xl(['H','h'],['H','Y']);   // her mother had it, so she is a carrier
    push('Q8 phenotypes', ansOf(Q[7]), (q8.daus==='0%' ? 'Females without hemophilia' : 'Females with and without hemophilia')
          + ', males ' + (q8.sons==='50%' ? 'with and without hemophilia' : q8.sons==='100%' ? 'with hemophilia' : 'without hemophilia'));
    push('Q9 Rr × RR pink', ansOf(Q[8]), hetPct('Rr','RR'));
    const codom = [...new Set(mono('FP','FP').map(z=>[...z].sort().join('')))].sort().join(', ');
    push('Q11 codominant genotypes', ansOf(Q[10]), codom);
    const q12 = blood('AO','BO');
    push('Q12 AO × BO', ansOf(Q[11]), ['A','AB','B','O'].every(t=>q12[t]===25) ? '25% of each type' : JSON.stringify(q12));
    push('Q14 ww × Ww widow\'s peak', ansOf(Q[13]), domPct('ww','Ww'));
    // the rescue variants
    push('V2 Rr × Rr red', vAns(Q[1]), domPct('Rr','Rr'));
    push('V4 AB × AB types', vAns(Q[3]), 'Types ' + bl(blood('AB','AB')).join(', ').replace(/, (\w+)$/,' and $1'));
    push('V7 hh mother × HY daughters carriers', vAns(Q[6]), xl(['h','h'],['H','Y']).dausCar);
    const v8 = xl(['N','N'],['n','Y']);
    push('V8 NN × nY everyone normal', vAns(Q[7]), v8.all==='0%' ? 'Every child has normal vision' : '?');
    push('V9 pink × pink white', vAns(Q[8]), homRecPct('Rr','Rr','r'));
    const v12 = blood('AO','OO');
    push('V12 AO × OO', vAns(Q[11]), `${v12.A}% type A, ${v12.O}% type O`);
    push('V14 bb × BB black', vAns(Q[13]), domPct('bb','BB'));
    // Unit 7-2
    push('7-2 RrYy gametes', ansOf(find(B,/RrYy/)), gam('RrYy').join(', '));
    push('7-2 PpCc × PpCc ratio', ansOf(find(B,/Two PpCc plants are crossed\. What phenotype ratio/)), ratio(di('PpCc','PpCc')));
    push('7-2 PpCc × PpCc both recessive', ansOf(find(B,/green stem AND potato/)), di('PpCc','PpCc')[3] + '/16');
    push('7-2 PpCc × ppcc ratio', ansOf(find(B,/PpCc plant is crossed with a ppcc/)), ratio(di('PpCc','ppcc')));
    const pc = di('PPCc','ppCc');
    push('7-2 PPCc × ppCc purple and potato', ansOf(find(B,/PPCc plant is crossed with a ppCc/)), pct(pc[1], 16));
    const unc = ((parseFloat(domPct('TT','Tt')) + parseFloat(domPct('Tt','Tt')))/2) + '%';
    push('7-2 uncertain TT/Tt × Tt', ansOf(find(B,/equally likely to be TT or Tt/)), unc);
    push('7-2 XDXd × XDY daughters carriers', ansOf(find(B,/carrier mother/)), xl(['D','d'],['D','Y']).dausCar);
    push('7-2 XDXD × XdY son affected', ansOf(find(B,/An affected father/)), xl(['D','D'],['d','Y']).sons);
    const abbo = blood('AB','BO');
    push('7-2 AB × BO', ansOf(find(B,/type AB blood has children with a parent whose genotype is BO/)),
         `${abbo.A}% type A, ${abbo.AB}% type AB, ${abbo.B}% type B`);
    push('7-2 two type A parents, type O child', ansOf(find(B,/their child has type O/)), blood('AO','AO').O ? 'Both AO' : '?');
    push('7-2 152 : 48 is about 3 : 1 → Pp × Pp', ansOf(find(B,/152 purple/)),
         Math.round(152/48)===3 && recPct('Pp','Pp')==='25%' ? 'Pp × Pp' : '?');
    return res;
  }, {QID,BID});
  const badX = crosses.filter(c=>!c.ok);
  ck(`every cross re-derived here matches the shipped answer (${crosses.length} crosses: the quiz's, its variants', and 7-2's)`, !badX.length, badX);

  // ---- variants
  const vars = await p.evaluate((QID)=>{
    const u = window.__shipped[QID];
    return u.questions.map(q=>({id:q.id, ok: !!q.variant && q.variant.opts.length===4 && new Set(q.variant.opts).size===4
      && q.variant.ans>=0 && q.variant.ans<4 && q.variant.q!==q.q.replace(/^Q\d+ — /,'')
      && q.variant.steps.length>=3 && q.variant.steps.length<=6 && /^\*\*/.test(q.variant.ex.main)
      && !/\b(all|none) of the above\b/i.test(JSON.stringify(q.variant))}));
  }, QID);
  ck('every question has a fresh, well-formed four-option rescue variant with no positional reference', vars.every(v=>v.ok), vars.filter(v=>!v.ok));

  // ---- the paper-entry grid, grading, and the rescue round
  const grid = await p.evaluate((QID)=>{
    go('guideentry', {unitId:QID, classId:'bio'});
    const rows = [...document.querySelectorAll('#screen .grow')];
    const labels = rows.map(r=>r.querySelector('.gn').textContent);
    const four = rows.every(r=>r.querySelectorAll('.gopt button').length===4);
    const tall = [...document.querySelectorAll('#screen .gopt button')].every(x=>x.getBoundingClientRect().height>=44);
    rows[6].querySelectorAll('.gopt button')[2].click();
    const a = guidePass(QID).answers || {};
    return {labels, four, tall, set7: a['q7']===2};
  }, QID);
  ck('the entry grid has rows 1-15, four 44px letters each, and a tap on row 7 records C against Q7',
     JSON.stringify(grid.labels)===JSON.stringify(Array.from({length:15},(_,i)=>String(i+1))) && grid.four && grid.tall && grid.set7, grid);

  const pass = await p.evaluate((QID)=>{
    const u = DATA.records[QID];
    const wrong = ['q2','q8','q12'];
    u.questions.forEach(q=>guideSet(u.id, q.id, wrong.includes(q.id) ? (q.ans+1)%4 : q.ans));
    gradeGuide(u);
    const lg = logs().filter(l=>l.unitId===u.id)[0];
    const misses = all('miss').filter(m=>m.unitId===u.id).map(m=>m.qid).sort();
    const rq = buildRescueUnit(u.id);
    return {correct:lg && lg.correct, total:lg && lg.total, paper:!!(lg && lg.paper), misses,
            rescue: rq ? rq.questions.length : 0,
            fresh: !!rq && rq.questions.every(rv=>{ const o=u.questions.find(q=>'rv_'+q.id===rv.id);
              return o && rv.q!==o.q && rv.opts.length===4; }),
            tableInRescue: !!rq && rq.questions.some(rv=>rv.graph && rv.graph.table)};
  }, QID);
  ck('a paper pass with three misses grades 12 of 15 as a paper pass', pass.correct===12 && pass.total===15 && pass.paper, pass);
  ck('the three misses land on the ladder against q2, q8 and q12', JSON.stringify(pass.misses)===JSON.stringify(['q12','q2','q8']), pass.misses);
  ck('the rescue round asks a fresh variant for each, and the variants carry their blank squares',
     pass.rescue===3 && pass.fresh && pass.tableInRescue, pass);

  // ---- tables
  const tables = await p.evaluate(({QID,BID})=>{
    const items = [];
    [QID,BID].forEach(id=>{ const u=window.__shipped[id];
      u.cards.forEach(c=>c.graph && items.push({where:id+' '+c.id, g:c.graph, kind:'card'}));
      u.questions.forEach(q=>{ if(q.graph) items.push({where:id+' '+q.id, g:q.graph, kind:'q'});
        if(q.variant && q.variant.graph) items.push({where:id+' '+q.id+'.variant', g:q.variant.graph, kind:'q'}); }); });
    const host = document.getElementById('screen'); host.innerHTML='';
    const res = items.map(it=>{
      const n = graphNode(it.g); if(!n) return {where:it.where, ok:false, why:'no node'};
      host.appendChild(n);
      if(!it.g.table) return {where:it.where, ok: !!n.querySelector('svg polyline'), kind:'chart', bar:true};
      const t = it.g.table;
      const want = (t.head?t.head.length:0) + t.rows.reduce((s,r)=>s+r.length,0);
      const got = n.querySelectorAll('th,td').length;
      const hl = n.querySelectorAll('td.hl,th.hl').length;
      const blank = it.kind==='q' ? [...n.querySelectorAll('td')].every(td=>td.textContent==='?') : null;
      return {where:it.where, kind:it.kind, ok: got===want && hl===(t.hl||[]).length && n.classList.contains('tbl'),
              got, want, hl, wantHl:(t.hl||[]).length, blank};
    });
    return res;
  }, {QID,BID});
  const tbls = tables.filter(t=>!t.bar);
  ck(`every table renders with its exact cell count and highlighted cells (${tbls.length} tables, ${tables.length-tbls.length} bar charts)`,
     tables.every(t=>t.ok) && tbls.length>=40, tables.filter(t=>!t.ok));
  ck('no question or variant table fills in a box: every cell is "?"',
     tbls.filter(t=>t.kind==='q').every(t=>t.blank) && tbls.filter(t=>t.kind==='q').length>=20, tbls.filter(t=>t.kind==='q' && !t.blank));
  ck('cards carry filled squares with highlighted cells', tbls.filter(t=>t.kind==='card' && t.hl>0).length>=10, tbls.filter(t=>t.kind==='card').length);

  // ---- the shelf
  const shelf = await p.evaluate(({QID,BID})=>{
    go('shelf', {classId:'bio', series:'Biology 8', open:QID});
    const stops = [...document.querySelectorAll('#screen .stop')].map(s=>({t:s.querySelector('.t').textContent, prep:s.classList.contains('prep')}));
    const oc = document.getElementById('shelfopen');
    const sh = shelvesFor('bio');
    const book = sh.shelves.find(s=>s.name==='Biology 8');
    return {stops, ids: book ? book.units.map(u=>u.id) : [], loose: sh.loose.map(u=>u.id),
            band: !!oc && !!oc.querySelector('.prepband')};
  }, {QID,BID});
  const ids = shelf.ids;
  const iQ = ids.indexOf(QID), iB = ids.indexOf(BID), i71 = ids.indexOf('unit-bio-u7');
  const lastLesson = Math.max(...['unit-bio-u1','unit-bio-u1b','unit-bio-u2','unit-bio-u3','unit-bio-u3c','unit-bio-u4','unit-bio-u5','unit-bio-u6','unit-bio-u7',BID].map(x=>ids.indexOf(x)));
  ck('7-2 shelves straight after 7-1 as the last numbered lesson', i71>=0 && iB===i71+1 && lastLesson===iB, ids);
  ck('the quiz review trails every numbered lesson, in the order:1 bucket with the other study guides',
     iQ>lastLesson && ['unit-bio-q1','unit-bio-sgt1','unit-bio-sgt2'].every(x=>ids.indexOf(x)>lastLesson) && !shelf.loose.includes(QID) && !shelf.loose.includes(BID), ids);
  ck('the quiz review\'s stop is gold-ringed and its open card wears the prep band',
     shelf.stops.some(s=>/Genetics Quiz Review/.test(s.t) && s.prep) && shelf.band, shelf.stops);

  // ---- a full round on 7-2, by tapping
  const round = await p.evaluate(async (BID)=>{
    const sleep = ms => new Promise(r=>setTimeout(r,ms));
    quizState = null; ctx.pre = null;
    go('quiz', {unitId:BID, classId:'bio'}); await sleep(20);
    if(!quizState) return {built:false};
    const u = unitFor(BID); const n = quizState.order.length;
    let right=0, steps=0, tablesSeen=0;
    while(view==='quiz' && steps++<40){
      const q = u.questions[quizState.order[quizState.i]];
      if(document.querySelector('#screen .gtable')) tablesSeen++;
      const bt = [...document.querySelectorAll('#screen .opt:not([disabled])')].find(x=>x.lastChild && x.lastChild.textContent===q.opts[q.ans]);
      if(!bt) return {stuck:q.id};
      bt.click(); await sleep(5);
      if(quizState.answered===q.ans) right++;
      const next = document.getElementById('qnext'); if(!next) return {stuck:'next'};
      const last = quizState.i===n-1; next.click(); await sleep(10);
      if(last) break;
    }
    const lg = Object.values(DATA.records).filter(r=>r.type==='log' && r.unitId===BID && !r.deleted);
    return {built:true, n, right, logged:lg.length, tablesSeen};
  }, BID);
  ck('a full 7-2 round plays by tapping, every answer scores, and it logs', round.built && round.n>0 && round.right===round.n && round.logged>=1, round);

  // ---- both decks, and a square on both faces
  const deck = await p.evaluate(async ({QID,BID})=>{
    const res = {overflow:[]};
    for(const id of [QID,BID]){
      go('cards', {unitId:id, classId:'bio'});
      const total = DATA.records[id].cards.length; let seen=0, both=0;
      for(let k=0;k<total;k++){
        cardState.i=k; cardState.flipped=false; render(); await new Promise(r=>setTimeout(r,4));
        const c = DATA.records[id].cards[cardState.order[k]];
        const faces = [...document.querySelectorAll('#screen .face')];
        if(faces.length) seen++;
        if(c.graph && c.graph.table && faces.length>=2 && faces.every(f=>f.querySelector('.gtable'))) both++;
        faces.forEach(f=>f.querySelectorAll('.graph-wrap').forEach(w=>{ const t=w.querySelector('table')||w.querySelector('svg');
          if(t && t.getBoundingClientRect().right > w.getBoundingClientRect().right + 1) res.overflow.push(id+' '+c.id); }));
      }
      res[id] = {total, seen, both, withTable: DATA.records[id].cards.filter(c=>c.graph&&c.graph.table).length};
    }
    return res;
  }, {QID,BID});
  ck('both decks walk to the end, and every card with a table shows it on both faces',
     [QID,BID].every(id=>{ const d=deck[id]; return d.seen===d.total && d.both===d.withTable && d.withTable>0; }), deck);
  ck('no card\'s table or chart runs past its paper on a 390px phone', !deck.overflow.length, deck.overflow);

  // every question's (and variant's) table, on the real quiz screen
  const qfit = await p.evaluate(async ({QID,BID})=>{
    const bad = []; let seen = 0;
    for(const id of [QID,BID]){
      quizState = null; ctx.pre = null;
      go('quiz', {unitId:id, classId:'bio'}); await new Promise(r=>setTimeout(r,20));
      const u = unitFor(id);
      u.questions.forEach((q,i)=>{ if(!q.graph) return;
        quizState.order = u.questions.map((_,k)=>k); quizState.i = i; quizState.answered = null; render();
        const w = document.querySelector('#screen .graph-wrap'); if(!w) { bad.push(id+' '+q.id+' none'); return; }
        seen++;
        const t = w.querySelector('table')||w.querySelector('svg');
        if(t.getBoundingClientRect().right > w.getBoundingClientRect().right + 1) bad.push(id+' '+q.id); });
      quizState = null; go('today');
    }
    return {bad, seen};
  }, {QID,BID});
  ck('every question with a table or chart shows it on the quiz screen without running past its paper', !qfit.bad.length && qfit.seen>=15, qfit);

  // ---- privacy and marks
  const priv = await p.evaluate(({QID,BID})=>{
    const whole = JSON.stringify(window.__shipped[QID]) + JSON.stringify(window.__shipped[BID]);
    return { names: /\b(Ortiz|Sedona|River)\b|\b(Mr|Mrs|Ms|Dr)\.\s|@|\brm \d|\broom \d/i.test(whole),
             marks: /\b(she|her) (got|scored|missed|answered)\b|\bscored\b|points? (out of|possible)|graded randomly|\b\d+ (of|out of) \d+ (right|correct)\b/i.test(whole),
             readNote: /read for its questions only/.test(window.__shipped[QID].parentNote.text) && /read for its questions only/.test(window.__shipped[BID].parentNote.text),
             british: /\b(colour|favourite|practise|organise|grey)\b/i.test(whole) };
  }, {QID,BID});
  ck('no name, teacher, room, mark or score anywhere, both notes say read for questions only, American spelling',
     !priv.names && !priv.marks && priv.readNote && !priv.british, priv);

  // ---- one screenshot of a Punnett-square card
  if(SHOT){
    await p.evaluate(async ()=>{
      document.querySelectorAll('.modal-overlay,.toast').forEach(n=>n.remove());
      const id = 'unit-bio-u7-quiz';
      go('cards', {unitId:id, classId:'bio'});
      const cs = DATA.records[id].cards; const want = cs.findIndex(c=>/Two heterozygous parents/.test(c.term));
      cardState.i = cardState.order.indexOf(want); cardState.flipped=false; render();
      await new Promise(r=>setTimeout(r,300)); window.scrollTo(0,0);
    });
    await p.screenshot({path:SHOT, fullPage:true});
  }

  let bad=0;
  out.forEach(r=>{ if(!r.ok){ bad++; console.log('FAIL', r.n, '→', JSON.stringify(r.got).slice(0,500)); }
                   else console.log('  ok', r.n); });
  console.log(`${out.length} assertions`);
  console.log(bad ? `${bad} FAILURES` : 'ALL PASS');
  console.log('errors:', errs.length ? errs : 'none');
  await b.close();
  process.exit(bad ? 1 : 0);
})();
