/* Sedona's English 8 Pre-Comp Review shelf: three fresh practice tests built
   from the class study guide and its key (tools/builders/build_pc_english.py).

   They ship LIVE (no `status`), so they are seeded exactly as shipped. Pinned
   here: the unit fields, the shape of every question, that no graded item
   reuses the guide's own examples, that every point where the key reads wrong
   is graded nowhere, an independent re-derivation of every objective answer,
   the To Kill a Mockingbird spoiler bound (chapters 1 to 13), a privacy and
   mark sweep, a full round on each, the deck, and the card tables. */
const { chromium } = require('playwright');
const PORT = process.argv[2] || 8414;
const MINE = ['eng-pc-1', 'eng-pc-2', 'eng-pc-3'];
const IDS = ['unit-eng-pc1', 'unit-eng-pc2', 'unit-eng-pc3'];
const NEIGHBOURS = ['eng-t1-plot', 'eng-t1-context', 'eng-t1-diction', 'eng-t1-tone', 'eng-t1-fig',
                    'eng-t1-sym', 'eng-t1-tkam', 'tkam-1', 'tkam-c10', 'eng-grammar-verbals',
                    'eng-grammar-commas'];
// Distinctive words from the study guide's own examples. Allowed on cards
// (the key's answers are the recap), never in a graded stem, passage or option.
const GUIDE = /Bogot|Kansas|Toto|Arachne|Athena|Romeo|Juliet|lonely as a cloud|world.s a stage|honey bee|Homestead|pillow|Glamour|Patterson|Larry Bird|Jasmine|wallet|Mindy|toy store|hedgehog|dark, stormy|polar ice|Arctic|lugubrious|insomniac|Bob the Builder|Joe was born|frozen water|blooming|Benji|Olivia|Rocket science|learning new languages|showcasing|horror novels|cracked windshield|to earn points/i;
const LATE = ['trial', 'verdict', 'guilty', 'lynch', 'the mob', 'jailhouse', 'mayella', 'missionary',
              'dill runs away', 'under the bed', 'under her bed', 'testif', 'bob ewell', 'courtroom',
              'jury', 'tom robinson'];

/* Independent answer key: a fragment of each objective stem or passage, and
   what the answer must be, worked out again here rather than read from the
   builder. Every one of these must be found and must match. */
const KEY = [
  ['make another character stand out by contrast', 'Foil'],
  ['tore down the posters', 'Antagonist'],
  ['refuses to speak to the new girl', 'Dynamic character'],
  ['grumpy shopkeeper', 'Flat and static'],
  ['pressed my ear to the door', 'First person'],
  ['You step off the bus', 'Second person'],
  ['shaking hands', 'Third person omniscient'],
  ['set the envelope on the table', 'Third person objective'],
  ['Dev wondered', 'Third person limited'],
  ['most generous man', 'Direct characterization'],
  ['counted her coins twice', 'Indirect characterization'],
  ['share a lab table', 'Character dynamics'],
  ['attitude toward the subject', 'Tone'],
  ['Fog swallowed the pier', 'Imagery'],
  ['worth more than their worst', 'Theme'],
  ['rattletrap', 'Diction, and with it the tone'],
  ['burglar', 'Dramatic irony'],
  ['Graceful as always', 'Verbal irony'],
  ['speeding ticket', 'Situational irony'],
  ['struck by lightning', 'Cosmic irony'],
  ['extra flashlight', 'Foreshadowing'],
  ['Which point of view is To Kill', 'First person'],
  ['The orchestra ___', 'is'],
  ['The committee ___', 'announces'],
  ['The band ___', 'plays'],
  ['Coach drove Ana and ___', 'me'],
  ['Ana and ___ finished', 'I'],
  ['Kayla loves sketching', 'Gerund'],
  ['howling wind', 'Participle'],
  ['to paint the fence', 'Infinitive'],
  ['repaired bike', 'Past participle'],
  ['to win the regional final', 'Adverb'],
  ['Malik, please pass', 'Direct address'],
  ['students ___ into the hall', 'poured'],
  ['ball hits the post', 'hits; it should be hit'],
  ['tray of silverware', 'Simile'],
  ['tornado in socks', 'Metaphor'],
  ['staircase grumbled', 'Personification'],
  ['thousand pounds', 'Hyperbole'],
  ['breezy week', 'Understatement'],
  ['first set of wheels', 'Synecdoche'],
  ['Splat', 'Onomatopoeia'],
  ['rainbow bridge', 'Euphemism'],
  ['bees turn nectar', 'Expository writing'],
  ['city council', 'Persuasive writing'],
  ['six traits', 'Peer editing'],
  ['rabid dog', 'Symbolism'],
  ['never scared of anything', 'Unreliable narrator'],
];

