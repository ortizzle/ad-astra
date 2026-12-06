/* Sedona's English 8 "Grammar Test" shelf, four parts, built from the class's
   grammar test practice deck (tools/builders/build_eng_grammar.py).

   These four ship LIVE (no `status`), by Chris's instruction of 12/2, so the
   test seeds them exactly as shipped and checks she can see them without any
   approval. Everything else is pinned by its TEACHING rather than by question
   id, plus the two rules the deck itself makes easy to break: no graded stem
   reuses one of the deck's own quotations, and nothing graded drills a point
   where the deck's answer key looked wrong (those live on cards only). */
const { chromium } = require('playwright');
const PORT = process.argv[2] || 8419;
const MINE = ['eng-grammar-verbals','eng-grammar-clauses','eng-grammar-commas','eng-grammar-agreement'];
const IDS = ['unit-eng-gram-verbals','unit-eng-gram-clauses','unit-eng-gram-commas','unit-eng-gram-agree'];
const NEIGHBOURS = ['eng-t1-plot','eng-t1-context','eng-t1-diction','eng-t1-tone',
                    'eng-t1-fig','eng-t1-sym','eng-t1-tkam','tkam-1','ww9-lesson-01'];
// Distinctive words from every one of the deck's quotations and model answers.
const DECK = /drakon|green poison|mossy ground|bookshelves|rightful place|bitterness|pogo|fighting monsters|Greenland|penguins|icebreaker|Nepos|Mithridates|Monte Cristo|cereal|raccoon|feet wet|Pikachu|electric shock|Mary likes|John Adams|George Washington|wander by|Rigby|Royal Guard|little bunnies|Jem\b|Atticus|make out what she|Boo Radley|solicitor|Animal Farm|Hero of Time|tigers|terminal|Max\b|loch ness|Running early|Peter\b|bird’s nest|fiery snow|Hunger Games|Harry/i;
(async () => {
  const b = await chromium.launch({executablePath: process.env.CHROMIUM_PATH || '/opt/pw-browsers/chromium'});
  const p = await b.newPage({viewport:{width:390,height:844}});
  const errs = []; p.on('pageerror', e => errs.push(String(e.message)));
  await p.goto(`http://localhost:${PORT}/index.html`, {waitUntil:'networkidle'});
  await p.waitForFunction(() => typeof DATA !== 'undefined' && DATA && DATA.records);
  const out = []; const ck = (n, ok, got) => out.push({n, ok: !!ok, got});

  const seed = await p.evaluate(async ({mine, nb, ids}) => {
    for (const f of nb) {   // the existing English shelf, approved as on her phone
      const j = await (await fetch('./content/'+f+'.json',{cache:'no-store'})).json();
      const u = Object.values(j.records).find(x=>x.type==='unit');
      u.status='approved'; u.updatedAt=Date.now()-1000; DATA.records[u.id]=u;
    }
    for (const f of mine) { // exactly as shipped: no status touched
      const j = await (await fetch('./content/'+f+'.json',{cache:'no-store'})).json();
      for (const u of Object.values(j.records)) DATA.records[u.id]=u;
    }
    saveLocal();
    const live = units().map(u=>u.id);
    return ids.map(id => { const u = DATA.records[id];
      return {id, live: live.includes(id), classId:u.classId, title:u.title, libv:u.libv,
              order:u.order, round:u.round, prep:!!u.prep, quarter:u.quarter,
              hasStatus:'status' in u, updatedAt:u.updatedAt, cards:u.cards, qs:u.questions,
              note:(u.parentNote||{}).text||'', blob:JSON.stringify(u)}; });
  }, {mine: MINE, nb: NEIGHBOURS, ids: IDS});
  const [V, C, M, A] = seed;
  const now = Date.now();

  ck('all four load under the real english classId', seed.every(u => u.classId === 'english'), seed.map(u=>u.classId));
  ck('all four ship live: no status field, and units() shows them unapproved',
     seed.every(u => !u.hasStatus && u.live), seed.map(u=>[u.hasStatus,u.live]));
  ck('prep:true, libv 1, quarter 2, round 10, no order on every part',
     seed.every(u => u.prep && u.libv === 1 && u.quarter === 2 && u.round === 10 && u.order == null),
     seed.map(u=>[u.prep,u.libv,u.quarter,u.round,u.order]));
  /* The rule is "in the past, never the future". An upper bound on how far
     past rotted this check two days after the files shipped. */
  ck('updatedAt is stamped in the past',
     seed.every(u => now - u.updatedAt > 2.5*3600e3),
     seed.map(u => Math.round((now-u.updatedAt)/60000)+'m'));
  ck('every title carries the structural "Grammar Test · N " form',
     seed.every((u,i) => u.title.startsWith('Grammar Test · ' + (i+1) + ' ')), seed.map(u=>u.title));
  ck('12-15 cards and 14-20 questions per part, all three levels',
     seed.every(u => u.cards.length >= 12 && u.cards.length <= 15 && u.qs.length >= 14 && u.qs.length <= 20 &&
                     [1,2,3].every(lv => u.qs.some(q => q.lv === lv))),
     seed.map(u=>[u.cards.length,u.qs.length]));

  const shelf = await p.evaluate(() => {
    const s = shelvesFor('english');
    const f = n => (s.shelves.find(x=>x.name===n)||{units:[]}).units.map(u=>lessonLabel(u));
    return {names: s.shelves.map(x=>x.name), g: f('Grammar Test'), t1: f('Test 1').length,
            loose: s.loose.map(u=>u.title)};
  });
  ck('a "Grammar Test" shelf holds the four parts, ascending 1..4',
     shelf.g.length === 4 && shelf.g.every((l,i) => l.startsWith(String(i+1)+' ')), shelf.g);
  ck('the Test 1 shelf keeps its seven parts and nothing fell loose',
     shelf.t1 === 7 && shelf.loose.length === 0, shelf);

  const allQ = seed.reduce((a,u) => a.concat(u.qs), []);
  for (const u of seed) {
    const nm = u.title.split(' · ')[1].split(' ')[0];
    ck(nm + ': four unique options and a valid answer on every question',
       u.qs.every(q => (q.kind||'mc') === 'mc' && q.opts.length === 4 && new Set(q.opts).size === 4 && q.ans >= 0 && q.ans < 4),
       u.qs.filter(q => new Set(q.opts).size !== 4).map(q=>q.id));
    const slots = [0,1,2,3].map(i => u.qs.filter(q => q.ans === i).length);
    ck(nm + ': answers spread across all four slots', slots.every(n => n > 0), slots);
    ck(nm + ': every card leads with a bold answer, at most three bullets',
       u.cards.every(c => c.def.startsWith('**') && (c.def.match(/\n• /g)||[]).length <= 3),
       u.cards.filter(c => (c.def.match(/\n• /g)||[]).length > 3).map(c=>c.term));
  }
  ck('no stem opens on a neighbouring question’s scenario',
     !allQ.some(q => /^(That same|The same|For that same|Using the same|In the same)\b/i.test(q.q) || /that same/i.test(q.q)),
     allQ.filter(q => /same/i.test(q.q)).map(q=>q.q.slice(0,50)));
  ck('nothing points at a slide or the deck, and nothing refers to an option by position',
     !allQ.some(q => /\b(the|this) (slide|deck|worksheet|passage above)\b/i.test(q.q)) &&
     !allQ.some(q => /\b(all|none|both) of the above\b|\b(first|second|third|last) (option|choice|answer)\b/i
       .test([q.q, q.ex.main, q.ex.tip].concat(q.steps, q.opts).join(' '))), 'ok');
  ck('3-6 steps on every question, and every explanation leads bold',
     allQ.every(q => q.steps.length >= 3 && q.steps.length <= 6 && q.ex.main.startsWith('**')), 'ok');
  ck('no graded stem reuses one of the deck’s own quotations',
     !allQ.some(q => DECK.test(q.q)), allQ.filter(q => DECK.test(q.q)).map(q=>q.q.slice(0,60)));

  /* A stem may never hand over its answer: any grammar label that appears in
     the correct option and in no wrong option must not appear in the stem. */
  const TERMS = ['participial','gerund','infinitive','appositive','adjective clause','adverb clause',
                 'noun clause','nonessential','direct address','coordinate','dependent clause',
                 'direct object','object of the preposition','subject','past participial'];
  const leaks = allQ.filter(q => {
    const right = q.opts[q.ans].toLowerCase(), wrong = q.opts.filter((o,i)=>i!==q.ans).map(o=>o.toLowerCase());
    return TERMS.some(t => right.includes(t) && !wrong.some(w => w.includes(t)) && q.q.toLowerCase().includes(t));
  });
  ck('no stem names the label that is its own answer', leaks.length === 0, leaks.map(q=>q.q.slice(0,60)));

  /* Per part, by its teaching. */
  const terms = u => u.cards.map(c=>c.term);
  ck('verbals: participle, gerund and infinitive each have a card, plus the dangling modifier',
     ['Participle','Participial phrase','Gerund','Infinitive','Dangling modifier'].every(t => terms(V).includes(t)), terms(V));
  ck('verbals: the chart table gives each verbal its job',
     V.cards.some(c => c.graph && c.graph.table && c.graph.table.rows.length === 3 &&
       /adjective/.test(c.graph.table.rows[0][2]) && /noun/.test(c.graph.table.rows[1][2])), 'table');
  const vAns = V.qs.map(q => q.opts[q.ans]);
  ck('verbals: gerund jobs graded: subject, direct object, object of a preposition',
     vAns.some(a => /^Subject/.test(a)) && vAns.some(a => /^Direct object/.test(a)) &&
     vAns.some(a => /^Object of the preposition/.test(a)), vAns);
  ck('verbals: infinitive as adverb (modifying an adjective and a verb) and as adjective are graded',
     vAns.includes('The adjective “hot”') && vAns.some(a => /^Adverb modifying “woke”/.test(a)) &&
     vAns.some(a => /^Adjective modifying “place”/.test(a)), vAns);
  ck('verbals: a gerund-vs-participle question and a to + noun trap',
     V.qs.some(q => /GERUND rather than a participle/.test(q.q)) &&
     V.qs.some(q => /infinitive phrase\?/.test(q.q) && q.opts.some(o => /^to the /.test(o))), 'ok');
  ck('verbals: the electric-shock purpose infinitive is never graded after a noun object',
     !V.qs.some(q => /shock|uses an?/.test(q.q)), 'ok');

  ck('clauses: essential and nonessential clauses and appositives each have a card',
     ['Essential clause','Nonessential clause','Appositive','Essential appositive','Adjective clause','Who, whom, whose']
       .every(t => terms(C).includes(t)), terms(C));
  ck('clauses: the essential/nonessential table says commas on one side only',
     C.cards.some(c => c.graph && c.graph.table && /Commas/.test(c.graph.table.rows[0][0]) &&
       c.graph.table.rows[0][1] === 'No'), 'table');
  ck('clauses: commas come in pairs, and the meaning of commas is graded',
     C.qs.some(q => /punctuates its nonessential clause/.test(q.q)) &&
     C.qs.some(q => /more than one brother/.test(q.q)), 'ok');
  ck('clauses: who / whose choices are graded',
     C.qs.some(q => q.opts[q.ans] === 'who') && C.qs.some(q => q.opts[q.ans] === 'whose'), 'ok');
  ck('clauses: the disputed “where” and noun-clause points are on cards and graded nowhere',
     terms(C).includes('Noun clause') && terms(C).some(t => /Where/.test(t)) &&
     !C.qs.some(q => /^An adverb clause|^A noun clause/.test(q.opts[q.ans])), 'ok');

  ck('commas: every rule the deck applies has a card',
     ['Commas in a series','Coordinate adjectives','Cumulative adjectives','Comma before a coordinating conjunction',
      'Direct address','Mild interjections','Repeated words','Introductory phrases and clauses',
      'Appositives and nonessential clauses'].every(t => terms(M).includes(t)), terms(M));
  ck('commas: coordinate-vs-cumulative, “for” as a conjunction and the compound-predicate trap are graded',
     M.qs.some(q => /a cold, rainy afternoon/.test(q.opts[q.ans])) &&
     M.qs.some(q => /before “for,”/.test(q.q)) &&
     M.qs.some(q => /unnecessary comma/.test(q.q) && /, and raced/.test(q.opts[q.ans])), 'ok');
  ck('commas: the rule chart is a seven-row table',
     M.cards.some(c => c.graph && c.graph.table && c.graph.table.rows.length === 7), 'table');

  ck('agreement: fragments, parallel structure, agreement and reference each have a card',
     ['Sentence fragment','Parallel structure','Subject–verb agreement','Always-singular pronouns',
      'Some, any, none, all, most','“There is” and “there are”','Pronoun–antecedent agreement',
      'Unclear pronoun reference'].every(t => terms(A).includes(t)), terms(A));
  const aAns = A.qs.map(q => q.opts[q.ans]);
  ck('agreement: each → singular, SANAM both ways, and there are → plural are graded',
     aAns.includes('wears') && aAns.includes('has') && aAns.includes('roll') && aAns.includes('are') &&
     aAns.includes('its') && aAns.includes('it, means, they'), aAns);
  ck('agreement: the indefinite-pronoun table has its three columns',
     A.cards.some(c => c.graph && c.graph.table && c.graph.table.head.length === 3 &&
       /Depends/.test(c.graph.table.head[2])), 'table');

  ck('the parentNotes flag every key disagreement found in the deck',
     /by drinking/.test(V.note) && /electric-shock/.test(V.note) && /landing on my back/.test(V.note) &&
     /where/.test(C.note) && /realized/.test(C.note), 'notes');
  ck('every parentNote stands alone and says the deck prints no test date',
     seed.every(u => /no test date/.test(u.note) && !/^(The same|As in part)/.test(u.note)), 'notes');
  ck('privacy: no teacher or student name, no school, no score in any record',
     !seed.some(u => /Collins|Cassandra|Sedona|BASIS|\bMs\.|\bMr\.|\bMrs\.|she got|\d+\s*\/\s*\d+|\d+%|score/i.test(u.blob)),
     seed.filter(u => /Collins|Cassandra|Sedona|BASIS|\bMs\.|\bMr\.|she got|\d+%|score/i.test(u.blob)).map(u=>u.id));

  const gold = await p.evaluate(() => {
    go('shelf', {classId:'english', series:'Grammar Test', open:'unit-eng-gram-commas'});
    const stops = [...document.querySelectorAll('#screen .stop')];
    const oc = document.getElementById('shelfopen');
    return {stops: stops.length, prep: stops.filter(s => s.classList.contains('prep')).length,
            band: oc && oc.querySelector('.prepband') ? oc.querySelector('.prepband').textContent : null,
            title: oc ? oc.querySelector('h3').textContent : null};
  });
  ck('all four stops are gold-ringed, and the opened part wears the Test prep band',
     gold.stops === 4 && gold.prep === 4 && /Test prep/i.test(gold.band||'') && /3 Commas/.test(gold.title||''), gold);

  for (const u of seed) {
    const play = await p.evaluate(async (uid) => {
      quizState = null;
      go('quiz', {unitId: uid, classId: 'english'});
      let guard = 0;
      while (view === 'quiz' && guard++ < 150) {
        const opts = [...document.querySelectorAll('#screen .opt:not([disabled])')];
        if (opts.length) { opts[0].click(); await new Promise(r=>setTimeout(r,4)); }
        await new Promise(r=>setTimeout(r,8));
        const next = document.querySelector('#screen .btn-primary, #screen .explain.go-on');
        if (next) { next.click(); await new Promise(r=>setTimeout(r,8)); continue; }
        if (!opts.length) break;
      }
      const l = all('log').find(x => x.unitId === uid && x.mode === 'quiz');
      return {logged: !!l, total: l && l.total};
    }, u.id);
    ck(u.title.split(' · ')[1] + ': a full round of 10 plays and logs', play.logged && play.total === 10, play);
  }

  for (const u of seed) {
    const deck = await p.evaluate(async (uid) => {
      cardState = {}; go('cards', {unitId: uid, classId: 'english'});
      const n = DATA.records[uid].cards.length;
      let seen = 0, tables = 0;
      while (cardState.unitId === uid && seen < n + 2) {
        tables = Math.max(tables, document.querySelectorAll('#screen .gtable').length);
        const knew = [...document.querySelectorAll('button')].find(b => /Knew it/.test(b.textContent));
        if (!knew) break;
        knew.click(); seen++; await new Promise(r=>setTimeout(r,5));
      }
      return {seen, n, tables};
    }, u.id);
    ck(u.title.split(' · ')[1] + ': the deck walks to the end, and its table renders on both faces',
       deck.seen >= deck.n && deck.tables >= 2, deck);
  }

  out.forEach(r => console.log((r.ok ? ' ok ' : 'FAIL ') + r.n + (r.ok ? '' : ' -> ' + JSON.stringify(r.got).slice(0,300))));
  console.log(out.every(r=>r.ok) ? 'ALL PASS' : 'FAILURES');
  console.log('page errors:', errs.length ? errs.slice(0,10) : 'none');
  await b.close();
  if (!out.every(r=>r.ok) || errs.length) process.exit(1);
})();
