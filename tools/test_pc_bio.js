/* Biology 8 · Pre-Comp Review — four fresh practice tests (bio-precomp-1..4).

   Built from the teacher's free-response Pre-Comp study guide (Units 1-7). The
   units ship LIVE (no status), so they are seeded exactly as shipped.

   Pins, by reasoning rather than by question id:
     - classId 'bio' (the v136 orphan trap), prep + precomp, quarter 2, libv 1,
       round = question count, updatedAt in the past; the four form one
       "Pre-Comp Review" shelf in order 1..4, beside the Biology 8 shelf.
     - Shape: 4 unique options, ans in range, answers across all four slots,
       order questions stored with ans 0; no back-reference, no positional
       reference, no self-answering stem, no phantom picture.
     - Every numeric answer RE-DERIVED here from its own stem, independently of
       the builder: means, medians, water molecules, chromatids, meiosis counts,
       autosomes, gamete combinations, complementary strands, Chargaff, RNA,
       Punnett percentages, X-linked odds, F2 counts, tetrads.
     - Every question Punnett square is blank ("?" in every box); graphs render
       real SVG with real extent and no overlapping labels; tables render.
     - The study guide's items are all on cards, including the ones earlier
       units never taught.
     - Fresh: none of the guide's own examples or the earlier units' numbers in
       a graded stem.
     - A full round logs on each unit; each deck walks; a privacy/mark sweep.
   Usage: node tools/serve.js . 8412 &  node tools/test_pc_bio.js 8412 */
const { chromium } = require('playwright');
const PORT = process.argv[2] || 8412;
const FILES = ['bio-precomp-1', 'bio-precomp-2', 'bio-precomp-3', 'bio-precomp-4'];
const NEIGHBOURS = ['bio-unit-1','bio-unit-1b','bio-unit-2','bio-unit-2b-enzymes','bio-unit-3-cells',
  'bio-unit-4-mitosis','bio-unit-5-meiosis','bio-unit-6-dna','bio-unit-7-genetics','bio-unit-7b-punnett',
  'bio-sg-test1','bio-sg-test2','bio-unit-7-quiz','bio-quiz1-review'];

