/* Latin I · Roman Numerals and Latin I · The Roman Banquet (12/2).
   Built by tools/builders/build_latin_dec.py from the two Latin I class decks.

   Seeds the whole Latin shelf (the library's latin-* files plus these two,
   which are not in CONTENT_LIBRARY yet) and pins:
   - classId, live (no status), quarter 2, libv, round, the shelf order
   - every numeral conversion re-derived by THIS file's own converter, and
     every offered slip different from the answer
   - the deck's own example numbers never used in a graded conversion
   - tables rendering on cards and questions, and no question's table
     printing its own answer
   - answers across all four slots, unique options, no back/positional refs
   - sp on every single-Latin-term card
   - a full round and the deck on both units, and a privacy sweep */
const { chromium } = require('playwright');
const PORT = process.argv[2] || 8418;
const IDS = ['unit-latin-numerals', 'unit-latin-banquet'];
const MINE = ['content/latin-numerals.json', 'content/latin-banquet.json'];

// independent converter: greedy from a table built here, parse by look-ahead
const R = [[1000,'M'],[900,'CM'],[500,'D'],[400,'CD'],[100,'C'],[90,'XC'],[50,'L'],[40,'XL'],[10,'X'],[9,'IX'],[5,'V'],[4,'IV'],[1,'I']];
const toR = n => R.reduce((s,[v,r]) => { while(n>=v){ s+=r; n-=v; } return s; }, '');
const V = {I:1,V:5,X:10,L:50,C:100,D:500,M:1000};
const fromR = s => [...s].reduce((t,c,i)=> t + (i+1<s.length && V[s[i+1]]>V[c] ? -V[c] : V[c]), 0);
const okR = s => /^[IVXLCDM]+$/.test(s) && toR(fromR(s)) === s;
const num = t => +String(t).replace(/,/g,'');
const DECK = new Set([...Array(20).keys()].map(i=>i+1).concat([30,40,50,60,70,80,90,100,200,300,400,500,600,700,800,1000,22,35,101,93,45,44,99,21,37,52,43,89,98]));

