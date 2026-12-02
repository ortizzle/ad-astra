/* The graph field's new visuals (v223 / Wayfinder v207, same file in both
   apps): tables, the unit circle in an equal-scale window, trig curves with
   π-labelled ticks, and label positions. Pins:
   - a table renders inside the paper wrap, with header/row-header cells and
     a highlighted cell, through graphNode (so every render site gets it)
   - a circle series draws one closed polyline that is round on screen in a
     square window (width ≈ height)
   - a sin series spans its amplitude, and xpi ticks read π/2, π, 3π/2, 2π
   - piLabel's arithmetic, including negatives and π/6
   - a 'sw' label sits left of and below its dot
   - an old graph with none of the new fields renders exactly as before
   - the paper wrap is light on a dark page (Wayfinder lacked the rule) */
const { chromium } = require('playwright');
const port = process.argv[2] || 8420;
let fails = 0;
const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage({viewport:{width:390,height:844}});
  const errs = []; pg.on('pageerror', e => errs.push(e.message));
  await pg.goto(`http://localhost:${port}/index.html`, {waitUntil:'networkidle'});
  const r = await pg.evaluate(() => {
    document.documentElement.dataset.theme = 'dark';
    const host = document.getElementById('screen'); host.innerHTML = '';
    const tbl = graphNode({table:{title:'Bb × Bb', head:['', 'B', 'b'], rows:[['B','BB','Bb'],['b','Bb','bb']], rowHead:true, hl:[[1,2]], note:'3 : 1'}});
    host.appendChild(tbl);
    const circ = graphNode({w:[-1.2,1.2,-1.2,1.2], square:true, series:[{type:'circle', r:1}, {type:'pts', pts:[[0,0],[0.5,0.866]]}],
      pts:[{x:0.5,y:0.866,label:'(1/2, √3/2)', pos:'ne'},{x:-0.5,y:-0.866,label:'SW', pos:'sw'}]});
    host.appendChild(circ);
    const sine = graphNode({w:[0,6.3,-2.5,2.5], gx:Math.PI/2, gy:1, xpi:true, series:[{type:'trig', f:'sin', a:2}]});
    host.appendChild(sine);
    const old = graphNode({w:[-5,5,-5,5], series:[{type:'line', m:1, b:0}]});
    host.appendChild(old);
    const bb = n => n.getBoundingClientRect();
    const cpoly = circ.querySelectorAll('polyline')[0];
    const cb = bb(cpoly);
    const spoly = sine.querySelector('polyline');
    const xticks = [...sine.querySelectorAll('text')].map(t => t.textContent);
    const sw = [...circ.querySelectorAll('text')].find(t => t.textContent === 'SW');
    const swDot = circ.querySelectorAll('circle')[1];
    const pts = spoly.getAttribute('points').trim().split(' ').map(p => +p.split(',')[1]);
    const bg = getComputedStyle(tbl).backgroundColor;
    return {
      tblOk: tbl.classList.contains('graph-wrap') && tbl.querySelectorAll('th').length === 5 && tbl.querySelectorAll('td').length === 4,
      hl: tbl.querySelector('td.hl')?.textContent, title: tbl.querySelector('.gtitle')?.textContent, note: tbl.querySelector('.gnote')?.textContent,
      tblBg: bg, oldBg: getComputedStyle(old).backgroundColor,
      round: cb.width / cb.height, cpts: cpoly.getAttribute('points').trim().split(' ').length,
      sineSpan: Math.max(...pts) - Math.min(...pts), xticks,
      swLeft: bb(sw).right <= bb(swDot).left + 1, swBelow: bb(sw).top >= bb(swDot).top,
      pi: [piLabel(Math.PI/2), piLabel(Math.PI), piLabel(3*Math.PI/2), piLabel(-Math.PI/4), piLabel(Math.PI/6), piLabel(0), piLabel(2.5)],
      oldPoly: old.querySelectorAll('polyline').length
    };
  });
  ok(r.tblOk, 'a table renders through graphNode inside the paper wrap: 5 header cells, 4 data cells');
  ok(r.hl === 'bb' && r.title === 'Bb × Bb' && r.note === '3 : 1', 'highlighted cell, title and note render ' + JSON.stringify([r.hl, r.title, r.note]));
  ok(/255, 253, 244/.test(r.tblBg) && /255, 253, 244/.test(r.oldBg), 'the paper wrap is light on a dark page ' + r.tblBg + ' / ' + r.oldBg);
  ok(r.cpts >= 100 && Math.abs(r.round - 1) < 0.03, 'the unit circle is one closed, round polyline in a square window ' + r.round.toFixed(3));
  ok(r.sineSpan > 100, 'a 2·sin curve spans its amplitude vertically ' + r.sineSpan.toFixed(1));
  ok(['π/2','π','3π/2','2π'].every(t => r.xticks.includes(t)), 'xpi ticks read π/2, π, 3π/2, 2π ' + JSON.stringify(r.xticks));
  ok(JSON.stringify(r.pi) === JSON.stringify(['π/2','π','3π/2','−π/4','π/6','0','2.5']), 'piLabel arithmetic ' + JSON.stringify(r.pi));
  ok(r.swLeft && r.swBelow, "a 'sw' label sits left of and below its dot");
  ok(r.oldPoly === 1, 'an old line graph with none of the new fields still renders');
  ok(errs.length === 0, 'no page errors ' + JSON.stringify(errs));
  await b.close();
  console.log(fails ? `${fails} FAILED` : 'ALL PASS');
  process.exit(fails ? 1 : 0);
})();