(async () => {
  const b = await chromium.launch({executablePath: process.env.CHROMIUM_PATH || '/opt/pw-browsers/chromium'});
  const p = await b.newPage({viewport:{width:390,height:844}, deviceScaleFactor:1});
  const errs = []; p.on('pageerror', e => errs.push(String(e.message)));
  await p.goto(`http://localhost:${PORT}/index.html`, {waitUntil:'networkidle'});
  await p.waitForFunction(() => typeof DATA !== 'undefined' && DATA && DATA.records, null, {timeout: 15000});
  await p.waitForTimeout(300);
  const out = [];
  const ck = (n, ok, got) => out.push({n, ok: !!ok, got});

  const seed = await p.evaluate(async ([files, neigh]) => {
    const ids = [], raw = [];
    for (const f of files) {
      const u = Object.values((await (await fetch(`./content/${f}.json`, {cache:'no-store'})).json()).records)[0];
      raw.push({id: u.id, status: u.status, libv: u.libv, quarter: u.quarter, ua: u.updatedAt, prep: u.prep,
                precomp: u.precomp, round: u.round, n: u.questions.length, order: u.order, cls: u.classId});
      DATA.records[u.id] = u; ids.push(u.id);
    }
    let n = 0;
    for (const f of neigh) {
      try { const u = Object.values((await (await fetch(`./content/${f}.json`, {cache:'no-store'})).json()).records)[0];
        u.status = 'approved'; u.updatedAt = Date.now() - 5000; DATA.records[u.id] = u; n++; } catch (e) {}
    }
    saveLocal();
    return {ids, raw, n};
  }, [FILES, NEIGHBOURS]);
  ck('all four units seeded, with the Biology shelf alongside', seed.ids.length === 4 && seed.n >= 12, seed.n);
  ck('ship live: no status, libv 1, quarter 2, prep + precomp, round = questions, past updatedAt, no order',
     seed.raw.every(r => r.status === undefined && r.libv === 1 && r.quarter === 2 && r.prep === true &&
       r.precomp === true && r.round === r.n && r.ua < Date.now() - 3600e3 && r.order === undefined), seed.raw);
  ck('classId is bio and the app recognises it',
     await p.evaluate(ids => ids.every(id => DATA.records[id].classId === 'bio' && !!CLASS_BY_ID.bio), seed.ids), seed.raw.map(r => r.cls));
  ck('they reach her side through units()', await p.evaluate(ids => ids.every(id => units().some(u => u.id === id)), seed.ids));

  /* ---- shape */
  const struct = await p.evaluate(ids => {
    const bad = [], counts = [];
    ids.forEach(id => {
      const u = DATA.records[id], lv = {1:0,2:0,3:0}, slots = [0,0,0,0];
      u.questions.forEach(q => {
        lv[q.lv]++;
        if (q.opts.length !== 4 || new Set(q.opts).size !== 4) bad.push(id + '/' + q.id + ': options');
        if (!(q.ans >= 0 && q.ans <= 3)) bad.push(id + '/' + q.id + ': ans');
        if (q.kind === 'order' && q.ans !== 0) bad.push(id + '/' + q.id + ': order ans');
        if (q.kind !== 'order') slots[q.ans]++;
        if (q.steps.length < 3 || q.steps.length > 6) bad.push(id + '/' + q.id + ': steps');
        if (!/^\*\*/.test(q.ex.main)) bad.push(id + '/' + q.id + ': ex.main');
        const a = q.opts[q.ans], esc = a.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
        if (q.kind !== 'order' && a.length > 2 && new RegExp('(^|[^0-9A-Za-z])' + esc + '($|[^0-9A-Za-z])', 'i').test(q.q))
          bad.push(id + '/' + q.id + ': stem contains its answer');
      });
      u.cards.forEach(c => { if (!/^\*\*/.test(c.def)) bad.push(id + '/' + c.id + ': def'); });
      counts.push({id, cards: u.cards.length, q: u.questions.length, lv, slots});
    });
    return {bad, counts};
  }, seed.ids);
  ck('4 unique options, ans in range, bold leads, 3–6 steps, no self-answering stem', struct.bad.length === 0, struct.bad);
  ck('18–25 questions and 10–30 cards per unit', struct.counts.every(c => c.q >= 18 && c.q <= 25 && c.cards >= 10 && c.cards <= 30), struct.counts);
  ck('answers use all four slots in every unit', struct.counts.every(c => c.slots.every(n => n >= 3)), struct.counts.map(c => c.slots));
  ck('all three levels in every unit, none below a fifth', struct.counts.every(c => [1,2,3].every(l => c.lv[l] >= c.q / 5)), struct.counts.map(c => c.lv));

  const lang = await p.evaluate(ids => {
    const bad = [];
    const BACK = /^(the same|that same|for (that|the) same|using the same|in the same|with the same)\b/i;
    const BACK2 = /\b(that same|as (above|before)|in the previous|the study guide|the worksheet|the packet|question \d)\b/i;
    const POS = /\b(all|none) of the above\b|\boptions? [a-d]\b|\b(first|second|third|last) (option|choice|answer)\b/i;
    ids.forEach(id => DATA.records[id].questions.forEach(q => {
      if (BACK.test(q.q.trim()) || BACK2.test(q.q)) bad.push(id + '/' + q.id + ': back-reference');
      if (POS.test([q.q, ...q.opts, ...q.steps, q.ex.main, q.hint].join(' '))) bad.push(id + '/' + q.id + ': positional');
      if (/\b(graph|table|square)\b/i.test(q.q) && /\b(the|in the|shows)\b/i.test(q.q) && !q.graph &&
          /\bthe (graph|table)\b/i.test(q.q)) bad.push(id + '/' + q.id + ': names a picture it lacks');
    }));
    return bad;
  }, seed.ids);
  ck('no back-references, no positional references, no phantom pictures', lang.length === 0, lang);

  /* ---- numeric answers, re-derived from each stem */
  const num = await p.evaluate(ids => {
    const Q = ids.flatMap(id => DATA.records[id].questions.map(q => Object.assign({uid: id}, q)));
    const right = q => q.opts[q.ans];
    const res = [];
    const pin = (name, re, f) => {
      const hits = Q.filter(q => re.test(q.q));
      if (!hits.length) { res.push({name, ok: false, why: 'no question'}); return; }
      hits.forEach(q => { const want = f(q, q.q.match(re)); res.push({name, ok: String(right(q)) === String(want), got: right(q), want}); });
    };
    const nums = s => (s.match(/\d+(\.\d+)?/g) || []).map(Number);
    pin('mean of the plants', /What is the mean height/, q => {
      const v = nums(q.q.split('measured after three weeks: ')[1].split(' cm')[0]); return (v.reduce((a, b) => a + b, 0) / v.length) + ' cm'; });
    pin('water from dehydration', /built from (\d+) amino acids/, (q, m) => String(+m[1] - 1));
    pin('chromatids at metaphase', /body cell has (\d+) chromosomes\. How many chromatids/, (q, m) => String(2 * m[1]));
    pin('meiosis halves once', /body cells have (\d+) chromosomes\. How many chromosomes are in each cell after meiosis I/,
        (q, m) => `${m[1] / 2} after meiosis I, ${m[1] / 2} after meiosis II`);
    pin('autosomes', /How many autosomes/, () => String(46 - 2));
    pin('gamete combinations', /has (\d) pairs of homologous/, (q, m) => String(2 ** +m[1]));
    const COMP = {A:'T',T:'A',C:'G',G:'C'}, RNA = {A:'U',T:'A',C:'G',G:'C'};
    pin('complementary DNA', /strand of DNA reads ([ACGT]+)/, (q, m) => [...m[1]].map(x => COMP[x]).join(''));
    pin('RNA partner', /pair with the DNA strand ([ACGT]+)/, (q, m) => [...m[1]].map(x => RNA[x]).join(''));
    pin('Chargaff', /is (\d+)% cytosine\. What percent is adenine/, (q, m) => ((100 - 2 * m[1]) / 2) + '%');
    const cross = (a, b) => { const out = []; for (const x of a) for (const y of b) out.push([x, y].sort().join('')); return out; };
    pin('Bb x bb white', /A Bb hamster is crossed with a bb/, () => (cross('Bb', 'bb').filter(g => g === 'bb').length * 25) + '%');
    pin('RY x YY orange', /An orange fish is crossed with a yellow/, () => (cross('RY', 'YY').filter(g => g === 'RY').length * 25) + '%');
    pin('F1 x F1 ratio', /two F1 plants are crossed, what ratio/, () => {
      const c = cross('Pp', 'Pp'); const pur = c.filter(g => /P/.test(g)).length; return `${pur} purple : ${4 - pur} white`; });
    pin('carrier mother: sons', /carrier \(XᴰXᵈ\) and a man without/, () => {
      const sons = ['Xᴰ', 'Xᵈ'].map(m => [m, 'Y']); return (sons.filter(s => s[0] === 'Xᵈ').length / sons.length * 100) + '%'; });
    pin('two children both ee', /Two Ee parents have two children/, () => ((1 / 4) * (1 / 4) * 100) + '%');
    pin('median of the trays', /What is the median\?/, q => {
      const v = nums(q.q.split('sprouted ')[1].split(' seeds')[0]).sort((a, b) => a - b); return String(v[(v.length - 1) / 2]); });
    pin('tetrads', /2N = (\d+) chromosomes\. How many tetrads/, (q, m) => String(m[1] / 2));
    pin('F2 short count', /(\d+) F2 seeds are grown/, (q, m) => String(m[1] / 4));
    return res;
  }, seed.ids);
  ck('every numeric answer re-derived from its own stem', num.length >= 17 && num.every(r => r.ok), num.filter(r => !r.ok));

  const order = await p.evaluate(ids => ids.flatMap(id => DATA.records[id].questions.filter(q => q.kind === 'order')
    .map(q => ({id, first: q.opts[0], last: q.opts[3]}))), seed.ids);
  ck('order questions stored first-to-last (enzyme, lytic cycle, cell cycle)',
     order.length === 3 && /moves toward/.test(order[0].first) && /attaches/.test(order[1].first) &&
     /bursts/.test(order[1].last) && /^G1/.test(order[2].first) && /^M:/.test(order[2].last), order);

  /* ---- pictures */
  const pics = await p.evaluate(ids => {
    const host = document.createElement('div');
    host.style.cssText = 'position:absolute;left:0;top:0;width:330px;background:#fff';
    document.body.appendChild(host);
    const res = []; let squares = 0, qBlankOK = true;
    const overlap = (a, b) => a.left < b.right - 0.5 && b.left < a.right - 0.5 && a.top < b.bottom - 0.5 && b.top < a.bottom - 0.5;
    ids.forEach(id => {
      const u = DATA.records[id];
      [...u.cards.map(c => ['card', c]), ...u.questions.map(q => ['q', q])].forEach(([kind, o]) => {
        if (!o.graph) return;
        host.innerHTML = '';
        const node = graphNode(o.graph);
        const r = {at: id + '/' + o.id, kind, ok: !!node};
        if (!node) { res.push(r); return; }
        host.appendChild(node);
        if (o.graph.table) {
          r.table = true;
          r.ok = node.querySelectorAll('tr').length >= 2 && node.querySelectorAll('td,th').length >= 4;
          if (kind === 'q' && /Punnett/.test(o.graph.table.title || '')) {
            squares++;
            if (!o.graph.table.rows.every(row => row.slice(1).every(c => c === '?'))) qBlankOK = false;
          }
          res.push(r); return;
        }
        const svg = node.querySelector('svg');
        const lines = [...node.querySelectorAll('polyline')];
        const ys = lines.flatMap(l => (l.getAttribute('points') || '').trim().split(/\s+/).map(s => +s.split(',')[1]));
        r.extent = ys.length ? Math.max(...ys) - Math.min(...ys) : 0;
        const boxes = [...node.querySelectorAll('text')].map(t => ({t: t.textContent, b: t.getBoundingClientRect()}));
        const hits = [];
        for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++)
          if (overlap(boxes[i].b, boxes[j].b)) hits.push(boxes[i].t + ' × ' + boxes[j].t);
        r.hits = hits;
        r.ok = !!svg && lines.length >= 1 && r.extent > 40 && hits.length === 0;
        res.push(r);
      });
    });
    host.remove();
    return {res, squares, qBlankOK};
  }, seed.ids);
  ck('every graph renders as real SVG with real extent and no overlapping labels, every table renders',
     pics.res.length >= 30 && pics.res.every(r => r.ok), pics.res.filter(r => !r.ok));
  ck('questions carry pictures to read (graphs, data tables, blank squares)', pics.res.filter(r => r.kind === 'q').length >= 14,
     pics.res.filter(r => r.kind === 'q').length);
  ck('every question Punnett square is blank — "?" in every box', pics.squares >= 4 && pics.qBlankOK, pics.squares);

  const curves = await p.evaluate(() => {
    const t1 = DATA.records['unit-bio-pc1'];
    const g = re => t1.questions.find(q => re.test(q.q)).graph.series[0].pts;
    const peak = pts => pts.reduce((a, b) => (b[1] > a[1] ? b : a));
    const ph = g(/fish stomach/), tp = g(/heated to 60/), sb = g(/point P/);
    const sl = (a, b) => (b[1] - a[1]) / (b[0] - a[0]);
    return {phPeak: peak(ph)[0], phAns: t1.questions.find(q => /fish stomach/.test(q.q)),
            tPeak: peak(tp)[0], tDeadAbove55: tp.filter(p => p[0] >= 55).every(p => p[1] < 1),
            subRises: sb.every((p, i) => !i || p[1] > sb[i - 1][1]),
            subFlat: sl(sb[sb.length - 2], sb[sb.length - 1]) < 0.05 * sl(sb[0], sb[1])};
  });
  ck('the enzyme graphs have the features the text claims (pH peak = answer, 37 °C peak, dead above 55 °C, substrate plateau)',
     curves.phAns.opts[curves.phAns.ans] === `About pH ${curves.phPeak}` && curves.tPeak === 37 && curves.tDeadAbove55 &&
     curves.subRises && curves.subFlat, curves);

  /* ---- coverage of the guide, including what earlier units never taught */
  const cover = await p.evaluate(ids => {
    const cards = ids.flatMap(id => DATA.records[id].cards);
    const blob = cards.map(c => c.term + ' ' + c.def + ' ' + JSON.stringify(c.graph || '')).join(' ');
    const need = {
      'qualitative/quantitative': /Qualitative vs quantitative/, 'control group purpose': /baseline/,
      'levels incl. control': /control group .*counts as one of the levels/, 'line vs bar': /continuous data and a bar graph/,
      'mean median mode': /Median: the middle/, 'outliers': /median is better when there are outliers/,
      'water polarity': /partly negative/, 'hydrophobic': /hydrophobic/, 'four macromolecules + 1:2:1': /1:2:1/,
      'amino acid R group': /R group/, 'activation energy': /Activation energy/, 'used again': /used again and again/,
      'dehydration/hydrolysis': /Dehydration synthesis joins/, 'denaturation': /Denaturation is/,
      'pH graph': /optimal pH/, 'temperature graph': /about 37/, 'substrate curve': /levels off/,
      'starch glycogen cellulose chitin glucose': /Chitin.*exoskeletons/, 'fat phospholipid steroid': /Four fused carbon rings/,
      'respiration fuel': /carbohydrates, mainly glucose/, 'six characteristics': /sense and respond/,
      'cell theory': /all cells come from existing cells/, 'organelles': /Centrosome.*Contractile|Contractile vacuole/,
      'free vs bound ribosomes': /Free ribosomes float/, 'prokaryote vs eukaryote': /Membrane-bound organelles/,
      'plant-only organelles': /Chloroplasts, which capture/, 'prokaryote structures': /Plasmid/, 'endosymbiont + evidence': /Evidence 3/,
      'secreted protein path': /Golgi apparatus → vesicle → cell membrane/, 'vesicle/vacuole/lysosome': /A vesicle carries/,
      'three microscopes': /transmission electron microscope shows/, 'virus parts': /capsid/, 'virus non-living': /non-living/,
      'lytic/lysogenic': /Lysogenic: the viral DNA/, 'why cells divide': /unicellular organisms divide to reproduce/,
      'cell cycle': /G1 \(grow\)/, 'G0 blanks': /liver cells can leave G0/i, 'PMAT': /Anaphase: sister chromatids/,
      'cytokinesis + labels': /cleavage furrow.*cell plate/, 'chromosome numbers': /Autosomes in a diploid cell: 44/,
      'mitosis vs meiosis': /Five differences/, 'asexual vs sexual': /Asexual: one parent/, 'meiosis phases': /Metaphase I: pairs line up/,
      'crossing over / independent assortment timing': /Prophase I: tetrads/, 'what separates when': /homologous pairs separate in anaphase I/,
      'purpose of meiosis': /genetic variation through crossing over/, 'chromosome terms': /Karyotype/,
      'nucleotide': /A phosphate group, a five-carbon sugar/, 'DNA vs RNA': /Four differences/, 'base pairing': /adenine pairs with uracil/,
      'Chargaff': /%A = %T/, 'DNA polymer': /sugar-phosphate backbones/, 'bonds in the helix': /weak hydrogen bonds/,
      'chromatin/chromosome/chromatid': /Chromatin is loose DNA/, 'nucleosome/gene/chromosome': /A nucleosome is DNA wound/,
      'why/where replication': /nucleus during S phase/, 'replication enzymes': /Helicase unzips/, 'semi-conservative': /semi-conservative/,
      'template, start, end, product': /origins of replication/, 'repair': /repair enzyme/, 'mRNA': /messenger RNA/,
      'Mendel': /bred pea plants/, "Mendel's laws": /Independent assortment: genes/, 'Punnett Tt x tt': /Tt × tt/,
      'incomplete vs codominance': /Blend vs both|Incomplete dominance: the heterozygote is a blend/,
      'sex-linked': /Traits carried on the X chromosome/, 'four exceptions': /multiple alleles/, 'hybrid/true breeding': /true-breeding organism/,
      'vocabulary': /Heterozygous/, 'P F1 F2': /F1 × F1 gives an F2/, 'probability': /multiply the chances/,
      'tall x tall -> short': /Both parents must be heterozygous/
    };
    return Object.entries(need).filter(([k, re]) => !re.test(blob)).map(([k]) => k);
  }, seed.ids);
  ck('every study-guide item is on a recap card', cover.length === 0, cover);

  const gaps = await p.evaluate(ids => {
    const cards = ids.flatMap(id => DATA.records[id].cards);
    const added = re => cards.some(c => re.test(c.term) && c.from === 'added');
    return {micro: added(/microscope/i), repair: added(/Repairing/), mrna: added(/mRNA/), mendel: added(/Gregor Mendel/),
            pf: added(/P, F1/), notes: /three types of microscopes/.test(DATA.records['unit-bio-pc2'].parentNote.text) &&
            /repair/.test(DATA.records['unit-bio-pc3'].parentNote.text)};
  }, seed.ids);
  ck('items earlier units never taught are tagged added and named in the notes', Object.values(gaps).every(Boolean), gaps);

  const fresh = await p.evaluate(ids => {
    const stems = ids.flatMap(id => DATA.records[id].questions.map(q => q.q + ' ' + q.opts.join(' '))).join(' | ');
    const banned = [/GGACTAAT/, /Tt [x×] tt/, /BW [x×] WW/, /XᵈY/, /TACGGATC/, /cat'?s? body cell/i, /2N = 14\b/, /guinea pig/i];
    return banned.filter(re => re.test(stems)).map(String);
  }, seed.ids);
  ck("no guide example and no earlier unit's number in a graded stem", fresh.length === 0, fresh);

  /* ---- shelf */
  const shelf = await p.evaluate(() => {
    const sh = shelvesFor('bio');
    const pc = sh.shelves.find(s => /^Pre-Comp Review$/.test(s.name));
    return {names: sh.shelves.map(s => s.name), pc: pc ? (pc.lessons || pc.units).map(u => u.title) : null,
            loose: sh.loose.map(u => u.title).filter(t => /Pre-Comp/.test(t))};
  });
  ck('one Pre-Comp Review shelf, Practice Tests 1–4 in order, beside Biology 8, nothing loose',
     shelf.pc && shelf.pc.length === 4 && shelf.pc.every((t, i) => t.includes('Practice Test ' + (i + 1) + ':')) &&
     shelf.names.includes('Biology 8') && shelf.loose.length === 0, shelf);

  /* ---- a full round and the deck on every unit */
  const rounds = await p.evaluate(async ids => {
    const res = [];
    for (const id of ids) {
      quizState = null; ctx.pre = null;
      go('quiz', {unitId: id, classId: 'bio'});
      if (!quizState) { res.push({id, built: false}); continue; }
      const u = unitFor(id); let right = 0;
      quizState.order.forEach((qi, i) => {
        const q = u.questions[qi];
        answer(u, q, q.ans);
        if (quizState.answered === q.ans) right++;
        if (i < quizState.order.length - 1) { quizState.i++; quizState.answered = null; }
      });
      const n = quizState.order.length;
      finishQuiz(u);
      document.querySelectorAll('.modal-overlay').forEach(m => m.remove());
      res.push({id, n, total: u.questions.length, right, logged: all('log').some(l => l.unitId === id)});
    }
    return res;
  }, seed.ids);
  ck('a full round is the whole test, every right answer scores, and it logs',
     rounds.every(r => r.built !== false && r.n === r.total && r.right === r.n && r.logged), rounds);

  const deck = await p.evaluate(async ids => {
    const res = [];
    for (const id of ids) {
      go('cards', {unitId: id, classId: 'bio'});
      let steps = 0;
      while (cardState && cardState.unitId === id && steps++ < 60) {
        const k = [...document.querySelectorAll('button')].find(b => /Knew it/.test(b.textContent));
        if (!k) break; k.click(); await new Promise(r => setTimeout(r, 5));
      }
      res.push({id, steps, cards: DATA.records[id].cards.length});
    }
    return res;
  }, seed.ids);
  ck('every deck walks to the end', deck.every(r => r.steps >= r.cards && r.steps < 60), deck);

  /* ---- privacy and mark sweep (no names written here: titles and shapes only) */
  const priv = await p.evaluate(ids => {
    /* The source file's own name is long and underscored; it is meant to be there. */
    const blob = JSON.stringify(ids.map(id => DATA.records[id])).split('G8_PreComp_Study_Guide_2026-27_VA.pdf').join('SRC');
    const bad = [];
    if (/\b(Mr|Mrs|Ms|Dr)\.\s/.test(blob)) bad.push('a titled name');
    if (/@/.test(blob)) bad.push('an @');
    if (/\b[0-9A-Za-z_-]{28,}\b/.test(blob.replace(/"(id|unitId)":"[^"]*"/g, ''))) bad.push('a Drive-id-shaped string');
    if (/\b(she|you) (got|scored|earned)\b|\bscored\b|\bgrade[sd]? (of|was)\b|\d+ ?\/ ?\d+ (points|correct)/i.test(blob)) bad.push('a mark');
    if (/!/.test(ids.map(id => DATA.records[id]).flatMap(u => [...u.cards.map(c => c.def), ...u.questions.map(q => q.q + q.ex.main)]).join(' ')))
      bad.push('an exclamation mark');
    if (/\b(colour|behaviour|centre|organise|practise|favourite)\b/i.test(blob)) bad.push('British spelling');
    return bad;
  }, seed.ids);
  ck('privacy and mark sweep: no names, no ids, no marks, no exclamation marks, American spelling', priv.length === 0, priv);

  out.forEach(r => console.log((r.ok ? ' ok ' : 'FAIL ') + r.n + (r.ok ? '' : ' -> ' + JSON.stringify(r.got).slice(0, 800))));
  console.log(out.every(r => r.ok) ? 'ALL PASS' : 'FAILURES');
  console.log('page errors:', errs.length ? errs.slice(0, 10) : 'none');
  await b.close();
  if (!out.every(r => r.ok) || errs.length) process.exit(1);
})();