(async () => {
  const b = await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/opt/pw-browsers/chromium'});
  const p = await b.newPage({viewport:{width:390,height:844}});
  const errs=[]; p.on('pageerror',e=>errs.push(String(e.message)));
  await p.goto(`http://localhost:${PORT}/index.html`,{waitUntil:'domcontentloaded'});
  await p.addScriptTag({path:__dirname+'/seed.js'}); await p.waitForTimeout(300);
  const out=[]; const ck=(n,ok,got)=>out.push({n,ok:!!ok,got});

  const seeded = await p.evaluate(async (MINE)=>{
    const files = CONTENT_LIBRARY.filter(f=>/latin-/.test(f)).concat(MINE);
    for(const f of files){
      const j = await (await fetch(f,{cache:'no-store'})).json();
      Object.values(j.records).forEach(r=>{ if(r&&r.type){ if(r.status==='draft') r.status='approved'; put(r); } });
    }
    saveLocal();
    return true;
  }, MINE);
  const units = await p.evaluate(IDS=>IDS.map(id=>JSON.parse(JSON.stringify(DATA.records[id]))), IDS);
  const [NU, BU] = units;
  for(const u of units){
    ck(`${u.id}: classId latin, live (no status), quarter 2, libv 1, round 10`,
       u.classId==='latin' && !('status' in u) && u.quarter===2 && u.libv===1 && u.round===10,
       {c:u.classId,s:u.status,q:u.quarter,l:u.libv,r:u.round});
    ck(`${u.id}: 12–20 cards and 15–22 questions`, u.cards.length>=12 && u.cards.length<=20 && u.questions.length>=15 && u.questions.length<=22, [u.cards.length,u.questions.length]);
    // put() re-stamps updatedAt in the store, so read the shipped file's own stamp
    const fileStamp = Object.values(require('fs').existsSync(__dirname+'/../'+MINE[IDS.indexOf(u.id)]) ? JSON.parse(require('fs').readFileSync(__dirname+'/../'+MINE[IDS.indexOf(u.id)],'utf8')).records : {})[0].updatedAt;
    ck(`${u.id}: the shipped updatedAt is stamped hours in the past`, fileStamp < Date.now() - 2*3600e3, fileStamp);
    const mc = u.questions.filter(q=>(q.kind||'mc')==='mc');
    const slots=[0,0,0,0]; mc.forEach(q=>slots[q.ans]++);
    ck(`${u.id}: answers spread across all four slots`, slots.every(n=>n>0), slots);
    ck(`${u.id}: every MC/order question has four unique options`,
       u.questions.filter(q=>q.kind!=='spell').every(q=>q.opts.length===4 && new Set(q.opts).size===4), null);
    ck(`${u.id}: no back-references or positional references`,
       !u.questions.some(q=>/^(the same|that same|for that|using the same)/i.test(q.q) || /of the above|(first|second|last) option/i.test(JSON.stringify(q))), null);
    ck(`${u.id}: 3–6 steps, bold explanations, bold card leads`,
       u.questions.every(q=>q.steps.length>=3&&q.steps.length<=6&&q.ex.main.startsWith('**')) && u.cards.every(c=>c.def.startsWith('**')), null);
    ck(`${u.id}: order questions stored in order with ans 0`, u.questions.filter(q=>q.kind==='order').every(q=>q.ans===0), null);
    // stems never contain their own answer (spell excepted: there the answer is typed)
    const self = u.questions.filter(q=>q.kind!=='spell' && q.q.toLowerCase().includes(String(q.opts[q.ans]).toLowerCase()));
    ck(`${u.id}: no stem contains its own correct answer`, !self.length, self.map(q=>q.id));
  }

  // ---- numerals, re-derived independently
  const conv = NU.questions.map(q=>{
    let m;
    if((m = q.q.match(/^Which Roman numeral is ([\d,]+)\?$/)) || (m = q.q.match(/^Type the Roman numeral for ([\d,]+)\.$/))){
      const n = num(m[1]), a = q.opts[q.ans];
      return {id:q.id, n, kind:'write', right: a===toR(n), wrongsDiffer: q.opts.every((o,i)=>i===q.ans || (o!==a && !(okR(o) && fromR(o)===n)))};
    }
    if((m = q.q.match(/^What number is ([IVXLCDM]+)\?$/))){
      const n = fromR(m[1]);
      return {id:q.id, n, kind:'read', right: okR(m[1]) && num(q.opts[q.ans])===n, wrongsDiffer: q.opts.every((o,i)=>i===q.ans || num(o)!==n)};
    }
    if(/numeral is 2,005|correct way to write/.test(q.q)){
      const n = num(q.q.match(/([\d,]{2,})/)[1]), a=q.opts[q.ans];
      return {id:q.id, n, kind:'write', right:a===toR(n), wrongsDiffer:q.opts.every((o,i)=>i===q.ans || fromR(o)!==n || !okR(o))};
    }
    return null;
  }).filter(Boolean);
  ck('at least seven conversions, each answer re-derived by an independent converter', conv.length>=7 && conv.every(c=>c.right), conv);
  ck('every wrong option on a conversion is a different number or an illegal numeral', conv.every(c=>c.wrongsDiffer), conv.filter(c=>!c.wrongsDiffer));
  ck('no graded conversion reuses a number the deck prints', conv.every(c=>!DECK.has(c.n)), conv.map(c=>c.n));
  const ord = NU.questions.find(q=>q.kind==='order');
  ck('the numeral ranking really is smallest to largest, every numeral legal', ord && ord.opts.every(okR) && ord.opts.map(fromR).every((v,i,a)=>!i||a[i-1]<v), ord && ord.opts.map(fromR));
  const rules = NU.questions.find(q=>/breaks the rules/.test(q.q));
  ck('the rule-breaker question has exactly one illegal numeral, and it is the answer', rules && rules.opts.filter(o=>!okR(o)).length===1 && !okR(rules.opts[rules.ans]), rules && rules.opts);
  const il = NU.questions.find(q=>/as IL/.test(q.q));
  ck('the IL slip is explained as XL + IX', il && /XL \+ IX/.test(il.opts[il.ans]) && toR(49)==='XLIX', il && il.opts[il.ans]);
  const sym = NU.cards.find(c=>/seven Roman numerals/.test(c.term));
  ck('the symbol chart pairs each numeral with its value', sym && sym.graph.table.rows.every(([r,v])=>V[r]===num(v)) && sym.graph.table.rows.length===7, sym && sym.graph.table.rows);
  const pairs = NU.cards.find(c=>/six subtracting pairs/.test(c.term));
  ck('the six subtracting pairs table is correct and tagged added', pairs && pairs.from==='added' && pairs.graph.table.rows.every(([p,,v])=>fromR(p)===num(v) && okR(p)) && pairs.graph.table.rows.length===6, pairs && pairs.graph.table.rows);
  const wcard = NU.cards.find(c=>/one place at a time/.test(c.term));
  ck('the place-value card\'s numerals add up to its number', wcard && wcard.graph.table.rows[1].join('')===toR(3847), wcard && wcard.graph.table.rows);
  const tens = NU.cards.find(c=>/Tens and hundreds/.test(c.term));
  ck('the tens-and-hundreds table matches the converter on every row', tens && tens.graph.table.rows.every(([d,o,t,h])=>o===toR(+d)&&t===toR(10*d)&&h===toR(100*d)), null);
  ck('the parent note names the octaginta and dua spellings', /octaginta/.test(NU.parentNote.text) && /dua\b/.test(NU.parentNote.text), null);

  // ---- tables on questions never print their own answer; tables are many
  const qTables = units.flatMap(u=>u.questions.filter(q=>q.graph&&q.graph.table).map(q=>({u:u.id,id:q.id,ans:String(q.opts[q.ans]),cells:JSON.stringify(q.graph.table)})));
  ck('no question\'s table contains its own answer', qTables.length>=3 && qTables.every(t=>!t.cells.includes(t.ans)), qTables.map(t=>[t.id,t.ans]));
  const nTables = units.reduce((s,u)=>s+u.cards.filter(c=>c.graph&&c.graph.table).length+u.questions.filter(q=>q.graph&&q.graph.table).length,0);
  ck('at least 15 tables across the two units', nTables>=15, nTables);

  // ---- banquet content by its teaching
  const seat = BU.cards.find(c=>/Who lies on which couch/.test(c.term));
  const seatRows = seat && Object.fromEntries(seat.graph.table.rows);
  ck('seating: imus host and family, medius guests of honor, summus regular guests',
     seatRows && /host/.test(seatRows['lectus imus']) && /honor/.test(seatRows['lectus medius']) && /regular/.test(seatRows['lectus summus']), seatRows);
  const nine = BU.questions.find(q=>/At most, how many people/.test(q.q));
  ck('nine diners = 3 couches × 3 people', nine && nine.opts[nine.ans]==='9', nine && nine.opts[nine.ans]);
  const meals = BU.questions.find(q=>q.kind==='order');
  ck('the meals order runs ientāculum, prandium, cēna, mensae secundae', meals && meals.opts.join('|')==='ientāculum|prandium|cēna|mensae secundae', meals && meals.opts);
  const layout = BU.cards.find(c=>/from above/.test(c.term));
  ck('the U-shaped layout and the slaves serving are flagged added', layout && layout.from==='added', layout && layout.from);
  ck('garum tastes like soy or fish sauce; ketchup is only its popularity', (()=>{ const g=BU.questions.find(q=>/garum/.test(q.q)); return g && /Soy sauce or fish sauce/.test(g.opts[g.ans]); })(), null);

  // ---- sp on every single-Latin-term card
  const latinTerm = /^[a-zāēīōū ,]+$/;
  const noSp = units.flatMap(u=>u.cards.filter(c=>latinTerm.test(c.term) && !c.sp).map(c=>c.term));
  const spCount = units.reduce((s,u)=>s+u.cards.filter(c=>c.sp).length,0);
  ck('every Latin-term card carries a respelling, in the pronunciation unit\'s shape', !noSp.length && spCount>=20 && units.every(u=>u.cards.filter(c=>c.sp).every(c=>/^[A-Za-z .'-]+$/.test(c.sp))), {noSp, spCount});
  ck('spell answers are plain letters only', units.every(u=>u.questions.filter(q=>q.kind==='spell').every(q=>/^[a-zA-Z]+$/.test(q.opts[0]))), null);

  // ---- shelf
  const shelf = await p.evaluate((IDS)=>{
    const sh = shelvesFor('latin');
    const book = sh.shelves.find(s=>s.name==='Latin I');
    go('shelf', {classId:'latin', series:'Latin I', open:IDS[0]});
    const stops = [...document.querySelectorAll('#screen .stop .t')].map(t=>t.textContent);
    return { units: book ? book.units.map(u=>u.title) : null, loose: sh.loose.map(u=>u.id), stops };
  }, IDS);
  const sorted = shelf.units && [...shelf.units].sort((a,b)=>a.localeCompare(b,undefined,{numeric:true}));
  ck('both shelve on Latin I beside the existing parts, in title order, nothing loose',
     shelf.units && shelf.units.length>=5 && ['Latin I · Roman Numerals','Latin I · The Roman Banquet'].every(t=>shelf.units.includes(t)) &&
     JSON.stringify(shelf.units)===JSON.stringify(sorted) && !shelf.loose.some(id=>IDS.includes(id)), shelf);

  // ---- render: a card table on both faces, question tables in the quiz
  const rend = await p.evaluate(async ()=>{
    const res = {};
    go('cards', {unitId:'unit-latin-numerals', classId:'latin'});
    const u = DATA.records['unit-latin-numerals'];
    const want = u.cards.findIndex(c=>/seven Roman numerals/.test(c.term));
    cardState.i = cardState.order.indexOf(want); render();
    res.faces = [...document.querySelectorAll('#screen .face')].map(f=>f.querySelectorAll('table.gtable').length);
    res.cells = [...document.querySelectorAll('#screen .face table.gtable')][0]?.querySelectorAll('td').length;
    res.wide = Math.max(...[...document.querySelectorAll('#screen table.gtable')].map(t=>t.getBoundingClientRect().right));
    const b = DATA.records['unit-latin-banquet'];
    quizState=null; go('quiz', {unitId:b.id, classId:'latin'});
    const tq = b.questions.findIndex(q=>q.graph&&q.graph.table);
    quizState.order[quizState.i] = tq; render();
    res.quizTable = !!document.querySelector('#screen table.gtable');
    res.quizHas = document.querySelector('#screen table.gtable')?.textContent;
    quizState=null;
    return res;
  });
  ck('a card\'s table renders on both flashcard faces', rend.faces.length===2 && rend.faces.every(n=>n===1) && rend.cells===7, rend);
  ck('no table runs past the 390px screen', rend.wide<=390, rend.wide);
  ck('a question\'s table renders in the quiz', rend.quizTable, rend.quizHas);

  // ---- play: a full round and the deck on each
  for(const id of IDS){
    const play = await p.evaluate(async (id)=>{
      const u = DATA.records[id];
      quizState = null;
      go('quiz', {unitId:id, classId:'latin'});
      let guard=0;
      while(view==='quiz' && guard++<120){
        const inp = document.querySelector('#screen input[type=text]');
        if(inp && quizState.answered===null){
          const q = u.questions[quizState.order[quizState.i]];
          inp.value = q.opts[0].toLowerCase(); inp.dispatchEvent(new Event('input'));
          document.querySelector('#screen .btn-primary').click();
          await new Promise(r=>setTimeout(r,8)); continue;
        }
        const opts=[...document.querySelectorAll('#screen .opt:not([disabled])')];
        if(opts.length) for(const o of opts){ o.click(); await new Promise(r=>setTimeout(r,4)); }
        await new Promise(r=>setTimeout(r,8));
        const next=document.querySelector('#screen .btn-primary, #screen .explain.go-on');
        if(next){ next.click(); await new Promise(r=>setTimeout(r,8)); continue; }
        if(!opts.length) break;
      }
      document.querySelectorAll('.modal-back, .modal').forEach(m=>m.remove());
      const l = all('log').filter(x=>x.unitId===id && x.mode==='quiz').pop();
      go('cards', {unitId:id, classId:'latin'});
      const n = cardState.order.length;
      let shown=0;
      for(let i=0;i<n;i++){ cardState.i=i; render(); if(document.querySelector('#screen .face')) shown++; }
      return { logged: !!l, total: l && l.total, n, shown };
    }, id);
    ck(`${id}: a full ten-question round plays through and logs`, play.logged && play.total===10, play);
    ck(`${id}: the whole deck renders card by card`, play.n>=12 && play.shown===play.n, play);
  }

  // spell accepts lower case for a Roman numeral
  const spl = await p.evaluate(()=>{
    const u = DATA.records['unit-latin-numerals'];
    const qi = u.questions.findIndex(q=>q.kind==='spell' && /^[IVXLCDM]+$/.test(q.opts[0]));
    quizState=null; go('quiz', {unitId:u.id, classId:'latin'});
    quizState.order[quizState.i] = qi; render();
    const inp = document.querySelector('#screen input[type=text]');
    inp.value = u.questions[qi].opts[0].toLowerCase(); inp.dispatchEvent(new Event('input'));
    document.querySelector('#screen .btn-primary').click();
    const r = quizState.answered === u.questions[qi].ans; quizState=null; return r;
  });
  ck('a Roman numeral typed in lower case is accepted', spl, spl);

  // privacy
  const whole = JSON.stringify(units);
  ck('no names, marks or links to people in either record', !/Ortiz|Sedona|River|Mr\.|Mrs\.|Ms\.|Dr\.|@|\bscored\b|she (got|wrote|answered)|\d+\s*out of\s*\d+/i.test(whole), null);

  // screenshot one table card at dsf 1
  const s = await b.newPage({viewport:{width:390,height:844}, deviceScaleFactor:1});
  await s.goto(`http://localhost:${PORT}/index.html`,{waitUntil:'domcontentloaded'});
  await s.waitForTimeout(300);
  await s.evaluate(async (MINE)=>{
    for(const f of MINE){ const j = await (await fetch(f,{cache:'no-store'})).json(); Object.values(j.records).forEach(r=>put(r)); }
    go('cards', {unitId:'unit-latin-banquet', classId:'latin'});
    const u = DATA.records['unit-latin-banquet'];
    cardState.i = cardState.order.indexOf(u.cards.findIndex(c=>/from above/.test(c.term))); render();
  }, MINE);
  await s.waitForTimeout(400);
  await s.screenshot({path: process.env.SHOT || '/tmp/latin_dec_table.png'});

  let bad=0;
  out.forEach(r=>{ if(!r.ok){ bad++; console.log('FAIL', r.n, '→', JSON.stringify(r.got).slice(0,500)); } else console.log('  ok', r.n); });
  console.log(bad ? `${bad} FAILURES` : 'ALL PASS');
  console.log('errors:', errs.length ? errs : 'none');
  await b.close();
  process.exit(bad ? 1 : 0);
})();
