/* Exam-week pick-up times, from the school's dismissal notice of 12/10.
   Pins each day's pick-up on the event and on Today's day card (an early-release
   day must never show the usual 2:45), the 8:25 start on 12/17 and 12/18, and
   No Late Bird on 12/18. The clock is pointed at each day, so it cannot rot.
   The notice's fee and sibling rules are a parent's business and stay out. */
const { chromium } = require('playwright');
const port = process.argv[2] || 8411;
let fails = 0;
const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage();
  const errs = []; pg.on('pageerror', e => errs.push(e.message));
  await pg.goto(`http://localhost:${port}/index.html`, {waitUntil:'networkidle'});
  const day = d => pg.evaluate(d => {
    AZ.today = () => d; AZ.nowMinutes = () => 6 * 60;
    go('today');
    return {txt: document.getElementById('screen').textContent,
            er: earlyReleaseOn(d) ? earlyReleaseOn(d).dismiss || null : null,
            evs: eventsOn(d).map(e => ({name: e.name, note: e.note || '', kind: e.kind}))};
  }, d);
  const d15 = await day('2026-12-15'), d16 = await day('2026-12-16'),
        d17 = await day('2026-12-17'), d18 = await day('2026-12-18');
  ok(/^12:00 PM/.test(d15.er || ''), '12/15 pick-up 12:00 PM');
  ok(/^12:30 PM/.test(d16.er || ''), '12/16 pick-up 12:30 PM');
  ok(/pick-up 12:00 PM/.test(d15.txt) && /pick-up 12:30 PM/.test(d16.txt), 'both exam days print their pick-up on the day card');
  ok(d17.er === null, '12/17 is not an early release');
  const s17 = d17.evs.find(e => /8:25/.test(e.name + e.note));
  ok(s17 && /8:25 AM to 2:45 PM/.test(s17.note) && /no zero or 8th hour/.test(s17.note), '12/17 runs 8:25 to 2:45 with no zero or 8th hour');
  ok(/8:25 AM start/.test(d17.txt), '12/17 pins on Today');
  ok(d18.er === '12:00 PM' && /pick-up 12:00 PM/.test(d18.txt), '12/18 pick-up 12:00 PM, not "not published"');
  const e18 = d18.evs.find(e => e.kind === 'early');
  ok(e18 && /8:25 AM to 12:00 PM/.test(e18.note) && /No Late Bird/.test(e18.note), '12/18 starts 8:25 and has No Late Bird');
  ok(d15.evs.concat(d16.evs).every(e => e.kind !== 'exam' || /Late Bird is open until 5:30/.test(e.note)), 'exam days say Late Bird runs to 5:30');
  const all = JSON.stringify([d15.evs, d16.evs, d17.evs, d18.evs]);
  ok(!/\$|fee|sibling|free bird|@/i.test(all), 'no fee or sibling rules, no email');
  ok(errs.length === 0, 'no page errors ' + JSON.stringify(errs));
  await b.close();
  console.log(fails ? `${fails} FAILED` : 'ALL PASS');
  process.exit(fails ? 1 : 0);
})();