(async () => {
  const b = await chromium.launch({executablePath: process.env.CHROMIUM_PATH || '/opt/pw-browsers/chromium'});
  const p = await b.newPage({viewport: {width: 390, height: 844}});
  const errs = []; p.on('pageerror', e => errs.push(String(e.message)));
  await p.goto(`http://localhost:${PORT}/index.html`, {waitUntil: 'networkidle'});
  await p.waitForFunction(() => typeof DATA !== 'undefined' && DATA && DATA.records);
  const out = []; const ck = (n, ok, got) => out.push({n, ok: !!ok, got});

  const seed = await p.evaluate(async ({mine, nb, ids}) => {
    for (const f of nb) {
      const j = await (await fetch('./content/' + f + '.json', {cache: 'no-store'})).json();
      const u = Object.values(j.records).find(x => x.type === 'unit');
      u.status = 'approved'; u.updatedAt = Date.now() - 1000; DATA.records[u.id] = u;
    }
    for (const f of mine) {
      const j = await (await fetch('./content/' + f + '.json', {cache: 'no-store'})).json();
      for (const u of Object.values(j.records)) DATA.records[u.id] = u;
    }
    saveLocal();
    const live = units().map(u => u.id);
    return ids.map(id => { const u = DATA.records[id];
      return {id, live: live.includes(id), classId: u.classId, title: u.title, libv: u.libv, order: u.order,
              round: u.round, prep: !!u.prep, precomp: !!u.precomp, quarter: u.quarter,
              hasStatus: 'status' in u, updatedAt: u.updatedAt, cards: u.cards, qs: u.questions,
              note: (u.parentNote || {}).text || '', src: u.srcName || '', blob: JSON.stringify(u)}; });
  }, {mine: MINE, nb: NEIGHBOURS, ids: IDS});
  const [T1, T2, T3] = seed;
  const now = Date.now();
  const nm = u => u.title.split(' · ')[1].split(':')[0];

  ck('all three load under the real english classId', seed.every(u => u.classId === 'english'), seed.map(u => u.classId));
  ck('all three ship live: no status, and units() shows them',
     seed.every(u => !u.hasStatus && u.live), seed.map(u => [u.hasStatus, u.live]));
  ck('prep, precomp, libv 1, quarter 2, no order, round = question count',
     seed.every(u => u.prep && u.precomp && u.libv === 1 && u.quarter === 2 && u.order == null && u.round === u.qs.length),
     seed.map(u => [u.prep, u.precomp, u.libv, u.quarter, u.order, u.round, u.qs.length]));
  ck('updatedAt about three hours in the past, never the future',
     seed.every(u => now - u.updatedAt > 2.5 * 3600e3 && now - u.updatedAt < 48 * 3600e3),
     seed.map(u => Math.round((now - u.updatedAt) / 60000) + 'm'));
  ck('titles carry "Pre-Comp Review · Practice Test N:"',
     seed.every((u, i) => u.title.startsWith('Pre-Comp Review · Practice Test ' + (i + 1) + ':')), seed.map(u => u.title));
  ck('18-25 questions, 12-30 cards, and all three levels on every test',
     seed.every(u => u.qs.length >= 18 && u.qs.length <= 25 && u.cards.length >= 12 && u.cards.length <= 30 &&
                     [1, 2, 3].every(lv => u.qs.some(q => q.lv === lv))),
     seed.map(u => [u.cards.length, u.qs.length]));
  ck('source names the class study guide and its key', seed.every(u => /Pre comps review 2026/.test(u.src) && /answer key/.test(u.src)), seed[0].src);

  const shelf = await p.evaluate(() => {
    const s = shelvesFor('english');
    const f = n => (s.shelves.find(x => x.name === n) || {units: []}).units.map(u => u.id);
    return {pc: f('Pre-Comp Review'), loose: s.loose.map(u => u.title), names: s.shelves.map(x => x.name)};
  });
  ck('a "Pre-Comp Review" shelf holds the three tests in order, and nothing fell loose',
     JSON.stringify(shelf.pc) === JSON.stringify(IDS) && shelf.loose.length === 0, shelf);

  const allQ = seed.reduce((a, u) => a.concat(u.qs), []);
  for (const u of seed) {
    const mc = u.qs.filter(q => (q.kind || 'mc') === 'mc');
    const ord = u.qs.filter(q => q.kind === 'order');
    ck(nm(u) + ': four unique options and a valid answer on every question',
       mc.every(q => q.opts.length === 4 && new Set(q.opts).size === 4 && q.ans >= 0 && q.ans < 4) &&
       ord.every(q => q.opts.length === 4 && q.ans === 0) && mc.length + ord.length === u.qs.length,
       u.qs.filter(q => new Set(q.opts).size !== 4).map(q => q.id));
    const slots = [0, 1, 2, 3].map(i => mc.filter(q => q.ans === i).length);
    ck(nm(u) + ': answers spread across all four slots', slots.every(n => n > 0), slots);
    ck(nm(u) + ': every card leads bold, at most three bullets',
       u.cards.every(c => c.def.startsWith('**') && (c.def.match(/\n• /g) || []).length <= 3),
       u.cards.filter(c => !c.def.startsWith('**') || (c.def.match(/\n• /g) || []).length > 3).map(c => c.term));
    ck(nm(u) + ': at least two cards carry a table', u.cards.filter(c => c.graph && c.graph.table).length >= 2, 'tables');
  }
  ck('the writing-process order question is stored in true order',
     T3.qs.some(q => q.kind === 'order' && /^Research/.test(q.opts[0]) && /^Finalize/.test(q.opts[3])), 'order');

  ck('no stem opens on a neighbouring question’s scenario',
     !allQ.some(q => /^(That same|The same|For that same|Using the same|In the same|This same)\b/i.test(q.q) || /that same/i.test(q.q)),
     allQ.filter(q => /same/i.test(q.q)).map(q => q.q.slice(0, 50)));
  ck('nothing points at the guide or worksheet, and nothing refers to an option by position',
     !allQ.some(q => /\b(the|this|your) (worksheet|study guide|packet|passage above)\b/i.test(q.q)) &&
     !allQ.some(q => /\b(all|none|both) of the above\b|\b(first|second|third|last) (option|choice|answer)\b/i
       .test([q.q, q.ex.main, q.ex.tip].concat(q.steps, q.opts).join(' '))), 'ok');
  ck('3-6 steps on every question, every explanation leads bold, passages under 46 words',
     allQ.every(q => q.steps.length >= 3 && q.steps.length <= 6 && q.ex.main.startsWith('**') &&
                     (!q.passage || q.passage.split(/\s+/).length <= 45)), 'ok');
  ck('no graded stem, passage or option reuses one of the guide’s own examples',
     !allQ.some(q => GUIDE.test([q.q, q.passage || ''].concat(q.opts).join(' '))),
     allQ.filter(q => GUIDE.test([q.q, q.passage || ''].concat(q.opts).join(' '))).map(q => q.q.slice(0, 50)));

  const TERMS = ['simile', 'metaphor', 'personification', 'hyperbole', 'understatement', 'euphemism', 'synecdoche',
    'onomatopoeia', 'symbol', 'foil', 'antagonist', 'protagonist', 'dynamic', 'static', 'flat', 'round',
    'omniscient', 'limited', 'objective', 'first person', 'second person', 'direct', 'indirect', 'dramatic',
    'verbal irony', 'situational', 'cosmic', 'sarcasm', 'gerund', 'participle', 'infinitive', 'appositive',
    'expository', 'persuasive', 'motif', 'theme', 'tone', 'mood', 'imagery', 'diction', 'foreshadow',
    'prediction', 'unreliable', 'adverb', 'peer editing'];
  const leaks = allQ.filter(q => {
    if (q.kind === 'order') return false;
    const right = q.opts[q.ans].toLowerCase(), wrong = q.opts.filter((o, i) => i !== q.ans).map(o => o.toLowerCase());
    const stem = (q.q + ' ' + (q.passage || '')).toLowerCase();
    return TERMS.some(t => right.includes(t) && !wrong.some(w => w.includes(t)) && stem.includes(t));
  });
  ck('no stem names the label that is its own answer', leaks.length === 0, leaks.map(q => q.q.slice(0, 60)));

  // Independent answer key
  const miss = [], wrongA = [];
  for (const [frag, want] of KEY) {
    const hit = allQ.filter(q => (q.q + ' ' + (q.passage || '')).includes(frag));
    if (!hit.length) { miss.push(frag); continue; }
    hit.forEach(q => { if (q.opts[q.ans] !== want) wrongA.push([frag, q.opts[q.ans]]); });
  }
  ck('every objective answer matches the independent key (' + KEY.length + ' items)',
     !miss.length && !wrongA.length, {miss, wrongA});

  // Points where the key reads wrong are graded nowhere
  ck('disputed key points are graded nowhere (reader prediction, "teachers has", "while driving", jury, T/F)',
     !allQ.some(q => /prediction/i.test(q.opts[q.ans])) &&
     !allQ.some(q => /\bteachers\b|while driving|\bjury\b|TRUE or FALSE/i.test(q.q + (q.passage || ''))) &&
     !allQ.some(q => q.opts.some(o => /^Suspense$/i.test(o))), 'ok');
  ck('each disputed point is on a card',
     T1.cards.some(c => /writer foreshadows; the reader predicts/.test(c.def)) &&
     T1.cards.some(c => /Indirect/.test(c.term) && /TRUE/.test(c.def)) &&
     T2.cards.some(c => /teachers HAVE/.test(c.def)) &&
     T2.cards.some(c => /while he was driving/i.test(c.def)) &&
     T3.cards.some(c => /Pre-write, research, draft, revise, finalize/.test(c.def)), 'cards');
  ck('parentNotes name the source and every key disagreement',
     seed.every(u => /Pre comps review 2026/.test(u.note) && /graded nowhere|ours/.test(u.note)) &&
     /Suspense/.test(T1.note) && /indirect characterization/.test(T1.note) && /1, 2, 2, 3/.test(T1.note) &&
     /teachers/.test(T2.note) && /pillow/.test(T2.note) && /Charm/.test(T2.note) && /huge, colorful, and ugly/.test(T2.note) &&
     /blank/.test(T3.note) && /no vocabulary section/.test(T3.note), 'notes');

  // To Kill a Mockingbird stays within chapters 1-13; the slur never appears
  const late = [T1, T3].map(u => [u.id, LATE.filter(t => u.blob.toLowerCase().includes(t))]).filter(x => x[1].length);
  ck('nothing in tests 1 and 3 reaches past chapter 13 of To Kill a Mockingbird', !late.length, late);
  ck('the slur is never printed', !seed.some(u => /n[i1]gg/i.test(u.blob)), 'ok');

  // Spelling, tone, privacy
  const student = u => u.qs.map(q => [q.q, q.passage || '', q.ex.main, q.ex.tip].concat(q.opts, q.steps).join(' ')).join(' ') +
                      u.cards.map(c => c.def + ' ' + (c.hint || '')).join(' ');
  ck('American spelling and no exclamation marks in student-facing copy',
     !seed.some(u => /colour|favour|organis|practise|behaviour|neighbour|centre\b|grey\b/i.test(u.blob) || /!/.test(student(u))),
     seed.map(u => (student(u).match(/.{20}!/) || [''])[0]));
  const PRIV = /Sedona|BASIS|\bMs\.|\bMr\.|\bMrs\.|[Ss]he got|[Ss]he scored|\d+ out of \d+|\bscored?\b|\d+\s*\/\s*\d+|\d+%|\bgrades?\b|1DpG30|1NB9vQ|[A-Za-z0-9_-]{28,}/;
  ck('privacy: no student, teacher or school name, no Drive id, no mark',
     !seed.some(u => PRIV.test(u.blob.replace(/\b12\/1[56]\b/g, ''))), seed.map(u => (u.blob.replace(/\b12\/1[56]\b/g, '').match(PRIV) || [''])[0]));

  // Gold prep ring and band
  const gold = await p.evaluate(() => {
    go('shelf', {classId: 'english', series: 'Pre-Comp Review', open: 'unit-eng-pc2'});
    const stops = [...document.querySelectorAll('#screen .stop')];
    const oc = document.getElementById('shelfopen');
    return {stops: stops.length, prep: stops.filter(s => s.classList.contains('prep')).length,
            band: oc && oc.querySelector('.prepband') ? oc.querySelector('.prepband').textContent : null};
  });
  ck('all three stops are gold-ringed and the opened test wears the Test prep band',
     gold.stops === 3 && gold.prep === 3 && /Test prep/i.test(gold.band || ''), gold);

  // A full round on each, with passage plates rendering
  for (const u of seed) {
    const play = await p.evaluate(async (uid) => {
      quizState = null;
      go('quiz', {unitId: uid, classId: 'english'});
      let guard = 0, plates = 0;
      while (view === 'quiz' && guard++ < 400) {
        const pl = document.querySelector('#screen .passage');
        if (pl && pl.offsetHeight > 0) plates++;
        const opts = [...document.querySelectorAll('#screen .opt:not([disabled]):not(.picked)')];
        if (opts.length) { opts[0].click(); await new Promise(r => setTimeout(r, 4)); }
        await new Promise(r => setTimeout(r, 8));
        const next = document.querySelector('#screen .btn-primary, #screen .explain.go-on');
        if (next) { next.click(); await new Promise(r => setTimeout(r, 8)); continue; }
        if (!opts.length) break;
      }
      const l = all('log').find(x => x.unitId === uid && x.mode === 'quiz');
      return {logged: !!l, total: l && l.total, plates, n: DATA.records[uid].questions.length};
    }, u.id);
    ck(nm(u) + ': a full round plays every question and logs; any passage renders on its plate',
       play.logged && play.total === play.n && (play.plates > 0 || !u.qs.some(q => q.passage)), play);
  }

  // The deck walks; tables render with real extent and the right row count
  for (const u of seed) {
    const deck = await p.evaluate(async (uid) => {
      cardState = {}; go('cards', {unitId: uid, classId: 'english'});
      const n = DATA.records[uid].cards.length;
      let seen = 0, tables = 0, okRows = true; const bad = [], seenT = new Set();
      await new Promise(r => setTimeout(r, 60));
      while (cardState.unitId === uid && cardState.start && seen < n) {
        const card = DATA.records[uid].cards[cardState.order[cardState.i]];
        let t = document.querySelector('#screen .gtable');
        if (card && card.graph && card.graph.table) {
          for (let w = 0; w < 25 && !(t && t.offsetHeight); w++) { await new Promise(r => setTimeout(r, 20)); t = document.querySelector('#screen .gtable'); }
          if (!t || t.offsetHeight < 40) { okRows = false; bad.push([card.term, t ? t.offsetHeight : null]); }
          else { if (!seenT.has(card.term)) tables++; seenT.add(card.term); if (t.querySelectorAll('tr').length !== card.graph.table.rows.length + (card.graph.table.head ? 1 : 0)) okRows = false; }
        }
        const knew = [...document.querySelectorAll('button')].find(b => /Knew it/.test(b.textContent));
        if (!knew) break;
        knew.click(); seen++; await new Promise(r => setTimeout(r, 60));
      }
      return {seen, n, tables, okRows, bad, want: DATA.records[uid].cards.filter(c => c.graph && c.graph.table).length};
    }, u.id);
    ck(nm(u) + ': the deck walks to the end and every table renders with real height and its rows',
       deck.seen >= deck.n && deck.okRows && deck.tables === deck.want, deck);
  }

  out.forEach(r => console.log((r.ok ? ' ok ' : 'FAIL ') + r.n + (r.ok ? '' : ' -> ' + JSON.stringify(r.got).slice(0, 400))));
  console.log(out.filter(r => r.ok).length + '/' + out.length + (out.every(r => r.ok) ? ' ALL PASS' : ' FAILURES'));
  console.log('page errors:', errs.length ? errs.slice(0, 10) : 'none');
  await b.close();
  if (!out.every(r => r.ok) || errs.length) process.exit(1);
})();
