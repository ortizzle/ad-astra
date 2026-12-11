# Claude Guide — Ad Astra

> **This repo is public.** Names, schools, teachers and Drive folder IDs are
> deliberately absent here — they live in the `roster` record (entered in the
> grown-up settings, carried by the private Gist) and in Claude's private
> project memory. Do not paste them back into any tracked file.

## What this is

A school-year learning PWA for one **8th-grade** student, SY 2026–27.
Successor to the Summer Science Lab, rebuilt from scratch around three things the
old app didn't have: her **real class schedule and academic calendar**, a **shared
data layer** so a parent sees the same content and progress from their own device, and
an **automated content pipeline** so study material comes from Drive documents
instead of being hand-written into the source.

The same engine is forked for a younger sibling in **Wayfinder** — see the
sibling-app note below.

---

## Architecture

Four files. No build step, no backend, no npm.

| File | Purpose |
|---|---|
| `index.html` | The entire app — inline CSS and JS |
| `manifest.json` | PWA install metadata |
| `icon.svg` | App icon (constellation mark) |
| `sw.js` | Service worker. **Bump `CACHE_VERSION` on every deploy.** |

Keep it this way. If `index.html` approaches ~4,000 lines, raise splitting into
`index.html` + separate `.js` files loaded with `<script src>` (still no build
step) rather than doing it unilaterally.

---

## The data model — read this before changing storage

Everything is one flat **record store**, `DATA.records`, keyed by id. Every record
has `id`, `type`, and `updatedAt`. This is what makes Gist sync safe.

| `type` | What it is |
|---|---|
| `unit` | Study content: `{classId, title, cards[], questions[], status}`. `status:'draft'` means it is waiting for a grown-up and is hidden from her; absent or `'approved'` means live. |
| `log` | One completed study session: `{mode, classId, unitId, date, correct, total, seconds, xp, hints}` |
| `focus` | One completed Pomodoro block: `{classId, minutes, date, xp}` |
| `miss` | A Growth Zone entry — one missed question, plus its `box`/`due` on the review ladder |
| `cleared` | A question that survived all five review intervals |
| `qstat` | Per-question tally `{qid, attempts, correct}` — powers strong/weak topics |
| `mood` | An emotion check: `{when:'pre'|'post', logId, readiness, feeling}` |
| `assess` | A test/quiz/project: `{classId, kind, title, date, score}` |
| `badge` | An earned badge |
| `prefs` | Her personalization (accent, avatar, nickname, motto, goals) — **one singleton record with `id:'prefs'`** |

**XP, level, streak, and accuracy are never stored.** They are derived from `log`
and `focus` records by `stats()`. This is deliberate: derived values cannot drift
between two devices, so there is no counter to reconcile during a merge. Do not
add a stored `xp` field — recompute instead.

`prefs` is a record rather than a localStorage key on purpose, so her theme and
goals follow her to any device she signs the Gist into. Secrets (API key, Gist
token, parent passcode hash) stay in localStorage and are deliberately **not**
records — they must never enter the shared Gist.

**Deletes are tombstones.** `softDelete(id)` writes `{deleted:true, updatedAt}`;
it never removes the key. Without this, deleting a unit on one device and syncing
from another resurrects it. Tombstones older than 60 days are purged during merge —
**except a unit's, which is kept forever** (v209; see *A discard that holds*).

**Where DATA is stored: IndexedDB, not localStorage (v216 / Wayfinder v196, both apps).**
Every app at `ortizzle.github.io` shares ONE ~5 MB localStorage allowance, and
this engine's content library alone grew to about half of it (Ad Astra 2.5 MB,
Wayfinder 1.8 MB in Oct 2026) — the phone filled up and every family app,
including the Reading Room, started failing to save. `DATA` now lives in
IndexedDB (`<ns>db`, object store `kv`, key `data`) through `DataDB`; secrets
and small per-device switches (`Store`) stay in localStorage. `loadLocal()` is
**async** and the boot block runs inside `booted = loadLocal().then(…)`;
`saveLocal()` hands off to `writeData()`, which coalesces bursts of writes.
On first launch the old `<ns>data` localStorage copy is merged in by
`Sync.merge` and removed once IndexedDB holds it. If IndexedDB can't open, it
falls back to localStorage exactly as before. Do not move `DATA` back into
localStorage, and do not add other large values there — the space is shared.
`tools/test_idb_storage.js` covers the move, reloads, a leftover old-tab copy,
sandbox, and a library bigger than localStorage's share.
Since v217 (Wayfinder v197) boot also calls `askPersist()`, which asks Chrome
(`navigator.storage.persist()`, once, silently) not to clear the site's storage
under disk pressure. The grant covers all of ortizzle.github.io.
**Boot never waits on IndexedDB for more than `DB_WAIT` (3 s), since v218 /
Wayfinder v198.** If the read has not answered by then, the app draws from
localStorage. **Since v222 / Wayfinder v204 the read is never abandoned**: a
late answer is MERGED into the session (`adoptLate()`), and a read that errors
is a failure, never an empty store. See *A slow start is not an empty app*
below.

**Merging** is per-record, newest `updatedAt` wins (`Sync.merge`). Saving always
fetches remote first, merges, then writes — never a blind overwrite.

If you change a record's shape, bump `SCHEMA_VERSION` and add a step to
`migrate()` so older devices upgrade in place.

---

## Sync

Progress *and* content flow through one private GitHub Gist. Both devices enter
the same Gist ID and a token with only the `gist` scope. Content a parent generates
on a laptop appears on the student's phone; her progress appears on theirs.

The Gist ID and token live in `localStorage` only. **Never hardcode either into
the HTML — this repo is public.** Same for the Anthropic API key.

The app is fully usable with sync off. `Sync.load()` swallows network errors by
design: offline-first, local always works.

---

## School data

`CLASSES` and `CAL` are derived from the school's published `.ics` timetable and
academic-calendar PDF. **This** schedule is identical Monday–Friday, which is why
`CLASSES` is a flat array; Wayfinder's rotates by weekday and is structured
differently.

`CAL.closed` holds no-school date ranges; `CAL.quarters` drives the quarter
countdown; `CAL.milestones` drives "on the horizon" (Pre-Comp exams 12/15–12/16,
Comp exams 5/11–5/13, etc. — the grades 6–8 testing calendar).

All date logic uses **Arizona time** via the `AZ` helper. Arizona has no DST.
Never derive "today" from `toISOString()` — it rolls over at 5pm local.

---

## Adding study content

Three routes, in order of preference:

1. **From Drive (best).** Pull the class materials from the student's Drive folder,
   write a `unit` record, and add it to the store. Anchor every card and question
   to the actual source — do not invent facts. This is the intended workflow once
   teachers start posting notes.
2. **In-app AI generation.** Setup → Anthropic key, then Study → "Generate a unit
   from notes". Uses `claude-opus-5` with a JSON schema via `output_config.format`,
   so the response is guaranteed-valid JSON with no fence-stripping. Browser-direct
   (`anthropic-dangerous-direct-browser-access`), key from `localStorage`.
3. **Hand-written.** Only for small fixes.

### Unit shape

```js
{
  id, type:'unit', classId:'bio', title:'Unit 3: Cell Division',
  quarter:2, source:'Bio notes 10/14 (Drive)',
  cards:[ {id, term, def, hint, eq?} ],
  questions:[ {id, lv:1|2|3, q, opts:[4], ans:0-3, hint, steps:[…],
               ex:{main, tip, mnemonic?}} ]
}
```

**`steps` (v26, both apps): every question carries 3–6 strings that walk from
the question to the answer, one concrete move each, last step states the
answer.** After a wrong answer the quiz offers "Walk me through it" and reveals
them one per tap — free, because it is remediation, not part of the hint
economy, and only after answering so it teaches rather than leaks. Misses copy
`steps` onto the miss record so review-ladder rounds keep the walkthrough.
`UNIT_SCHEMA` requires it on generated units; hand-written units should include
it too.

Mergeable content files live in `content/` — each is a `{v, records}` JSON.
List every shipped file in `CONTENT_LIBRARY`; the parent view's "Check the
library" button fetches them from the app's own origin (no account, no
backend), merges through `Sync.merge`, and reports what arrived. Tombstones
beat library copies, so a discarded unit never resurrects — to re-ship one
deliberately, bump its `updatedAt` past the discard. Restore still works for
the same files as a manual fallback. Units shipped either way are
`status:'draft'`, so they land in the review queue, not in her app.

**Stamp `updatedAt` in the PAST — hours back, minimum.** A future-stamped
record wins every merge against real edits until the clock catches up, so the
parent's approvals silently revert to draft. This bit on 2026-08-08 (two files
shipped ~18h ahead). `migrate()` now clamps any record more than an hour in
the future on every ingest, so gists self-heal — but the clamp is a backstop,
not permission.

**Reading-companion additions (v32, both apps):** questions may carry
`passage` (a short quoted excerpt, under ~40 words and quoted exactly,
rendered as a styled quotation) and `kind:'order'` (put-in-order: `opts`
lists exactly 4 events in the CORRECT sequence with `ans:0`; she sees them
shuffled and taps them into order; inside `answer()`, −2 is the
wrong-sequence sentinel and −1 stays out-of-time). Misses carry `kind` and
`passage`, so review-ladder rounds re-ask faithfully. Book units set
`book:true`, which hides Beat the clock — a literature quiz is not a race.
Book units are split by chapter range, spoiler-bounded, and released through
the draft queue as she reads; ungraded "ponder" cards are a content
convention, not a mechanic.

- 15–30 cards; 18–24 questions (6–8 each at level 1 recall / 2 apply / 3 analyze).
  Quizzes run in **rounds of 5** (`QUIZ_ROUND`), least-practised questions first —
  don't tune question counts around "one sitting"; rounds handle that.
- `opts` must be exactly 4 with no duplicates, and `ans` must index into it.
  `generateUnit()` filters malformed questions before storing — keep that guard.
- `hint` on a card is a memory hook, never a restatement of the definition.
- `ex.main` explains *why* the answer is right, not just what it is.
- `classId:'__all__'` makes a unit appear under every class.

### Content rules (Chris-approved, 2026-08 — apply to EVERY unit, both apps)

- **Standalone always.** Never reference "the worksheet", "your practice sheet",
  or a numbered problem from the source material. A question restates all the
  context it needs. Fresh scenarios beat reworded worksheet problems — the sheets
  are her homework; this app is *extra*.
- **Standalone from its SIBLINGS too, which is the half that got missed.**
  `pickRound()` serves 5 questions from the unit and shuffles them, so the
  question next door is usually absent. A stem may not open "The same student…",
  "For that same data…", "Using the same fit…", and an OPTION may not name a
  thing only a neighbouring question introduced. This shipped for real on
  2026-08-16: Science Quiz 1 asked about "the same student" as question 4 of 5,
  with one option mentioning a sidewalk that lived in a question the round never
  served. Everything a question needs is its own stem, its own `passage`, its own
  `graph`, and the unit title in the eyebrow — that is the entire context she
  gets. `check_content.py` now errors on a back-referencing stem and on "the
  graph shown" with no graph attached; it cannot catch a stem that leans on a
  scenario more loosely, so read new questions as if each were the only one.
- **A question may never contain its own answer.** In a vocabulary question
  this is the commonest way to ship an item that tests nothing: glossing the
  word in the stem — "Which word means the OPPOSITE of accustom (to get used
  to something)?" — hands over the very fact being tested, and asking for a
  SYNONYM while glossing is worse still, because the gloss usually *is* the
  answer ("concept (a general idea)" → `idea`). Chris caught this on
  2026-09-01. The rule generalises past vocabulary: a stem states the
  situation, never the knowledge. Where a word has two senses, disambiguate
  with a part-of-speech tag ("As an ADJECTIVE…") or a usage sentence
  ("Grandma retired at nine and slept soundly") — **context, never a
  definition.** Definitions belong on the card, in `steps`, and in `ex.main`,
  all of which she meets only after answering.
- **Distractors are the other half of the same bug.** Stripping the gloss
  achieves nothing if the wrong options are unrelated filler drawn at random
  from the word list — she still answers by eliminating on part of speech.
  Every option should be the same part of speech as the answer, and each
  should hold a *different* real relationship to the stem word. The strongest
  distractor in a synonym/antonym item is the word's own opposite number: put
  a synonym in an antonym question and she has to actually read which was
  asked. Check each one does not accidentally also work.
- **Bold answer first.** A card `def` LEADS with the straightforward answer
  wrapped in `**bold**` (one short sentence that works alone as the study
  answer), then at most 2–3 supporting `\n• ` bullet lines. `richify()` renders
  the bold; never use innerHTML for content.
- **Bullets are real.** Multi-item definitions/explanations use `\n• ` lines —
  the CSS preserves newlines.
- **Graphs where graphs teach.** Attach a `graph` spec (see `renderGraph()`:
  window `w`, typed `series` — line / vertex-form parabola / abs / pts — plus
  marked `pts`, `xl`/`yl` labels) to any card or question about reading a graph,
  and say "the graph shown". Verify the plotted function actually has the
  features the text claims. Math/physics units should use them liberally.
- **Formulas go in `eq`** fields — they render in textbook serif italics.
- **Verify provided answers.** When source material includes answer keys, re-derive
  every answer independently and flag misprints to Chris (they happen — the
  Lesson 1-1 vocab key had two).
- **Video-based material:** transcripts are usually unfetchable; build from the
  sheets and say so in `parentNote` — never invent video specifics.
- **A sheet she has already done is a source of QUESTIONS, not something to
  grade.** Chris, 2026-09-27, on an uploaded lesson check: *"This was included
  for the questions. Not corrections or scoring. I'll enter scores manually
  unless explicitly stated."* So when her completed work arrives in Drive, read
  it for **what it asks** — the ideas, the shapes, the traps — and build coverage
  of those. Do not tally her marks, do not summarise how she did, and do not put
  a score, a grade or an "she aced it" anywhere: not in `parentNote`, not in a
  builder comment, and not in these files, all of which are public. **Both
  CLAUDE.md files are as public as the code**, so the rule binds the write-up as
  hard as it binds the content.
  - **Correction-driven content needs the ask, every time.** Several units
    (Wayfinder v161, v165, Ad Astra v141) were built AROUND her wrong answers,
    which was right — he had asked for the material to be reviewed against her
    paper. That is the explicit case this rule names. Absent it, an upload is
    material, not a marking job.
  - **Scores reach the app one way: he types them in the parent view**, where
    they live as `assess` records in the private Gist and feed
    `gradesBySubject`, the study plan and the runway. That path already exists
    and is the private one; a score in a content file would be a second, public
    copy of something the app already handles correctly.
  - `tools/test_density.js` pins this on the first unit built under it — a
    regex sweep of the whole shipped record for a mark, a fraction or "she got",
    **verified by prepending "She got 20 out of 20" and watching it fail**.
- **Encouragement, not scorekeeping.** Answer feedback comes from `CHEER_RIGHT` /
  `CHEER_WRONG` — varied, warm, growth-mindset, no exclamation-mark cheerleading.
- Every unit ships as `status:'draft'` for the review queue. No exceptions.

### Quiz variety (v64 / Wayfinder v52, both apps)

Two changes to how a round is chosen and shown, both from watching a real
session (Chris, 2026-08): a question she had already missed — and which was
therefore already sitting in the Growth Zone — came back around in an ordinary
quiz a few rounds later.

**Growth-Zone questions sort last in `pickRound()`.** A missed question is
already ON the review ladder, which has scheduled when it returns. Letting it
also compete for an ordinary quiz slot asks it twice and crowds out questions
she has never seen. It sorts behind everything else (`x.g-y.g` before the
attempts comparison) rather than being excluded, because a short unit — or one
where she has missed everything — still needs questions to serve. Measured: a
laddered question went from ~10/40 rounds to 0/40 while due, and back to 16/40
once the ladder cleared it.

**Multiple-choice options are shuffled per question.** They used to render in
fixed order with a fixed `ans` index, so the answer could be learned by
position, which is not knowing the answer. The permutation lives on
`quizState.optArr`, keyed by `optFor` = question id, so revealing a hint
(which re-renders) does not reshuffle the options underneath her mid-question.
`answer()` still receives the **original** index, so `q.ans`, the miss record
and every explanation downstream are untouched.

> ⚠️ **Content must never refer to an option by position.** No "the first two
> options", no "all of the above". Two existing questions did and were
> rewritten. `kind:'order'` and `kind:'spell'` are unaffected — order already
> shuffles its own display, and spell has one option.

The underlying cycle is unchanged and is working as designed: with 20 questions
and rounds of 5, rounds 1–4 cover the unit with no repeats and round 5 wraps.
Repetition after a full pass is correct; repeating a laddered question was not.

### Analogy questions (v73 / Wayfinder v58, both apps)

`kind:'analogy'` renders a standardized-test analogy — the stem on its own
plate (`analogyStem()`, `.analogy`), reading `WORD : WORD :: ? : ?`, above
ordinary multiple choice. Built at Chris's request for Wordly Wise, whose own
exercises use the format; the engine travels to both apps.

- **`q` holds ONLY the stem pair**, uppercase, exactly two words around one
  colon and nothing else. Options are lowercase `word : word` pairs.
  `analogyStem()` falls back to plain text if the stem does not parse, so a
  malformed stem degrades rather than rendering something misleading.
- **Underneath it is plain MC**, so option shuffling, the miss ladder,
  qstats and "see it again tomorrow" all work untouched. Nothing new is
  stored.
- **The relationship is the content, not the answer.** Every `ex.main` NAMES
  it — degree, antonym, synonym, type-to-category, person-to-action, or
  "lacks" — because naming it is the transferable skill. Wrong options must
  each hold a DIFFERENT nameable relationship, never a near-miss of the
  right one.
- **Every analogy must have one cleanly correct answer.** An item where the
  best option is merely the closest structural match is a weak item — one
  shipped in Book 9 Lesson 5 (VENERATE : RESPECT) and was replaced rather
  than excused. Chris writes these rather than lifting the book's, so the
  bar is higher than the book's, not equal to it.
- **Four per vocabulary lesson, four different relationships**, with wrong
  options drawn from relationships already named elsewhere in that lesson —
  so eliminating requires naming rather than feel.
- In `UNIT_SCHEMA` and the generation prompt, so generated vocab units can
  use it too — drafts still gate everything.

### The Algebra topic shelf (v85)

**A topic is the book, and everything belonging to that topic is a part of
it** — not just the homework lessons. Chris's call, 2026-08: Topic 1's four
lessons are homework-derived, but the Test 1 Study Guide is Topic 1 material
too and belongs on the same shelf, not on a shelf of its own.

The convention, and it applies to every topic from here on:

| Part | Title | `order` |
|---|---|---|
| Lesson | `Topic N · N-L Title` | *(none)* |
| Class study guide | `Topic N · Test N Study Guide` | 1 |
| Rescue Round (fresh variants on what she missed) | `Topic N · Test N Rescue Round` | 2 |
| Topic Review | `Topic N · Topic Review` | 3 |

- `unit-sgt1` was **retitled onto the Topic 1 shelf keeping its id**, so the
  progress and Growth Zone misses already attached to it stayed attached.
  Retitle, never re-mint, when moving a unit into a series — the same rule
  Wayfinder's `unit-m11` established.
- Editing a shipped content file means bumping its `updatedAt`, which
  re-drafts the unit on synced devices, so the grown-up re-approves once. It
  is tagged `wasApproved` and the queue labels it as an update, not new
  content.
- River's math shelves (Wayfinder) already follow the same shape and carry no
  `order` — their Topic Reviews sort last on title alone. Leave them; adding
  `order` would re-draft them for no visible gain.

### Topic 2 — Quadratic Functions and Equations (v132)

All 7 lessons (`aga_24_a2_0201..0207_se.pdf` in her Drive folder, uploaded
2026-08-25) shipped as `alg-topic2-01.json` … `-07.json`: vertex form,
standard form, factored form, complex numbers, completing the square, the
Quadratic Formula, linear-quadratic systems. 9–15 cards and 20 questions
each, shelving onto `Topic 2` the same way Topic 1 does — no `order` set, so
they sort 2-1 through 2-7 on title alone.

- **Every numeric answer was independently computed with `sympy` before
  being written into a question** — vertex/intercept arithmetic, factoring,
  the discriminant, complex-number operations, linear-quadratic
  intersections — never worked by hand and never copied from the textbook's
  own numbers. This caught one real error before it shipped: a completing-
  the-square rounding question (2-5 · q19) was first drafted with `x ≈ 0.37`
  from mental estimation; the actual root is `0.3753`, which rounds to
  `0.38`. Every fresh scenario in these 7 lessons uses numbers not printed in
  the source PDF, per the standalone-questions rule — the textbook's own
  worked examples and "Try It!" numbers were used only to calibrate style
  and difficulty, never copied into a question.
- **Graphs render liberally**, per the math/physics rule — vertex-form
  parabolas on the concept cards, with the vertex point labeled, using the
  same `renderGraph` `parabola` series type Topic 1 and the physics units
  already use.
- `tools/test_alg_topic2.js` walks all 7 flashcard decks and a full quiz
  round end to end, and structurally re-validates every question (4 unique
  options, `ans` in range) against the live schema, not just at authoring
  time.

> ⚠️ **`ExamView - Alg 2 Study Guide Test 2.pdf`, in the same Drive folder,
> is NOT Topic 2 material.** Its actual content is piecewise-defined
> functions and arithmetic sequences/series — Topic 1 Lessons 1-3 and 1-4,
> already shipped as `alg-topic1-03.json` / `-04.json`. It was not built
> into a "Topic 2 Test 2 Study Guide" unit; building it under that title
> would have shipped a study guide that quizzes the wrong material right
> before a real test. Flagged to Chris rather than guessed at — find out
> what Test 2 actually covers before shipping a study guide for it.

### Topic 1 · Test 2 Study Guide (v133)

Chris confirmed it: the ExamView PDF really is titled "Test 2" for her
class, and its content — piecewise-defined functions and arithmetic
sequences/series — is genuinely Topic 1 material (Lessons 1-3 and 1-4), not
Topic 2. `unit-sgt2` ships **built exactly like `unit-sgt1`**, per Chris's
own instruction: same `guide:true` paper-study-guide pattern, shelved onto
**Topic 1** (`order:1`, right alongside the four Topic 1 lessons and the
Test 1 Study Guide) because the shelf sorts by content, not by the label on
the paper the school handed out — the Topic-1-vs-Topic-2 folder mismatch
that shipped Topic 2's seven lessons does not repeat here.

- **The PDF was read directly, not through Drive's native extraction.**
  The first pass (`search_files`/`read_file_content`) came back with
  multi-column OCR reflow errors — one question's stem had merged with the
  next question's answer options. Downloading the file via
  `download_file_content`, decoding it locally, and reading the actual PDF
  gave a clean, page-by-page extraction (including the two questions built
  from a graph). Trust the rendered PDF over Drive's OCR snippet on any
  multi-column source.
- **All 30 answers were independently re-derived and matched the printed
  key with zero discrepancies** — a change from Test 1's guide, which
  caught two real misprints in the book's own key. Verified with the same
  discipline regardless: nothing here was assumed correct because the guide
  before it needed correcting.
- **Five questions were adapted from a graph or free-response original into
  an equivalent, independently verified multiple-choice question** (Q1
  evaluate-from-a-piecewise-graph, Q2 boundary inclusion, Q4 domain/range/
  min/max from a table, Q16 a sit-ups sequence term, Q22 a beads-in-a-
  necklace series total) — same "(adapted — …)" convention Test 1's guide
  established, so the entry grid still works with a single letter tap even
  where the paper wanted a graph or written response.
- Every one of the 30 questions carries a hand-authored, independently
  verified `variant` for the Rescue Round, same as Test 1's guide.
  `tools/test_sg2.js` exercises the whole loop end to end: paper entry with
  a realistic mixed pass, `gradeGuide()`'s tally/misses/qstats, the
  walkthrough, the rescue round drawing only from what was missed, and the
  shelf carrying all six Topic 1 parts (four lessons, two study guides).

### Growth Zone cleanup — a grown-up-only correction tool (v134, THIS APP ONLY)

Chris asked for a way to remove a question from the Growth Zone. Misses
landing there is automatic and stays automatic — this is the other
direction, for when the QUESTION was the problem: a misprint since fixed in
a content edit, a duplicate, or one that no longer applies. It is not a
shortcut for her. `SCREENS.growthedit`, reached from a "Manage the Growth
Zone" card in the parent view (only rendered when at least one `miss`
exists), lists every miss grouped by subject — same box bar, same "due
now"/"back in N days" line as her own screen — with a "Remove from the
Growth Zone" button on each.

- **Deliberately unreachable from her side.** Her own `SCREENS.growth` gains
  no button and no new code path. The Growth Zone's founding rule —
  "information, not a verdict" — depends on it not being a list she can
  quietly edit down herself; a self-serve delete button would turn a review
  ladder into a mechanic for avoiding review.
- **`softDelete(m.id)`, not a hard delete.** The miss record tombstones like
  every other delete in the app, so it can never resurrect from a stale
  device's sync, and Sync.merge handles it exactly like discarding any other
  record. Nothing else is touched — not the unit, not her `qstat` tally, not
  her XP. If she goes on to miss the live question again later, it lands
  back on the ladder as a brand new miss, same as always.
- **No confirmation modal.** One question, one tap, immediately reversible
  in effect (missing it again just re-adds it) — the same weight as
  dismissing a suggested assessment, which already ships with a bare ✕ and
  no modal. A bulk "clear everything" action would need one; a single row
  does not.
- `tools/test_growthedit.js` covers the whole loop: the entry card only
  appears in the parent view, every miss renders with a working Remove
  button, removing one drops the count by exactly one and re-renders in
  place, the record is a tombstone rather than erased, and — the rule that
  matters most — her own Growth Zone screen never shows the control.

### Grades, tabulated by subject (v135 / Wayfinder v113, both apps)

Chris asked whether grade data could be "calculated and tabulated based on
subject" as it's entered, with subjects that have nothing recorded still
visible rather than dropped. `gradesBySubject(date)` does exactly that:
derived at render time from `assess` records, same discipline as XP/level/
streak elsewhere — nothing new is stored, so there is no per-subject average
field that could drift out of sync with the underlying grades. A new "By
subject" card sits at the top of the parent view's Tests & quizzes section,
above the existing flat list (which stays, unchanged, for adding/editing
individual entries).

- **Scoped to the current quarter.** `currentQuarter(date)` already exists
  for the header's own "Quarter N" line; grades don't carry a `quarter`
  field of their own, so scoping filters by `a.date` against the quarter's
  `start`/`end`. A dragged-along average from a finished quarter would
  misrepresent how the current one is going, and "nothing recorded" needs a
  time window to mean anything actionable.
- **Every `STUDY_CLASSES` subject renders, even at zero — this is the
  point.** The existing activity "By subject" card (further down the same
  screen) deliberately SKIPS a subject with no sessions and no goal; this
  card does the opposite on purpose. A subject with nothing entered this
  quarter shows "No grades entered yet" rather than disappearing, because a
  silent gap is exactly what a parent scanning this can't act on.
- **Graded vs. pending are counted separately.** An assessment can exist
  with `score:null` (added, not marked yet) — `gradesBySubject` reports
  `graded`/`pending` as distinct counts, so "1 grade · 1 not marked yet"
  reads as two different facts, not one blurred number.
- **The average is a plain mean of each assessment's stored percentage** —
  no weighting by points or kind. The schema already normalizes points/outOf
  down to `score` (v84's grades-as-points work); tabulating averages it the
  same way a report card would, without inventing precision the school
  itself doesn't establish.
- **The value column stays short, on purpose.** `.row .v` is
  `white-space:nowrap` (the same trap `guidewalk`'s steps hit once already —
  see the learning-pass section above); "No grades entered yet" reads as the
  `.k small` subtext under the subject name, never as the `.v` value, which
  only ever holds a percentage or an em dash.
- `tools/test_gradesbysubj.js` seeds a graded subject (verifies the average
  and confirms a grade from a prior quarter is excluded), a pending-only
  subject, and a subject with nothing at all — and checks the card text
  directly, including the quarter label.

### Kinematics 1 · Equations of Motion, the Ramp Lab, and Biology Quiz 1 Review (v136)

Chris uploaded new material into both girls' Drive folders; these three
ship for Sedona.

- **`phys-kinematics-equations.json`** (`unit-phys-eqs`) — from HW05
  ("Kinematic Equations 1 and 2") and HW06 ("Kinematic Equations 3 and 4"),
  combined into one unit since all four SUVAT equations are one coherent
  skill (picking the equation missing exactly the one quantity a problem
  never mentions). 18 questions, every numeric answer independently
  verified with sympy — this caught a real arithmetic slip mid-build (a
  thrown-down-ball velocity written as 43.2 m/s where 3 + 9.8×4 actually
  works out to 42.2). g is taken as 9.8 m/s² throughout, matching how the
  source worksheet's own dynamite-blast problem is set up.
- **`phys-ramp-lab.json`** (`unit-phys-ramp`) — from the Ramp Lab handout.
  The lab itself asks her to collect real data, which doesn't exist yet, so
  this covers the REASONING behind it instead: why a position-time graph
  under acceleration is curved and has to be linearized (plot against t²,
  not t), what a steeper ramp or a push at the start does to the measured
  acceleration, the Moon-gravity scaling, and percent error. The one numeric
  question on the sheet (a multi-leg average-speed word problem) turns out
  to be impossible as printed — the time budget is already spent before the
  last leg starts — so it's echoed with fresh numbers plus a second version
  that lands on a real, if extreme, answer (120 km/h), so she isn't
  blindsided expecting every version to resolve to an ordinary number.
- **`bio-quiz1-review.json`** (`unit-bio-q1`) — the actual returned
  "8th Grade Biology Scientific Method Quiz," shipped `guide:true` exactly
  like the Algebra study guides: paper-entry grid, instant grading, a
  walkthrough of misses, hand-verified variants for the rescue round. Two
  versions of the real quiz exist (V1/V2, same 23 items in a different
  option order — ordinary test security, not different content); V1's order
  is used as the canonical transcription. **Only 18 of the 23 items are
  scored here** — five (a three-part free-response exercise-variable
  question, and two "describe what's wrong with this graph" prompts) were
  never multiple choice on the real paper, so they don't fit an A/B/C/D
  grid without misrepresenting what she actually circled (the same principle
  that keeps guide-unit option order fixed to begin with). Two of those
  ideas (a graph needs a title; a non-zero y-axis exaggerates differences)
  land as recap cards instead, and the y-axis one is already a full lesson
  in `bio-unit-1`. The two graphs behind the scored questions (a three-line
  vegetable-consumption trend, a depth-vs-bubble-rate data table) were read
  from the PDF's actual images via `download_file_content` + a direct
  `Read`, not the OCR text extraction, which cannot see graphs at all.
  Confirmed with Chris before building, since an untitled "Quiz" PDF with
  two versions and no visible answer key could just as easily have been an
  upcoming test — building study content from a live, not-yet-administered
  quiz would be studying the test itself, not the material it covers.
- `tools/test_newcontent.js` walks all three: a full quiz round and
  flashcard deck on each physics unit (including the `kind:'order'`
  ramp-ranking question), and the Biology guide's full paper-entry →
  grading → rescue-round loop.

> ⚠️ **`bio-quiz1-review.json` and, on first draft, `bio-unit-3-enzymes.json`
> both shipped with `classId:'biology'` — the real id is `'bio'`** (matching
> `bio-unit-1.json`/`bio-unit-1b.json`/`bio-unit-2.json`). A unit under a
> classId `CLASS_BY_ID` doesn't recognize is effectively orphaned: it never
> shelves with the rest of Biology, never appears on the subject screen, and
> the mistake produces no error anywhere — nothing crashes, it just silently
> doesn't show up. Caught only because `test_enzymes.js` navigated to the
> real subject screen and checked for the spine; `test_newcontent.js`'s
> guide-flow test for the same unit called `gradeGuide()`/`buildRescueUnit()`
> directly and never touched `CLASS_BY_ID`, so it passed the whole time this
> was broken. `bio-quiz1-review.json` had already shipped with the bad id —
> fixed in place with `libv` bumped (2), the same "immune to the approval
> race" mechanism documented above. **Always verify a new content file's
> `classId` against an existing shipped file for the same subject** before
> trusting it, and prefer a test that actually navigates to the subject
> screen over one that only calls the unit's own functions directly.

### Biology 8 · Enzymes, shipped as "Unit 3" (v137 — renumbered in v179/v180)

Built from four photographed pages of her completed "Enzyme Review" packet
(not from Drive — Chris photographed the physical binder). Covers enzyme
specificity (shape/active-site matching), the substrate-plus-"-ase" naming
pattern, digestive enzymes vs. synthesizing enzymes (DNA polymerase, ATP
synthase), reading a pH-vs-activity or temperature-vs-activity graph, and
what denaturation actually changes at the molecular level. 12 cards, 18
questions, every scenario fresh — none reuse the packet's own molecule-shape
diagrams or pepsin's/trypsin's exact pH values (those appear only inside
explanations, as real-world reference facts, never as the graded question).

- **Two of her own written answers turned out to be worth flagging in
  `parentNote`, independent of the unit itself.** Question 13 asked what two
  internal body conditions could replace "Z" on a generic rise-then-fall
  enzyme-activity graph; she wrote "Substrate" and "active site," but the
  very next question on the same page correctly names the real answer as pH
  and temperature — and a graph shaped like that (up, peak, down) is the
  textbook curve for pH or temperature, not substrate concentration (which
  typically rises then flattens, not falls) or "active site" (a fixed
  structural feature, not a condition that varies). Question 14 asked what
  KIND of organic molecule an enzyme is; she wrote "catalyst," which is the
  right word for what an enzyme DOES, not what it IS (a protein) — the same
  mix-up the unit's own cards (`c1`/`c2`) separate on purpose. Every other
  answer on the packet was correct; this isn't a pattern of struggling, just
  two specific, nameable mix-ups worth a word from Chris.
- **The below-optimum/above-optimum asymmetry gets its own cards and
  questions** (`c7`/`c8`, `q9`/`q10`): below an enzyme's optimal temperature
  it's merely slow and fully reversible; well above it, denaturation is
  permanent. The packet's own questions (21–23) touch this but don't state
  the reversibility distinction outright, so it's called out explicitly
  here — a common exam trap is treating "too cold" and "too hot" as
  symmetric outcomes when they aren't.
- `tools/test_enzymes.js` seeds all four Biology units together, confirms
  the new one shelves correctly under the real "Biology 8" spine (the check
  that caught the classId bug above), and walks a full flashcard deck and
  quiz round.

### Test prep, in gold (v139 / Wayfinder v116, both apps) + Biology Test 1 Study Guide

Chris: test prep has to STAND OUT, "anytime it's test prep." Two pieces:

**The treatment (engine, both apps).** A unit flagged **`prep:true`** — or
any `guide:true` unit, since a paper guide is test prep by definition —
wears an opaque gold "✍️ TEST PREP" band above its title and a 2px gold
card edge (`prepcard`/`prepband`), and its stop on the topic map wears a
gold pip ring (`.stop.prep`). Rules that are the point:

- **`prep:true` is an explicit content flag, never inferred** — same rule as
  `book`/`guide`/`bee`/`capstone`. Deriving it from upcoming `assess`
  records was considered and rejected: a unit would silently gain and lose
  the band as tests came and went, and the runway already owns time-based
  urgency. The flag says what a unit IS, not when it matters.
- **Guides get the treatment for free** (`u.guide || u.prep`), so the three
  shipped guide units (both algebra study guides, the Biology quiz review)
  did not need editing, re-shipping, or re-approval.
- **The gold is the done-pip/crest gold** (#f2ca63 with #2a1c00 ink — the
  already-measured ≈11:1 pair `.pip.done` ships), opaque per the badge
  rule, and identical in both themes on purpose: like the note-from-home
  post-it, it reads as a physical object, not theme chrome. A DONE prep
  stop keeps the full gold done pip — done outranks prep.

**The content (`bio-sg-test1.json`, `unit-bio-sgt1`, THIS APP ONLY).** Built
from the teacher's own "Test 1 (Monday 8/31) Study Guide" PDF — Units 1 and
2 in one test. The real test is FILL-IN-THE-BLANK, so the unit is built
recall-first: 27 cards covering every blank on the guide (the nextUp copy
tells her to say each answer out loud before flipping — production practice,
not recognition), then 24 fresh-scenario questions including a
`kind:'order'` pH ranking and two Chargaff calculations with different
numbers than the guide's own 37%. `prep:true`, `book:true`, `order:1`,
shelving onto Biology 8 beside the Quiz Review.

- **Her own filled-in answer on the guide's FIRST blank is wrong** — she
  wrote "dependent variable" for "a proposed explanation linking what is
  changed to a predicted outcome" (answer: hypothesis). Flagged prominently
  in `parentNote` because she'd otherwise rehearse the error from her own
  paper all weekend; the unit's first card and first question both target
  exactly that distinction. Her other filled blank (quantitative) was right.
- **Two content calls made honestly rather than confidently**: "which
  biomolecules are polar" teaches carbs + nucleic acids (lipids nonpolar,
  proteins mixed/amphipathic) with a note to confirm what her class marked;
  and "breaking bonds ___ energy" teaches the chemically correct direction
  (breaking ABSORBS, forming RELEASES) with a card explaining why the "ATP's
  broken bond releases energy" shorthand is about the whole reaction. Both
  are in `parentNote`.
- `tools/test_biosg1.js` covers the unit end to end plus the treatment:
  both prep stops gold-ringed on the shelf, the band on the opened card, an
  ordinary lesson NOT getting it, and no Beat-the-clock door (`book:true`).

### Tutoring on Today (v140 / Wayfinder v118, both apps)

Chris granted a one-time read of both girls' Google Calendar (2026-08-30) to
check for scheduled tutoring, with the explicit ask that it "show up in the
daily briefing." A new **`TUTORING`** constant (weekday + times, no other
fields) renders a quiet card on Today, the same visual weight as Student
hours but a separate card, because it is a different fact: Student hours are
optional extra time with a teacher; tutoring is a standing appointment.

- **Read once, not synced live.** The app has no Google OAuth and gains none
  here — this is the same boundary the Drive pipeline and the "no write path
  to Drive" rule already draw. Her calendar was read by Claude directly (a
  connector already available in the session, distinct from Drive), and the
  result was hand-transcribed into `TUTORING`, exactly like `STUDENT_HOURS`
  is hand-transcribed from the newsletter. If the schedule changes on the
  calendar, it will not show here until this is refreshed by hand.
- **Times only, same privacy rule as everywhere else in this file.** The
  tutor's name and email are deliberately not in `TUTORING` or anywhere else
  in this public repo.
- **Not gated on a school day.** `STUDENT_HOURS` only makes sense when school
  is in session; tutoring is an outside commitment and keeps running on a
  weekend or a school holiday (Sedona's runs Sundays; a Labor-Day-Monday
  tutoring session for a sibling app's equivalent case is exactly what
  `tools/test_tutoring.js` checks for). It is keyed on the real weekday
  (`wd`, i.e. `AZ.weekday(AZ.today())`), never a shown/future day.
- Sedona's real slots as read from the calendar: **Sundays, 1:00–3:00 pm**
  and **Wednesdays, 3:00–5:30 pm**, weekly, via video call. A one-off Sunday
  session on 8/23 at a different time and a physical address did not fit the
  weekly pattern and was treated as a makeup, not a third recurring slot.
- `tools/test_tutoring.js` checks both weekly slots render with the right
  time, a non-tutoring day renders nothing, and (documented above) that it
  is not accidentally school-day-gated.

### What the completed guide got wrong (v141, THIS APP ONLY)

Chris uploaded Sedona's **completed** Test 1 study guide the day before the
test ("Biology Study Guide - Test 1 - ANSWERS.pdf", Drive, 2026-08-30) and
asked for the material to be reviewed against it. Read the same way the
first pass was — `download_file_content`, decode, render the pages with
`pypdfium2` and read the images — since the answers are handwritten and no
text extraction can see them at all.

**Confirmed with Chris before changing anything: these were her own answers,
not checked against a teacher's key.** That single fact decided every edit
below, and it is the reason to ask rather than infer — had they been the
teacher's, the correct response would have been the opposite in two of the
three cases (match the key, note the real chemistry in the explanation). A
graded question that trains her against what the test marks correct is worse
than no question.

Most of the guide is right — all of Unit 1's vocabulary, the CHON(PS) chart,
all four levels of protein organisation, saturated vs. unsaturated, and the
Chargaff calculation (37% C → 37% G → 13% A, 13% T). **The first blank now
reads "hypothesis", so the v139 flag is resolved** — she fixed it herself.
Three answers were wrong, and all three had already been flagged as open
questions in v139's `parentNote`, so this closes them:

- **"Breaking bonds ___ energy" — she wrote "releases" (and "making bonds
  uses").** It is the reverse, and this is not a convention difference:
  pulling two bonded atoms apart always costs energy. The misconception comes
  straight from the "breaking ATP's phosphate bond releases energy"
  shorthand, which describes the whole reaction — the new bonds formed
  afterwards release more than the break cost. `c26` now leads with the
  magnet analogy and `q23`'s explanation names the ATP shorthand outright.
  **The shipped answer was already correct and did not move.**
- **Bond strength order — she wrote "ionic, covalent, metallic, hydrogen".**
  Genuinely ambiguous between courses: general chemistry ranks ionic first
  (lattice energy), biology ranks covalent first, because the question is
  about bonds inside a watery cell where water pulls ionic bonds apart. This
  is a biology class, so `c9`/`q7` keep covalent-first — but both now NAME
  the other convention rather than treating her answer as simply wrong, and
  note that the blank asks for three types, not the four she listed.
- **"Which biomolecules are polar" — she wrote carbohydrates and proteins.**
  The shipped card was *also* incomplete, in the other direction (it said
  carbohydrates and nucleic acids, calling proteins "the mixed case"). The
  defensible teaching is the odd one out: **lipids are nonpolar; the other
  three all carry polar groups**, nucleic acids most of all with their
  charged phosphate backbone. `c11` rewritten, and a new **`q25`** added —
  the guide has a blank for this and nothing graded covered it. Its four
  options are identical but for the biomolecule name, so the length-bias
  check stays clean.

`parentNote` was rewritten around what is now known rather than what was
open, and adds the one thing the multiple-choice app cannot practise: **the
real test is fill-in-the-blank, and five of her right answers are
misspelled** — experemental, controled, inferance, deoxiribose, matallic.

`libv` bumped to 2 with `updatedAt` stamped in the past, per the
approval-race rule — so the fix lands even though the unit was shipped
before Chris approved it. `tools/test_biosg1.js` gained nine assertions
covering all three corrections by their *teaching*, not merely their
presence.

### The equations on the sheet, and the textbook's definitions (v142)

Chris: the physics teacher shared equations and textbook pages — put the
equations somewhere they pull up during physics, and make study material
from the textbook.

**The equations went into `SHEETS.physics`**, which already existed as the
Unusual Conversion Factors sheet and already renders a button on the subject
screen AND inside every physics quiz. Nothing new was built: the entry gained
sections and was renamed `Formulas & conversions`. It now leads with Table
5–2's four constant-acceleration equations, then the definitions of average
velocity/acceleration, free fall, what each motion graph's slope and area
mean, and a notation row. Conversion factors keep their sections underneath.

- **The four equations are labelled by what they LEAVE OUT** — missing
  position, missing final velocity, missing time, missing acceleration —
  because that is how `phys-kinematics-equations.json` already teaches
  choosing between them. Same names on the sheet and in the unit.
- **A notation row earns its place**: her worksheets write `Δx`, the textbook
  writes `d − d₀`, and they are the same quantity. Both notations reach her,
  so the sheet says so rather than letting her guess.
- `.frow` is `flex-direction:column` and wraps, so long equations are safe
  there — this is NOT the `.row .v` nowrap trap.

> ⚠️ **Superseded by v143 — the teacher's own sheet DOES exist.** v142
> shipped the textbook's Table 5–2 transcription and said in this file that
> no separate handout was in Drive. That was wrong: `Equations.docx` was
> sitting in the Physics 8 folder and my `parentId` search simply didn't
> return it. Chris pointed at it ("I resaved the equation sheet in physics
> folder") and it replaced the transcription. **A search that comes back
> empty is not evidence a file is absent** — say "I didn't find it", not
> "it isn't there", and ask.

**The unit is `phys-ch3-describing-motion.json`** (`unit-phys-ch3`), from
chapter 3, shelving onto the existing `Kinematics 1` spine. It is
deliberately the VOCABULARY chapter — motion diagrams, the particle model,
coordinate systems and origins, position vectors, scalar vs. vector,
displacement, distance, time interval, and the operational definitions of
average velocity, average speed, instantaneous velocity and average
acceleration.

- **Chapter 5 was deliberately NOT built as a unit.** Its graphs are already
  `phys-kinematics-graphs.json` (20 cards, slope/area/best-fit) and its
  equations already `phys-kinematics-equations.json`. A chapter-5 unit would
  have re-asked what she has met. Checked the existing card lists before
  building rather than after.
- The three ideas the unit targets hardest are the ones that actually cost
  marks: distance (scalar) vs. displacement (vector), average speed vs.
  average velocity (a full lap = large speed, zero displacement), and a
  negative acceleration meaning "velocity is shrinking", never "moving
  backwards".
- No graphs, on purpose. Chapter 3 is pre-graph — its visual is the motion
  diagram, a row of dots — and `renderGraph` draws an axed, gridded plot,
  which would misrepresent one. "Graphs where graphs teach" is not "graphs
  everywhere".

**Ad Astra's `tools/builders/unit_common.py` was behind Wayfinder's** and
gained two things from it, both additive and backwards-compatible: a `kind`
parameter on `q()` (default `'mc'`, so every existing builder is unaffected)
and `_balance()`, which rotates correct answers across the four positions.
Ad Astra content had been drifting to `ans:0` for want of it. `build()`'s
option validation is now kind-aware to match.

`tools/test_phys_ch3.js` covers both halves: the sheet opens with all four
equations and still carries its conversion factors, g and the notation note
render, the unit shelves with the other Kinematics 1 parts, the Sheet tool
is reachable from inside a physics quiz, and answers are spread across all
four positions.

### The Lemonade Crime got a sibling: To Kill a Mockingbird, re-chunked (v162, THIS APP ONLY)

Chris: Sedona had only read through chapter 5 of To Kill a Mockingbird, but
`unit-tkam1` (the reading companion shipped earlier) covered chapters 1–8 —
she couldn't use any of it without risking chapters 6–8 spoiling ahead of
where she actually is. Recreated into a smaller chunk, same id, same
filename: the unit now stops exactly at chapter 5.

**This was a real rewrite, not a retitle.** Unlike the Algebra study-guide
shelving cases where a unit gets renamed while its content stays put, several
cards and questions here were BUILT OUT OF chapters 6–8 material — the porch
raid and mended pants (ch. 6), the further knothole gifts and the cemented
knothole (ch. 7), Miss Maudie's fire and the blanket (ch. 8) — and had to be
either cut outright or rewritten from scratch around what actually happens
by the end of chapter 5:

- **One card was dropped entirely** (a "predict what happens to the
  cemented knothole" ponder card — the cementing is a chapter 7 event she
  hasn't reached) and replaced with a chapter-5-appropriate prediction: will
  Jem and Dill actually stop tormenting Boo, now that Atticus has caught them.
- **Three cards were trimmed** (Boo's record, the knothole's contents, the
  legend-vs-evidence motif) to drop the mended pants and blanket and stop at
  what the knothole has actually given up through chapter 4 (gum, two old
  pennies) — the twine, medal, watch and soap figures are chapter 7.
- **Six of the fourteen questions were fully rewritten**, replacing an order
  question and a spot-the-lie question built entirely from chapters 6 and 8,
  plus four questions about the porch raid, the soap figures, the cementing,
  and the fire — none of which she's read. The replacements draw on chapter
  1's Boo backstory (the scissors incident, never asked about in the original
  unit) and chapter 5's Miss Maudie conversation and fishing-pole scene,
  giving chapter 5 more coverage than the original ch. 1–8 unit gave it.
- **Two cards and two questions are new**: the "foot-washing Baptists" concept
  (Miss Maudie's explanation for why the Radleys shut their door — religion,
  not a monster) and a dedicated card on the fishing-pole note itself.

Since `unit-tkam1` had never been approved — no progress was attached to it —
reusing the id and bumping `libv` was safe; there was no "retitle, never
re-mint" concern here because there was nothing yet to preserve.

`tools/test_tkam1.js` covers both halves: the ordinary functional checks
(counts, a full quiz round, both order questions, the passage plates, the
19-card deck, no Beat the clock) AND a content-safety sweep — it scans the
whole unit's JSON for chapter 6–8 tells (mended, blanket, cement, porch
raid, shotgun, "chapter 6/7/8") and fails if any of them slipped back in.
Future chunks (chapters 6–8 and beyond) can ship the same way once she's
actually read that far.

### Fewer, clearer gridlines (v163 / Wayfinder v145, engine only here)

Wayfinder's US map packed 12 longitude tick labels into `renderGraph()`'s
300-unit SVG closely enough that adjacent ones measurably overlapped.
`renderGraph()` gained optional `g.lx`/`g.ly` — a label step, a whole
multiple of `gx`/`gy`, that thins which gridlines get a printed number
while every gridline still draws (so the fine grid stays usable for
estimating between lines, only the label clutter goes). Every graph spec
in this app omits both, so `lx`/`ly` default to `gx`/`gy` and nothing here
renders any differently. See wayfinder/CLAUDE.md's section of the same
name for the full story, including the exact measurement that caught it.

### The map, on tap (v164 / Wayfinder v146, engine only here)

Chris: "can we make the actual map, a tool to reference when questions are
asked?" A unit may now carry **`mapRef`** — a graph spec, opened via
`openMapRef(u)` exactly like `openSheet()` opens a `SHEETS` entry — as a
door on its own card (`unitCard()`) and again as a "🗺️ Map" button in the
quiz's own tool row, alongside Hint/Calculator/Sheet. Content-shaped like
`sorts`/`bee`/`guide` — a unit opts in by carrying the field, never
inferred — and the tool row resolves the REAL source unit via
`unitFor(q._srcUnit || u.id)`, the same resolution `answer()` already uses,
so a laddered or reviewed question from a mapRef unit still offers it even
though the synthetic wrapper unit in that moment carries no `mapRef` of its
own. See wayfinder/CLAUDE.md's section of the same name for the full
reasoning and the measurement discipline. Engine only here — no Ad Astra
unit carries `mapRef` yet, so `unitCard()`'s new door and the tool row's
new button are both dead code until one does, the same posture `SHEETS`
already ships in before a teacher issues a reference sheet.

### Atlas paper (v165 / Wayfinder v147, engine only here)

Chris, looking at the new map tool: "can we make the map have its own
white background so it looks like it was ripped out of an Atlas." A graph
spec may now carry **`atlas:true`** — content-shaped, never inferred, so
an ordinary math/physics graph is untouched — and `graphNode()` adds an
`atlas` class its `.graph-wrap` carries: an explicit white/cream page
background, a lifted-page shadow, a slight rotation, and the same
`feTurbulence` grain the Cardstock flashcard treatment (v161) already
uses, deliberately theme-independent like that same grain. See
wayfinder/CLAUDE.md's section of the same name for the full reasoning.
Engine only here — no Ad Astra graph carries `atlas` yet.

### The Trivia Ladder gets a memory (v165 / Wayfinder v147, engine in both apps)

Chris: "can we have the girls see when they finish the trivia" and "can
we store game points in the stars tab... so the girls can see how they've
done." A finished board's log now carries `done:true` and its flavor
`points` score (via the new `ladderPoints()`, shared by the finish screen
and the log write). Two visibility surfaces read it: both Trivia Ladder
doors (`unitCard()`'s lesson door and the subject screen's mix-mode door)
gain a "Last played Sep 7 · 5,500 pts" status line via `ladderLast()`, and
a new "🎯 Trivia Ladder" card on Stars (right after Trophies) reports
boards finished and the all-time best score in the game's own gold pill.
Real XP, qstats and misses are completely unaffected — this is two new
fields on an existing record, not a second ledger. See wayfinder/
CLAUDE.md's section of the same name for the full reasoning, including
why this is a deliberate, narrow reversal of the v156 "points reset every
play" rule. `tools/test_ladder.js` (same file, both apps) gained the three
new assertions.

### Approve in bulk, release on a schedule (v182 / Wayfinder v163, both apps)

Chris: *"I made a change and just asked to approve 30 lessons — can we make
it so these can be approved in bulk. there isn't much that I review. I just
don't want all of the lessons to go live too far ahead of the lessons."*

**Bulk approval alone would have made his second sentence worse**, which is
why this is two features and not one. Thirty taps is the complaint; thirty
lessons landing in her app at once is the thing he is protecting against by
tapping thirty times. So **approving and RELEASING come apart**: he reads a
whole topic in one sitting, she meets it a lesson at a time.

**`releaseOn`** — an ISO date an approved unit may carry, before which she
cannot see it. Absent means live now, so every record written before this is
unaffected and **no migration is needed**.

- **`liveUnit()` is the one definition of "she can see this."** `units()` was
  already the single gate for her whole side (only two places in the app read
  `all('unit')` at all — verified before building, not assumed), so the filter
  goes in once. Three other places tested `status !== 'draft'` by hand and now
  go through `liveUnit()` too — the parked-round resume door and a stored
  Junior Jeopardy question, either of which could otherwise have resumed INTO
  a held-back unit.
- **The queue gets a checkbox per row and a select-all**, and the checkbox is
  its own target BESIDE the card rather than inside it: tapping the card must
  still open the full read, which is the whole reason the queue exists. The
  selection is session-scoped (`ctx._sel`) and cleared on every exit — a tick
  is not a decision until Approve.
- **Three paces, chosen in one modal**: all today, one a school day, one a
  week. School-day pacing walks weekends and `CAL.closed` (a lesson a day means
  a lesson a SCHOOL day), and the modal previews the last date before he
  commits. **The first unit always lands today whatever the pace** — he is
  approving it now, and holding the first one back would only confuse.
- **`SCREENS.scheduled`** lists what is held with its date, "Release it now"
  per row and "Release all now" behind a confirm, reached from a line on the
  parent view's Study material card ("📬 7 scheduled · next Friday, September
  11"). Held units leave the review queue entirely — they are read — so this
  is the only place they live, and it has to exist for the hold to be
  reversible.
- **The single-unit Approve button still means NOW** and deletes any
  `releaseOn`. Its label is "Approve — send it to her"; a hold inherited from
  a bulk pass on an earlier version must not survive a button that says that.

> ⚠️ **`drafts()` returned insertion order, and a paced release made that a
> real bug.** `all()` is `Object.values(DATA.records)` — arbitrary, and it
> shifts as records are rewritten. Harmless while every approval was one tap;
> not harmless now, because a paced release hands out dates **in the order
> shown**. The first run scheduled lesson 1 for the 25th and lesson 2 for
> today. `drafts()` now sorts by subject then title, numeric-aware — the same
> sort the shelf uses — so the queue reads like the shelf and the release order
> is correct by construction. Caught by the test, not by reading the code.

> ⚠️ **A real pre-existing bug, found by screenshotting the new modal: the
> global `label{}` rule is uppercase/letterspaced/700, and `.trustrow` never
> reset it.** So the passcode modal's trusted-device line ("Stop asking on
> this device") has rendered in **bold capitals since v93, in both apps** — it
> just never got looked at, because nobody screenshots a passcode prompt.
> Measured before and after (`text-transform: uppercase` → `none`) rather than
> eyeballed. Fixing `.trustrow` fixes that line and the new radio rows
> together; this is the `.erline`/`.brief-prose` specificity trap for the
> third time, and the lesson repeats: **a `<label>` used as a sentence has to
> opt out of the field-caption styling.**

`tools/test_bulkapprove.js` (same file, both apps) seeds twelve drafts and
walks it end to end: a checkbox per draft, Approve disabled until something is
ticked, the queue in shelf order, tapping a card still opening the full read,
select-all → one-a-school-day, only the FIRST going live with eleven held, the
dates strictly ascending and never on a weekend or a day off, a held unit
absent from the shelf / `units()` / a shuffle round, "Release it now" and
"Release all now", the parent line, the default pace writing no hold at all,
and a single-unit approve clearing an inherited one.

### The app always comes up (v218 / Wayfinder v198, both apps)

Chris, the morning after v216 moved `DATA` into IndexedDB: *"Sedona's app
won't restart."* The phone was not available to inspect, so the failure was
reproduced rather than read off a screen. The v217 build was booted headless
under every storage state the move could leave behind: a fresh install, her
real 3.7 MB library sitting in the old localStorage key, the relaunch after
the move, and localStorage filled to the brim. It came up every time, and
`test_swflow.js` and `test_idb_storage.js` both passed against it. What it
could not survive was IndexedDB not answering.

**Since v216, nothing draws until `loadLocal()` resolves, and IndexedDB on
Android can hang**: `open()` or a read that never fires success or error.
v215 drew synchronously from localStorage and had no such dependency. On the
v217 build a hung `open()` leaves `#screen` empty after nine seconds and
forever after: an app that "won't restart". Three fixes, all engine:

- **`DB_WAIT` (3 s) on `open()` and on `get()`.** Past it, `DataDB.giveUp()`
  sets `gaveUp`, the boot falls back to the localStorage branch, and a late
  answer is closed and ignored. Ignoring it is the point: the fallback session
  may be holding less than IndexedDB does (the legacy copy was cleared by the
  move), and a late `ok` would let `writeData()` overwrite the full copy with
  the partial one. Writes in the fallback session go to localStorage, and the
  next healthy launch merges them back through the same one-time-move path,
  by `Sync.merge`'s rules.
- **A start-up that throws shows a card**, "The app didn't start properly", with
  a 44px Reload button and the error's message in small print, instead of a
  blank screen. `booted.catch` only; nothing on that path touches stored data.
- **Refresh on the update bar asks the worker that is waiting at the moment of
  the tap** (`reg.waiting || w`), and reloads anyway after four seconds if no
  takeover arrives. v216 and v217 deployed 23 minutes apart. A bar built for
  the first worker posts to a worker that the second has made redundant, and
  the button sits on "…" forever. A reload is always safe, because
  `index.html` is fetched network-first.

> **Not confirmed on her phone.** This is the failure that fits the timing
> and the symptom, and the one the v217 build demonstrably cannot survive.
> If she still sees a blank screen after this lands, the card will now say
> why, and that message is the next thing to read.

`tools/test_boot_resilience.js` (same file, both apps, 10 assertions) pins:

- a hung `open()` drawing the screen in under seven seconds from the
  localStorage copy
- a change made in that session reaching localStorage, and then IndexedDB on
  the next healthy launch
- a hung read doing the same without losing a single record
- a planted start-up error showing the card and its Reload button at 44px
- Refresh posting to the replacement worker, not the replaced one

**Run against the v217 build, all ten fail**, the hung `open()` with an empty
screen after nine seconds.

### Wordly Wise Book 9 · Lessons 8, 9 and 10 (v218, THIS APP ONLY)

Chris: *"Let's update Sedona's vocab lessons with new words."* Three PDFs
landed in her English Wordly Wise folder on 10/27: `Lesson 8.pdf`,
`Lesson 9.pdf` and `Lesson 10.pdf`. Each is the two word-list pages only,
with no exercises. So every question is ours, with fresh scenarios rather
than the book's sentences, and every `sp` respelling was read off the book's
pronunciation guide by rendering the pages, since Drive's OCR mangles the
diacritics.

| id | words | |
|---|---|---|
| `unit-ww9-08` | adroit … tacit | 15 cards / 19 q |
| `unit-ww9-09` | allure … transmute | 15 / 21 |
| `unit-ww9-10` | amputate … trite | 15 / 19 |

- **Built by `tools/builders/build_ww9_08_10.py`** through `unit_common.build()`,
  so `_balance()` spreads the answers. It asserts every word is the subject
  or answer of a question. `quarter:2`, `libv:1`, drafts.
- **Four analogies per lesson, four different named relationships**, per the
  v73 rule. Each lesson adds one relationship Book 9 had not used:
  - Lesson 8: the one guided : the one who guides
  - Lesson 9: part to whole, and "cannot be"
  - Lesson 10: person to action
- **Each lesson is built around its near-miss pairs**, with the wrong half of
  each pair offered as a real option:
  - Lesson 8: prodigy and protégé; avocation and vocation; militant and
    military; and "lacks" against "has" in PARIAH : ACCEPTANCE
  - Lesson 9: cleave's two opposite senses, one question each
  - Lesson 10: beneficiary and benefactor, aptitude and attitude,
    practicable and practical, gratis and gratitude

  Benefactor, attitude, practical, apprise and appreciate are not on the
  lists. They are named on cards and in explanations, never as answers.
- **The glossed-stem rule is pinned, not trusted**: no stem contains its own
  correct answer.

`tools/test_ww9_08_10.js` (41 assertions) seeds Lessons 1–10 and pins:

- the shelf running 1 to 10
- per lesson: the fifteen list words, bold leads with respellings and hooks,
  every word asked about, four distinct relationships, the `WORD : WORD`
  shape, no self-answering stem, all four answer slots, a round that logs,
  and the deck
- each named trap by its teaching
- a privacy sweep

**Verified by flipping the prodigy answer to protégé and planting the answer
in the gratis stem**, and watching exactly those assertions fail.

### Pre-Comp: its own ladder, renewal rounds and a mock exam (v224, THIS APP ONLY)

Chris, 12/6, with the Pre-Comp review files in Drive: *"focused in the next 2
weeks intensely on pre-comp, which is material from the previous months since
the start of the grade... create unique and new testing... review all the
growth areas and start afresh, with pre-comp having its own growth and renewal
area, and additional support for making practice interesting and meaningful."*

**`PRECOMP`** names the exam days and their subjects:

| Day | Subjects |
|---|---|
| 12/15 | `algeo`, `english` |
| 12/16 | `history`, `bio`, `physics` |

The area runs from 12/6 through the last exam (`pcActive()`), and then every
door to it disappears.

**The ladder is new and separate: `pcq` records, one per question**, keyed
like a miss (`pcq_<unitId>_<qid>`).

- A question is **renewed** the first time she gets it right in Pre-Comp.
- A miss puts it on a short ladder, **`PC_GAPS` = 1, 2, 3 days**. It is
  renewed after three right in a row, and a later miss puts it back on.
- The gaps are short on purpose. The Growth Zone's 21-day rung would land
  after the exams.
- `pcCredit()` runs from `answer()`, so the ladder survives an app kill
  mid-round.
- `pcq` is in `PROGRESS_TYPES`.

**"Start afresh" was read as a fresh ladder, not a wiped Growth Zone.** Her
Growth Zone records are untouched; deleting them was not something to do
without asking.

- **A miss in a Pre-Comp round goes on the Pre-Comp ladder, never the Growth
  Zone** (`miss: … && !u.pc`), so one slip is never on two queues.
- **"Review all the growth areas":** Growth Zone questions in the five
  subjects come up early in every round (tier two). A right answer promotes
  them there too, through `finishQuiz`'s existing non-review promotion.

**The pool** (`pcUnits`) is every live unit in the subject.

- Excluded: own decks, the Bee and paper guides (their options are the
  paper's, and several lean on a picture), plus `kind:'spell'` questions.
- Included: the new `precomp:true` Pre-Comp Review units.

**A renewal round** (`buildPrecompUnit(cid)`, `__precomp__`, 10 questions)
fills in this order:

1. up to 4 due on the Pre-Comp ladder
2. up to 3 from the Growth Zone
3. questions never seen here, dealt round-robin across lessons with the
   least-renewed lesson first (`pcRoundRobin`)
4. settling questions
5. anything else

It is interleaved by construction, and `pickRound` keeps that order
(`if(u.pc)`). **The source lesson is named only after she answers**
(`.pc-from`). Naming it first would do the half of the work the exam tests:
recognising what a question is about.

**The mock exam** (`__pcmock__`, 25 questions) samples every lesson
round-robin, whatever has been renewed. Its log carries **`pcBreak`**, the
right/total per source lesson. The results modal names the weakest four lessons
under **"Where tomorrow goes"**, and the Pre-Comp screen shows the last mock.

**`SCREENS.precomp`** shows:

- the two exam days with countdowns
- **Today's two subjects** (`pcPlan`): most back first, then least renewed,
  then the nearer exam
- one card per subject, wearing its colour, with:
  - "N of M renewed" and a bar
  - due, settling and Growth Zone counts
  - a **renewal map**: one 22px square per lesson, filling as it renews. It is
    display-only (too small to be a tap target), and the line under it names
    the two least-renewed lessons.
  - the Renewal round, Mock exam and Lessons buttons

**Doors:**

- a hero `cardButton` (`precompDoor`) on Today, above the daily three, and on
  Study, under the perch
- a "Pre-Comp has its own ladder" card in the Growth Zone, placed under the
  review doors so the daily habit stays the first action (`test_batch6`'s
  first-action check caught it at the top)

The results modal and the check-in return to `precomp`. `modeLabel` names both
modes.

`tools/test_precomp.js` (27 assertions) seeds the whole library and pins the
clock at 12/8. It pins:

- the pool's exclusions
- a 10-question round interleaving four or more lessons, with a Growth Zone
  question in it
- all three doors
- the screen: five subjects, two days, the plan and the map, with 44px buttons
  and no sideways scroll
- the lesson named only after answering
- a miss landing on the Pre-Comp ladder due tomorrow and NOT on the Growth Zone
- nine renewals
- the Growth Zone question promoted
- the 1-2-3 ladder, and a renewed question falling back on a miss
- the mock: 25 questions, spread, a breakdown that adds up, "Where tomorrow
  goes", and the last mock shown
- the doors gone on 12/17

**Verified by dropping the `!u.pc` guard and watching the Growth Zone
assertion fail.**

**`PRECOMP.skip` scopes the pool to what each school review says is on the
exam.** An entry ending in `*` is a prefix. A skipped lesson stays on its
shelf; it only leaves the renewal pool and the mock.

| Subject | Skipped | Why |
|---|---|---|
| `physics` | `unit-phys-dyn1-circle` | not on the blueprint |
| `english` | Wordly Wise, the TKAM chapter companions, Plot Diagram, TKAM Background | the review has no vocabulary, no plot recall, and nothing of the novel past its narrator and the mad dog |
| `algeo` | Topic 2, Topic 4, the Algebra 1 readiness review | the review's contents page marks Topic 2 "not assessed on PC" and does not list the others |

Momentum and impulse stay in Physics, even though the blueprint omits them,
because the study guide asks about them. Biology covers Units 1–7, so it skips
nothing.

**The content: four Pre-Comp Review shelves, one per subject.** All are live
(no `status`), `prep:true`, `precomp:true` and `quarter:2`. Each practice test
has `round` equal to its question count, so it is one sitting. Each subject was
built by its own subagent with its own builder and test.

| Subject | Units | Built from |
|---|---|---|
| Biology | `unit-bio-pc1..4`: Practice Tests 1–4 (Units 1–2; 3–5; 6–7; all mixed) | the 28-page free-response study guide, no key |
| Physics | `unit-phys-pc-t1..t3`: Practice Tests 1–3, blueprint-weighted; `unit-phys-pc-guide`: Review Packet, `guide:true`, 47 questions with `paperNo` | the blueprint, objectives, study guide and the keyed review packet |
| English | `unit-eng-pc1..3`: Literary Elements and Devices; Grammar; Reading, Writing and Figurative Language | the 9-page review and its key |
| Algebra & Geometry II | `unit-pc-alg-1..3`: Practice Tests 1–3, the same 24-question topic mix | the enVision review packet's contents page and Study Guide 6 |

- **Physics:** all 47 key letters re-derived and matched. Six items are missing
  from the paper and skipped by `paperNo`. Item 53 prints three options for a
  key of D; the fourth option was added.
- **English:** the key has several errors, each taught on a card, graded
  nowhere, and named in the `parentNote`:
  - "The teachers (has/have)" is keyed "has".
  - Two comma items miss commas.
  - One misplaced-modifier item still dangles after the key's fix.
  - One characterization true/false is keyed against the guide's own
    definition.
- **Algebra & Geometry II:**
  - The app had **no geometry units** before these. Geometry 1-7/1-8, 7 and
    8-1/8-2 are now covered only by these tests.
  - The contents page says "A2 Topic 7", but the pages under it are an
    Algebra 1 Topic 7 review (polynomial operations), so the tests cover both.
  - Topic 8-1 (inverse trig) has no material in Drive yet.
  - `hw73.pdf` added q20–q23 to Topic 7-3 (vertical shifts, reciprocal from
    reciprocal) and moved its `libv` to 2.
  - SG Test 1b is the paper already shipped as `unit-sgt1`.
- **`SHEETS.algeo` was re-transcribed** from the Pre-Comp copy of the formula
  sheet: all 26 rows numbered as printed, with h⊥ for perpendicular heights.
  The earlier copy had shortened several rows.
- **History has no Pre-Comp file in Drive.** Its renewal pool is the existing
  History units.

**Found on the way: paced releases could land inside Winter Break.**
`releaseDates()` stopped searching for the next school day after 14 days, and
Winter Break plus its weekends is 17, so a lesson paced across the break was
released on New Year's Day. The guard is now 60 (Wayfinder v210 too).
`test_bulkapprove.js` caught it once the calendar reached December.

### "Live now" or "in the review queue" (Wayfinder v215 / Ad Astra v227, both apps)

Chris, after the 12/11 units shipped: *"I don't see it after a few minutes and
checking the library after exiting the app and returning."*

**The library check itself was fine.** Run on the current build from a fresh
install, both new Wayfinder units arrived and were live at once.

The likely cause was a stale page. On Android, leaving a PWA and coming back
resumes the page already in memory, so it keeps the older `CONTENT_LIBRARY`,
which does not list the new files. The fix is to swipe the app away fully, or
tap Refresh on the update bar, check that Settings shows the new version, and
then check the library.

**One real bug turned up on the way: the toast lied about live units.** It
always ended "— in the review queue". Since v207 (Wayfinder) / v223 (Ad Astra),
units built from class material ship live with no `status`, so a parent was
told to look for them in a queue they never enter.

`fetchLibrary()` now counts what arrived with `liveUnit()`:

- "N new units live now"
- "N new units in the review queue", for drafts only
- updates to units you had approved, which are still re-drafted

`tools/test_library_toast.js` (same file, both apps, 4 assertions) runs a real
library check on a fresh install. It pins the live count against the units that
arrived live, the draft count only when drafts arrived, no live units described
as queued, and a second check saying "already in sync".

### Exam-week pick-up times (v226, THIS APP ONLY)

Chris, with the school's dismissal notice of 12/10: *"Let's include this in the
kids apps. Early pickup times."* The notice covers grades 5–12, so only this app
changed. River's campus is not on it, and her 12/18 dismissal (11:40 AM) was
already in Wayfinder from the 12/4 Cub Hub.

| Day | For 8th grade | In `CAL.events` |
|---|---|---|
| Tue 12/15 | 12:00 PM | already there (Pre-Comp notice of 10/16) |
| Wed 12/16 | 12:30 PM | already there |
| Thu 12/17 | 8:25 AM–2:45 PM, no zero or 8th hour | new `kind:'note'`, "Short day · 8:25 AM start" |
| Fri 12/18 | 8:25 AM–12:00 PM, No Late Bird | gained `dismiss:'12:00 PM'` |

- **12/18 used to print "time not published yet"** on the day card. It now
  prints 12:00 PM.
- **12/17 is not an early release**: pick-up is the usual 2:45, so it is a note,
  never `early:true`. Its note says Theatrical Design is off that morning,
  because an 8:25 start skips the 7:30 class. 12/18's note says the same.
- The two exam days now say Late Bird is open until 5:30.
- **Left out:** the $25 Late Bird drop-in fee and the sibling rule. They are a
  parent's business, not hers.

`tools/test_early_dec.js` (11 assertions) points the clock at each of the four
days and pins each pick-up on the event and on the day card, the 8:25 start, No
Late Bird, and a sweep for the fee and sibling rules.

`tools/test_rising9.js`'s privacy sweep had a staff surname and a street name
written into its regex. That is the v205 Wayfinder trap: the sweep put into this
public repo the thing it guards against. It now sweeps for a title
(`Mr.`/`Mrs.`/`Ms.`/`Dr.`) and a street-address shape instead.

### Pre-Comp Review · Practice Exam 1, Reworked (v225, THIS APP ONLY)

Chris: *"Check folders for new material."* One new school file since the
Pre-Comp batch: **"Comprehensive guide for practice exam 1"**, added to Physics
8 on 12/9. It is a ten-page step-by-step walkthrough of a 36-question physics
practice exam. For each question it gives the idea it wants, the substitution,
the answer letter and a "remember" line. It also has a formula sheet and a list
of final reminders. Sedona's eleven `physics pre comp sg_N.jpg` photos (12/6)
are her filled-in copy of the Physics Pre-Comp Study Guide, which v224 already
built from the PDF, so they added nothing.

**The exam paper itself is not in Drive.** The walkthrough gives each right
answer but never the wrong ones, and seven questions lean on graphs and a force
diagram it describes without drawing. So it could not become a `guide:true`
paper-entry unit, and it was not transcribed. `phys-pc-exam1.json`
(`unit-phys-pc-pe1`, built by `tools/builders/build_pc_physics_pe1.py`) is a
**rework**:

- the same 36 questions, in the same order and the same seven parts
- each asking the same skill with fresh numbers, its own v–t and d–t graphs,
  and a named slip behind every wrong option
- 16 cards: the walkthrough's formula sheet and reminders, one idea per card
- `prep`, `precomp`, live, `round:36`, so it joins the renewal pool and the
  mock exam, and shelves on the physics Pre-Comp Review book

Details:

- **All 36 of the walkthrough's answers were re-derived and agree.**
- **The builder runs only the header of `build_pc_physics.py`** to reuse its
  helpers (`nq`, `tq`, `cd`), so the other four physics units are not rebuilt
  or re-stamped.
- **`FORBID` keeps the exam's own numbers out of every stem and option.** It
  caught ten clashes on the first build.
- The distance–time graph puts a stop between the walk out and the walk home.
  So the turnaround is at C, where the stop ends, not at B, where it begins.
- The force diagram in the last two questions is described in words, because
  `renderGraph` cannot draw arrows.

`tools/test_pc_physics_pe1.js` (19 assertions) re-derives every numeric answer
from its own stem and pins:

- the flags, the shelf and the renewal pool
- the shape
- both graphs, and the turnaround at C
- the absence of the walkthrough's numbers
- a privacy sweep
- a full 36-question round and the deck

Three older tests had rotted with the calendar and were fixed:

- **`test_pc_physics`, `test_pc_english` and `test_pc_math`** capped
  `updatedAt` at a few hours or days old.
- **`test_pc_physics` also pinned the exact shelf.** It now checks its own
  four parts in order and allows others to join.

### Pictures for the lesson, and study sets that ship live (v223 / Wayfinder v207–v209)

Chris, 12/2: *"Can we make questions for self practice and study? No need to
ask for approval in the app, you can just post them all to the app when
ready."* and, for Sedona, *"the more graphic we can make it the better, so for
science and math, the better the charts, graphs, and images showing what is
being taught."*

**Units built from class material now ship with no `status`** (absent =
approved), so they go live on the next "Check the library" rather than
waiting in the review queue. `check_content.py` reports "status is None" on
these files by design; the checker stays as the guard against an accidental
one. **The one exception he named is River's Phantom Tollbooth**, whose
chapter reviews stay drafts so he can pace them. This rule is per request,
not permanent: ask again if a later batch is ambiguous.

**The graph field grew (engine, identical in both apps):**

- `g.table = {title, head, rows, rowHead, hl:[[r,c]], note}`: a labelled
  table (Punnett squares, numeral charts, sign charts, data tables), drawn by
  `tableNode()` through `graphNode()`, so every place a graph renders shows
  one. Wide tables must fit 390px; the genetics test measures overflow.
- Series `circle` (`r, cx, cy`) and `trig` (`f:'sin'|'cos'|'tan', a, b, h, k`);
  `g.xpi` labels x ticks in multiples of pi (`piLabel`); `g.square` keeps equal
  scale so a circle is round; `pts[].pos` (`ne|nw|se|sw`) moves a label.
- A card's graph renders on both flashcard faces here (back only in
  Wayfinder).
- **Axis tick labels draw AFTER the series, with a paper-coloured halo**, so a
  sine curve crossing zero no longer strikes through its pi/2 label.
- A question's picture must never show its own answer: a question's Punnett
  square carries "?" in every box, and the unit-circle cards put the
  coordinates on the back only. Several tests pin this.

**The content, all `quarter:2`, all live:**

| id | title | |
|---|---|---|
| `unit-eng-gram-verbals` / `-clauses` / `-commas` / `-agree` | `Grammar Test · 1–4` | from the class deck; its answer-key slips are taught on cards only |
| `unit-latin-numerals` | `Latin I · Roman Numerals` | 13 tables; the slides' *octaginta* and *dua* are named beside the usual *octōgintā* and *duae* |
| `unit-latin-banquet` | `Latin I · The Roman Banquet` | the triclinium plan as a table; the Apicius date is not graded |
| `unit-bio-u7-quiz` | `Biology 8 · Unit 7 Genetics Quiz Review` | `guide:true`, `order:1`, key re-derived, a variant on every question |
| `unit-bio-u7b` | `Biology 8 · Unit 7-2: Punnett Square Practice` | from the sub-plan worksheet; test crosses, dihybrids, X-linked carriers, blood donation |
| `unit-alg-t7-01..03` | `Topic 7 · 7-1 … 7-3` | angles and the unit circle, evaluating trig functions, graphing sine and cosine; 38 of 40 cards carry a picture |

- **Every number is computed and asserted in its builder** (sympy for trig,
  allele crosses for genetics, a converter for numerals), every distractor is
  a named slip, and none of the sources' own examples is graded.
- **Key and textbook errors, named in each parentNote rather than taught:**
  the genetics quiz's Q3 answer settles Unit 7-1's open question (dominant
  means "can hide the recessive"), its Q14 calls a dominant heterozygote a
  "carrier", and the 7-3 textbook says |b| > 1 *increases* the period (it
  decreases it), along with four smaller slips in 7-2 and 7-3.
- The sub plan's cover sheet (teacher, rooms) was not used; nothing names
  anyone.

Tests: `test_visuals.js` (same file, both apps), `test_eng_grammar.js`,
`test_latin_dec.js`, `test_bio_genetics_quiz.js`, `test_alg_topic7.js`.

### A slow start is not an empty app (v222 / Wayfinder v204, both apps)

Chris, the morning after v221: *"Sedona's app was empty. I logged in as a
parent and activated her units. They were all there. But why did that happen?
It reset everything it seems."* The phone was not available, so the failure
was reproduced rather than read off a screen. Two engine bugs from v216–v218,
both now pinned by `tools/test_boot_resilience.js`:

- **A slow read started the app empty.** v218 gave IndexedDB three seconds
  and then booted from localStorage, ignoring the late answer for the rest of
  the session. But the v216 move had emptied localStorage, so a read that
  merely took four seconds (a cold phone reading a 4 MB library) drew an app
  with nothing in it. A library check then put every unit back in the review
  queue as a draft, which is what Chris saw. The data in IndexedDB was never
  touched; the app just never looked at it.
- **A read that ERRORED was treated as an empty store, and written back.**
  `get()`'s `onerror` resolved like "nothing stored", the boot took the success
  branch and saved an empty `DATA` over the real one. That one destroys the
  phone's copy, and only the Gist can restore it.

The fix, identical in both apps:

- **`DataDB.read()` resolves `{v}` on success and `null` on any failure.**
  Only a success is ever written back. `get()` itself now returns `{v}`.
- **A timeout no longer abandons the read.** The app still draws from
  localStorage at `DB_WAIT`, but the pending read is kept, and when it answers
  `adoptLate()` merges it into the session by `Sync.merge`'s per-record rules,
  in place, then switches writes back to IndexedDB and clears the fallback copy.
- **`Sync.load()` and `Sync.save()` read `DATA` after awaiting the Gist**, not
  before. Both used to capture `DATA` as an argument ahead of the network call,
  so anything that replaced it meanwhile (the late adoption, a restore) was
  overwritten when the pull came back. `save()` also merges into the current
  `DATA` at the end rather than replacing it, so a write made during the PATCH
  survives.

> ⚠️ **The v218 test passed while the bug was live, because it seeded
> localStorage.** Every hang case started with a legacy copy in localStorage,
> which is exactly the state the v216 move removes. Cases 5 and 6 now seed
> IndexedDB only. **Run against the v221 build, the slow read leaves one record
> of forty and the errored read leaves zero.** Pin the state the phone is
> actually in.

**Her data was not lost.** The Drive backup of 10/27 holds 143 of her study
sessions, her Growth Zone and 90 approved units, so her phone syncs, and the
Gist has everything. The empty session's approvals are newer than the Gist's
copies and win the merge, which is harmless. `test_idb_storage.js` was updated
for `get()`'s new shape.

### Unit 7 · Genetics, and Dynamics 2 (v221, THIS APP ONLY)

Chris: *"I added River's progress report to Drive. and updated some more items
for Sedona too."* Two new folders of hers on 11/16: Biology `Unit 7` (the
genetics lecture deck, in two copies, the second a superset) and Physics
`Dynamics 2` (an N2L worksheet, a friction worksheet and a mass-and-acceleration
lab). Both were built by subagents that wrote only content, builders and tests,
then integrated here (the v208 split).

**Biology 8 · Unit 7-1: Genetics** (`bio-unit-7-genetics.json`, `unit-bio-u7`):
29 cards and 24 questions. Built by `tools/builders/build_bio_genetics.py`. The
deck was read as text, so its pictures were not seen.

- **Every Punnett percentage and ratio is computed by crossing the alleles** in
  the builder, which first checks its method against the deck's own crosses.
  The test re-derives each one from its stem. Graded crosses are fresh: none of
  the deck's widow's peak, bears, IᴬI × IᴮI, colorblind, dog-ear or hemophilia
  crosses appears in a graded stem.
- **Four careful calls, all in `parentNote`:**
  - The deck's knowledge check prints "All of the above" for what is true of
    a dominant allele. It is not: dominant is not "better" or "more common"
    (polydactyly). The unit teaches "it can hide the recessive".
  - "Use Mendelian genetics every time unless told not to" is framed as the
    class's default (assume complete dominance), not as biology.
  - Incomplete dominance is named and never defined in the deck, so a card adds
    it (pink snapdragons) against codominance (AB blood, roan). The deck's dog
    ears read as incomplete dominance though the deck says codominant, so that
    problem is graded nowhere.
  - Extra sex chromosomes come from nondisjunction in meiosis, so they are in
    every cell. Flagged `added`, and linked back to Unit 5-1.
- The four sex-chromosome conditions appear as names and karyotypes only.
- `tools/test_bio_genetics.js` (32 assertions). **Mutation-checked** by flipping
  one cross and planting a score.

**Dynamics 2**, a new shelf of three parts (`tools/builders/build_dynamics2.py`):

| id | title | |
|---|---|---|
| `unit-phys-dyn2-n2l` | `Dynamics 2 · 2-1 Applying Newton’s Second Law` | 18 cards / 20 q, an a–F graph |
| `unit-phys-dyn2-friction` | `Dynamics 2 · 2-2 Friction and the Coefficient` | 16 / 19 |
| `unit-phys-dyn2-lab` | `Dynamics 2 · 2-3 The Newton’s Second Law Lab: Mass and Acceleration` | 14 / 17 |

- **Dynamics 1 teaches the ideas, and Dynamics 2 is the multi-step layer.** It
  covers:
  - system acceleration and then tension from one block's own diagram
  - scale readings and working back from a reading
  - an angled pull lightening the normal force
  - μ at constant velocity
  - friction in an accelerating elevator
  - a block sliding up a rough slope, its stopping distance, and the slower
    trip back down
- **Every number is computed and asserted, every wrong option is a named slip**
  (mass as weight, the vertical pull not subtracted, sine and cosine swapped,
  one block's mass only, the g+a sign flipped, friction pointing the wrong way
  on the way up, tension equal to the pull), and no slip may round to the
  answer. `fresh()` refuses every number on the sheets; it caught one clash.
- **The lab has no data yet, so it is taught as reasoning**: why the hanging
  mass counts in the total, plotting a against 1/M (slope = hanging weight), the
  Moon (every acceleration one-sixth), and friction making the force come out low.
- **Flagged in the notes:**
  - The N2L sheet's FRQ 3 skips part (d).
  - The friction sheet's problem 2 depends on a picture that was not seen.
  - The lab asks for a percent DIFFERENCE but prints the percent-error formula.
- `tools/test_dyn2.js` (60 assertions) re-derives all 31 numeric answers from
  their stems. **Mutation-checked** by flipping a tension answer and planting a
  score.

### Rising 9th Grade Night (v220, THIS APP ONLY)

The 8th-grade post of 11/13 (`Rising 9th Grade Night.pdf`): a high school
information night for 8th graders and their families. The time is only on the
flyer image, so page 2 was rendered and read: **Wednesday 12/2, 6:00–7:00 PM**,
at school, with administrators, current high school students and the college
counselors. It is one `CAL.events` row, `kind:'community'`, and carries no
names, email or address.

`tools/test_rising9.js` (8 assertions) pins:

- the date, and that 12/2 is a Wednesday
- the flyer's time, the community kind and the single day
- the row reaching Coming up from Monday 11/30
- a privacy sweep

### Dynamics 1 · Test Study Guide, and the Biology review presentation (v219, THIS APP ONLY)

Chris: *"I've updated content in the girls folders."* Three files landed in
her Physics 8 `Dynamics 1` folder on 11/1:

- **`N1L_N3L_COM Study Guide.pdf`**, the teacher's list of mandatory
  objectives for the test on Newton's First and Third Laws and conservation
  of momentum. This is the source.
- **A 30-item "Newton's First and Third Laws" multiple-choice assessment**
  with no key. It has Name/Period/Date lines and may not have been sat yet,
  so it was read only to calibrate style and difficulty, and none of it is
  transcribed.
- **`0631_001.pdf`**, the 40-item momentum practice 1-7 was built from, now
  with a key and handwritten working. Read for what it asks only.

`phys-dyn1-sg.json` (`unit-phys-dyn1-sg`), titled
`Dynamics 1 · Test Study Guide: Newton’s Laws and Momentum`: 26 cards and 34
questions (two `kind:'order'`, one with a force–extension graph in
centimetres). `prep:true` and `order:1`, so it trails 1-1 to 1-7 in gold;
`round:12`. Built by a subagent that wrote only the content,
`tools/builders/build_dyn1_sg.py` and the test, then integrated here.

- **One card per cluster of objectives**, 33 clusters in all, from SI base
  units through predicting motion after a collision. Four cards the guide
  names but never explains are tagged `added`: the SI base-unit list, the
  free-body diagram steps, static vs dynamic equilibrium, and the
  weight/normal-force non-pair.
- **The third law's four characteristics are taught outright** (equal,
  opposite, simultaneous, on different objects), and weight with the normal
  force on a book is offered as the tempting non-pair.
- **Every number computed and asserted**, with every wrong option a named
  slip: mass used as weight, an upward pull added instead of subtracted,
  sine and cosine swapped, centimetres left unconverted, a momentum sign
  dropped, Δp done backwards, recoil speeds made equal. `fresh()` refuses
  the quiz's and the practice's numbers; it caught one clash (a 140 N banner,
  now 210 N).
- **g is 9.8 m/s²**, as the quiz says; the practice says 10. Both are named.
- **The `parentNote` offers to make the 30-item quiz a paper-entry guide**
  if Chris confirms it is practice.

**The Biology review presentation** (`Student-led review project`, Biology 8
folder, 11/1). Each pair teaches one unit's terms to the class for about 15
minutes, as Pre-Comp review. Hers is **Unit 3, organelles, on 11/18**, with
slides and five practice questions due the day before. Both dates are in
`CAL.events` with `classId:'bio'`, with no names. **No new unit was needed**:
`unit-bio-u3c` already carries every one of her 16 required terms. The
rubric's full topic list (Units 1 to 7, including genetics) is the class's
Pre-Comp vocabulary and is worth checking against the shelf before Review
Week.

`tools/test_dyn1_sg.js` (37 assertions) seeds all eight Dynamics 1 parts and
pins:

- the shelf order, and the gold ring and prep band
- 20 numeric answers re-derived from their own stems
- option shape and answer spread
- every objective cluster, by its teaching
- no reused quiz or practice numbers
- a full round, the graph and the deck
- a mark sweep

**Verified by flipping one answer and planting a score**: exactly the three
expected assertions failed.

### Dynamics 1 · 1-5 to 1-7: springs and momentum, and the N1L gaps in 1-3 (v215, THIS APP ONLY)

Chris: *"Let's review sedona's physics."* Five files landed in her Physics 8
`Dynamics 1` folder on 10/26:

- textbook chapter 9 (`09_Momentum.pdf`)
- a Conservation of Momentum homework (40 multiple-choice items)
- a spring-cart explosion lab
- a Hooke's Law lab
- an "N1L and N3L" forces assignment

`Dynamics 2` is still empty. Built by two parallel agents that wrote only
content, builders and tests, then integrated here (the v208 split).

| id | title | |
|---|---|---|
| `unit-phys-dyn1-hooke` | `Dynamics 1 · 1-5 Hooke’s Law and the Spring Lab` | 18 cards / 20 q, a Moon sort |
| `unit-phys-dyn1-impulse` | `Dynamics 1 · 1-6 Impulse and Momentum` | 17 / 22 |
| `unit-phys-dyn1-momentum` | `Dynamics 1 · 1-7 Conservation of Momentum` | 20 / 22, an elastic-or-inelastic sort |

- **Shelved in Dynamics 1 because that is the folder they are in**, numbered
  after 1-4. `quarter:2`, no `prep`: they are the lessons.
- **Both labs have no data yet, so they are taught as reasoning** (the Ramp
  Lab and Kinematics 2 · 2-3 call). The homework and the labs were read for
  what they ask; no marks are recorded anywhere.
- **Every number is computed and asserted in the builders**
  (`build_dyn1_hooke.py`, `build_dyn1_momentum.py`), including that no
  distractor is also correct. The builders refuse the sources' own numbers.
- The traps, each a real wrong option:
  - stretch read as length
  - the hanger left out
  - grams or kilograms used as newtons
  - inches used as metres
  - a slope that "changes on the Moon" (it does not; k belongs to the spring)
  - a dropped sign on a rebound
  - an impulse passed off as a force
  - kinetic energy assumed conserved when carts stick
  - recoil speeds made equal
  - "the total KE is still zero" after an explosion
- **1-3 gained what the N1L assignment asks and the shelf never taught**
  (`c15`–`c17`, `q16`–`q21`, appended so every old id keeps its meaning;
  `libv` 2):
  - an upward pull at an angle lightens the normal force, and so the friction
  - an angle read from the vertical swaps sine and cosine
  - two forces that are not at right angles are added by components
  The other three Dynamics 1 files were rebuilt, found to change only in
  `updatedAt`, and restored, so only 1-3 re-drafts.

**Flagged in the parentNotes, not smoothed over:**

- **Hooke's lab**
  - It never says which axis force goes on. The unit puts force on the
    vertical axis, so the slope is k.
  - It asks for a stretch in inches.
  - Her sheet's %Error = |b| / y_max · 100 leaves b and y_max undefined. The
    unit reads them as the y-intercept and the largest force, flagged `added`.
- **Momentum homework**
  - Her sheet prints `Δp = −Δp` with no labels.
  - Items 32 and 33 work out to answers that are not among their choices.
  - Items 26, 30 and 33 end with more kinetic energy than they started with:
    not physical, though the momentum arithmetic holds.
- **N1L assignment:** problem 2 says 53° "to the vertical" but draws its
  reference line horizontal.

`tools/test_dyn1_hooke.js` (51 assertions) and `tools/test_dyn1_momentum.js`
(54) seed the whole Dynamics 1 shelf. They pin:

- the order 1-1 to 1-7
- every numeric answer, re-derived from its own stem
- each trap by its teaching
- the order questions stored in order
- 1-3's old question ids unchanged
- a round and the deck on every part
- a mark sweep

**Mutation-checked:** a flipped answer (and, for momentum, a planted score)
failed exactly the expected assertions. `test_dyn1.js` passes unchanged.

### Unit 6 · DNA (v214, THIS APP ONLY)

Chris: *"let's also revisit the folders, there are other updates as well."*
Her Biology folder gained `Unit 6: DNA`: the class deck and a DNA Structure
and Replication homework. Built by a subagent that wrote only the content,
the builder (`tools/builders/build_bio_dna.py`) and the test, then
integrated here, the same split as Meiosis.

**Biology 8 · Unit 6-1: DNA** (`bio-unit-6-dna.json`, `unit-bio-u6`,
quarter 2): 24 cards and 22 questions, with one `kind:'order'` for the four
replication steps (unzip, prime, build, proofread).

- **The deck was read as text.** At 10.7 MB it is over the download cap, so
  its slide pictures were not seen, and the `parentNote` says so.
- **The Drive copy of the homework is blank**, so it was read for its
  questions only.
- **No outright source errors.** Three wordings are taught more carefully and
  flagged in `parentNote`:
  - a *nucleotide* has the three parts
  - Chargaff's rule holds only for double-stranded DNA
  - purine–pyrimidine pairing keeps the rungs an even width, rather than
    "causing" the helix
- **Every number is computed and asserted in the builder**, with fresh numbers
  (never the deck's GATTACATACG or 30% adenine): complementary strands,
  Chargaff percentages, base counts and hydrogen-bond totals.
- Three cards are tagged `added`:
  - why the backbone is covalent and the rungs are hydrogen bonds (the deck
    asks "Why?" twice)
  - where Chargaff's rule stops
  - why the lagging strand is built in pieces

`tools/test_bio_dna.js` (33 assertions) re-derives every answer from its stem
and pins the shelf (Unit 6-1 straight after Unit 5-1), the careful wordings,
the order question, a full round, the deck and a mark sweep. **Verified by
flipping one answer and planting a score, and watching exactly those two
assertions fail.**

### Unit 5 · Meiosis, the Pre-Comp days, and a concert (v212–v213, THIS APP ONLY)

Chris: *"Add the Strings concert to Sedona's calendar. And then let's run through
the folder for updates and run the proper associated tasks."* The concert was
already on her Google Calendar (she had added it herself), so v212 put it in
`CAL.events`: Wednesday 10/21, 6:00–8:00 PM, `kind:'community'`.

**Biology 8 · Unit 5-1: Meiosis** (`bio-unit-5-meiosis.json`, `unit-bio-u5`),
26 cards and 22 questions, from her new Biology `Unit 5: Meiosis` folder. It
was built by a subagent that wrote only the content, the builder
(`tools/builders/build_bio_meiosis.py`) and the test, then integrated here.
Same shape as the Mitosis unit (v197):

- **The deck could not be downloaded.** The 6.8 MB `.pptx` crashed the Drive
  connector, so it was read through `read_file_content`'s text version. The
  slide pictures were never seen, and the `parentNote` says so. The note
  outline was rendered with `pypdfium2`. The directed-reading sheet is a
  generic article-summary form with no meiosis content.
- **Two places the sources disagree, both taught the correct way and flagged:**
  - The outline says meiosis starts "from diploid somatic cells". Its own
    definition of a somatic cell rules that out, and the deck names germline
    cells. The unit teaches germline cells.
  - One slide reads as if the cell turns haploid only at the end of meiosis
    II. The outline ("two 1N cells" after telophase I) and the deck's own
    knowledge check (30 → 15 after meiosis I) say meiosis I. A graded
    question offers the slide's reading as a wrong option.
- **Every chromosome and chromatid count comes from a `stage(2N)` function,**
  checked first against the deck's own example. Graded stems use fresh
  diploid numbers, and a guard refuses the deck's 30, 60, 46 and 2²³.
- **What the material asks but never answers is tagged `added`**, five cards:
  - why body cells hold an even number of chromosomes
  - what meiosis and mitosis share
  - asexual vs sexual reproduction
  - the anaphase II count
  - why gametes must be haploid
- No images (textbook art, the v176 call).

`tools/test_bio_meiosis.js` (33 assertions) seeds the whole Biology shelf and
pins:

- the shelf: Unit 5-1 straight after Unit 4-1, every lesson numbered
- every count, re-derived in the test
- both slips, taught correctly
- the deck's numbers absent from graded stems
- the order question
- the v198 mark sweep
- a full round and the deck

**Verified by flipping one answer, reintroducing "somatic" and planting a
score, and watching exactly those three fail.**

**The Pre-Comp notice of 10/16** (`Upcoming Pre-Comps in December`, uploaded
to the school misc folder) turned the one two-day `Pre-Comp Exams` event into
two one-day events:

| Day | Subjects | Pick-up |
|---|---|---|
| Tue 12/15 | Math and English | 12:00 PM at the back of the school |
| Wed 12/16 | History, Biology and Physics | 12:30 PM at the back of the school |

- **Both are `early:true` with their own `dismiss`**, so the day card prints
  the real pick-up time rather than "not published yet".
- **The 12/7–12/14 review event now names Review Week**: no new material, and
  every class reviews.
- **Day 1's note carries the notice's own advice**: very little review on test
  days, rest and breakfast instead.
- **Not carried:** the percentage of the semester grade, which is a grade fact
  and not a calendar one, and the attendance warning.

### Saturday looks ahead (v211 / Wayfinder v188, both apps)

Chris, sending a screenshot of a Saturday Today: *"Sedona's page seems to be
missing some stuff."* Nothing was broken. Three things were empty at once:

- **The daily note had not been written since 10/11.**
- **There was nothing in Coming up**, because Ad Astra's calendar is empty
  until 12/7.
- **The brief was hidden on purpose.** `weekBrief()` returned `null` on a
  Saturday ("Monday is far enough away").

Only the brief was a design choice, and Chris reversed it: *"Show next week's
brief on Saturdays too."*

- **On a Saturday the brief plans the coming Monday to Friday**, the same week
  Sunday already plans (`monday` is the date + 2). No day is marked today or
  past, so every evening is a study evening and the CTA falls forward to the
  first workable day, as it already did on a Sunday.
- **The copy says "next week", never "this week".** Two days before the week
  starts, "this week" would mean the one that just ended. `wkWord` carries
  it into the three lead sentences, and the card's eyebrow reads *"Next week ·
  in short"* (`wk.ahead`). The divider stays **Your week**, because today's
  note sits under it too.
- **`covers()` and `ledgerTestIds` follow the new range for free**, so a test
  next week is not printed twice: the runway yields and Coming up skips it,
  as on any other day.

`tools/test_satbrief.js` (same file, both apps, 10 assertions) finds its
Saturday rather than naming one, seeds a test the following Wednesday and
real approved units, and pins:

- the brief exists
- its Monday equals Sunday's, and `ahead` is set on Saturday only
- five future rows
- "next week" in the lead
- study evenings before the test
- `covers()`
- the card under Your week with its eyebrow
- a weekday still planning its own week

**Verified against the previous build: 8 of 10 fail.**

### To Kill a Mockingbird, one quiz per chapter, 6–13 (v210, THIS APP ONLY)

Chris: *"I need tkmb chapter quizzes for 6-13."* Eight units, one per chapter,
shelving on the existing `To Kill a Mockingbird` spine behind the Ch. 1–5
companion (`unit-tkam1`), in chapter order on plain numeric title sort — no
`order` field.

| id | title |
|---|---|
| `unit-tkam-c06` | `To Kill a Mockingbird · Ch. 6: The Raid on the Radley Place` |
| `unit-tkam-c07` | `… Ch. 7: The Knothole Closes` |
| `unit-tkam-c08` | `… Ch. 8: Snow, Fire and a Blanket` |
| `unit-tkam-c09` | `… Ch. 9: Licked a Hundred Years` |
| `unit-tkam-c10` | `… Ch. 10: Mockingbirds and a Mad Dog` |
| `unit-tkam-c11` | `… Ch. 11: Mrs. Dubose` |
| `unit-tkam-c12` | `… Ch. 12: First Purchase` |
| `unit-tkam-c13` | `… Ch. 13: Aunt Alexandra` |

- **Nine cards and ten questions each** (3 recall / 4 apply / 3 analyze), one
  `kind:'order'` question per chapter, one ungraded Ponder card, `book:true`
  (no Beat the clock) and **`round` set to the whole chapter**, so each quiz is
  one sitting — a chapter quiz, not a sample of one.
- **There is no class material for these chapters in Drive** (her English
  folder was listed to the end), so like Ch. 1–5 they are built from the novel
  itself. Six passages are quoted, and **only lines whose exact wording was
  certain** — the licked-a-hundred-years line, the mockingbird line, Miss
  Maudie on talents, the conscience line, the courage line, and the opening
  "unfathomable" sentence of chapter 8. Everything else is paraphrased in the
  stem. A quote whose chapter could not be confirmed ("pink cotton
  penitentiary") was cut from chapter 9 rather than risked; a misplaced quote
  is worse than none.
- **Spoiler-bounded per chapter, enforced twice.** `tools/builders/tkam_common.py`
  wraps `unit_common.build()`, adds the book fields and passages after
  `_balance()`, and refuses to write a file containing a later chapter's tells.
  `tools/test_tkam_chapters.js` carries its OWN independent list per chapter,
  so a builder that forgets a word is still caught. **Verified by planting
  "Tom Robinson" in chapter 7 and watching exactly that assertion fail.**
- **The slur is never printed** ("a racial slur", "an ugly name for Atticus");
  the test sweeps for it. The charge against Tom Robinson is stated once,
  plainly and briefly, on a chapter 12 card and asked about nowhere; that
  unit's `parentNote` says so, and chapter 11's names the morphine addiction.
- **Release them as she reads.** Each unit spoils nothing past its own chapter,
  and the bulk-approve pace "one a school day" (v182) is the natural way to
  approve all eight in one sitting without putting chapter 13 in front of her
  on the day she starts chapter 6.

> ⚠️ **The first sweep word list had `guilty` in it, and it flagged a wrong
> option reading "He wants her to feel guilty".** The v185 over-blunt-regex
> lesson again: the trial tell is `found guilty` / `not guilty`, not the word.

### A discard that holds (v209 / Wayfinder v184, both apps)

Chris: *"fix the tombstone resurrection bug."* Found in v208 while chasing a
calendar-rotted test: `Sync.merge` purged every tombstone older than 60 days,
and **units are the one record the app re-ships**. `fetchLibrary()` merges
every `CONTENT_LIBRARY` file on each "Check the library", so once a discarded
unit's tombstone aged out, nothing remembered the discard. The first library
check after the purge erased the tombstone; the NEXT one put the unit back in
the review queue as a draft. It never reached her unread — drafts gate it —
but a discard that silently stops holding is a bug in the one screen meant to
catch mistakes.

- **Unit tombstones are never purged.** `keep(id, rec)` exempts `type:'unit'`
  and, for tombstones written before `softDelete` kept `type`, any `unit-` id.
  A unit tombstone is ~80 bytes; the store does not notice. Every other
  record type still ages out at 60 days, which the test pins too, so the
  store still does not grow forever.
- **The deliberate re-ship still works and is unchanged:** a shipped copy
  stamped past the discard wins the merge, exactly as `libv` and this file
  already describe.
- **Not recoverable: tombstones already purged.** Any unit discarded before
  mid-August and synced since early October has already lost its tombstone,
  so it may already be back in the review queue. Discarding it again now
  holds for good.
- Older clients still purge, but a merge is a union: a device on the new code
  keeps its own copy of the tombstone and writes it back on its next save.

`tools/test_tomb_purge.js` (same file, both apps) discovers a unit from
`CONTENT_LIBRARY` rather than naming one, seeds a 70-day-old tombstone, serves
the shipped file stamped BEFORE the discard (a real discard always comes after
the file it discards — a copy stamped after it is the deliberate re-ship), and
runs the library check **twice**, since the old code needed two checks to put
the unit back in the queue. It also pins the type-less legacy tombstone, an
old log tombstone still being purged, a recent one kept, and the re-ship
still working. **Verified by reverting the fix and watching four assertions
fail, including the unit back in the queue.**

> ⚠️ **The first version of the test proved nothing about the real bug.** It
> dated the tombstone 70 days back but served the library file at its real,
> newer date — so the library read it as a deliberate re-ship and resurrected
> the unit with the fix in place. Pin the scenario as it happens: the discard
> comes after the file.

### Dynamics 1 and Topic 4 — Rational Functions (v208, THIS APP ONLY)

Chris: *"Let's review the girls folders, i've updated content."* Two new Drive
folders for Sedona, both created 10/14: **`Dynamics 1`** in Physics 8 and
**`Topic 4`** in Algebra & Geometry II. Every folder was listed to the end of
its page token, and the five days before the sweep window were checked for
anything the v203 pass had missed (only the formula guide's earlier draft and
a file shared with Chris that was nobody's coursework). Built by three
parallel agents, one per bundle, which wrote content, builders and tests only;
`CONTENT_LIBRARY`, versions and this file were integrated afterwards so no two
agents ever edited the same file.

**Dynamics 1** — a new shelf, four numbered parts, from textbook chapters 6
(`06_Forces.pdf`) and 7 (`07_2D+Forces_Kinematics.pdf`). No objective sheet
was in the folder, so the objectives are the chapters' own.

| id | title | |
|---|---|---|
| `unit-phys-dyn1-newton` | `Dynamics 1 · 1-1 Forces and Newton's Laws` | 20 cards / 19 q, a balanced-or-unbalanced sort |
| `unit-phys-dyn1-weight` | `Dynamics 1 · 1-2 Weight, Friction and Apparent Weight` | 19 / 20, a mass-or-weight sort |
| `unit-phys-dyn1-incline` | `Dynamics 1 · 1-3 Equilibrium and Inclined Planes` | 15 / 16 |
| `unit-phys-dyn1-circle` | `Dynamics 1 · 1-4 Circular Motion and Torque` | 16 / 16 |

- **Section 7.2, projectile motion, was deliberately NOT built.** Kinematics 2
  · 2-2 was built from this same chapter in v181 and already teaches every
  7.2 topic card for card. Compared before writing, the v142 / v189
  discipline, and `test_dyn1.js` asserts no Dynamics 1 card re-teaches it.
- **1-4 may belong to a later unit.** It is built because her sheet carries
  `F_net = ma = mv² / r`, but nothing says her class covers 7.3 now; its
  `parentNote` suggests holding it with a later `releaseOn` if so.
- **No free-body diagrams are drawn**, and that is the v142 motion-diagram
  call again: `renderGraph` draws axed graph paper with plain polylines and no
  arrowheads, so a force arrow would be a line on a grid. Forces are described
  in words and every note says so. Arrows would be an engine change, not made.
- **Her sheet's g = −9.8 and the units never fight**: weights use the size,
  direction is said in words, and one card says the minus IS the direction.
- The traps each carry a real wrong option: the pull that "must win" on a
  crate at constant speed, "equal and opposite" offered as a third-law pair
  for a book on a table, the full weight as the normal force on a slope or
  under an extra push, one engine force in place of the net force, static
  friction's ≤ read as =, 900 N as a tug-of-war tension, and centrifugal
  answers in 1-4.
- Every number through sympy and `eq()`, with `distinct()` asserting no
  distractor equals the answer — it caught a 5.67-vs-5.68 s pendulum slip.
  The pendulum and torque formulas are not on her sheet, and the cards say so.

**Topic 4 · Rational Functions** — five lessons on a new `Topic 4` shelf,
shaped exactly like Topic 3 (v185): `Topic 4 · 4-N Title`, 12–13 cards and 20
questions each (7/7/6), no `order`, titles taken from the student-edition
headers and slide title pages.

| id | title |
|---|---|
| `unit-alg-t4-01` | `Topic 4 · 4-1 Inverse Variation and the Reciprocal Function` |
| `unit-alg-t4-02` | `Topic 4 · 4-2 Graphing Rational Functions` |
| `unit-alg-t4-03` | `Topic 4 · 4-3 Multiplying and Dividing Rational Expressions` |
| `unit-alg-t4-04` | `Topic 4 · 4-4 Adding and Subtracting Rational Expressions` |
| `unit-alg-t4-05` | `Topic 4 · 4-5 Solving Rational Equations` |

- **4-5 is built from the lesson SLIDES alone** (`…_0405_lps.pptx`); there is
  no `0405_se.pdf`. Every equation on those slides is an image, so the .pptx
  was unzipped and the slide images read. Its `parentNote` and `srcName` say
  so, and it should be checked against the textbook pages if they arrive.
- **Rational graphs need no engine change.** There is no rational series type,
  so each curve is a `pts` series sampled in the builder, densely near every
  pole, with an off-window point between branches so `renderGraph` starts a
  new polyline rather than joining them across the asymptote. The test pins
  two polylines per reciprocal graph.
- **Three source problems, flagged rather than copied:** a 4-5 slide labels
  an intersection (−1, 0.063) where both sides equal 1/12 ≈ 0.083; the slides
  call a negative current speed "extraneous" when it is a valid root the
  situation rejects (both ideas are taught and named); and the textbook models
  "gas left in a tank varies inversely with miles driven", which is a falling
  line, not inverse variation — taught as the counter-example, with a line in
  the 4-1 `parentNote` in case her class marks it the book's way.
- **Every displayed option is parsed back into sympy** (`topic4_common.py`:
  `same()` asserts the answer, `differs()` asserts no distractor is also
  correct). That caught an "unsimplified" 4-3 distractor that was in fact
  equal to the answer. `sol()` multiplies by the least common denominator,
  not the product of denominators, which had invented a spurious excluded
  root on the slides' own example.
- Traps with airtime: three-of-four products agreeing in an inverse-variation
  table, a falling table that is not inverse, `x + 3` moving the graph LEFT, a
  cancelled factor being a hole, a graph crossing its horizontal asymptote,
  cancelling terms instead of factors, the divisor's numerator joining the
  excluded values, restrictions read from the ORIGINAL denominators, an
  average speed of 48 not the midpoint 50, and "twice as fast" meaning half
  the time. The 4-1 "falling is not enough" card and the 4-4 average-speed
  card are tagged `from:'added'`.

`tools/test_dyn1.js` (49 assertions) and `tools/test_alg_topic4.js` both seed
their neighbours alongside (Kinematics 1 and 2; Topics 1–3), so each "its own
shelf" is a claim about coexistence, and pin every trap by its teaching rather
than by question id. `test_dyn1.js` was verified by deleting the
moving-needs-no-net-force card and swapping one distractor, and watching
exactly those two fail. Both builders' first regex failures were the known
family: `\b75 kg` matching "0.75 kg" (now anchored `(?<![\d.])`), and "mph"
against a stem that says "miles per hour".

### A note on your week, and the Wonder Jar (v204 / Wayfinder v179, both apps)

Chris: *"Can we create a space for you to give a qualitative message to the
girls that summarizes what they have coming up and what they might wish to do
based on upcoming schedule?"* He chose to have it written by Claude in a
scheduled session each Sunday, and to let that session **deploy on its own**.
In the same message: *"Can we include a link to the girls' Wonder Jars as
well."*

**The brief already wrote two sentences, and that is why this is a second
voice rather than a rewrite of the first.** `weekBrief()` assembles its prose
from the app's own numbers: tests entered, lessons open, review due. It cannot
see the newsletter, the calendar, a study guide that landed in Drive on
Friday, or a Tuesday where tutoring runs into practice. The note is the read
on the week; the brief stays the numbers under it. The note renders under the
**Your week** divider, above the brief card, as a plain `card weeknote`.

**It lives in `week-note.json` at the repo root.** It is not in `index.html`
and not in the record store, and both choices are deliberate:

- **An unattended deploy must never touch code.** The Sunday session edits
  this one file and nothing else, so a bad week can cost a note, never the
  app.
- **No `CACHE_VERSION` bump is needed for a note-only deploy, and this is the
  one exception to that rule.** The service worker is network-first for
  same-origin files, and `week-note.json` is not in `SHELL`.
- **It is identical on every device, like `CAL.events`**, so it ships by
  deploy rather than by sync. It is also as public as the code, which sets
  the hard rule for its content: **it may say what is coming; it may never say
  how she is doing.** No marks, no Growth Zone counts, no answers of hers, no
  names, no teachers, nothing from the calendar beyond what this repo already
  carries (school events, tests, tutoring, clubs).

```json
{"v":1, "week":"2026-10-11", "written":"2026-10-11",
 "text":"First paragraph, with **bold** allowed.\n\nSecond paragraph."}
```

- **`week` is the SUNDAY that starts the week** (`AZ.weekStart`), and the note
  renders only during that week. A missed Sunday costs one empty week, never
  a stale note that talks about last Thursday as though it were coming.
- **`validWeekNote()` rejects anything else:** a non-Sunday week, empty text,
  over 1,500 characters, a missing week, or HTML. Offline with nothing cached,
  the service worker falls back to `index.html`, so `r.json()` throws, and the
  copy already on the device is kept.
- **Cached device-locally** (`Store` key `weeknote`, not a record) so it shows
  offline. Fetched at boot, and again when the app comes back to the
  foreground at most once an hour, because a PWA can sit open for days.
- **Rendered through `richify()`**: blank lines split paragraphs and `**bold**`
  renders bold. It never uses innerHTML, so markup in the text stays text.
- **Provenance on screen:** *"Written by Claude on Oct 11, from your school's
  newsletters and your calendar."* That is the source-contract rule. The note
  must never borrow the school's voice or a parent's, and the note from home
  stays his alone.

**The Wonder Jar door** (`wonderJarDoor()`) sits directly under the note from
home, because both are purely hers and nothing there is counted. It opens
`https://ortizzle.github.io/wonder-jar/` in a new tab.

**It looks like the jar, not like this app (v206 / Wayfinder v181, both apps).** Chris:
*"Can we make the wonder jar option look like the wonder jar?"* So the door
wears Wonder Jar's own identity, lifted from that repo rather than imitated:

- **The jar is Wonder Jar's own icon**, the same lid, band, glass path and three
  firefly glows from its `icon.svg`, built with `createElementNS` and cropped to
  the jar (`wonderJarSVG()`). The fireflies pulse and the stars twinkle only
  under `prefers-reduced-motion: no-preference`.
- **Its palette and font:** the night gradient (`#2b2a6b → #1a1b4b → #0b0c2a`),
  the gold-to-pink title gradient, and **Fredoka** 600 for "Wonder Jar".
  Fredoka is self-hosted (`fonts/fredoka.woff2`, a 16KB latin subset, OFL)
  and in the SW shell, for the v93 reason: an identity font from a CDN is the
  one that fails on a captive portal. It is used for this title only.
- **Theme-independent on purpose**, like the post-it and the atlas page: it is
  the front door of another place, not app chrome, so it is the jar's night in
  light mode too. Subtitle `#c9c6ec` measures over 7:1 on the lightest stop.
- The line is the jar's own verb, *"Whisper a happy thought"*, kept short
  enough to sit on one line at 390px.

- **No per-girl link is needed, and that is what kept names out of both
  repos.** Wonder Jar remembers whose phone it is on (`phone_owner`, set once
  at first launch), so the plain URL opens her own jar with no code.
- **It shows all day, every day.** The jar has its own after-4pm reminder, so
  this is a door, never a second nag.
- The two apps share an origin (`ortizzle.github.io`), but nothing here reads
  Wonder Jar's storage. Its entries are hers and its streaks are its own.

**The session** is a Routine on Chris's account, "Daily notes for the
girls", firing **every morning at 5:53 am** Arizona time into a fresh session
(it began weekly; see *Daily, not weekly* below).

> ⚠️ **From 10/11 to 10/17 no note shipped, while every run reported
> success.** A fresh routine session had no Google Calendar or Drive tools,
> and its only GitHub tool was `add_repo`. With nobody watching it could not
> attach the repos, so each run gave up within a minute and still counted as
> done. On 10/17 the routine moved: it now fires into the long-running
> development session, which already has both repos with push access and both
> Google connectors. It writes from a detached worktree of `origin/main`, so
> the development branch is never touched. The old routine is paused, not
> deleted. **A routine's "succeeded" means the run ended, not that the work
> landed.** Check `git log -- week-note.json` on main.
> Because notes now land on `main` daily, **merge `origin/main` into the
> development branch before every code deploy**, or the push to main is
> rejected.
**Its Drive and Calendar connectors have to be attached from the claude.ai
Routines page**: a routine created from a session cannot pass them through.
Without them, it falls back to the repos' own calendar data and says so in its
report. **It never overwrites a note already written for its week**, so a
hand-written note wins, and a rerun is harmless. Its prompt carries what this public file cannot: the girls'
calendar ids and the Drive folder ids. It reads:

- the week's newsletters
- both girls' calendars and the family calendar
- each repo's `CAL.events`, `SUGGESTED_ASSESS`, `TUTORING`, `CLUBS` and
  `content/`

It then writes both notes in each app's own voice (dry here, plainer and
warmer in Wayfinder), validates them, and pushes `week-note.json` straight to
`main` in each repo. **Anything a newsletter adds that the app lacks**, such as
a new test date or a changed early release, **is reported back to Chris rather
than edited in**, because that would be touching code unattended.

`tools/test_weeknote.js` (same file, both apps, 13 assertions) pins:

- no file → no card and no error
- the jar door's URL, new tab, `noopener` and 44px
- a current note under the divider and above the brief
- paragraphs and bold rendering, with an `<img onerror>` staying text
- the provenance line
- last week's note stored but not shown
- five malformed files all rejected, with the good copy kept
- the note surviving offline
- the note never entering the record store
- a privacy sweep of the shipped file: no mark, score, address or link, no
  "she/her", and no exclamation marks

**Verified by removing the week check and the Sunday check, and watching
exactly the three expected assertions fail.**

**Daily, not weekly (v205 / Wayfinder v180).** Chris, a day after it shipped: *"Can we
make the notes daily?"* Engine and routine both changed; nothing else did.

- **A note now carries `day` OR `week`, never both.** `day` is the one date it
  is for and it renders on that date only, eyebrowed *"A note for today"*.
  `week` (a Sunday) still works and still renders all week, so a note written
  by hand for a whole week remains possible. `validWeekNote()` rejects a note
  claiming both, and a `day` that is not an ISO date.
- **Yesterday's note never lingers into this morning.** Before the morning
  run lands, she sees no note rather than one that calls yesterday "today".
  The hourly foreground re-check is what picks the fresh one up when the app
  was opened before 6 am.
- **The file keeps its name, `week-note.json`,** even though it usually holds
  a day now. Renaming it would have cost a second fetch path for no visible
  gain; this paragraph is the price instead.
- **The run is at 5:53 am**, so the note is live before drop-off and says
  what today holds: the shape of the school day, what comes after it, and one
  suggestion for tonight given what is ahead. Sunday's run reads the week
  ahead, which is what the weekly note used to do.
- **It still skips a day that already has a note**, matched on `day` only, so
  a hand-written day note wins and a rerun is harmless. A `week` note does
  NOT block the daily run.
- The first note under the new shape is the hand-written week-of-10/11 note,
  re-dated as a `day` note for Sunday 10/11 so the first morning run (that
  Sunday) leaves it in place.

`tools/test_weeknote.js` gained the day cases: today's day note renders and
says "today", yesterday's is stored but not shown, and the two new malformed
shapes are rejected. **Verified by disabling the date check and watching both
the stale-week and the stale-day assertions fail.**

> **Each repo ships `week-note.json` from day one, as a placeholder dated
> to a past Sunday.** Without the file, every launch before the first Sunday
> logged a 404 in the console. The placeholder passes `validWeekNote()` and
> never renders, because its week has already gone.

### The formula guide, behind every formula on the sheet (v203, THIS APP ONLY)

Chris: *"My wife added a guide sheet for physics and I think we can use it as a
tool in the physics section almost as is. Can we add it as a clever resource
tool?"* Three files landed in her Physics 8 folder on 10/5–10/6:

- **`Equation_Sheet_Student_Guide.pdf`**, 31 pages. This is the guide. It was
  written at home and follows her teacher's sheet in order: one entry per
  formula, 28 in all. Each entry gives what the formula calculates, every
  symbol with its unit, when to use it, a worked example with each step shown,
  the common mistakes, and a yellow note wherever the sheet itself is unclear.
- **`Physics_Formula_Guide.pdf`**, 10 pages, an earlier and shorter draft of
  the same guide. It was read but not used, because the later one supersedes
  it.
- **`Equation sheet.pdf`**, a one-page photo of the printed sheet she holds,
  read as an image.

**The guide's formulas ARE the physics Sheet's**, the transcription
`SHEETS.physics` has carried since v143. So nothing new was bolted on.

- **`FORMULA_GUIDE`** holds the 28 entries. They are generated into
  `index.html` between `FORMULA_GUIDE:BEGIN/END` markers by
  `tools/builders/build_formula_guide.py`, so a rerun replaces the block.
- **Each of the teacher's 28 sheet rows carries its guide number as a third
  element, and that makes the row a 44px door.** Tapping a formula swaps the
  modal to that formula's entry. "‹ Back to the sheet" returns to the row she
  tapped, because the box is what scrolls and its position is kept.
- **One modal, two views, rather than a second modal on top.** Close always
  means done with the sheet.
- **Rows the guide does not cover get no door.** That is waves and light,
  circuits, the notation and textbook blocks, and the conversions. The `›`
  appears only where there is something behind it.

> ⚠️ **Inside a quiz, the worked example is withheld.** `SHEETS` reach the
> quiz's tool row because they restate what the class hands out on paper. The
> standing Reference-sheets rule is *"reference, not answers: don't put worked
> examples or solution steps in a sheet."* The symbols and the mistakes to watch
> for are reference. A worked example is a solution, and one open during a quiz
> is a template to copy. `openSheet(cid, {quiz:true})`, the tool row's call,
> renders the entry without it and says so: *"The worked example stays out of
> the quiz. It is in the guide on the Physics page."* Off the quiz, it shows in
> full.

**The clever part: "🧭 Which formula?"** (`SCREENS.formulas`, a door on the
physics subject screen). She picks the quantity she is trying to find, then
ticks what the problem gives her.

- The guide's formulas sort themselves: the ones that use ONLY what she has
  come first, then, under their own heading, the ones a single quantity short.
  Each of those names the missing quantity, which is usually the first step of
  a two-step problem.
- It is the guide's own "when to use it", made answerable. Each entry's `v` is
  the list of variable sets it can be solved from: `F_net = ma = mv²/r` is
  `[[F,m,a],[F,m,v,r]]`, and impulse has three.
- g, G and c are on the sheet, so they always count as known and appear in no
  set.
- Six entries answer no "I know these, I want that" question, so the finder
  never offers them: the quadratic, percent error, Δp = −Δp and the three
  constants.
- **F from m, v and r offers gravitation alongside the circle on purpose.**
  With masses and a distance it really does fit. The finder narrows the
  choice; the entry's "when to use it" is where she picks.

> ⚠️ **The finder is a STUDY door and must never reach the quiz's tool row.**
> Choosing "the equation missing the one quantity a problem never mentions" is
> the exact skill `phys-kinematics-equations.json` tests, so a finder open
> during that quiz does the choosing for her. It is the word-list rule (v191)
> again.

**A real transcription gap, closed by the photo.** The printed sheet reads
`F_net = ma = mv² / r`. The app's row said only `F_net = ma`, which dropped the
circular-motion half. It now matches the paper, and the row is relabelled
"Second law · and in a circle". Two smaller fixes:

- The work–energy row takes the printed sheet's square brackets.
- The sheet's `note` tells her the `›` rows open.

Two things the photo does NOT have are kept. The waves and circuits sections
come from `Equations.docx` (v143), and the photo may simply be one page of the
handout.

**Transcribed nearly as written, and checked.**

- **Every worked example's arithmetic is re-derived in the builder** before
  anything is written: all 28, including the 687 N person-on-Earth figure and
  the √30 ≈ 5.5 m/s work–energy answer. They all held.
- **The guide's eight notes to ask the teacher are kept as "Worth asking your
  teacher" boxes** rather than smoothed over. They cover:
  - what the quadratic's a, b and c are
  - what b and y_max are in percent error
  - mv²/r sharing a line with the general law
  - the minus sign on gravitation
  - g = −9.8 inside PE = mgh
  - the undefined subscript o
  - Δp = −Δp as literally written
  - what c_v's v means

  These are the same ambiguities v143 recorded about the sheet.
- **Provenance is on every entry**: *"From the guide written at home to go with
  your teacher's sheet. The formula is hers; the explanation is the guide's."*
  This keeps the school's authority off text the school did not write, the same
  reason the textbook blocks are labelled as the textbook's. Nobody is named,
  since the repo is public.

`tools/test_formula_guide.js` (24 assertions) pins:

- the 28 entries and the 28 rows in sheet order
- **each guided row's formula equal, character for character, to its entry's**,
  so an explanation can never drift onto a different formula from the one she
  tapped
- no door on uncovered rows
- the printed sheet's mv²/r
- the eight notes and the six finder-less entries
- 44px doors, the right entry opening at the top, and Back restoring the row
- **the real quiz tool row withholding the example while keeping the symbols
  and the mistakes**
- no finder in the quiz
- the finder's answers on five cases, including the one-short list naming v_f
- the results screen's order and headings, and a result opening its full entry
- 4.5:1 on every new reading surface in both themes (worst 5.47:1)

**Verified by stripping one row's guide number, letting the example through in
quiz mode, and putting the finder in the quiz tool row.** Five assertions
failed, all from those three causes.

> **Two older tests broke on this run, and neither was a regression.**
>
> - **`test_phys_ch3.js` pinned `'F_net = ma'`, which was the transcription
>   gap itself.** The test asserted the cut-short string the printed sheet
>   proves wrong. It now pins `F_net = ma = mv² / r`.
> - **`test_ledger.js` failed identically on the v202 build, which is how it
>   was ruled out.** It rendered "this week", and this week is Fall Break
>   (10/5–10/9). With no school days there are no study rows, so it measured
>   nothing and reported null. It now walks forward to the first day whose
>   week has study rows and points `AZ.today` there. Pin the rule, never the
>   almanac. **Wayfinder's copy of the same file has the same rot and was not
>   touched here.**

> ⚠️ **The first placement of `SCREENS.formulas` was above `const SCREENS = {}`**
> and would have been a temporal-dead-zone ReferenceError at boot. This is the
> Wayfinder v114 trap, caught by grepping for the declaration before the first
> run. The screen lives just below that line now, with a comment saying why.
> The rest of the guide code sits beside `openSheet`, because plain functions
> and constants have no ordering constraint.

### Latin I · Vocabulary Quiz 1 (v202, THIS APP ONLY)

Chris: *"I added a Latin quiz vocab list for Sedona."* The file is
**`quiz - Oct 2.pdf`** in her Latin folder: one page, fifteen typed
dictionary entries, and two handwritten notes beside them. It is a photo
with no text layer, so it was rendered with `pypdfium2` and read as an image.
`latin-vocab-1.json` (`unit-latin-vocab1`) has 15 cards and 29 questions,
four of them `kind:'spell'`. It shelves on `Latin I` after the two existing
parts, flagged `prep:true` because it was built for a named quiz.

- **One card per word, and each card leads with the meaning the list gives.**
  The full dictionary entry (genitive, gender, principal parts) follows in
  italics, because reading an entry is half of what a vocabulary quiz tests.
- **Her two margin notes are on the cards.** *amica* sits under *amicus*,
  and "big" joins "great" for *magnus*. They are notes, not marks, so the
  v198 rule has nothing to keep out. The test sweeps the record for her name
  and for any score anyway.
- **Every card carries a hand-authored `sp`**, in the pronunciation unit's
  convention: CAPS for the stressed syllable, v = w, c and g hard. Each one
  was worked out syllable by syllable. *agricola* is ah-GREE-koh-lah because
  its second-to-last syllable is short and open; *audio* and *video* stress
  their first syllable for the same reason.
- **The list sets one trap, and the unit names it.** *agricola* ends in -a
  like *puella* but is **masculine**, so "the great farmer" is
  *agricola magnus*. It has its own card line, two questions and a line in
  `parentNote`.
- **`-ne` is carded as `-ne (question suffix)`.** The space in the term keeps
  it out of Star sky: it is not a word to say into a microphone.
- **Spelling questions use only the plain-letter words** (agricola, puella,
  donum, puer). The spell check is an exact match, and *vidēre*'s macron is
  not something to make her type.
- **What the list does not print is flagged `from:'added'`**: the derivative
  hooks (agriculture, magnify, data…), the infinitive-is-the-second-form
  rule, and the two case questions that lean on Unit 1.

> ⚠️ **The quiz is dated the day it was uploaded**, so the note says this
> unit is mainly for keeping the words fresh. All fifteen come back in later
> units, so it was still worth building.

> ⚠️ **The coverage test found a real gap on its first run.** *video* had a
> card, and appeared as a wrong option twice, but no question had it as the
> answer. A word that is only ever a distractor is never practised. One
> question (*videt* → *video*) closed it. The check reads each question's
> stem plus its CORRECT option, never the whole option list.

`tools/test_latin_vocab1.js` (20 assertions) seeds the whole Latin shelf and
checks:

- all fifteen words: a card, a bold lead with the list's meaning, a
  respelling, and a question that asks about it
- the agricola trap, the two margin notes, and the derivative questions
  flagged `added`
- plain-letter spelling answers, and a spelling question typed in capitals
  being accepted
- answers in all four slots, four unique options, no back-references or
  positional references
- the shelf, the gold ring and the prep band
- a full round that logs, the deck with its respellings, and the privacy
  sweep

**Verified by deleting the *multus* card, flipping the agricola answer to
*magna*, and prepending a made-up score.** Seven assertions failed, all from
those three causes.

### Algebra Test 4 Study Guide, Part 1 — with a page missing (v201, THIS APP ONLY)

Chris: *"Can we check Sedona's drive for a math study guide and follow our study
guide logic and deploy for her?"* The file is **`math study guide.test 4.pdf`**,
uploaded on 9/30 to the Algebra & Geometry II folder. Its header reads
**"Alg 2 SG T6 P1"**: that is the ExamView file name, the same mismatch Test 2's
guide had. It is a scan with no text layer, so all six pages were rendered and
read as images. `alg-sg-test4.json` (`unit-alg-sgt4`) is built **exactly like
`unit-sgt1` / `unit-sgt2`**:

- `guide:true` gives it the paper-entry grid, instant grading, the walkthrough
  and the rescue round
- `book:true`
- `order:1`, shelving as `Topic 3 · Test 4 Study Guide, Part 1` after the seven
  Topic 3 lessons

It also covers Topic 2 material (quadratics, complex numbers). It shelves on
Topic 3 because that is the newest topic it covers and the test is named for it.

> ⚠️ **The upload is missing the paper's page 2.** Scan pages 2 and 3 are two
> photos of the same page, so **questions 9–19 never arrived**. Nothing was
> invented for them. Building the unit at all exposed an engine gap: the entry
> grid labelled rows `String(i+1)`, so a unit that does not carry every question
> in order **renumbers**. Row "9" would have held paper #20, and every letter
> she entered from #9 on would have landed on the wrong question.
>
> Questions may now carry **`paperNo`**, and the grid prints
> `q.paperNo || i+1`. The change is additive: every earlier guide omits it and
> renders exactly as before. When page 2 arrives, its eleven questions slot in
> by `paperNo` and `libv` is bumped.

> ⚠️ **Question 31 has two right answers on the paper.** Options b
> (*−3, 3, 4*) and c (*3, −3, 4*) list the same zeros. Rendered at 3× and
> zoomed, they show the same graph. A one-letter grid would mark one of two
> correct letters wrong. So #31 is **not graded**; a card teaches its zeros
> and says either letter is right.

**There is no answer key in the upload**, so every answer was derived
independently with sympy and asserted in the builder. The same was done for
each of the 22 rescue variants, all with fresh numbers.

**Option order is the paper's, letter for letter.** That is why the builder
writes the unit itself rather than going through `unit_common.build()`.
`build()` calls `_balance()`, which would reorder the options and make the
app's C stop being the paper's C.

Three items are adapted, the same "(adapted — …)" convention Test 2 used:

- **#24** is fill-in on paper. Its three blanks are asked as one
  remainder question.
- **#27** and **#30** offer graphs as choices. Their options here are the labels
  printed under each graph.

All three are tagged `added`. Their letters cannot match the paper, so the first
card tells her to leave them blank on the grid. Blanks are never marked wrong.

The copy in Drive was read for its questions only, under the v198 rule.

`tools/test_alg_sgt4.js` (19 assertions) pins the following:

- the classId and flags
- the paper numbers on the records **and on the rendered grid rows**
- a tap on the row labelled "20" landing on #20
- option order identical to the shipped file
- **the answer letters, both re-derived in the test and against the key**
- no question numbered 9–19
- #31 ungraded, with its card
- the note naming both problems
- the three adapted items flagged
- a four-miss paper pass grading 18 of 22, the misses on the right questions,
  and four fresh rescue variants
- the Topic 3 shelf position, the gold ring and the band
- the privacy sweep

**Verified by rendering the grid without `paperNo` and flipping #23's answer.
Exactly four assertions failed: both answer-key checks and both grid checks.**

> ⚠️ **Again, the privacy sweep's first failure was my regex.**
> `marked (right|wrong)` caught the card's own *"Blanks are never marked
> wrong"*. That alternative is now `she was marked`. This is the 9/30-date trap
> from v200 one release later. **Sweep for the claim, never for a word the
> app's own reassurance uses.**

### Biology Test 2 Study Guide, Units 3 and 4 (v200, THIS APP ONLY)

Chris: *"Just added a biology study guide in unit 4. Please update Sedona's app
with study material."* The file is **`unit 3 and 4 Study Guide.pdf`** in the
Biology Unit 4 folder, which is the teacher's own *"Test 2 (Wednesday 9/30) Study
Guide"*. It covers **both** units. `bio-sg-test2.json` (`unit-bio-sgt2`) has 49
cards and 42 questions, including six `kind:'spell'` questions. It is shelved as
`Biology 8 · Test 2 Study Guide` with `prep:true`, `book:true` and `order:1`,
beside the Test 1 guide, and it is built the same way as that guide.

> ⚠️ **The folder listing's first page returned only the two files v197 was
> built from.** The guide was on the next page of the same query. Paginate
> until the token runs out before saying what a folder holds (v142, v185, v178).

**It is a scan with no text layer, and the Drive copy is her filled-in one.** All
six pages were rendered with `pypdfium2` and read as images. Under the v198 rule
the guide was read for **what it asks**. Every blank, all nineteen chart rows and
every prompt has a card. Her answers were not tallied or summarised and were not
used to shape the content. The `parentNote` says so, and the test sweeps the
whole shipped record for a mark.

**Checked against the teacher's Unit 3 deck before writing**, and three things
came out of it:

- **The fourth eukaryotic kingdom is taught both ways.** The guide's blank is
  followed by *"(single cellular)"*. The class's own slides list eukaryotic cells
  as *"animal, plant, algae, and fungal"*. The standard kingdom name is
  **protists**, with algae as its best-known members. Both words are on the card,
  and the note suggests asking the teacher which one the key wants. Picking one
  would have been a guess about somebody else's key.
- **The cytoskeleton card does not pick a side on prokaryotes.** The chart asks
  about it, and this level teaches it both ways. Every other row's presence
  answer is settled by the deck, so this is the only row left open.
- **Viruses, the two prokaryotic domains, cyanobacteria and the microscope are
  not in the deck.** The guide states most of that material in its own
  sentences, and those sentences are the source. Three things the guide only
  asks about are tagged `from:'added'`:
  - why viruses are not alive
  - the downside of reproducing by mitosis
  - why only the fine knob is used at high power

The test is fill-in-the-blank on the guide's pattern, so the unit is recall-first.
`nextUp` tells her to say each answer out loud before flipping the card. Six
spelling questions practise the words a blank will ask for: somatic, haploid,
gametes, histones, cytokinesis and archaea.

The teacher's note on the microscope says a test item may show a student making a
mistake. Two questions do that:

- coarse knob on the blue lens
- trying to find the cell at high power

A `kind:'order'` question covers the first four steps. Every number was computed
and asserted in the builder:

- SA:V for 3 µm and 2-vs-5 µm cubes
- 3 X's + 2 singles = 5 chromosomes / 8 chromatids
- a 5-chromosome cell: 10 chromatids at metaphase, 10 chromosomes in anaphase

None of them reuses the guide's own pictures.

Drawing tasks stay on paper:

- the virus
- the five-chromosome mitosis series
- the cell plate
- the chart's drawing column

The cards give the counts and features to check a drawing against.

`tools/test_biosg2.js` has 32 assertions. It seeds the whole Biology shelf and
pins:

- the classId
- prep, book and order; no paper-entry `guide` flag, because the real test is
  not multiple choice
- the stop's position after every numbered lesson, the gold ring and the band
- no Beat the clock
- `_balance`, four unique options, no back-references and no positional
  references
- **every section of the guide by its teaching**, including presence on eighteen
  chart rows
- both slide-forced calls
- the three `added` tags
- the recomputed numbers
- the order question stored in order
- a spelling question typed in capitals and accepted
- the v198 mark sweep
- a full round and the deck

**Verified by deleting the endosymbiont card, flipping the anaphase answer and
prepending a made-up score line, and watching exactly those three assertions
fail.**

> ⚠️ **Two assertions failed first as MY bugs.** The mark sweep's
> `\d+/\d+` matched the test's own date, *9/30*, so it strips the date first.
> The "nothing loose" check tripped on a pre-existing loose `unit-c`
> (`Unit 1: Key Terms`) that has nothing to do with this unit. It now asserts
> only that this unit is not loose. Pin the rule, not the neighbourhood.

### US History Unit 2, from a topic list (v199, THIS APP ONLY)

Chris: *"I've updated the girls folders. If we can build new materials."* Her US
History folder gained **`8US2.1-2.3TESTTOPICS.odt`** — the teacher's own list of
what the Unit 2 test (*Revolution and Independence, 1754–1783*) covers, in three
sections. Three parts ship, one per section, shelving as `Unit 2` beside Unit 1:

| id | title | |
|---|---|---|
| `unit-hist-u2p1` | `Unit 2 · 1 The French and Indian War` | 11 cards / 12 q |
| `unit-hist-u2p2` | `Unit 2 · 2 The Road to Revolution` | 13 / 17 |
| `unit-hist-u2p3` | `Unit 2 · 3 The War for Independence` | 11 / 14 |

**A topic list NAMES what is tested and says nothing about it**, and her class
slides and textbook pages for Unit 2 are not in Drive — searched by folder and
by full text for three of the topics, and only the list came back. So the
substance is standard US history, and **every card and question is flagged
`from:'added'`**; the objectives are `source`, because the list really does say
what is on the test. Marking the facts `source` would put her school's name on
things its own material never stated — the v197 checkpoints rule. Each
`parentNote` says so on its own, since the review queue shows one unit at a time.

- **`prep:true` on all three, no `order`** — a unit built for a named test IS
  test prep (v139, v194). The numbering lives in the title, so the shelf sorts
  1 → 3 structurally.
- **Built through `unit_common.build()`, not `hist_common.py`.** Unit 1's helper
  hard-codes Unit 1's `srcName` and a container path, and never calls
  `_balance()` — the v181 all-answer-A bug, still live in it. It was left alone
  rather than patched, since nothing else calls it now.
- **Two traps the LIST itself sets, each taught deliberately.** *"Treaty of
  Paris"* appears under **both** 2.1 and 2.3, because there are two: 1763 ends
  the French and Indian War, 1783 ends the Revolution. Each treaty question
  offers the other treaty as a real wrong option, and one question asks why
  there are two. And the list spells **"Phyllis Wheatley"**; she signed herself
  **Phillis**, after the ship that brought her from Africa, so the card teaches
  Phillis and names the other spelling as a variant — worth Chris knowing which
  one her teacher will accept on a fill-in-the-blank.
- **Her syllabus says exams are multiple choice, primary sources,
  fill-in-the-blank and short answer.** So two Declaration of Independence lines
  and one Common Sense line are quoted **exactly** as `passage` plates (all under
  45 words); the Boston Massacre engraving is asked about as propaganda — *a
  source can be real and biased*; and every `nextUp` tells her to say each card
  aloud before flipping, the recall-first reasoning `bio-sg-test1` used.
- **The advantages-and-disadvantages questions use the OTHER side's traits as
  wrong options**, since sorting traits by side is the likeliest test format.
  The Tea Act question offers "doubled the price" as a real wrong option: it made
  tea cheaper, and the anger was about accepting the tax.
- Elizabeth Freeman's case quotes the Massachusetts constitution's own words —
  *"all men are born free and equal"* — rather than paraphrasing them into
  something gentler than what she actually took to court.

`tools/test_hist_u2.js` (37 assertions) seeds Unit 1 alongside, and pins the
shelf, `prep`/`libv`/no-`order`, **every card and question flagged `added` and
the objectives `source`**, each `parentNote` standing alone, answers across all
four slots, a chronology question per part stored in order, no stem pointing at
her list, both treaties taught and each offered as the other's wrong option,
Phillis on everything she sees, each trap by its teaching, the Declaration
quoted exactly, a privacy sweep for names and marks, the gold prep band, a full
round on each part, a passage plate rendering, and a deck walking to the end.
**Verified by flipping one card to `source` and softening the Tea Act
distractor, and watching exactly those two fail.**

> ⚠️ **The standalone-note assertion failed on the first run, and it was right.**
> Parts 2 and 3 opened *"The same caveat as part 1…"* — a back-reference, in a
> note Chris reads one unit at a time. The rule that binds question stems binds
> a `parentNote` too. And one assertion was MY bug: a sweep for "Phyllis
> Wheatley" read the whole record and caught the parent note explaining the
> spelling, where naming it is the point — the v194 lesson, sweep only what she
> sees.

**Not built, deliberately:** `Mid-Tri 1 Progress Report.pdf` landed in her
folder the same day. It is grades, and grades reach the app one way — Chris
types them in the parent view (the standing rule under **Content rules**) — so
it was not opened. Sedona's Paw Print of 9/25 is still the documented
image-only dead end (Wayfinder v177).

### Unit 4 · The Cell Cycle and Mitosis (v197, THIS APP ONLY)

Chris: *"folders are updated, can we have some updated documentation?"* — and
one folder was Sedona's new **Biology 8 · Unit 4**, which answers a question
she had asked directly a few days earlier (*"do I have a unit in mitosis?"*,
then: no, and no source material for one). `bio-unit-4-mitosis.json`
(`unit-bio-u4`) is 27 cards and 20 questions, shelving onto the Biology 8
spine as **`Unit 4-1`**, the numbered form v180 put on every other lesson.

**It is built from TWO sources read against each other, and that is where both
of its interesting findings came from** — the teacher's own 39-slide lecture
deck (`G8_Cell Cycle and Mitosis_VA.pdf`) and the graded **Mitosis Videos**
worksheet. Either one alone would have shipped a unit with a hole in it.

- **The worksheet grades two things the deck never says.** Its Video 1
  questions 5 and 6 ask how many checkpoints the cell cycle has and what
  happens to a cell that fails one. Measured rather than assumed: the word
  **"checkpoint" appears twice on that worksheet and zero times across all 39
  slides**, and **"apoptosis" appears in neither** — it is said aloud in the
  video. So a student revising from the deck alone cannot answer two graded
  questions. Both get cards, and both are tagged **`from:'added'`**, because
  the deck cannot source them and marking them `source` would put the school's
  name on something its own material never said.
- **One slide looks like a slip, and it contradicts her own homework.** The
  cytokinesis slide reads *"Cell completely divides in two (chromosome
  reduction)"*. Mitosis is not reductional — that is meiosis, which her class
  does next unit — and the same slide says three lines above that each new
  nucleus gets an **identical** set. The worksheet settles it: its fruit-fly
  question grades 8 chromosomes in → 8 in each daughter cell. The unit teaches
  the correct version and one question targets exactly that, with the
  `parentNote` flagging the slide rather than smoothing it over. **Teaching
  her the slide's parenthetical would have cost her the mark on her own
  homework**, which is the same reasoning the v141 study-guide corrections
  turned on: what the marks say decides the posture, so find out which source
  is being marked.
- **The teacher's own mnemonic is kept** — interphase as the "triple double"
  (double in size, double the organelles, double the DNA) — because a hook the
  class already shares is worth more than a better one they do not.
- **The below-the-surface asymmetry gets its own cards**, the way the Enzymes
  unit's did: G1/S/G2 are where the work happens, **G0 is not a failure
  state**, and a cell resting in G0 is the strongest distractor on the
  why-cells-divide question rather than a throwaway.

> ⚠️ **No diagrams, deliberately, and the reason is the v176 call repeated.**
> The deck's phase photographs are textbook figures — one page is stamped
> *"Copyright © 2008 Pearson Education"* outright — so they are not ours to
> republish from a public repo, exactly as the Cells unit decided. Commons
> public-domain mitosis diagrams do exist and could be added later, but **every
> filename has to be verified before it ships rather than pattern-guessed**:
> three of the Cells unit's seven punctuate differently, so a guess is wrong
> about a third of the time. In the meantime one card describes what each phase
> looks like in a stained root tip, which is the skill the photographs were
> there to teach.

> ⚠️ **A Drive full-text search for "mitosis" matched the Cells deck, and it
> was matching "mitochondria".** Rendering and extracting all 39 pages of
> `G8_Cells_VA.pdf` proved the word appears in it **zero** times — which is the
> only reason Sedona was not told her existing Biology shelf already covered
> this. A search hit is not evidence of coverage any more than an empty search
> is evidence of absence (v142, v185).

> ⚠️ **`check_content.py` flagged q8 at 67%, above the library's band, and the
> fix made the item better.** Its distractors ran half the length of the answer
> and were thin besides. Each is now a real misconception at a comparable
> length — and one of them, *"a cell that grows past a certain size is pushed
> into G0"*, is a genuine near-miss rather than filler. Worst remaining warning
> is 25% ("Three" against "Five"), a short-word artifact of the same class the
> Cells unit's six are.

`tools/test_bio_mitosis.js` (25 assertions) seeds the **whole Biology shelf**,
so "it shelves as Unit 4-1" is a claim about coexistence rather than about an
empty subject screen, and pins each finding **by its teaching rather than by
question id**, which would not survive a renumber: the classId (the v136 orphan
trap), the shelf ascending by unit then part with the numbered form on every
lesson, answers spread across all four slots, no back-references and no
positional references, the checkpoints and apoptosis gap present and flagged
`added`, the chromosome number preserved through division, the counting rule,
no card or question pointing at an image, the `kind:'order'` phase sequence
really stored in order, a full quiz round, and the 27-card deck walking to the
end. **Verified by stripping the checkpoint and apoptosis cards and flipping
the chromosome-number answer, and watching exactly the three expected
assertions fail.**

> ⚠️ **One of the 25 failed first as MY bug and read as a content failure.**
> The S-phase assertion swept a blob built from `term + def`, and that teaching
> lives in the card's **hint** — which she reads, so it counts as taught. Same
> family as the v194 wrong-field regexes: the content was correct and present,
> one field over.

### Every deck gets its list (v196 / Wayfinder v174, both apps)

Chris: *"I like seeing the flashcard words listed out as an option. Can we do
that for all sections of flashcards?"* The word list (v191) shipped on the
fourteen vocabulary lessons; it now reaches **62 of 63 decks here and 54 of 58
in Wayfinder**, and it needed no content authored for it, because the cards
were always the list.

**What made the narrow gate necessary was the LABEL, not the audience, and
seeing that is what made the widening one small change rather than a rewrite.**
v191's first cut gated on "six or more single-word cards" and put
*"Word list — all 6 words"* on an eighteen-card Biology deck — false, and a
partial list that says "all" is worse than none. The fix then was to shrink the
audience until the label happened to be true. The fix now is to make the label
read off what actually prints:

- **`wordListCards()` returns every card that has an answer to hide** — a
  multi-word TERM belongs in a list, which is the whole of the change. It no
  longer borrows `skyCards()`, which draws a narrower line (single sayable
  words) because a microphone needs one; a printed list does not. **Ponder
  cards stay out**: a dinner-table prompt has no answer to cover and nothing
  to recall.
- **`wordListNoun()` picks the noun from the deck.** Every entry one word → a
  *word* list; anything else → a *term* list, on the door, in the modal title
  and in the note. "Word list" on a deck of multi-word terms is simply the
  wrong word, and the count beside it is now the length of the printed list,
  so both halves of the label are true by construction.
- **The floor is three, not six.** Two entries is not a list; three is. Exactly
  one deck in either library falls under it (Biology's two-card Unit 1 Quiz
  Review), where a door would be pure furniture.

> ⚠️ **Widening the gate widened the hazard, so the standing rule matters
> MORE now, not less: it must never reach the quiz's tool row.** `SHEETS` and
> `mapRef` belong there because they restate what the class hands out on paper.
> A term list with its meanings, open during that lesson's own quiz, is the
> glossary — the glossed-stem rule one level up. Four of `test_wordlist.js`'s
> assertions exist only to pin this, and half of them are new: the rule was
> only ever checked on a vocabulary deck before.

> **A Spelling Bee deck passes the raw test and is still excluded** (`!u.bee`),
> and that exclusion now carries the whole weight the gate used to: the Bee
> ANNOUNCES its word and refuses to show it until she has spelled it, so
> printing all thirteen on one screen hands over the one thing that unit
> withholds.

**Considered and left alone: the ASL Alphabet.** Its 27 rows would read
"A → The ASL fingerspelling handshape for the letter A" — true, and useless,
because the meaning of those cards is the picture. It gives nothing away and
excluding it would need a rule that exists for one deck, so it renders like
everything else.

`tools/test_wordlist.js` (same file, both apps, 34 assertions) **discovers two
units** rather than one — the first word-list deck and the first term-list
deck — since the labels have to be right on both and only the first was ever
covered. It pins the coverage claim itself (every subject with lessons has a
list; nothing was authored), both doors word for word, the terms matching the
deck exactly and in its order with phrases intact, nothing revealed before she
asks, one row revealing only itself, the meaning being the card's own lead,
both reveal-all states, 44px everywhere, six gate cases (a word deck, a mixed
deck, three entries, a deck with ponder prompts left out of the count, a bee
deck, a two-entry deck) and the quiet-quiz rule **on both kinds of deck**.
Reverting `hasWordList()` to the narrow form fails it at discovery.
`tools/contrast_wordlist.js` still measures nothing below 4.5:1 — worst
**5.34:1** here across 288 samples, 5.38:1 in Wayfinder across 360.

> ⚠️ **The probe had to pick its unit more carefully once every deck
> qualified.** It took `[0]` of the qualifying units, which used to be a
> vocabulary lesson and is now whatever sorts first — and a deck without `sp`
> has no say-as line, so `getComputedStyle(null)` threw. It now prefers a deck
> whose cards all carry `sp`, and null-guards the token anyway.

### The velocity it lands WITH (v195)

Chris: *"Let's build and deploy physics updated file."* Her Physics 8 folder's
**`Projectile Motion.pdf`** — a five-problem "Horizontal Projectile Motion"
worksheet — finishes its first problem with *"What is the resultant velocity of
the ball just before it hits the floor? (Magnitude and direction)"*. Items 2
through 5 are time-of-fall and range questions `2-2` and `2-3` already teach;
**1(e) is the one genuinely new skill on the sheet**, so `unit-phys-k2-projectiles`
grows by three cards and six questions rather than a new unit being minted for
one idea. 16 cards / 17 questions → **19 / 23**.

**The gap was narrower than first flagged, and worth stating precisely.** The
combining idea was already on a card (`Speed at any instant` — "combine the two
components with Pythagoras"). What was missing: **no question anywhere had ever
computed a resultant**, and the **direction was absent entirely** — no card, no
question, no impact angle in the unit. The tell is in the builder itself:
`build_kinematics2_b.py` has asserted `rnd(sp.sqrt(12**2 + (g*t20)**2)) == 23.2`
since v181, so the landing speed was **computed, asserted, and then never
written into anything**. A value the builder proves and discards is a gap with a
receipt.

- **Two correct cards collide here, and that collision is the content.** `The
  arc is symmetric` says a projectile "arrives at exactly the speed it left
  with" — true, and only for one that returns to its launch HEIGHT. A ball
  rolling off a table never does, so it always lands faster than it rolled. A
  student holding the first card and meeting the worksheet's table problem
  reaches the wrong answer by correct reasoning from the wrong case. The new
  card names the boundary and a question offers the symmetric rule as a real
  wrong option rather than quietly dropping it.
- **The impact angle's decoys had to be checked for meaning the same thing.**
  `67.2° below the horizontal` is the answer; `22.8° below the horizontal` is
  the ratio flipped. But "67.2° from the vertical" describes the *same arrow*
  as 22.8° below the horizontal — two options, one direction, an ambiguous
  item. It is not offered; the other two decoys are `above the horizontal`
  (right size, wrong side — it is falling) and `0°` (forgetting it gained any
  vertical speed). The test pins that no option restates another.
- **Every number computed with sympy and asserted before reaching a question**,
  and none of the sheet's own figures (1.0 m table, 3 m, 9.4 m roof, 7.2 m/s,
  4.5 m/sec tiger, 1.6 m/sec diver) is reused — the standalone rule. `vᵧ² = 2gh`
  lands on 35.28 exactly, so the square carries no rounding.
- **The cards are APPENDED, not inserted.** `card()` numbers by position, so
  adding them mid-list would renumber every later card and make `unitDelta`
  show untouched cards as changed in the re-approval queue.
- `libv` **2**, so the edit wins the approval race whether or not Chris already
  approved v181's version; `source` and `srcName` now name the worksheet.
  **It re-drafts once** and the queue labels it an update, not a stranger.

> ⚠️ **`rnd()` in the builders returns a raw float, so `== 5.94` can be false.**
> `rnd(vyI, 2)` came back `5.9399999999999995` and the assertion failed on a
> number that was perfectly correct. The existing assertions in that file happen
> to land on binary-exact values (2.02, 24.2) and never hit it. New assertions
> go through `eq(x, n, want)`, which rounds the float a second time at the same
> precision before comparing.

> ⚠️ **`test_k2.js` pinned `16 cards, 17 questions` exactly, and this change
> broke it on arrival — the third time this file has recorded that rot**
> (`test_phases.js`'s exact-18, `test_cells.js`'s `libv === 1`). A unit must be
> free to GROW when her work shows a gap; the count was standing in for the
> four-unique-options invariant, which is what it asserts now, plus a minimum.

> ⚠️ **Two of the nine new assertions failed first as MY bugs, both reading as
> content failures.** A bare `9\.4 m` in the "none of the sheet's figures is
> reused" sweep matched the pre-existing, unrelated distractor **`29.4 m`**
> (9.80 × 3.0) — sweep for the sheet's distinctive *pairings*, never loose
> numbers. And a regex against the card's quoted lead forgot that
> `JSON.stringify` escapes those quotes, so `direction. is` could not match
> `direction\" is`.

The nine new assertions were **verified by stripping the three cards and six
questions back out and watching all nine fail**, then restoring. `check_content.py`
reports zero errors and zero warnings on the unit.

### English Test 1, seven parts from her own notes (v194, THIS APP ONLY)

Chris: *"Let's update Sedona's English folder. Some new material there for her
test 1."* Her English Drive folder had **`English - Test 1.pdf`** — thirteen
pages of her OWN handwritten unit notes, uploaded 2026-09-23. It splits cleanly
into seven topics, so the shelf does too.

| id | title | |
|---|---|---|
| `unit-eng-t1-plot` | `Test 1 · 1 Plot Diagram` | 14 cards / 16 q |
| `unit-eng-t1-context` | `Test 1 · 2 Context Clues and Inferences` | 12 / 16 |
| `unit-eng-t1-diction` | `Test 1 · 3 Diction` | 12 / 18 |
| `unit-eng-t1-tone` | `Test 1 · 4 Tone and Mood` | 14 / 18 |
| `unit-eng-t1-fig` | `Test 1 · 5 Figurative Language` | 22 / 22 |
| `unit-eng-t1-sym` | `Test 1 · 6 Symbolism and Motifs` | 14 / 17 |
| `unit-eng-t1-tkam` | `Test 1 · 7 To Kill a Mockingbird: Background` | 11 / 12 |

- **All seven are `prep:true` and none sets `order`.** A study unit built for a
  named test genuinely IS test prep, which is what the v139 flag means. The
  numbering lives in the TITLE (`Test 1 · N `), so the shelf sorts 1 through 7
  structurally rather than by luck — the v180 Biology lesson, applied before an
  inversion could ship rather than fifty versions after one.
- **The pages were RENDERED with `pypdfium2`, not read through Drive's OCR**, and
  that decided two real things. Drive filed **"Style & voice" under "Tone is
  NOT"**, where it belongs to *why use tone* — building from the text layer would
  have taught the exact opposite of her page, on the one distinction this lesson
  exists for. It also scrambled the five context-clue steps out of order. **The
  rendered page is the source of truth for anything in a list.**
- **Her notes' own examples live on the CARDS; every graded question uses a fresh
  one.** The notes are her homework and this app is extra, so none of "I will get
  to this issue right away", "Red is looking pretty sus", "I ate an apple" or the
  soda/pop pair is answerable from memory of the page.
- **Part 7 was scoped against `tkam-1.json` before a word was written** (the v142
  discipline). That unit is the chapters 1–5 reading companion — plot, characters,
  Boo Radley — and carries none of the biography, the 1960 publication or the
  1933–1935 dating. Zero overlap, and the test sweeps for it. Nothing in part 7
  reaches past chapter five, so it is safe to approve at whatever point she has
  read to.
- Every factual claim on her TKAM page was verified independently — author,
  publication year, the lawyer father, the abandoned law degree, the airline job,
  the friends who funded the writing year, the dating. All of it holds.

**Two things on her pages are worth a grown-up's eye, and both are in
`parentNote` rather than silently smoothed over.** Her concrete-diction line
reads *"refer to things that appeal to the specific"* and trails off; the
standard definition is **the SENSES**, and her own example ("I ate an apple")
fits the sensory reading exactly, so it is almost certainly a dropped word. And
her pun line — *"words that sound the same but have different meanings"* —
describes one kind of pun; a pun can also turn on a single word carrying two
meanings at once. The card teaches both. **These are her own notes, not a
teacher's key**, which is what decides the posture: teach the standard version
and flag it (the v161 rule), rather than matching a key (the v141 rule).

> ⚠️ **Three question stems pointed a reader back at her own notes — "Her notes
> give falling action TWO primary purposes…" — and that is two rules broken at
> once.** The standalone rule says a question restates all the context it needs,
> and the second-person rule says everything she sees says *your*, never *her*.
> Four hints, steps and explanations said "Her notes" to her as well. **Third
> person is correct in exactly two places, and a question stem is neither of
> them.** Caught by the new test on its first run against real content, which is
> the only reason it is not shipped — `check_content.py` cannot see this, because
> the stems are perfectly well-formed and restate nothing they are missing.

Four questions ran above the library's accepted length band and were fixed by
**giving the distractors real substance rather than vaguing the answers** (v185).
Three were the same shape: `Personification` (15 characters) against
`Hyperbole`/`Oxymoron`/`Synecdoche`, and `Understatement` against `Litotes`. A
device's name is not ours to pad, so the fix was better distractors —
`Implied metaphor` and `Standard metaphor` are the genuine near-misses for
personification and sit in its length band anyway — and, for the litotes item,
naming what marks each option ("Understatement, with no denial" against
"Litotes, built on a denial"), which evens the lengths *and* makes the item
harder in the right way. `check_content.py` reports zero errors across all seven;
worst remaining warning is 23%.

`tools/test_eng_t1.js` (51 assertions) pins the shelf and then each part **by its
teaching rather than by question id**, which would not survive a renumber: the
classId (the v136 orphan trap), seven parts ascending 1–7 with the reading
companion still on its own shelf and nothing loose, `prep`/`libv`/no-`order` on
every one, answers spread across all four slots (the v181 `_balance` bug), no
back-references and no positional references, **no stem pointing at her notes**,
style-and-voice taught as something tone DOES, the three things tone is NOT, both
determiner lists with diction named as the overlap, all eight kinds of diction and
all seventeen figurative devices, litotes as a kind of understatement, repetition
as what makes a motif, the traditional meanings named as a starting point rather
than a key, part 7 not re-asking the companion, the gold prep band on all seven
stops, a full quiz round on each, a passage rendering on its own plate, and the
22-card deck walking to the end.

> ⚠️ **Three of those 51 were MY bugs, not the app's, and all three read as
> content failures.** An "everything is MC" assertion failed on the two parts
> that ship a `kind:'order'` question (four options by contract, `ans:0` — assert
> the contract per kind); a sweep for the reading companion's characters read the
> whole record and caught the **parent note explaining the scoping**, where third
> person is correct; and a regex written with `\u2019` could never match a card
> written with a straight apostrophe. Also: **`go('quiz')` builds its own
> `quizState`**, so one assembled beforehand is thrown away — navigate first,
> then steer the round it built.

> **Answered, 2026-09-27.** The only thing the test date decided was the
> **bulk-approve pace** — release all seven at once, or one a school day.
> Chris: *"Should go all at once regardless."* So all seven release together
> whenever he approves them, the pace picker's default (all today) is the right
> one, and nothing in code changes.
>
> ⚠️ **The question was asked badly, and that is worth recording.** It was put
> as "no `english` entry in `SUGGESTED_ASSESS`, no date on her notes", which
> dragged an ASSESSMENT-entry mechanism into a question about when STUDY
> MATERIAL goes live — two unrelated things — and Chris read it, reasonably, as
> being asked about his grading workflow: *"I'm confused about 3, because I
> enter grades manually."* He does, and that has never been in doubt.
> `SUGGESTED_ASSESS` is only a one-tap shortcut for a date a **newsletter or a
> teacher's note** supplies, and nothing about it changes who enters a score:
> tests and grades reach the app one way, by him typing them into the parent
> view. A release-pace question is about the study material and should say only
> that.

### The note moves up (v193 / Wayfinder v173, both apps)

Chris: *"Let's move the note to just below the daily 3 section."* It sat under
Coming up; it now sits directly under the daily three, which puts it above the
week rather than after it.

**This reverses a deliberate earlier call, and the reversal is the interesting
part.** The note was put below Coming up on purpose (Ad Astra v120 / Wayfinder
v103, also Chris's): third from the top it was the first thing the eye landed
on and the screen effectively ended there, so burying it made it a reward for
scrolling past the week. Living with it produced the opposite read — the one
card on Today that is purely FOR her, with nothing to do and nothing to plan
around, was the one she had to scroll furthest to reach. Under the daily three
it lands right after the single ritual that asks something of her and before
everything that is merely scheduled.

- **The rule that decides the slot: a note from home is not news she has to
  plan around.** Coming up, the runway and the brief are all things with dates
  attached; the note has none, so sorting it among them was always a category
  error. Directly under the daily three, the top of Today reads: the one thing
  to do, then the one thing that is just hers, then the week.
- **Nothing about the note itself changed** — same singleton `pnote` record,
  same post-it treatment that refuses the dark theme, same `NOTE_IDEAS`
  suggestions in the parent's composer. Only the position in the render moved.
- Measured rather than assumed, on a seeded Today with the daily three
  actually rendering: **daily three → note → Coming up** in both apps. The
  first probe ran on a clean install, where `buildDailyUnit()` returns nothing
  and the daily three door never renders at all — so it put the note above
  Coming up and looked right while proving nothing about the ordering that was
  asked for. A screenshot taken in the same pass was blank mid-stagger; the
  compose animation has to settle (or `reducedMotion`) before Today photographs.

### Needs you (v192 / Wayfinder v172, both apps)

Chris: *"Would there be a way for you to provide me with a summary of what
needs attention daily. Could this come in the form of an email? Or another
method? Perhaps in the home app?"*

**The in-app half ships first, and it is built so a delivered summary could
never disagree with it.** Four facts a grown-up has to act on lived four
screens apart — drafts to read, releases held back, tests sat but unmarked,
questions she flagged — so answering "what needs me today" meant walking the
whole parent view and assembling it yourself. `needsYou(date)` gathers them
into one definition, derived at render time like everything else on that
screen, and a **"Needs you"** `.card.ac` leads the parent view with the
result. It replaces the drafts-only lead card that was there before.

- **It is HIS list, never a list about HER.** The Growth Zone, her streak,
  her accuracy and her open lessons are all deliberately excluded — they are
  hers, and a to-do list assembled out of them would turn the parent view
  into a scoreboard of her, which is the one thing that screen refuses to
  be. Every row is something a grown-up does, not something she owes.
- **The partition is `a.score == null`, never `!a.score`** — the same rule
  v190's grading split runs on, and for the same reason: a real zero is a
  grade, and reading it as unmarked would park it in the to-do list forever.
  Pinned with a seeded 0%.
- **An upcoming test is not a chore.** Only `a.date <= date` counts. A test
  still ahead is waiting on the school; it is in the store so the runway and
  the brief can see it, and listing it here would recreate exactly the false
  to-do the grading split just removed one card down.
- **Two rows are warnings, not doors** (`.nyrow.warn`, a plain div rather
  than a button). **Sandbox left on** is the one real footgun on the list:
  nothing she does is saved, and its banner stops being seen by day two. A
  **sync that has not run in 36 hours** is the other — `Sync.load()` swallows
  network errors by design, which is right for her and means a dead token
  goes quiet, so this is the only place it can surface. Neither has a screen
  to open; both are states to notice.
- **Held releases are an aside, not a count of things owed.** A paced release
  is a decision already taken, running to a schedule he chose, so it reports
  on its own line under the rows with one door to `SCREENS.scheduled` — and
  the duplicate 📬 door on the Study material card came out, because the
  count was being printed twice.
- **Nothing waiting SAYS so** — "nothing is waiting on you" — rather than
  rendering an empty card, the same rule "Worth a word" already follows. An
  ordinary evening is information.

> **The email was asked about and deliberately not built.** A daily emailed
> summary needs a scheduled session holding both Gist IDs and a GitHub token
> it can read them with — and a classic `gist`-scope token can read *and
> write* every gist on the account, the girls' data included. That trade-off
> is Chris's to make, not one to make for him, and he chose to live with the
> card first. If it is ever built: it reads `needsYou()` and **only sends
> when something is actually waiting**, or it becomes an email nobody opens,
> which is worse than no email.

`tools/test_needsyou.js` (same file, both apps, 11 assertions) pins the rules
rather than the seeded rows: a clean install saying nothing is waiting with
zero rows, drafts / unmarked tests / a flag each surfacing, a test scored zero
counting as graded, an upcoming test not counting, **her nine due reviews
never appearing**, 44px on every tappable row, the draft count printed once
with the old lead card gone, a held unit rendering as an aside with exactly
one door, and sandbox rendering as a warning div that is not pressable.
`tools/contrast_needsyou.js` sweeps five reading tokens over the accent-washed
card across accent × sky × theme — worst **5.25:1** here across 240 samples,
6.09:1 in Wayfinder across 300; nothing below 4.5.

> ⚠️ **`drafts()` sorted twice, so v182's shelf-order sort has been dead
> since the day it shipped — in BOTH apps.** A trailing
> `.sort((a,b)=>(b.updatedAt||0)-(a.updatedAt||0))` had ridden on the end of
> that expression since v66; v182 *prepended* the subject-then-title sort to
> it, and only the last sort counts. So this file's claim that "the queue
> reads like the shelf and the release order is correct by construction" was
> never true of the shipped app. It is not cosmetic: **a paced bulk release
> hands out dates in the order shown**, so approving a topic released it
> newest-updated-first — with twelve seeded lessons the fix's own test now
> shows lesson 12 getting today and lesson 1 getting three weeks out, which
> is exactly backwards and exactly the bug v182 was written to prevent.
> Verified before removing it that nothing wants newest-first: of four
> `drafts()` callers, three read only `.length` and the fourth is the queue.
> **Sorting an array twice is not "sort by A, then B" — it is "sort by B".**

> ⚠️ **`test_bulkapprove.js` caught this only about one run in five, which is
> why it survived.** It seeded all twelve drafts with one `Date.now()-1000`,
> so they tied on `updatedAt` and a stable sort kept the title order — unless
> the loop happened to straddle a millisecond, which split the batch and
> rotated the queue by a varying amount. The tell was the rotation MOVING
> between two runs minutes apart; a sort bug does not drift. The seed now
> runs `updatedAt` deliberately BACKWARDS against the title, so shelf order
> and newest-first disagree outright and the guard is deterministic —
> **verified by restoring the stray sort and watching it fail 12 → 1.** A
> test that only sometimes sees the bug is not a guard, and a single green
> run against the old build proves nothing.

> ⚠️ **`test_ux2.js`'s Coming-up assertion was pinned to a day offset and
> Wayfinder's calendar finally broke it.** It seeded a test at today + 10 and
> expected the row; Coming up squeezes that from both sides — this week's
> tests are filtered out because the brief's ledger already lists them, and
> the list is capped at `slice(0,6)`. On 2026-09-21, River's Spirit Week put
> five dress days plus a lunch into those six rows and pushed the test off
> the end, so the same file passed in Ad Astra and failed here for reasons
> that had nothing to do with either app. It now walks out from today and
> takes the first date the row actually appears on. **Pin the rule, never the
> almanac** — the fourth time this file has had to say so.

### The word list (v191 / Wayfinder v171, both apps)

Chris: *"for the different wordly wise units, can we figure out a way to
include the complete word list? What is the best way to do that?"*

**The complete list was already there, and checking that first is what
decided the design.** Every Wordly Wise lesson in both apps ships exactly 15
cards, one per word, in the book's own alphabetical order, each carrying the
word, its `sp` respelling, its part of speech and its definition — 14 units,
15/15, no gaps. So nothing needed authoring. What was missing was a place to
see all fifteen AT ONCE: the flashcard deck is shuffled and shows one at a
time by design, the quiz never shows more than five, and the unit card's
folded details give only counts. The word list is a render site, not content.

`openWordList(u)` is a modal off the unit card — the `openSheet`/`openMapRef`
idiom, which is already proven at length by the physics sheet's 56 equations.

- **Derived from the cards, never authored.** One source of truth, so the
  list and the deck cannot drift, and every future vocabulary lesson has one
  for free — the same call Pair Up made ("no content flag and nothing to
  author").
- **Meanings are hidden until she asks, and each row reveals only itself.**
  Cover, recall, check, move on. A bare list is a retrieval cue; a list with
  the meanings showing is reading. "Show every meaning" opens the lot for a
  quick scan. This is the recall-first reasoning `bio-sg-test1` already used
  for a fill-in-the-blank test.
- **The row shows how to SAY the word before it shows what it means.** `sp`
  is a pronunciation, not the answer, and the standing `sp` rule is that it
  always renders where it is spoken.
- **The meaning is the card's own first line** (`defLead`) — the bold lead
  plus its part-of-speech tag, which is exactly one line per word. The
  bullets underneath stay on the card.

> ⚠️ **It must NEVER reach the quiz's tool row.** `SHEETS` and `mapRef` both
> put a button there, and that is right for them: a formula sheet or a map
> restates what the class hands out on paper, so the skill under test is
> untouched. A vocabulary list WITH its meanings, open during a vocabulary
> quiz, is the answer key — the glossed-stem rule one level up. Two of
> `test_wordlist.js`'s assertions exist only to pin this.

> ⚠️ **The first gate was "six or more single-word cards" and it shipped a
> lie.** That is `skyCards`'s own line, so it looked like the right reuse —
> but it caught 17 Ad Astra units and 13 Wayfinder ones, including
> *"Word list — all 6 words"* on an EIGHTEEN-card Biology deck. A partial
> list that says "all" is worse than no list: she would revise six terms
> believing she had seen the lot. `hasWordList()` now requires the deck to BE
> a word list — **every** card a single word, six minimum — which makes the
> label true by construction and yields exactly the 14 vocabulary lessons.
> **A Spelling Bee deck passes that test and is excluded anyway** (`!u.bee`):
> the Bee announces its word and refuses to show it until she has spelled it,
> so printing all thirteen on one screen hands over the one thing that unit
> withholds.

> ⚠️ **`display:block` beats the UA's `[hidden]{display:none}`, so setting
> `d.hidden = true` hid nothing — and the test passed anyway because it read
> the PROPERTY.** Every meaning rendered on screen while fifteen assertions
> went green. Caught by screenshotting the modal, which is the only reason it
> is not live. `.wld[hidden]{display:none}` restates it, and the test now
> measures `getComputedStyle().display` and `offsetHeight` instead of the
> flag — **verified by reverting the CSS and watching it fail.** Any element
> given a `display` of its own has to restate `[hidden]` itself.

> The modal is built once by `showModal`'s `build(box)` and is **not** owned
> by `render()`, so a row toggles its own nodes directly. Calling `render()`
> here would rebuild the screen behind the modal and leave the list alone —
> the v188 note-draft trap, in reverse.

`tools/test_wordlist.js` (same file, both apps, 22 assertions) **discovers
its own unit** rather than naming one in argv, since the two libraries use
different ids and a hardcoded one is the harness rot this file keeps paying
for: it loads the whole shipped library and takes the first unit the app
itself says has a word list. It pins the door and its count, the words
matching the deck exactly and in its order, nothing revealed before she asks,
one row revealing only itself, the meaning being the card's own lead rather
than a rewritten copy, both reveal-all states, 44px on every row, the four
gate cases (a real list, a mixed deck, a bee deck, a three-word deck), and
the two quiet-quiz rules. `tools/contrast_wordlist.js` sweeps six reading
tokens across accent × sky × theme on both an open and a shut row, since an
open row lays `--ac-8` over `--raised` — the tint trap `.felt` and the Growth
Zone chip both hit. Worst case **5.34:1** here across 288 samples, 5.38:1 in
Wayfinder across 360; nothing below 4.5.

### Ungraded first, graded tucked away (v190 / Wayfinder v170, both apps)

Chris: *"For grading quizzes, once graded can they get tucked away or ordered
separately, so I can focus on ungraded quiz and tests?"* The parent view's
Tests & quizzes list was one flat run of the twelve most recent, newest first,
with a graded row and one still waiting on a number sitting identically among
each other. A graded row is finished business; the list is what he acts on.

**Three groups, not two, and the third is why this is worth writing down.**
"Ungraded" holds two genuinely different facts. An assessment whose date has
passed is waiting on HIM for a number. One still ahead is waiting on the
school, and is only in the store at all so the study plan, the runway and the
brief can see it. Merging them would have put four upcoming tests at the top
of a list whose entire job is to say what needs typing in — the same complaint
one level down.

- **Waiting on a score · N** leads, newest first: the one she just sat is the
  one a grade is about to arrive for.
- **Still to come** follows, soonest first, and its rows say **"Edit"** rather
  than "Add score". The button is the same edit door either way, but a test
  that has not happened has no score to add, and four rows reading "Add score"
  under that heading would put the false to-do straight back.
- **The graded ones fold behind one door** — "Show the 3 already graded",
  session-scoped on `ctx._showGraded`, capped at `GRADED_SHOWN` (20) when
  opened. Nothing is hidden silently: the door names the count, and the
  by-subject card directly above it is where the full history actually lives
  and always has.
- **Everything marked says so** ("nothing is waiting on you") rather than
  rendering an empty group, the same rule "Worth a word" already follows.

> ⚠️ **The partition is `a.score == null`, never `!a.score`.** A real zero is a
> grade. This is the identical bug v84 found driving `studyPlan()` — a test she
> scored nothing on kept reading as "not marked yet" — and it would land here
> in a worse place, permanently parking a zero in the to-do list. Pinned by the
> test with a seeded 0%.

Two CSS additions, both purely additive and both measured on the rendered card
rather than reasoned about. `.eyebrow.grp` gives a **second** eyebrow partway
down a card a `--gap` of air: the `.row` above it is not `:last-child`, so it
keeps its own bottom border, and a flush eyebrow reads as that border's caption
instead of a heading for what follows. And `.card .row+.btn` gives the fold
door the same `--gap-row` two stacked buttons already get — the `.card .btn+p`
family from v159, one more adjacency.

> `drafts()`-style ordering is not a risk here: `assessments()` already sorts
> by date, so all three groups derive from one sorted list and the order is
> correct by construction rather than by insertion.

`tools/test_gradesplit.js` (same file, both apps, 18 assertions) pins the RULE
rather than the seeded titles: the waiting group and its count, the zero
counting as graded, the two groups' orders, nothing graded rendering while the
fold is shut, the door naming its count and flipping to Hide, the Edit-vs-Add
score labels, both measured gaps, a row still opening its edit modal, and the
all-marked message.

> `tools/test_suggest.js` (Wayfinder) had **rotted by the calendar for the
> second time** and was rewritten while it was in front of me. It pinned the
> 9/18 quiz by name; that expired on 9/19 and took four other assertions down
> with it — exactly what v160 already fixed once when it pinned the 9/10 test
> and broke on 9/11. It now runs the whole accept-flow against whichever
> suggestion is still ahead TODAY and names no date at all. **Pin the rule,
> never the almanac** — and check the browser actually gets closed, since a
> missing `b.close()` is why the first run of the rewrite hung rather than
> failed.

### The quiz that was shared blank, and the lab with no data yet (v189)

Chris: *"The physics quiz was shared with us blank so I wanted to build lessons
from it to help with either the actual quiz or the eventual review of the
material."* That sentence is what unblocked this — an unmarked quiz PDF in a
Drive folder is ambiguous in exactly the way the Biology Quiz 1 Review already
documented, so it was flagged rather than guessed at. Two units ship onto the
existing `Kinematics 2` shelf, taking it to four parts.

| id | title | |
|---|---|---|
| `unit-phys-k2-lab` | `Kinematics 2 · 2-3 Horizontal Projectile Motion Lab` | — |
| `unit-phys-k2-sgq1` | `Kinematics 2 · Quiz 1 Review: Vectors and Trig` | `prep:true`, `order:1` |

**The review was scoped against 2-1 before a single card was written**, the same
discipline that kept chapter 5 from becoming a unit in v142. `2-1 Vectors and
Components` already teaches resolving, SOHCAHTOA, choosing the ratio, the
unknown-in-a-denominator, recombining components, the radian-mode trap and the
45° crossover — none of it is repeated. What the paper asks that 2-1 does not
teach is exactly what this unit is, and the five gaps are its whole structure:

- **Adding THREE vectors where two of them partly cancel.** The paper's first
  item is 300 N north, 450 N east, 200 N south. Collapsing the north–south pair
  first turns a three-vector problem into an ordinary right triangle, and that
  move gets its own card.
- **Head-to-tail addition on paper**, and that the ORDER cannot change the
  resultant — the chain takes a different shape, its two ends do not move. Which
  makes re-adding a set in a different order a free check on your own arithmetic.
- **Saying a direction so somebody else could draw it.** "25° north of west" and
  "25° west of north" are 40° apart and read almost identically at speed. And
  `tan⁻¹` returns a perfectly correct angle measured from whichever component you
  put on the BOTTOM — 22.6° and 67.4° are both true of the same arrow — so a bare
  number with no axis named is not an answer at all. One question is built
  entirely on that.
- **The units-and-ratios item** the paper finishes on (sheets per ream, a weight
  per ream, a count of students). Rounding a count of real objects UP comes
  first, then the conversion; rounding at the end quietly changes the answer.
- **The plain definitions** of vector, scalar, resultant and magnitude.

**Every number is fresh, per the standalone rule** — none of the paper's own
300/450/200 N, 5000 m, 25°, or its sheets-and-students figures appears anywhere.
The quiz was read to calibrate what it asks, never copied.

**`prep:true` and `order:1` are both deliberate.** A quiz review genuinely IS
test prep, which is what the v139 flag means; and `order` is a whole-shelf bucket,
so it trails the three numbered lessons exactly the way the two Biology study
guides trail theirs. The lab gets neither — **a lab is not test prep**, and
flagging every unit that happens to sit near a test on the calendar would spend
the gold band for nothing.

**The lab unit teaches the reasoning, not a results table.** `Horizontal
Projectile Motion Lab.pdf` asks her to measure a Nerf launcher and then run a
PhET cannonball — data that does not exist yet, so inventing it would be
inventing her experiment. Same call the Kinematics 1 Ramp Lab made. What it
covers is the handout's own Question 1 and everything downstream of it: solving
Δy = ½gt² for t, substituting into Δx = v t to get **Δx = v √(2Δy / g)**, and
recognising that as a straight line once range is plotted against **√Δy**.

- **The slope is v √(2/g), not the launch speed**, and reading it straight off
  as a speed is the single mistake most likely to cost marks. It has its own
  card and its own question, and the wrong answer is offered as a real option.
- **The Moon question is worth stating carefully.** Gravity there is about six
  times weaker and the slope changes by only about **2.46** times, because g
  sits under a square root. "Six times farther" is a natural and quite wrong
  thing to write.
- Quadrupling the drop height only DOUBLES the range, for the same reason —
  which is the counterfactual the whole lab exists to make visible.
- Air resistance is named with a DIRECTION: a foam dart falls short, so a speed
  worked out this way reads a little low. "Ignoring air resistance" says little;
  "so this is an underestimate" says something a reader can use.

Every number in both units was computed with sympy inside the builder and
asserted before it could reach a question. That caught three real slips: the
linearized slope is 5.72, not the 5.74 I had drafted; the Moon ratio rounds to
2.46, not 2.459; and the percent-error item has to be computed from the **stated**
12.7 m/s rather than the unrounded 12.6714 behind it, or the printed answer and
the assertion disagree by a tenth of a percent.

> ⚠️ **The head-to-tail diagram's last leg rendered invisible, and only looking
> at it caught that.** The card's chain was `(0,0) → (4,0) → (4,3) → (7,5)`; the
> resultant from the origin to (7,5) passes through (4, 2.86), so the third leg
> lay almost exactly underneath it and the diagram showed a two-leg chain with a
> line through it. Moved to `(3,0) → (3,4) → (7,5)`, which no longer coincides
> anywhere. `test_k2_quiz.js` counts polyline vertices and vertical extent (the
> v185 probe rule — `renderGraph` emits `<polyline>`, never `<path>`), but a
> polyline that is drawn and hidden under another one passes that check. **A
> graph still has to be rendered and looked at.**

`check_content.py` reports zero errors; the worst length-bias warning across
both units is 25%, inside the library's accepted band. Two were fixed rather
than excused — a scalar question whose answer ran 50% long (now `Distance`
against `Displacement`/`Acceleration`/`Force`, where the answer is the
SHORTEST option) and an axis-labelling question at 64%.

`tools/test_k2_quiz.js` (37 assertions): the classId (the v136 orphan trap),
the four-part shelf in teaching order with Kinematics 1 untouched, `prep`/`order`
on the review and neither on the lab, answers spread across all four slots (the
v181 `_balance` bug, pinned), no back-references and no positional references,
**all five gaps asserted by their teaching rather than by question id**, the
lab's three named traps the same way, the `kind:'order'` ranking really stored
longest-first, the head-to-tail graph drawing two real polylines with height, a
full round on each with the physics Sheet reachable, the gold prep band on the
review and its absence on the lab beside it, and the deck walking to the end.

### Three-option questions in the builder (Wayfinder v169, tooling only here)

River's real vocabulary test has a parts-of-speech section offering exactly
three choices — noun, adjective, verb — so Wayfinder's units gained that
shape. The engine never needed anything: `optArr` maps over `q.opts` and the
letters come from position, so A/B/C renders correctly. What needed relaxing
was the authoring guard in `unit_common.build()` and `check_content.py`, and
both changes are shared tooling, so they are here too:

- **Three options are allowed only when the options ARE the parts of speech.**
  Gated on the option set rather than on a flag, so it cannot be used to wave
  through a thin three-option question of any other kind.
- **The length-bias check skips those items** — "adjective" is longer than
  "noun" and "verb", and the words are not ours to pad. Same reasoning as the
  existing guide-unit exemption.
- **`_balance()` rotates modulo the question's own option count**, not a
  hardcoded four. It would otherwise hand a three-option question the target
  slot 3 and throw an IndexError. Nothing shipped ever hit it, but Ad Astra's
  copy had the identical bug waiting.

> ⚠️ **The FORMAT is River's teacher's and is deliberately not applied here.**
> Sedona's Wordly Wise Book 9 is a different year, a different teacher and a
> different book, and nothing has been seen of how her English class actually
> tests. Do not reshape her vocabulary units to Wayfinder's five sections
> without a real paper of hers to work from — see wayfinder/CLAUDE.md,
> "Practice shaped like the real test", for what that evidence looked like.

> The two `unit_common.py` copies are NOT identical and never have been —
> Ad Astra's `card()` takes the image parameters the Cells unit needs and
> validates `order` in the 4-option branch, Wayfinder's `build()` takes
> `bee_`. Patch them per-file; a shared search-and-replace fails on both.

### Words for the note from home (v188 / Wayfinder v168, both apps)

Chris: *"can you generate messages for the post-it notes?"*

**The note's founding rule is that it did not come from the app** — it is the
one surface in either app that refuses the dark theme, warm paper tilted a
degree and a half, because it is supposed to look placed there by a person.
Generating its words is therefore exactly the thing that could hollow it out,
so the feature is built so that it cannot: **`NOTE_IDEAS` are suggestions, they
land in the TEXTAREA, and he still presses Post.** The app never posts one, and
never fills the box unasked. His hand is the last one on the words, which is
what keeps them his.

- **Opt-in.** A "Need words?" button under the box; nothing is shown until he
  asks. One line per occasion — before a test, a hard day, no reason at all,
  proud of the work, a heavy week, just silly — because a note gets posted for
  a reason. "Show me different ones" re-rolls; an ordinary re-render does not,
  so the list cannot reshuffle under his thumb while he reads it.
- **The suggestion previews in the note's own handwriting face**, at 19px
  rather than the note's 30px — a list to scan, not a note to read. Ordinary
  theme tokens: this is the parent's workbench, not the note.
- **Written in HIS voice, which is not the app's, and the difference is the
  point.** Contractions and an exclamation mark are fine here where the app's
  own copy refuses them. **The one rule that carries over is Dweck's**, and it
  matters more from a parent than from software: process and effort, never a
  fixed trait. Nothing in either pool says clever, smart or talented, and
  nothing mentions a grade — `tools/test_notewords.js` asserts both by regex,
  so a later addition cannot quietly break it.
- **The pools are IDENTITY, like the companion rosters** — Sedona's is drier
  ("This note took me twenty minutes. Enjoy it."), River's warmer and plainer
  ("The dog fell asleep on your bed again."). Do not sync them. The picker,
  the CSS and the test are engine and are byte-identical.

> ⚠️ **Measuring the lines on the real note caught one in each app that ran to
> FOUR handwritten rows** — nothing overflowed, so it would have shipped
> looking fine in code and like a wall on her phone. It renders at 30px in
> Caveat on a ~330px card, which is about 20 characters a line, so a 63-
> character note is four rows. Both were tightened and the test now pins
> **three rows maximum, measured on the rendered note** rather than by
> counting characters.

> ⚠️ **The first build's suggestion vanished the instant it was chosen, and
> the test is the only reason that is not live.** The click handler set
> `pnta.value` and then called `render()` — which rebuilds the textarea from
> the RECORD, so the suggestion was thrown away in the same tick it was
> picked, and tapping appeared to do nothing at all. The draft now lives on
> `ctx._noteDraft`, which the textarea initialises from and his own typing
> keeps in sync, and Post deletes. **A value set on a node that a re-render
> owns does not survive the re-render** — the same altitude mistake as
> reading a screen's state off the DOM.

### The rivals have to be the question's own (v187 / Wayfinder v167, both apps)

Chris, relaying a played session: *"the pair session was great but the answers
still seemed clear. One question had objects in order where there was only one
obvious match. A decoy would be good in that instance."* A screenshot of the
real board named the bug exactly, and v186's decoys were the cause.

**The reported question is the cleanest possible example.** *"Which list puts
these in order from LOWEST energy to HIGHEST energy?"* — answer, *"A steel
nail, milk in a glass, the air in the room."* It was the only comma-list of
objects among seven sentences and single words, so it could be matched **on
shape**, without knowing that a solid holds less energy than a gas. Meanwhile
the two decoys ("How much stuff the flour is made of", "No — each grain is
still a solid with its own shape") came from unrelated questions and competed
with nothing.

**v186 drew decoys from OTHER questions' right answers. They now come from each
prompt's OWN wrong options — one per prompt, so five prompts deal ten tiles.**
A question's authored distractors are already the same part of speech, the same
register, the same length band and — the half that matters here — the same
SHAPE: the rivals for a list answer are other orderings of the same list. So
one change kills the shape tell, the length tell and the elimination tell
together, and turns every pairing into the question the quiz actually asks:

| answer | its rival on the board |
|---|---|
| A steel nail, milk in a glass, the air in the room | The air in the room, milk in a glass, a steel nail |
| Their volume | Their mass |
| Liquid | Solid |
| The particles in both are moving at the same average speed | The bath and the cup contain the same number of particles |

- **The rival closest in LENGTH to the real answer is the one chosen**, since
  length is the tell that survives every other fix.
- **A prompt whose every wrong option is already on the board contributes
  none** — as another prompt's answer, or as an earlier rival — rather than
  duplicating a tile. It is still covered by the other four prompts' rivals.
- `PAIR_DECOYS` is gone: "one per prompt" is the rule, not a number to tune.

> ⚠️ **Doubling the tiles broke something I then had to fix: the board is
> taller than the phone, so a selected question scrolled out of sight while she
> hunted for its answer** — which is how a matching game turns into a memory
> game by accident. A sticky `.pairsel` bar carries the selection at the top of
> the viewport with a 44px ✕ to clear it. Caused by this change, so fixed with
> it rather than left to be reported.

> ⚠️ **The bar's eyebrow measured 4.14:1, and the giveaway was that all six
> accents failed at exactly the same ratio.** `#screen` overrides `--ac` with
> the SUBJECT's colour on any subject screen, so that was the science green on
> Wayfinder's River sky, not her accent — which is why the accent made no
> difference. It is `--muted` now and the 1.5px `--ac` border carries the
> accent, the same resolution the Growth Zone chip reached in v144. 5.59:1
> worst case across 480 samples in both apps.

`tools/test_pairup.js` pins the RULE rather than the tile count: every prompt
has a rival drawn from its own wrong options, no answer stands alone on length,
no tile is printed twice, and the selection survives a scroll. **Verified by
reverting `pickPairs` to v186's decoys and watching it fail** — `rivalled: 0`
of 5 — because a guard that passes on the bug it was written for is not a
guard.

### Pair up — matching that counts (v186 / Wayfinder v166, both apps)

Chris: *"Can we create a sorting game for the girls where it counts? Basically
a fun way to do matching."* Prototyped first as a standalone Artifact, then
built after he picked all three levels of counting: XP, progress toward
finishing the lesson, and misses landing in the Growth Zone.

**The reason matching could not count before is structural, and naming it is
what produced the design.** Swipe sort's items are `{t, k, why}` — **no id** —
so a sort item can carry no tally and can never become a `miss`; hence the
standing rule *"the quiz owns the ladder."* Match (removed in v154 as "not
very helpful") paired terms with definitions off the CARDS, which have no
tally either — that is precisely why it wasn't helpful. **A question already
has an id.** So Pair Up deals the lesson's own questions: the prompt on the
left, its correct option on the right, and pairing one correctly is simply
answering it. Zero new content, zero new record types, and it worked on every
shipped unit in both libraries the moment it existed.

**`creditAnswer()` is the whole point of the change.** The two writes that
turn an answer into progress — the `qstat` tally and the Growth Zone `miss` —
were extracted out of `answer()` into one function that Pair Up also calls.
One crediting path, so the game and the quiz can never drift; the same "one
function, one truth" correction the Recent-sessions label fix already learned.
`answer()` keeps only what is genuinely quiz-only: the speed bonus, the pace
measurement, the `items[]` drill-down, the guide's saved place, and
`finishQuiz`'s ladder settling. Verified against the old code hunk that the
rescue-variant and review-round guards are preserved exactly — a rescue
variant still writes no new miss and still returns before `saveRound`.

- **Always `plain:true`.** Pair Up is untimed, so every sighting genuinely
  finishes the lesson — the same call the Jeopardy board makes, and the
  reason the door can honestly say it counts.
- **Decoys, or the last pair is free.** A board deals `PAIR_ROUND` (5)
  prompts and `PAIR_ROUND + PAIR_DECOYS` (7) answer tiles, the two extras
  drawn from questions NOT on the board. Without them the pool shrinks as she
  goes and the final prompt has exactly one candidate left — she would be
  credited a right answer for having nothing else to tap.
- **The pool dedupes by answer text, and that is load-bearing rather than
  tidiness.** Two prompts whose correct answers read identically would put
  two identical tiles on the right and the pairing would be genuinely
  ambiguous — she could be marked wrong for tapping a tile that says the
  right thing. `order`/`slider`/`spell` are excluded for the Jeopardy
  board's own reason: their answer is not a single option you can put on a
  tile.
- **One miss per prompt per board.** A second wrong guess at the same
  question would reset a box she has not been re-tested on. And pairing it
  correctly *afterwards* deliberately credits nothing — crediting there would
  undo the miss she just made, seconds later, which is massed practice
  wearing a spaced-retrieval badge (the rescue round's own rule).
- **`pickPairs()` mirrors `pickRound()`'s ranking** — Growth-Zone-owed last,
  then least-attempted, then longest-unseen — a deliberate sibling function
  like `pickLadder`, rather than widening `pickRound`'s signature.
- **One `mode:'pair'` log updated in place** as pairs land, so leaving early
  keeps what she earned (Sort's and the ladder's rule). The completion bonus
  is scaled to the board so five pairs cannot out-earn a five-question round.

> ⚠️ **`opacity` is not a way to de-emphasise text, and the probe is what
> said so.** A paired tile was first dimmed with `opacity:.55`; composited
> properly its text measured **3.61:1** and its "PAIRED" mark **2.54:1** in
> light mode — a tile she still needs to read, to know what she has already
> matched. It is `color:var(--muted)` on a faint `--good` tint now, with the
> mark at full strength. `tools/contrast_pairup.js` models the opacity fade
> toward the page rather than ignoring it, which is the only reason this was
> visible at all. Worst case after the fix: 5.34:1 here, 5.63:1 in
> Wayfinder, across 288/360 accent × sky × theme samples.

> ⚠️ **The verdict was rendering somewhere she could not see it.** The board
> is taller than the phone, so pairing a tile near the bottom put the
> explanation at the top of the page — found by playing a board, not by
> reading the code. It scrolls into view now, on a NEW note only (every
> re-render would otherwise yank the page), behind the same
> `prefers-reduced-motion` gate as the shelf's opened card. Every note goes
> through one `pairSay()` setter so a later call site cannot forget the flag
> and quietly lose the scroll.

`tools/test_pairup.js` (same file in both repos, bar its default port) is
mostly about what lands in `DATA.records`, because the crediting IS the
feature: the door's gate, the deal and its orphan decoys, a right pairing
writing a real qstat with `plain` incremented and no miss, a wrong one
landing at box 0 due tomorrow, the no-double-record guard, recovering a
missed pair without undoing the miss, the scaled bonus in one log, and — the
assertion that says why this exists rather than Match — `quizProgress()`
counting those questions as met afterwards. It also asserts **every subject
in the library has at least one board**, since the claim the game makes is
that it needs no content authored for it.

### Topic 3 — Polynomial Functions, all seven lessons (v185)

Chris: *"I've updated Sedona's math section. Can we organize the topic 3 folder
into the appropriate lessons and build out great study material for her?"* Her
Drive "Topic 3" folder holds the student-edition pages plus a Mathematical
Literacy and Vocabulary sheet and answer key per lesson. Shipped as
`alg-topic3-01.json` … `-07.json`, 10–14 cards and **20 questions each** (7/7/6
across recall / apply / analyze), shelving onto a new `Topic 3` spine the same
way Topic 2 does — no `order` anywhere, so they sort 3-1 through 3-7 on title
alone.

| id | title |
|---|---|
| `unit-alg-t3-01` | `Topic 3 · 3-1 Graphing Polynomial Functions` |
| `unit-alg-t3-02` | `Topic 3 · 3-2 Adding, Subtracting, and Multiplying Polynomials` |
| `unit-alg-t3-03` | `Topic 3 · 3-3 Polynomial Identities` |
| `unit-alg-t3-04` | `Topic 3 · 3-4 Dividing Polynomials` |
| `unit-alg-t3-05` | `Topic 3 · 3-5 Zeros of Polynomial Functions` |
| `unit-alg-t3-06` | `Topic 3 · 3-6 Theorems About Roots of Polynomial Equations` |
| `unit-alg-t3-07` | `Topic 3 · 3-7 Transformations of Polynomial Functions` |

- **The lesson titles came from the school's own Mathematical Literacy sheets,
  not from the standard enVision sequence.** Guessing them from the topic number
  would have been easy and would have looked right; they were read off the
  sheets instead.
- **Every expansion, division, root and end behaviour is computed with sympy
  inside the builder and asserted before it can reach a question** — `ck()`
  expands both sides and compares, `deg()`/`lead()`/`end()` derive end behaviour
  rather than my eye asserting it, and `divmod_()` does every polynomial
  division. Nothing was worked by hand, and none of the sources' own numbers are
  reused: the textbook examples were read to calibrate difficulty and style
  only, per the standalone rule.
- **A real misprint on her 3-3 vocabulary sheet**, confirmed by rendering the
  PDF rather than trusting Drive's OCR: the "Square of a Sum" answer is printed
  `20x² + 40xy + 25y²` where (4x + 5y)² is `16x² + 40xy + 25y²`. The other three
  items on that sheet check out exactly. The builder asserts both the right
  answer and the fact that the printed one is wrong, so the misprint cannot be
  re-introduced by a later edit.
> ⚠️ **3-6's material WAS in the folder; I searched for the wrong filename and
> then said it was absent.** Every other lesson has an `aga_24_a2_03NN_se.pdf`,
> and 3-6 genuinely has no such file — so a `title contains '0306'` search came
> back empty and the first build shipped from the vocabulary sheet alone, with a
> `parentNote` saying the pages "were not uploaded". Chris: *"Lesson 3.6 is
> marked differently. it has '3-6 HW' in the title and there are two of them."*
> Both were sitting there as **`Lesson+3-6+HW.pdf`** and
> **`Lesson+3-6+HW+2,+33-38.pdf`**. This is the v142 `Equations.docx` lesson
> repeating almost word for word: **an empty search is not evidence of absence.**
> Say "I did not find it", name the pattern searched, and ask — the cost of
> asking is one sentence and the cost of not asking was a unit missing a quarter
> of its lesson. Both PDFs are scans with no text layer; `pypdfium2` read them.

**Reading the real homework changed the unit substantially.** Scope inferred
from a vocabulary sheet was right about the theorems and wrong about the
balance — roughly a quarter of the homework is **application word problems**
(a closet at 220 ft³, a fireproof safe at 540 in³ as a four-part task, a fish
tank at 176 ft³, a cost function at $1,706) where a volume or total is given
and the dimensions have to come back out of a polynomial. The first build had
**zero** of them. 3-6 went from 10 cards / 20 questions to **13 / 24**:

- Three cards and three questions on the application pattern, covering the two
  steps most often dropped: **substituting x back to get the dimensions rather
  than stopping at x**, and **discarding the roots a length cannot be** — the
  latter settled by the leftover quadratic's discriminant, so the two rejected
  roots never have to be computed at all.
- **The candidate-list question was rewritten because its leading coefficient
  was 1.** Her homework lists candidates for polynomials with leading
  coefficients of 2, 4 and 8, where the candidates are genuinely fractions; a
  leading coefficient of 1 makes every candidate a whole number and hides the
  entire difficulty. It now uses `2x³ − 5x² − x + 6`, and the builder asserts
  that **³⁄₂ really is one of its roots** — so "I only wrote the whole numbers"
  is not a tidy-looking mistake there, it loses a root outright.
- A quadratic-form quartic (`x⁴ + 5x² − 36`) whose factor `x² + 9` contributes
  a complex pair, since the homework's own Q27/Q28 are exactly this shape.
- Fresh numbers throughout, per the standalone rule — none of the source's
  220 / 540 / 176 / 1,706 appears. Every one verified with sympy, **including
  that no distractor triple also multiplies to the stated volume**, which is
  the specific way a dimensions question can quietly have two right answers.

> ⚠️ **`renderGraph()` had no polynomial curve type at all, which is why this
> needed an engine change before any content could be authored around it.** Its
> series types were `line`, `abs`, `pts` and a **vertex-form** parabola — fine
> for Topic 2, useless for a cubic or a quartic, which is the entire visual
> vocabulary of Topic 3. The new **`poly`** type takes coefficients
> highest-degree first, exactly the way standard form is written (`c:[1,0,-4,0]`
> is x³ − 4x), and evaluates by Horner's method. It samples at **160 points, not
> the parabola's 60**: a cubic or quartic can turn twice inside one window, and
> at 60 the turning points visibly flatten — which is the one feature a
> polynomial graph exists to show. Verified by rendering one and looking at it,
> not by trusting the vertex count. `GRAPH`'s enum and a `c` array joined
> `UNIT_SCHEMA` so generated units can use it too.

**The length-bias sweep was the other half of the work, and it caught a real
one of mine.** `check_content.py` flagged 3-2's q18 at **4000% — the worst in
either library**: the answer was a 41-character sentence ("It has no degree,
because the result is 0") against `2`, `5` and `0`. She could pick it without
reading the question. Ten more Topic 3 questions sat between 30% and 100%. All
eleven were fixed by **giving the distractors real substance, not by trimming
the answer into something vaguer** — and two of them got better as questions
in the process:

- 3-3's "Which statement is a polynomial identity?" offered one identity against
  three obvious equations (`x² = 16`). Its three wrong options are now
  *conditional equations dressed as identities* — a factored cubic, a
  two-variable `a² + 2ab + b² = 4ab`, a completed square — so eliminating means
  testing values rather than spotting the odd shape out. All four verified with
  sympy.
- 3-6's q8 had a **real content error**, found only because the length check
  sent me to read it. Its explanation said the fourth root of a degree-4 real
  polynomial with roots 1 + i and 3 "is not constrained by the conjugate rule at
  all." It is: a lone non-real root would demand a partner and there is no fifth
  slot, so that root **must be real**. The question, its options, its steps and
  its explanation were rewritten around that. It also carried a leftover
  `Q[-1]['opts'] = …` override patch stacked on top of the original `q()` call,
  with a half-finished step string in it — collapsed back into one correct call.

Worst remaining Topic 3 warning is 27%, inside the library's accepted band, and
the checker reports zero errors.

> ⚠️ **`renderGraph` draws a series as a `<polyline points=…>`, never a
> `<path d=…>`.** The only `<path>` elements in the SVG are the two axis
> arrowheads. My first graph probe counted path commands, got 2 on a perfectly
> good curve, and looked exactly like a rendering bug. It counts polyline
> vertices and their vertical extent now — a curve that is drawn but flat is
> still a failure.

> ⚠️ **A back-reference regex of `/\bthe same\b/` is too blunt and fails a good
> question.** It flagged 3-7's *"…whether a polynomial's two ends point the same
> way"*, where "the same" means "as each other" inside its own stem. The
> documented failure is a stem that OPENS on a neighbour's scenario — "The same
> student…", "That same stone…" — so the check is anchored to the start of the
> stem, plus `that same` anywhere. Pin the rule, not a phrase that happens to
> contain its words.

`tools/test_alg_topic3.js` (23 assertions): the classId (the v136 orphan trap),
the numbered form on every lesson and the shelf ascending 3-1..3-7 with no
`order` set, **Topics 1 and 2 seeded alongside** so "its own shelf" is a claim
about coexistence rather than about an empty subject screen, answers spread
across all four slots (the v181 `_balance` bug, pinned), no back-references and
no positional references, a `poly` graph rendering a real curve with real
vertical extent, every deck walking to the end, and a full quiz round on all
seven with the `algeo` Sheet reachable from inside it. Question counts are
asserted as a **minimum of 18, never an exact number** — a unit should be free
to grow when her work shows a gap (the Wayfinder v165 lesson), which is exactly
what 3-6 then did. Seven more assertions pin 3-6's homework coverage **by its
teaching rather than by question id**, which would not survive a renumber: the
P(x) = 0 set-up, the dimensions-not-x answer, the discriminant rejection, the
quadratic-form quartic, a fractional candidate list, the application card, and
the `parentNote` naming the HW sheets rather than a missing file.

> ⚠️ **`parentNote` is a `{text, from}` provenance object, not a string** — as
> are `summary`, `why` and `nextUp`. A bare regex against it stringifies to
> `"[object Object]"` and can only ever be false, which reads as missing content
> when the content is fine. My first version of that assertion failed for
> exactly this reason; the note was correct all along.

> The suite's own noise, recorded so it is not re-diagnosed: `test_bulkapprove.js`
> failed once in a batch run and passed standalone, because a `sed -i` version
> bump rewrote `index.html` underneath the running suite. **Do not edit the app
> while the suite is running against it.** Re-run clean, 52 of 58 files pass, and
> the other six are exactly the five v178 documented as stale plus
> `test_analogy.js`, the JSON probe v184 recorded. `test_swflow.js` still needs
> its second argv (`node tools/test_swflow.js <port> .`).

### The Junior Thespians, on the Tuesdays they actually meet (v184)

Chris forwarded the sponsor's meeting email and asked to put it on Sedona's
calendar and her app. The club **already existed** in `CLUBS` as
`jrthespian` — invite-only, no time, no cadence — so it was listed and
starrable but could never land on a day. It now carries `time:'3:50–4:30'`
and the twelve real dates.

**This is the v131 `dates` case, and the email itself is why.** The same note
says "every other Tuesday" and then lists dates that are not every other
Tuesday: five of the eleven gaps are 21 days and the winter one is 35. The
printed list wins outright; the two dates it names as NOT meeting — Oct 6
(Fall Break) and Feb 23 (Upper School tech week) — are simply absent from the
array, never encoded as rules of their own. `CAL.closed` independently agrees
on Oct 6, the same two-sources-agree confirmation ASL Club got on Presidents
Day. All twelve were verified to be Tuesdays and to miss every school closure
before they shipped.

> ⚠️ **The "N of yours are placed" count on the clubs screen tested the
> CADENCE, not placement.** `c.time && /^(weekly|bi-weekly)/.test(c.freq) &&
> clubFirstDate(c)` — which is not what `clubMeetsOn()` does, since that reads
> `dates` first and ignores `freq`/`first` entirely. A club whose only schedule
> is a real date list would have been reported as unplaced while its meetings
> were already rendering on her Study line-up. ASL Club masked this for fifty
> versions by keeping its superseded `freq`/`first` on the record. The
> predicate now accepts `dates`, and `test_clubs.js`'s own copy of it was
> aligned so the two cannot drift again.

- **`freq:'bi-weekly'` and `first:'Sept 29'` stay on the record**, per the ASL
  precedent: they are the sponsor's own framing and they feed the row's caption
  text. Placement never reads them. The caption therefore says "bi-weekly" on a
  club whose gaps are not all fourteen days — known, and left, because it is
  how the sponsor describes it and the dates carry the truth.
- **The teacher's name is not in the club, the desc or anywhere else in this
  repo**, same rule as `STUDENT_HOURS`, `TUTORING` and the History corrections.
  `tools/test_jrthespian.js` sweeps the shipped record for it directly.
- **Nothing places until she taps "I am signed up for this."** `clubState` is a
  stored `clubpicks` record, not code — a star is a wish and only registering
  is a claim about her afternoon — so the twelve dates are inert until that tap.

**On her real calendar, two things worth knowing.** Tae Kwon Do starts 4:35
every Tuesday and the club's pick-up deadline is 4:40, so every one of the
twelve is a tight hand-off — flagged in the event rather than booked over, the
same call the History corrections made. And a **`Jr. Thespian Society` entry
already existed** on her calendar from 8/31, recurring on
`FREQ=MONTHLY;BYDAY=2TU,4TU`: measured against the real list, that rule invents
**nine** meetings that do not happen (Feb 23 among them, and Dec 22 inside
Winter Break) and misses three that do. It was left in place and raised rather
than deleted — it is someone else's entry.

> Two more harness artifacts turned up running the full suite and are recorded
> here so they are not re-diagnosed as regressions: **`test_analogy.js` is a
> JSON-printing probe with no pass/fail line**, exactly like `test_lib.js` and
> `test_redraw.js`, so a sweep that greps for "ALL PASS" scores it as a
> failure; and **`test_swflow.js` takes the repo directory as a SECOND argv**
> (`node tools/test_swflow.js <port> .`) and dies on `undefined/sw.js` without
> it. Given both arguments it passes and restores `sw.js` correctly. Fifty-one
> of the suite's fifty-seven files pass; the other five are the stale ones v178
> already documented.

`tools/test_jrthespian.js`: all twelve honoured and every one a Tuesday, none
on a closed day, the two named skips absent, the two dates a pure bi-weekly
would have invented absent, nothing before the first meeting, the row reaching
her Study line-up with its time only once registered, an off-week Tuesday
empty, the placed-count fix, and the privacy sweep.

### The test-correction session, and the History hours that were missing (v183)

Chris forwarded a teacher's note about Sedona's US History Unit One exam,
offering test corrections at student hours **Tuesday 3:40–4:30**. *"Let's make
this an official part of her calendar for next week. And add it to Sedona's
calendar and the family calendar."* (The note's specifics — her mark and the
mark corrections earn — are deliberately not repeated here; see the rule below,
which this paragraph broke on its first draft and which the sweep caught.)

**The note contained two separate facts and they belong in different places.**

- **`STUDENT_HOURS` had no `history` row at all** — the planner this file was
  built from never listed one, and nobody noticed until a teacher's note
  supplied the times. That is a standing, **class-wide** fact, so it goes in
  code like every other row: Tuesdays, 3:40–4:30. Today's "Extra help today"
  card now names History on a Tuesday, and `nextHoursBefore()` can offer it
  ahead of a History test. This is the permanent half and it outlives next week.
- **The dated appointment** is one `CAL.events` entry on 2026-09-15,
  `kind:'note'`, `classId:'history'` (so the Coming up row wears History's gold
  and taps through to the subject).

> ⚠️ **Her mark is nowhere in either one, and that is the rule, not a
> nicety.** This repo is public. The event names the appointment and the task
> — "Bring your Unit 1 exam and work the corrections with your teacher" — and
> never her mark or the threshold. It is the same line `TUTORING`
> already draws: the commitment may live in code, the private detail behind it
> may not. `tools/test_histcorr.js` asserts the absence directly, sweeping the
> shipped event and hours data for a grade, a threshold or the word "score".
>
> The standing CLAUDE.md rule — *"Per-class tests stay as `assess` records —
> those are hers, and only she and a parent know them"* — still holds for the
> EXAM itself. The exam and its score are Chris's to enter in the parent view,
> where they reach `gradesBySubject` and the study plan privately through the
> Gist. Only the appointment is in code.

**A real conflict turned up by reading her actual calendar rather than trusting
the time on the note: Yellow Belt Tae Kwon Do starts 4:35 the same afternoon**,
five minutes after corrections end. Flagged to Chris rather than silently
booked over; the event says so on both calendars.

Both Google Calendar events were created — hers and the family's. Worth knowing
for next time: **the first attempt at hers was refused by the auto-mode
classifier for "Excess Sensitive Detail"** (a minor's grade in a description).
The fix was to strip the detail, which is what the guard is for — the family
copy, written for the parents, keeps the teacher's own wording.

> `tools/test_bulkapprove.js` (same file, both apps) had a **weekend time-bomb**:
> it swept every paced release date for "is a school day", including `rel[0]`,
> which is deliberately TODAY whatever the pace ("he is approving it now"). It
> passed Monday to Friday and failed every Saturday and Sunday — found by
> running it on a Sunday. It now exempts `rel[0]` and pins the rule instead of
> the calendar, the same correction `test_suggest.js` needed in Wayfinder v160.

### Kinematics 2 — vectors, components and projectiles (v181)

Chris: *"the folders are updated for sedona and river for new material to be
created."* Her Physics 8 folder had two new files — **"Kinematics 2
Objectives.pdf"** (the teacher's own objective list) and
**"Textbook 2D Kinematics.pdf"** (chapter 7). The objectives split cleanly in
half, so the unit does too: `phys-k2-vectors.json` (`unit-phys-k2-vectors`,
14 cards / 16 questions) and `phys-k2-projectiles.json`
(`unit-phys-k2-projectiles`, 16 cards / 17 questions).

**A new shelf, `Kinematics 2`, and both parts carry the numbered form.**
Kinematics 1 already holds four parts and this is a new unit of study with its
own objective sheet, not a fifth part of that one. The numbering is structural,
straight from v180's Biology lesson: `"Projectile Motion"` title-sorts AHEAD of
`"Vectors and Components"`, which is backwards for how the class meets them, so
`2-1` / `2-2` fixes the order by construction rather than by luck. Kinematics 1
keeps its unnumbered titles — **mixing the two forms inside ONE shelf is the
bug; two shelves may differ.**

- **Every number was computed with sympy inside the builder and asserted before
  it could be written into a question**, g = 9.80 m/s² throughout (matching the
  textbook and the existing Equations of Motion unit). This caught two real
  slips at build time: 50 cos 28° is 44.1, not the 44.2 I had drafted, and the
  landing speed off the 20 m cliff is 23.2 m/s, not 23.1. Neither would have
  looked wrong on the page.
- **None of the chapter's own worked examples is reused** — not the 15 m/s stone
  off a 44 m cliff, not the 4.47 m/s ball at 66°, not the 27 m/s football. They
  were read to calibrate difficulty and nothing else, per the standalone rule.
- **The three errors that actually cost marks each get deliberate airtime**:
  using the time to the TOP of the arc where the full hang time is needed (it
  halves the range, and 20.1 m is offered as a real wrong option against the
  correct 40.2 m); applying ½at² horizontally, where there is no acceleration
  to put in it; and reading "vertical velocity is zero at the top" as "the
  projectile stops at the top". 2-1's equivalents are the radian-mode
  calculator (cos 60° = 0.5 is the one-second test, and a radian-mode answer is
  a plausible number rather than an obviously wrong one) and an unknown side
  sitting in a denominator, which needs dividing rather than multiplying.
- **The 45° crossover is taught as a checking habit, not a fact** — above it the
  vertical component wins, below it the horizontal — because it catches a
  swapped sine and cosine without a calculator, which is the single commonest
  error in the topic. One question is built entirely around using it that way.
- **Ignoring air resistance is named as a simplification rather than a fact**,
  true enough for a dense compact object and wildly untrue for a golf ball, so
  the assumption is visible instead of hidden.

> ⚠️ **`build()` in THIS repo never called `_balance()`, and the first unit
> through it shipped all-answer-A.** v142 ported the function across from
> Wayfinder and the note in this file says so — but only the definition
> travelled, not the call, which Wayfinder's copy has always had. So the exact
> v167 bug was still live in the builder, and `check_content.py`'s own skew
> warning caught it the moment a new unit was built: 16 of 16 in slot A, on
> both files. **Scanned the whole library before fixing: every shipped unit is
> still fine**, because v167's rotation held and nothing else has been built
> through `build()` since. The call is now in `build()` with a comment naming
> what happened. Porting a function is not porting a feature — check the call
> site too.

`tools/builders/unit_common.py` also picked up Wayfinder's `REPO`-relative
output path (it had a hardcoded `/home/user/<app>/` that silently writes
nowhere useful on any other machine) and its `order_` parameter. Both additive.

`check_content.py` caught one real standalone violation of mine as well — a stem
opening "That same stone…", which restates all its own facts but still breaks the
rule, and was reworded. `tools/test_k2.js` covers both units: the classId (the
v136 orphan trap), the two-part shelf in teaching order with Kinematics 1
untouched, answers spread across all four slots (the `_balance` bug, pinned so it
cannot come back), no back-references and no positional references, a full round
with the physics Sheet reachable from inside it, the flashcard deck, the
`kind:'order'` ranking, and each named trap asserted by its teaching.

### The Biology shelf, numbered (v180, THIS APP ONLY)

Chris, on the v179 warning block's own proposal: *"let's do it. it makes sense
for now. we may change this later since we're still learning the way the
teacher organizes information."* So the numbered form River's maths shelves
already prove is now on every Biology lesson, and the shelf's order is
structural rather than lucky:

| id | title |
|---|---|
| `unit-bio-u1` | `Biology 8 · Unit 1-1: Experimental Design` |
| `unit-bio-u1b` | `Biology 8 · Unit 1-2: Data Analysis and Graphing` |
| `unit-bio-u2` | `Biology 8 · Unit 2-1: Biomolecules` |
| `unit-bio-u3` | `Biology 8 · Unit 2-2: Enzymes` |
| `unit-bio-u3c` | `Biology 8 · Unit 3-1: Cells and Cell Structures` |

The two `order:1` study guides (Test 1 Study Guide, Unit 1 Quiz Review) trail
them unchanged — `order` is a whole-shelf bucket and that is exactly what it is
for here.

- **This fixes a live inversion, not a hypothetical one.** The Unit 1 pair has
  read *Part 2, then Part 1* since the day it shipped — `"Unit 1 Part 2: Data
  Analysis…"` sorts above `"Unit 1: Experimental Design"` because a space beats
  a colon. v179 declined to add a second one; this removes the first.
- **Every lesson had to be renumbered, not just the ambiguous ones.** Verified
  live rather than assumed: a bare `"Unit 3: Cells…"` sorts BELOW a later
  `"Unit 3-2: …"` (a hyphen beats a colon), so leaving any lesson on the bare
  form just moves the inversion somewhere else. Mixing the two forms is the
  bug; the form has to be uniform across the shelf. `numeric:true` handles the
  far edge too — `Unit 10-1` correctly sorts after `Unit 3-2`.
- **Retitled, never re-minted** — all five keep their ids, so her qstats and
  any Growth Zone misses stay attached. Same rule `unit-sgt1`, `unit-a2r1` and
  Wayfinder's `unit-m11` follow.
- **The re-approval cost is the whole cost, and Chris took it knowingly.** A
  title is a `unitDelta` meta field, so each of the five re-drafts once and the
  queue labels them updates to units he already approved, not strangers. `libv`
  bumped and `updatedAt` stamped three hours back on every file, per the
  approval-race rule.
- **The numbering is provisional and this file should say so**: it is our best
  read of how the teacher groups the material (Unit 1 = experimental design and
  graphing, Unit 2 = biomolecules and enzymes, Unit 3 = cells), settled by
  Chris for enzymes and inferred for the rest from the Drive folder names and
  the decks' own title slides. If the teacher's own numbering turns out to
  differ, retitle again — the ids are what must not move.

> `tools/test_enzymes.js` now asserts the WHOLE shelf ascends by unit then
> part, not that Enzymes sits directly after Biomolecules. A pairwise check is
> exactly what let the Unit 1 inversion live undetected through fifty
> versions: it can only ever see the pair it was written about. It also
> asserts every lesson carries the numbered form, since one bare title is all
> it takes to reintroduce this.

### Enzymes is Unit 2 (v179, THIS APP ONLY)

Chris, settling the v176 flag: *"enzymes was part of unit 2."* So the inferred
"Unit 3" on the Enzymes unit was wrong, and the Cells unit — numbered from the
teacher's own deck — is the real Unit 3.

**Retitled, never re-minted.** `unit-bio-u3` keeps its id, so her question
tallies and any Growth Zone misses stay attached; only the name on the shelf
moved. Same rule `unit-sgt1`, `unit-a2r1` and Wayfinder's `unit-m11` already
follow. The file was renamed `bio-unit-3-enzymes.json` →
`bio-unit-2b-enzymes.json` (matching `bio-unit-1b.json`) so the repo does not
carry a filename that contradicts its own content; nothing references a content
file by name except `CONTENT_LIBRARY` and two tests, all updated. The Cells
`parentNote` lost the paragraph asking Chris to confirm this — a note that
tells him to go settle something already settled is worse than no note.

> ⚠️ **Superseded by v180 below — every Biology lesson now carries the
> numbered form (`Unit 2-2: Enzymes`), which is the structural fix this block
> raised and Chris then approved. The reasoning is kept because it is why the
> numbering exists.**
>
> ⚠️ **It was titled `Unit 2: Enzymes`, NOT `Unit 2 Part 2: Enzymes`, and the
> reason is a real ordering bug.** `shelvesFor()` sorts a book by title alone
> (after `own` and `order`), and a space sorts before a colon — so
> `"Unit N Part 2: …"` lands **above** its own `"Unit N: …"`. That inversion is
> live right now on the Unit 1 pair, which has read *Part 2, then Part 1* since
> the day it shipped: "Unit 1 Part 2: Data Analysis and Graphing" sorts before
> "Unit 1: Experimental Design". Naming Enzymes the same way would have added a
> second one, so it did not.
>
> **`order` is not the fix**, per the Wayfinder v102 warning: it is a
> whole-shelf key, so `order:1` would bucket Enzymes behind *every* order-0
> lesson — after Unit 3 Cells, and alongside the study guides.
>
> `Unit 2: Enzymes` sorts correctly **because B < E**, which is luck, not
> structure: a future `Unit 2: Acids` would jump to the front of its own unit.
> The structural fix is the numbered form River's maths shelves already prove
> (`Topic 3 · 3-1 …`, `3-2 …`, which `numeric:true` orders correctly) — here
> that would mean `Unit 2-1: Biomolecules` / `Unit 2-2: Enzymes` and the same
> for Unit 1, at the cost of re-drafting three units Chris has already
> approved. Not done unasked; raised instead — and Chris asked for it one
> version later, so v180 below is that change. `tools/test_enzymes.js` pins the
> id, the title and the position directly after Biomolecules, so the inversion
> cannot come back silently on THIS pair.

`libv` bumped and `updatedAt` stamped in the past on both files, per the
approval-race rule — a title is a `unitDelta` meta field, so both re-draft once
and the queue labels them updates rather than strangers. A `parentNote`-only
edit (Cells) is deliberately NOT a `unitDelta` field: `chg` mode hides the
unit-level blocks as "what was already read", so flagging it would hide the one
thing that changed. It re-drafts and shows in full, which is correct.

> `tools/test_cells.js` had pinned `libv === 1` exactly. Every honest content
> edit bumps `libv`, so that assertion fails on the next fix by construction —
> it asserts the field is PRESENT now. Pin what a change must preserve, never
> the version number that is supposed to move.

### The review pass (v178 / Wayfinder v158, both apps)

Chris: "let's run a full debug and app review." Every test in both repos
(51 here, 42 in Wayfinder), every contrast probe, the content checker, a
static sweep (parse, duplicate declarations, version lock-step, service-
worker shell, `CONTENT_LIBRARY` vs `content/`, forbidden patterns), a
runtime sweep that opens all 31 screens on a seeded app and collects thrown
and console errors (zero in both), and a screenshot pass over the main
tabs in both themes. Two real bugs, one flaky test, and some harness rot.

**The week ledger's study rows were invisible in light mode — both apps,
since v108 / v125.** A study row carried the class `subj` to wear its
subject colour — but `.subj` is the painted-tile treatment: `color:#fff`
and a dark bottom scrim drawn by `::after`. On the light card the subject
name rendered white on near-white, under a grey band. Dark mode masked it
completely (white on a dark scrim reads fine), which is why fifty versions
of screenshots never showed it and the v108 measurement — which read the
day label's colour, not the row's — passed. The modifier is **`ofsubj`**
now, in the JS and all three CSS selectors, so it can never match the tile
rules; `tools/test_ledger.js` (same file, both apps) measures the
light-mode row itself: no `::after`, the name in the text token, both the
name and the day label at 4.5:1+ against the card.

> ⚠️ **Never reuse `subj` as a modifier on anything that is not a painted
> tile.** `.subj`, `.subj::after` and `.subj > *` are bare class selectors
> and apply to any element carrying the class, whatever else it is.
> `subj-a`, `subjline`, `subjtag` and `subjdot` are all safe precisely
> because they are different tokens.

**`Sync.save()` could blind-overwrite the remote.** The pull was wrapped in
a swallowing `try/catch`, so a failed GET — a rate limit, a flaky
connection on the way in, a failed raw fetch of a truncated file — fell
through to a PATCH of the LOCAL copy over the remote: exactly the overwrite
the merge exists to prevent, and silent. It now propagates: a failed pull
means no write. `syncSoon` already retries on the next write and the manual
Push already says "Sync failed", so nothing user-facing changes except that
the other device's work survives. `tools/test_syncsave.js` (same file, both
apps) mocks `fetch`: a 403 on GET → `save()` throws and no PATCH is sent;
a good GET → the newer remote record wins the merge and the PATCH follows.

**`test_numberline.js` flaked one run in three.** It drags to
`ans + 3×tol` = 0.425 on a line whose `step` is 0.01, so the control snaps
her value to 0.43 and the assertion compared 0.43 against 0.425 — only
when `pickRound` happened to serve that question first. The target is now
snapped through the app's own `sliderDec()`. Test bug; the slider is fine.

**Harness rot, cleaned up rather than worked around**: `tools/test_hours.js`
in THIS repo was Wayfinder's schedule test (Mondays/Tuesdays/Thursdays
hours) — it can only fail here and `test_hours_aa.js` is the real one, so
it is gone. Five tests hardcoded `localhost:8130/8131` from an older
harness and now take the port from `argv` like every other test.
**Still stale and left alone, documented so nobody re-diagnoses them**:
`test_runway.js` and `test_newsletter.js` (both apps) query a `.runway`
class the brief rework removed and crash before their first assertion;
`test_guide.js`'s resume check (`order[0]` on a round the v117 resume
restores whole); `test_lib.js`, `test_redraw.js` and — in Wayfinder —
`test_math_shelf.js` and `test_wf_math.js` are probes that print JSON with
no pass/fail line. Everything else is green in both apps.

**Raised, not acted on: `index.html` is ~11,900 lines in both apps**,
against the standing "raise splitting at ~4,000" note in Architecture.
It parses, loads and tests fine, and the single-file rule is Chris's;
this is the flag the note asks for, not a change.

### The board waits for you (v177 / Wayfinder v157, both apps)

Chris, 2026-09: *"river lost her jeopardy progress. can we save progress in
case of hitting back by accident?"* Two separate bugs were losing a board,
and **only the second one is about reloading** — the first is the one that
actually cost her the game.

**Both Junior Jeopardy doors called `buildLadder()` unconditionally.** That
function MINTS a board; it does not open one. `SCREENS.ladder` has always
reused a matching live `ladderState` (`if(!ladderState || unitId !== u.id
…)`), so the screen itself would have resumed her game perfectly — but she
never got back to the screen with the board intact, because the door
re-dealt on the way in. Step out to Today by a nav tab or the back chip,
tap "📺 Junior Jeopardy" again, and a fresh 3×3 board with different
questions replaced the one she was four screens into. Nothing was written
anywhere; the state was simply overwritten in memory.
**`openLadder(u, cid)` is now the one way in** and only builds when there is
nothing to return to.

**And `ladderState` was memory-only**, so a reload, an app-kill or a long
enough background lost the board outright even without the door bug. It now
saves to `LADDER_KEY` — **device-local, never a record, one slot, day-scoped
— exactly the parked-round save (`ROUND_KEY`) and for exactly its reasons.**
A half-played board is a snapshot of one moment; syncing it would drop it
onto her other device mid-game, which is worse than losing it. Starting a
board in another subject overwrites the slot, same as a parked round.

- **The questions ride along in the save rather than being re-dealt.**
  `buildLadder`'s pick is random inside a tie (`jjOrder`'s `rnd`), so
  rebuilding from the source unit would hand her a DIFFERENT board and
  quietly call it the same one. `loadLadder()` restores `ladderUnit`
  wholesale from the stored questions.
- **Every stored question must still resolve to a live, approved question in
  its own unit**, or the save is discarded — the same fingerprint discipline
  `roundPrint()` applies to a parked round. A board dealt before its lesson
  was edited, re-drafted or discarded would otherwise ask something her
  qstats and misses can no longer be credited to.
- **A finished board clears the slot.** `saveLadder()` calls `clearLadder()`
  when every screen is played: the log is already written, `ladderLast()`
  already reports it, and the next tap should deal a fresh board. The
  in-memory `ladderState` survives, so the finish screen still renders.
- **The door says the board is waiting** — "Still playing · 4 of 9 screens",
  outranking the "Last played … pts" line, via `ladderPending()`, which peeks
  at the live state or the save WITHOUT restoring either. Losing a game
  silently is the actual complaint; a door that says the game is still there
  is half the fix.
- **Nothing was saved mid-question, deliberately.** `saveLadder()` runs at
  the end of `buildLadder()` and after `ladderReturn()`'s `ladderLog()` — the
  two moments the board itself changes. Dying mid-question restores the board
  with that tile still open, which is exactly the documented v156 rule
  ("leaving mid-question keeps the tile open") and what `answer()` already
  guarantees, since it writes the qstat and miss the instant she picks.

`tools/test_ladderresume.js` (same file, both apps) plays two screens, leaves
by a nav tab, and re-enters **through the real door** rather than
`go('ladder')` — the door is where the bug lived. **Verified by reverting the
door to its old one-liner and watching it fail**: the resumed board came back
with nine different question ids and every result null, which is precisely
what River saw.

### Unit 3: Cells, with real diagrams (v176, THIS APP ONLY)

Chris updated her Biology Drive folder and asked for a unit on cells "and
include images of cells, either from that material or other accurate and
complete sources." `bio-unit-3-cells.json` (`unit-bio-u3c`) is built from
**`G8_Cells_VA.pdf`** — the teacher's own Unit 3 lecture deck, uploaded
2026-09-09, with a clean text layer that read straight through. 27 cards, 18
questions (7 / 6 / 5 across the levels), shelving onto the existing Biology 8
spine. The other file in the folder is a page of video links with no content
to build from, per the video rule.

**Seven cards carry a labelled diagram** — prokaryote, animal cell, plant
cell, nucleus, mitochondrion, chloroplast, and the endomembrane system.

- **They are Wikimedia Commons, not the teacher's slides.** The deck's own
  figures are almost certainly textbook art; republishing them from a public
  repo is not ours to do. Commons public-domain reference art is the opposite
  case — reuse is the entire point of the licence — which is exactly the
  distinction the ASL alphabet already draws (v130: Commons images embed,
  the commercial video dictionary only links out).
- **Every filename was verified to exist and verified public domain by search
  before it shipped**, the same bar the 26 handshapes were held to. This was
  not ceremony: three of the seven punctuate differently
  (`Animal_cell_structure_en.svg`, `Plant_cell_structure-en.svg`,
  `Average_prokaryote_cell-_en.svg`), and a pattern-guess would have got two
  of them wrong. Mostly the LadyofHats illustrations Wikipedia's own cell
  articles use.
- **Commons is egress-blocked from this environment**, so the URLs could not
  be fetched to confirm — only searched. The hotlink mechanism itself is
  already proven in production by the alphabet's 26 images, and `test_cells.js`
  pins the exact filenames so a later edit cannot quietly alter one.

> ⚠️ **A fully-labelled diagram can never be a question's answer key.** Every
> label is printed on the picture, so "which organelle is shown here?" hands
> over the answer — the visual form of the glossed-stem bug. The diagrams
> teach on the CARDS; the questions stay text and test reasoning (predict what
> a gland cell is rich in, predict what fails when the Golgi is blocked, work
> the surface-area-to-volume ratio). `test_cells.js` asserts no question
> carries an image or points at one.

**`signImgNode()` became `cardImgNode()`** (with `.signimg` → `.cardimg`),
since it is no longer sign-specific. Three additive fields: `imgAlt` (real
alt text — the ASL default phrasing stays as the fallback, because those cards
predate the field and re-shipping them would cost a re-approval for nothing),
`imgWide` (a labelled diagram opts out of the 150px handshape plate, since its
labels ARE the content), and `imgCredit` (a fixed-dark credit line on the white
plate — it sits on the plate, not the card, so it must not follow the theme).
`unit_common.card()` gained matching optional parameters. Wayfinder has no such
helper, so this stays Ad Astra only.

> ⚠️ **The flashcard deck is SHUFFLED.** The card on screen is
> `u.cards[cardState.order[cardState.i]]` — setting `cardState.i` to a card's
> own index in a test shows a different card entirely, and the assertion fails
> pointing at the right term with the wrong card underneath it. Seek the
> POSITION in `order[]` instead. Cost twenty minutes here.

**Flagged rather than guessed: two units both claimed Unit 3.** This one is
numbered from both the Drive folder name and the deck's own title slide. The
existing Enzymes unit (`unit-bio-u3`) was built from a photographed packet with
no unit number visible, so its number was inferred. It shipped as-is with the
ambiguity named in `parentNote` for Chris to settle — **and he settled it in
v179 below: enzymes were taught as part of Unit 2.** Asking beat guessing here
by one unit either way; the guess in the `parentNote` (that the *inferred*
number was the one more likely wrong) happened to be right, which is not the
same as knowing.

`tools/test_cells.js`: the unit loads with `classId:'bio'` (the v136 orphan
trap), the seven exact filenames, alt text and credit on each, the diagram
rendering on the card back at the wide plate on fixed white, the ASL fallback
still narrow and unlabelled, no question pointing at a diagram, the Biology 8
spine, a full quiz round, and the secretory pathway shipping as a correctly
ordered `kind:'order'` question. `check_content.py` reports no problems; the
six length-bias warnings are all short-option artifacts (21 characters against
14) and were left rather than distorting real terminology to satisfy a ratio.

### Growth and Flag share a row, and a real 0px gap fixed (v174–v175 / Wayfinder v155–v156, both apps)

Chris, looking at an answered question: "can we have growth and flag share a
row and it say... add to growth and flag this question? then fix the
spacing." Two changes, both engine.

**The two secondary actions now share one `.btn-row`**, same layout pattern
Map/Leave and every other paired-button row already uses. `ag` (the 🌱
"see it again tomorrow" button) and `fb` (the 🚩 flag button) are built as
before but no longer appended straight to `root`; whichever of the two
actually renders for this question decides the shape — both in one row when
both apply, either one alone (full width, since `.btn-row .btn` is
`flex:1`) when only one does. A wrong answer never offers Growth; a rescue
variant never offers Flag, so the single-button case is common and needed to
look right on its own, not just as a fallback.

**The labels shortened to fit two across**: "🌱 Add to Growth" and "🚩 Flag
this question" (already-flagged: "🚩 Flagged"), replacing the old
sentence-length copy ("🚩 Something wrong with this question?", "🌱 Right,
but shaky? See it again tomorrow") that only worked full-width. `fb` also
dropped `btn-sm` — sharing a row with an ordinary `.btn-ghost` needs the same
font size and padding, or the two buttons visibly mismatch.

**"Fix the spacing" was a real, measured bug, not the row change itself.**
`.explain` carries `margin-top:12px` but had no bottom margin, and `.btn`
carries none of its own — whatever followed the explanation card sat flush at
**exactly 0px**, confirmed live with `getBoundingClientRect()` before touching
anything, same discipline as every other spacing fix in this file.

> ⚠️ **The first fix was a pairwise `.explain+.btn,.explain+.btn-row` rule,
> and it was the wrong altitude — corrected in v175 before the next deploy.**
> `.explain` can be followed by FOUR things, not two: the Growth/Flag row, a
> lone button, the **steps card** (`.card`), and the **companion perch**
> (`.perch`). A rescue variant answered wrong offers neither Growth (not
> right) nor Flag (`q._rescue`), so the walkthrough card lands directly under
> the explanation — measured at **0px on the shipped v174 build** and 14px
> after. Naming adjacencies one pair at a time fixes the ones you thought of.
>
> The real cause is that `.explain` is card-shaped but did not own a bottom
> margin the way `.card`, `.opt`, `.period`, `.door` and `.perch` all do. It
> now does — `margin:12px 0 var(--gap)` — and the pairwise rule is deleted.
> One property, all four adjacencies, and anything added after it later
> spaces itself for free. Adjacent sibling margins collapse to the larger of
> the two, so `.btn-row`'s own `margin-top:8px` still yields 14px.
>
> **A container-level `> * + *` "owl" rule was considered and rejected**: 38
> elements already declare their own `margin-bottom`, so an owl would stack
> on top of every one of them, and the quiz screen's root is a deliberately
> heterogeneous list that needs all three rhythm tokens at once — which one
> owl value cannot express. Of the three fixes of this shape in this file,
> v160's `.gz-chips+.card` has the same better form available; v159's
> `.card .btn+p` is genuinely pairwise and correct, because `.btn` must NOT
> own a bottom margin (it would fight `.btn-row .btn+.btn` and add trailing
> space at the foot of every card).

**The haptic moved out of the audio path (v175).** `navigator.vibrate` was
first written inline in `sfx()`'s `wrong` branch — which sits *after* the
`if(!AC) return` audio-availability check and *inside* the `try` whose catch
means "no audio here, the board plays silently". So a device with no
WebAudio, or any throw during audio setup, silently lost the buzz too. It is
now the first thing `sfx()` does after the `fx:'quiet'` gate, outside the
try, and goes through the existing **`tapBuzz()`** helper, which already owns
the `navigator.vibrate` guard and its own try/catch. Sound availability must
not gate touch feedback.

`answer()`'s standing comment — *"a miss deliberately gets nothing, the phone
never scolds"* — was left **false** by the v174 change and now names its one
exception outright, so the rule and its exception live together.

`tools/test_flag.js`'s button-text matchers were updated for the new copy
(same file, both apps); `test_ladder.js`, `test_rhythm.js`, `test_gzfilter.js`,
`test_misses.js` and `test_ux2.js` were re-run clean in both apps.

### A wrong answer, felt as well as heard (v173 / Wayfinder v154, both apps)

Chris: "for the jeopardy game can we make a wrong answer have 2 beeps and
vibration feedback?" `sfx('wrong')`'s two tones (233Hz then 175Hz) already
existed, but the second started at .19s while the first was still ringing
out its decay to .25s — the overlap read as one soft "wah-wah" glide, not
two beeps. The second tone now starts at .26s, safely after the first has
finished, so it reads as **beep… beep** rather than a portamento. The pitch
pair (still 233 then 175, still `'triangle'`, still gain .13) is unchanged
on purpose — Chris asked for two beeps, not a different sound, and the
existing "soft low two-note, not a buzzer" character (documented under
Junior Jeopardy's build) still holds.

**Vibration lives inside `sfx('wrong')` itself**, not a separate call site,
so it inherits the exact same gating the sound already had for free: the
`fx:'quiet'` opt-down returns before either fires, and it only ever plays on
this board (`sfx()` is called nowhere else on a miss — see `answer()`).
`navigator.vibrate([60,80,60])` — buzz, pause, buzz — mirrors the two-beep
cadence rather than one flat pulse, and is guarded by
`if(navigator.vibrate)` the same way `celebrate()`'s haptic already is, so a
browser without the Vibration API (iOS Safari) just skips it silently.

`tools/test_ladder.js`'s existing "sounds play without throwing, and stay
silent when quiet" assertion already exercises this call path; no new
assertion was needed since nothing about the *contract* changed — only the
timing of an existing tone and one additive, guarded side effect.

### Everything on the Algebra shelf (v172, THIS APP ONLY)

Chris: "Algebra & Geo include some lessons outside of the bookshelf. Can we
move everything onto the bookshelf? Maybe these can be Pre-Year Review or
something?" One loose unit: `unit-a2r1`, titled "Algebra 1 Tune-Up: The
Readiness Rebuild" — no ` · ` in its title, so `seriesOf()` never recognized
it as belonging to a series and it rendered as an ordinary loose card
alongside the Topic 1 and Topic 2 shelves rather than as its own spine.

**Retitled to `"Pre-Year Review · The Readiness Rebuild"`, keeping its id** —
the same "retitle, never re-mint" rule `unit-sgt1` and Wayfinder's `unit-m11`
already established, so any progress already attached to it (qstats, misses)
stays attached. It now shelves as its own one-lesson book named "Pre-Year
Review," sitting alongside "Topic 1" and "Topic 2" on the subject screen —
Chris's own suggested name, used verbatim as the series title, which reads
correctly since the unit really is Algebra 1 review material a placement
assessment surfaced, not this year's Topic content. A one-lesson shelf is
not a special case: the Wordly Wise and ASL shelves both started this way
too. `libv` bumped (this file had none before) and `updatedAt` stamped in
the past, per the approval-race rule, since the retitle needs to win the
merge regardless of whether Chris already approved the old title.

Verified directly rather than assumed: `shelvesFor('algeo')` now returns
`loose: []` and a fourth shelf named "Pre-Year Review" holding exactly this
one unit.

### Reduce the hard analogies, and make them earn the hard slots (v172, THIS APP ONLY)

Chris: "We can reduce the despot:ruler :: questions since these aren't
tested on just yet and a bit hard for Sedona. These should definitely be
the harder questions in any jeopardy game, or questions that often get
missed." The four analogies in Wordly Wise Book 9 · Lesson 5 were levelled
`[2, 2, 3, 3]` — VORACIOUS:HUNGRY and DESPOT:RULER both at level 2 (apply),
CALLOW:EXPERIENCE and WANE:GROW at level 3 (analyze). Junior Jeopardy's
column-fit already picks the LOWEST-level questions for the low-value tiles
and the highest for the high-value ones — so with two questions tied at
level 2, DESPOT:RULER (a genuinely subtle type-to-category relationship,
not a plain synonym like VORACIOUS:HUNGRY) could just as easily land on the
board's cheapest, easiest-looking tile as its hardest.

**`unit-ww9-05`'s `q10` (DESPOT:RULER) is now level 3**, matching
CALLOW:EXPERIENCE and WANE:GROW. The four analogies are now `[2, 3, 3, 3]`:
VORACIOUS:HUNGRY (the one genuinely easy synonym pairing) is the only
candidate for a Jeopardy board's low-value analogy tile, and DESPOT:RULER
can no longer be one — the column-fit cost function (`buildLadder`'s
sorted-pool + best-monotone-triple search) means the three tied level-3
questions compete only for the 200/300 slots from here on, never the 100.

**No lever exists to separately throttle a question's odds in an ORDINARY
(non-Jeopardy) round** — `pickRound()`'s ordering is least-attempted, then
Growth-Zone-owed-last, then recency; it does not weight by `lv`. Building
one was out of scope for a one-line difficulty fix, and the two venues Chris
actually named — Jeopardy's hard tier, and "questions that often get
missed" — both already work correctly once the level is right: Jeopardy via
the fix above, and the Growth Zone automatically, since a genuinely missed
question lands on the review ladder regardless of its authored level. Cutting
the analogy COUNT was considered and rejected — "four per vocabulary lesson,
four different relationships" is a standing content rule, and a lesson with
only three would be inconsistent with every other Wordly Wise lesson for no
real gain.

`libv` bumped, `updatedAt` stamped in the past, same file as the cloze
questions below (one content edit, two asks).

### A story to fill in (v172, THIS APP ONLY)

Chris: "As part of the vocabulary testing for english, are you able to
write short stories that include some of the words and then ask for the
words to be selected that fit into the right blanks? So a few sentence
story, which blanks, probably 4, and the girls need to complete the segment
with the correct answers."

**No engine change was needed.** A cloze blank turns out to be exactly what
`passage` already does for a reading companion — a short quoted excerpt
rendered as a styled quotation above the question — except the "quotation"
here is an original story rather than a book excerpt, and it carries
numbered blanks (①②③④) instead of being read straight through. Four
ordinary `kind:'mc'` questions (`q19`–`q22` in `unit-ww9-05`, Wordly Wise
Book 9 · Lesson 5) each carry the **identical, complete** story as their
`passage`, and each stem asks about exactly one blank ("Which word belongs
in blank ①?"). Every question is therefore fully self-contained — a round
that serves only ONE of the four still shows the whole story, satisfying
the standalone-from-siblings rule the same way a `passage`-bearing reading
question always has, rather than needing a new interactive "fill all four
blanks in one screen" widget.

- **A fresh, original scenario**, per the standalone-questions rule — not
  reworded from any worksheet or from the lesson's own example sentences.
  Four of the lesson's power/hardship words (despot, strife, impoverish,
  venerate) build one short story about a kingdom's fall, under the
  checker's ~40-word `passage` cap (44 words).
- **Context, never a gloss** — same rule as every vocabulary question in
  both apps. No blank's surrounding sentence states its word's definition;
  each is inferable only from what the story actually describes (a ruler
  who "taxed farmers until their fields lay bare" implies unchecked power,
  never stating despotism outright).
  Options are the same part of speech as the answer and hold different real
  relationships, not random filler — despot's distractors (diplomat,
  magistrate, chieftain) are all real political-role nouns that don't imply
  tyranny, so eliminating actually requires reading the sentence.
- **Answer positions balance 0,1,2,3 across the four blanks** (the `_balance`
  rule, hand-verified here since these were authored by hand rather than
  through the Python builder) — the v167 "fifty units, all answer A" mistake
  is exactly the trap four hand-written questions in a row would repeat if
  left unchecked.
- **`from:'added'`, level 2** — the vocabulary is sourced from the lesson,
  but the story itself is original framing, the same tag every analogy
  question in this file already carries for the identical reason.

`tools/test_ww9_cloze.js` (new): all four blank-questions exist, every one
shows the full story with all four numbered blanks (not just its own),
options are structurally valid (4 unique, answer in range), the four answers
spread across at least 3 different letters, answering each correctly scores
right, and an ordinary round on the lesson can draw one. `check_content.py`
was run against the whole library after this edit and flagged nothing new.

### The companion does more, and a clearer voice (v171 / Wayfinder v153, both apps)

Chris agreed to a scoped-down version of "the companion doing more work...
sharing words of encouragement during tests and games" — extend it to
existing pause points, never true mid-question interruption — plus a
separate bug: "when the AI says the words, it rarely says them correctly."
Engine, identical here — see wayfinder/CLAUDE.md's section of the same name
for the full reasoning. In short: two new companion moments, each firing
exactly once — a mid-round line in the answer explanation card at the
round's midpoint (`COMPANION_MID`), and a line on a Junior Jeopardy Daily
Double before she answers it (`COMPANION_DD`) — both skipped on Beat the
clock, the Growth Zone review, the daily three, and (the mid-round one)
Junior Jeopardy rounds generally, since the Daily Double already gets its
own. The dragon gained `mid`/`dd` entries in its own voice; every other
companion uses the shared defaults. Separately, `say()` now sets an explicit
`lang` and picks the best available real English voice via
`speechSynthesis.getVoices()`, instead of leaving the choice to whatever the
phone's default TTS happens to be — the standard fix for inconsistent
pronunciation on Android Chrome, unverifiable by ear from this environment
but safe and additive.

`tools/test_companion_mid.js` is the same file as Wayfinder's.

### One question, and it moves (v170 / Wayfinder v152, both apps)

Chris: rethink the pre-quiz mood questions, drop to one before plus the one
after (removing "teach it back"), make the survivor much bigger with no
Skip, and answering it should walk straight into the quiz. Plus a real bug:
the **+** that opens a session's dropdown in the parent's day view threw her
back to the top of the screen. Engine, identical here — see
wayfinder/CLAUDE.md's section of the same name for the full reasoning. In
short: `daySessionRow`'s toggle now mutates `ctx.openSes` (and explicitly
clears `ctx.allQ`, which the old `go()`-based rebuild used to drop as a
side effect) and calls `render()` instead of `go()`, which always scrolls to
top. `SCREENS.checkin` is down to one large readiness question
(`.checkin-big`/`.scale-big`, a rotating `READY_PROMPTS` pool via
`readinessPrompt()`) that commits and moves into the quiz on its own 350ms
beat — no Start button, no Skip, tapping a different option within the beat
corrects a mis-tap. The low-mood care note moved from pre-quiz to postmood
(reworded past tense) since the pre-quiz feeling tap it depended on is gone;
"teach it back" is removed outright, though `teach` stays a real record type
so old answers keep reading in "In her own words". The pre-quiz `mood`
record no longer writes `feeling`, which needed two downstream fixes:
`daySignals()`'s low-mood signal reads `s.post.feeling` instead (always
existed, so it still fires for every session), and the parent view's
"Average mood before studying" filters `undefined` out before averaging —
otherwise one new-style record poisons `avg()`'s sum to `NaN`.

`tools/test_polish.js`, `tools/test_misses.js`, `tools/test_ux2.js` and
`tools/test_ladder.js` are the same files as Wayfinder's, updated the same
way — including a bonus fix `test_polish.js` picked up along the way (a
stale check-in test was reusing a unit an earlier test had already parked a
round on, so the resume path silently won over the fresh readiness tap).

### A wager, and a report of the game (v169 / Wayfinder v151, both apps)

Chris, after confirming the quizState-leak fix held: "let's make double
jeopardy a wager they can make... It would nice to see a report of this
game on the parent side too. And to a smaller degree in the kids Star
tab." Engine, identical here — see wayfinder/CLAUDE.md's section of the
same name for the full reasoning. In short: Double Jeopardy's Daily
Double only (Round 1 keeps its plain flat double) becomes a real bet,
bounded between the tile's own value and her current running score, with
a native range slider and a live gold readout; when her score hasn't
caught up to the tile yet it degrades to the same flat-double modal
rather than offering a zero-width choice. Winning pays the wager and
losing costs exactly the wager, never the tile's flat value. A new
"Junior Jeopardy" card in the parent view (`ladderParentReport()`) reports
boards finished, best score, accuracy and — once a wager exists — the win
rate, plus a "Recent boards" list; "What she is using" gained one line
for boards finished. The Stars-tab card Chris asked for "to a smaller
degree" already shipped in v165 ("The Trivia Ladder gets a memory") and
was deliberately left as-is — wager detail is grown-up information, not
something her own screen needs to add.

**A real pre-existing bug surfaced building the report and was fixed
alongside it**: "Recent sessions" mislabeled every non-focus/non-quiz
session as "Flashcards" (Junior Jeopardy included) and every `mode:'quiz'`
session — Beat the clock, a Growth Zone review, a Shuffle round, the daily
three — as the bare word "Quiz," losing the distinction `modeLabel()`
already draws everywhere else. Fixed by routing through `modeLabel()`
instead of a second, drifted copy of the same logic.

`tools/test_ladder.js` is the same file as Wayfinder's, with the same new
assertions: Round 1's flat double untouched, the degraded modal at zero
score, the real slider's bounds and live readout, a loss costing exactly
the wager, the log's `wager`/`wagerWon` fields, the parent card's three
numbers and Recent-boards list, and both halves of the Recent-sessions
fix.

### The board that followed her home (v167 fix / Wayfinder v149 fix, both apps)

Chris reported it on Sedona's app too: leave a Junior Jeopardy question by
anything other than its own Leave button (a nav tab, the back chip), then
take an ordinary quiz elsewhere — after the mood check-in, she landed back
on the old Jeopardy board instead of the subject page. Root cause and fix
identical here — see wayfinder/CLAUDE.md's section of the same name for
the full account: `quizState` was left dangling with `ladder:true` because
`go()`'s leave-hook skips settling a ladder round on the assumption the
board cleans up after itself, true only via the board's OWN exit paths;
and `SCREENS.quiz`'s rebuild logic only replaced a quizState that was
absent, not one that was merely wrong for the new unit, so the stale
ladder state survived into the next quiz and hijacked its "Next" button
into `ladderReturn()`. Fixed in both places; `tools/test_ladder.js` is the
same file as Wayfinder's, including the reproduction.

### Fifty units, all answer A (v167 / Wayfinder v149, both apps)

Chris reported the first Junior Jeopardy board's answers "were all A".
The render-time shuffle was measured working in both apps; what the scan
found was that **31 shipped Ad Astra units** (every Algebra Topic 1 and 2
lesson, every Wordly Wise Book 9 lesson, History Unit 1, both Latin
units, Biology, the Physics equations and ramp units, ASL Class 1) were
authored with the correct answer in slot A on every question — the
`_balance()` step never ran on them. Three things shipped, identical
here: the checker warns on the skew, `fetchLibrary()` carries an
ORDER-ONLY update without re-drafting (`orderOnly()`, so the rebalance
never enters Chris's queue — `test_orderonly.js` covers it), and all 31
files were rotated with `libv` bumped and verified identical to HEAD
apart from option order. See wayfinder/CLAUDE.md's section of the same
name for the full account.

### Junior Jeopardy (v167 / Wayfinder v149, both apps)

The Trivia Ladder rebuilt as a game show at Chris's request, engine,
identical here — see wayfinder/CLAUDE.md's section of the same name for
all nine asks and every rule. In short: a 3×3 board of blue TV screens,
categories across the top (a question's authored `cat`, else a lesson's
analogies, else the lesson split I/II/III; the subject board makes every
column a lesson), harder questions on higher values chosen as the best
monotone fit to the row tiers, one Daily Double below the top row, a wrong
answer that costs the tile with the score flooring at zero as she goes,
WebAudio sounds gated on the `fx:'quiet'` opt-down and played only on this
board, and a Double Jeopardy (200/400/600, harder tiers, the last column
from an older lesson on the same shelf) once a board has been finished.
Answering still runs through the real quiz screen via a synthetic
`__ladder__` unit carrying `_srcUnit`, so Sedona's qstats, misses and XP
land on the real lesson exactly as before; `mode:'ladder'` stays as the
log key. `tools/test_ladder.js` is the same file as Wayfinder's.

### A shorter, slower clock (v166 / Wayfinder v148, both apps)

Chris asked about River's Beat the clock feeling long, which turned out to
be two separate things wearing one name: the per-question countdown
(`quizLimit()`, already calibrated to her own measured pace) and the round
SIZE, which had quietly been borrowed from the ordinary quiz's own sitting
size (`u.round||QUIZ_ROUND`) — up to 12 questions on a Topic Review. Fixed
both, since he asked for both: the clamp is 1.5x more generous (8–40s/20s
→ 12–60s/30s), and `pickRound(u, timed)` now deals a fixed
**`BEAT_CLOCK_ROUND`** (5) whenever timed, completely ignoring `u.round` —
the ordinary quiz keeps clearing the whole lesson exactly as before, only
the clock round shrank. Same call applies here: her Topic 1/2 study guides
and Bio guides all set `u.round` well above 5 for the ordinary quiz, so
this same fix shortens Sedona's Beat the clock rounds too. See
wayfinder/CLAUDE.md's section of the same name for the full reasoning.
`tools/test_beatclock.js` (same file, both apps) covers both halves plus
an end-to-end launch confirming the ordinary quiz is unaffected.

### Reading the map, not memorizing it (Wayfinder v144, engine only here)

Wayfinder built a lat/long practice map (Chris: a further-practice quiz with
a map) on top of `renderGraph()`, which needed one small engine addition
carried here too: optional `g.xabs`/`g.yabs` (strip the sign off an axis
for display) and `g.xsuf`/`g.ysuf` (append a letter, e.g. "°W") so a map
plotting real signed longitude can still show "112°W" instead of "-112" on
its tick labels. Every existing graph spec in this app omits these fields,
so nothing here renders any differently. See wayfinder/CLAUDE.md's section
of the same name for the full feature — an invented Arizona-only map
rebuilt around the real map her class uses (28 US cities, Drive-sourced),
every "memorize this city's exact coordinate" card and question removed in
favor of comparison and estimation, a real Wayfinder-only parity gap (its
flashcard screen never rendered `card.graph` at all), and a real label-
overlap rendering bug caught by measuring bounding boxes rather than
eyeballing.

### Cardstock (v161 / Wayfinder v142, both apps)

Chris: *"can we also make the flashcards look more like paper? is there a way
to do that? like the texture?"* Every subject already paints its flashcard
faces with a color-and-pattern fill (graph paper, ruled paper, cell dots,
Greek key…), but the fill itself was a flat, saturated digital gradient — it
read as an app tile, not a physical card. Mocked three grain strengths live
against real cards (Algebra's graph paper, English's ruled paper, a dark-mode
Latin card) before touching anything, per the usual practice of showing a
visual change before shipping it broadly; Chris picked the middle one.

**One SVG noise, blended low and soft.** `.face::before` layers a fine
`feTurbulence` fractal-noise tile (encoded inline, no new asset file) behind
every card face, `mix-blend-mode:soft-light` at `opacity:.22` — strong enough
to read as fiber/tooth on close inspection, subtle enough that the subject's
own saturated color and pattern lines are completely undisturbed. Two earlier
passes were rejected before this one: full-strength `overlay` at high opacity
turned the color muddy and grayish (more static than paper), and a coarser,
lower-frequency noise blotched rather than grained. The shipped version uses
a finer, higher-frequency turbulence and a gentler blend.

- **Applies to every face, subject-painted or plain** — `.face::before`, not
  scoped to `.subj`, so the rare `:not(.subj)` fallback (an unrecognized
  `classId`) gets the same cardstock read as an ordinary subject card, on
  both the plain surface color and the plain back gradient.
- **Sits at `z-index:0`, strictly behind the scrim and the text.** `.subj>*`
  is already `z-index:1`, and `.subj::after`'s legibility scrim paints above
  the grain in normal stacking order — the grain never touches anything a
  contrast measurement already covers, because it never reaches the pixels
  under the text or the scrim's own gradient.
- **`position:relative` added to the base `.face` rule**, not just `.subj`
  (which already had it) — a plain fallback face needs it too, or the
  `::before` positions against a larger ancestor and can bleed past the
  card's own rounded corners.

> ⚠️ **The Spelling Bee honeycomb card (Wayfinder) already owned `::before`
> for its opaque striped top bar**, at higher specificity (`.face.bee::before`
> beats `.face::before`). Confirmed live before shipping: the collision let
> `background-image` correctly stay the bee's own stripe (the only property
> the more specific rule fully overrides), but `opacity:.22`,
> `mix-blend-mode:soft-light` and `background-size:160px 160px` all leaked
> through unset, washing the bold black-and-yellow bar down to a barely
> visible wisp. Fixed with `.face:not(.bee)::before` — kept in this app's
> copy too, byte-for-byte, even though Ad Astra has no bee cards, so the
> shared engine block stays identical between repos.

`tools/test_papertexture.js` (same file, both apps): every real subject's
front AND back face keeps its own pattern and gains the grain at the exact
opacity/blend, a plain fallback face gets it too, her own handwritten deck
gets it (same door, same treatment), and — Wayfinder only — the bee card's
striped bar is asserted to stay fully opaque and blend-mode `normal`,
unaffected by the shared rule.

### Breathing room, take two (v160 / Wayfinder v141, both apps)

Chris, on v159's fix: *"for me, the issue was the bottom-most pills being
so close to the card below. almost flush."* v159 fixed a real 0px gap
inside the due card (button to caption) — but the one in the screenshot was
a different 0px gap, one row up: the last row of filter chips (subject or
unit pills) sitting flush against the due card underneath it.

**Same shape of bug, different pair of elements.** `.gz-chips` carries
`margin-top:11px` but no `margin-bottom`; `.card` carries no `margin-top`.
Two block siblings with nothing between them collapse to 0 — confirmed live
at exactly 0px before the fix, same discipline as v159. The fix is the same
kind of shared rule: `.gz-chips+.card{margin-top:var(--gap)}`, using the
block-to-block token (14px) rather than the tighter row rhythm the chips use
among themselves (`.gz-chips.units{margin-top:8px}`, unchanged) — leaving
the filter chips for the due card is a bigger transition than moving between
two rows of chips.

- **`.gz-chips+.card` catches either chip row**, subject or unit, whichever
  happens to be last before the card — no need to special-case which one is
  present, since both carry the base `.gz-chips` class the sibling selector
  matches on.
- Fixing this made `tools/test_rhythm.js`'s own gap sweep cleaner as a side
  effect: its "gaps seen" tally had a stray `"0":1` entry before this fix
  and does not after — independent confirmation this was the real,
  previously-uncaught 0px gap on the screen, not a second, separate one.

`tools/test_gzfilter.js` gained a second gap assertion (chips row to due
card, 12–16px tolerance for the sub-pixel jitter font-loading introduces at
measurement time — the same reason `test_rhythm.js` rounds).

### Breathing room under "Start review" (v159 / Wayfinder v140, both apps)

Chris sent a screenshot of the Growth Zone's due card — the heading, the
"Start review" button, then its caption ("Get one right and it goes quiet
for longer; miss it and it starts over.") sitting flush against the
button's bottom edge, with none of the breathing room the heading above it
gets — and asked to fix the spacing.

**The bug is in the CSS, not the markup.** `.card h2{margin-bottom:6px}`
gives the heading-to-button gap; `.btn` carries no margin of its own; and
`.card p{margin:0 0 10px}` sets `margin-top:0`. Stack a button directly
before a paragraph inside a card and the measured gap is exactly **0px** —
confirmed live with `getBoundingClientRect()` before touching anything,
same discipline the contrast probes use. Every OTHER card in both apps
puts its explanatory line *before* its button (`p`, then `.btn`), where `p`'s
own 10px bottom margin already does the job — this shape (button then
caption) is what the Growth Zone's "Start review" card does uniquely, so
the bug had nowhere else to show up.

**The fix is one shared rule, not a card-specific patch:**
`.card .btn+p,.card .btn-row+p{margin-top:var(--gap-row)}` — the exact same
10px `.btn+.btn` already gives two stacked buttons, so a button and its
caption now read as one family of "things after the button," not two
different rules that happen to collide at zero. Scoped to `.card` so it
never reaches buttons in modals, the nav, or the sandbox banner, where no
such adjacency exists to begin with. Purely additive: it can only ever ADD
space where there was accidentally none, never remove space anywhere else.

`tools/test_gzfilter.js` gained one assertion, measuring the live gap
between the due card's last button and its caption paragraph rather than
trusting the stylesheet: exactly 10px.

### Where to start (v158 / Wayfinder v139, both apps)

Chris, watching the companion on Study: *"I notice the companion will quote
the sum total growth section. Can we make it smarter and have it highlight
the subject that appears next up for a quiz, or where practice might be
needed? Can we change the font here too? Italics might be hard to read,
maybe we can change the color of the font and make it bigger?"* Two fixes,
both on the perch's due-review line, which was the one line on Study that
had regressed to a bare cross-subject count.

**The companion now names the subject leading the queue.** `threadTarget()`'s
`due` case used to return just a total — "7 questions are back" — built from
`dueMisses().length` across every subject at once, and the Study screen
turned that into "7 questions cycled back today" with nowhere to look. It now
groups the due misses by subject and ranks them with the *exact* nearest-
unscored-test-then-count ordering the Growth Zone screen's own subject chips
already use (v144), so "where to start" agrees wherever it is said. The line
becomes **"7 questions cycled back today — 4 in Algebra & Geometry II. That
is where to start,"** and a tap sets `gzFilter` to that subject before
opening Growth Zone — she lands already scoped to it, not on the full list.
A single-subject queue drops the em dash and just says "all in `<Subject>`."

- **No new ranking invented.** Reusing the Growth Zone's own
  nearest-test-then-count logic means a subject named here is the same one
  that chip would already show first — one honest ranking, not two that
  could disagree.
- **`when a test is inside two weeks, the line says so** ("4 in Algebra &
  Geometry II before your test") — the other half of "where practice might
  be needed": due count and test proximity both point at the same subject
  often enough that saying both costs one clause.
- The 'ramp' and 'plan' cases already named a subject (studyPlan's own
  ranking); only 'due' was summing across all of them. Nothing else on the
  perch changed.

**The font: no more italics.** `.perch.plan .bubble` inherited the base
`.bubble` style built for the companion's *voice* — Fraunces, italic, 14px —
which reads fine as a quick aside in a quiz-results modal but was hard to
read as the first thing on Study, sized up to a whole sentence. It is now
upright, 600 weight, 19px, and colored `--ac-fg` — the same "accent as text"
token already used for the bubble's own species-name eyebrow, so the line
now pops as a highlight rather than reading like a caption. Scoped to
`.perch.plan` only: the modal's companion lines and the affirmation swap
(`.perch.plan.aff`, deliberately still Fraunces italic — "so it reads as a
line, not a task") are untouched.

**The daily three, in gradient.** *"For the daily 3, can we make that card
standout via gradient coloring, or a sharper accent color?"* The not-yet-done
door was a plain card among plain cards. It now carries `.hero` — the same
accent-gradient, left-bordered treatment already used for the resume-round
door and the Grown-ups door — no new color invented, just the app's existing
"this deserves a look" idiom applied to a third door that earns it.

`tools/test_plan.js` gained two assertions: the due line names the subject
leading the queue and the count agrees, and the tap lands with `gzFilter`
set to it; plus a check that the bubble renders upright at 18px+. 
`tools/test_games.js` gained one: the daily-three door carries the hero
class.

### The grown-up door, and the ladder in gold (v157 / Wayfinder v138, both apps)

Two small, unrelated requests from the same conversation, shipped together
because both are cosmetic-but-not-trivial polish on doors Chris and Kat
already use daily.

**"In settings the girls rarely go here, but Kat and I go often to check
sandbox mode. Can we make parent access more highlighted and sandboxed as
well?"** The Grown-ups door on Settings was a `.card.quiet` dashed ghost
card — visually the least important thing on the screen, on the one screen
a parent opens constantly. It is now the FIRST thing on Settings, a `.hero`
`cardButton()` — the same treatment the resume-round and thread cards use
elsewhere — with a live eyebrow reading **"🧪 Sandbox is on"** or **"🧪
Sandbox is off"**, so the fact Kat and Chris keep checking is answered
before the tap, not after.

- **Status only, never a toggle, on the ungated side.** The eyebrow reads
  `sandboxOn()` and nothing else — no switch was added here. Sandbox is a
  real per-device write-blocking mode; a toggle reachable without the
  parent passcode would let either girl's own phone flip it with zero gate,
  which is a real regression the request did not ask for. The actual
  Sandbox switch stays exactly where it was, behind `openParentGate()`.
- **Nothing new is exposed.** The `.sandbox-banner` already announces this
  exact fact app-wide, on every screen, whenever sandbox is on — this only
  surfaces the same information one screen earlier, on the door that leads
  to turning it off.
- The eyebrow wears `--warm` only when sandbox is actually on
  (`.cb-eye.warn`); off, it reads in the ordinary muted eyebrow color, so
  the warm color still means "look at this," not "here is a status line."
- `tools/test_settings_door.js` (same file, both apps): the door renders
  first on Settings at 44px+, the eyebrow says "Sandbox is off" with no
  warning color by default, and flipping sandbox on flips the eyebrow's
  text and color without adding a control.

**"Can we somehow make trivia ladder show the points as if on a game show?
We can at least make that part fun, even within the app."** The ladder
already had its points — a plain `.row .k` label in the question header,
plain text in the results tally. Two of those spots, and only two, now
wear the app's existing done-pip/prep-band gold (`#f2ca63` on `#2a1c00`,
~11:1, already measured and already shipped elsewhere) as a rounded pill:
the in-question **"🎯 700"** badge, and the finish screen's own points
total, pulled out of the ordinary `.tally` chip row into its own gold
`.ladderscore` line above it.

- **Spend the gold in exactly two places, not a re-theme.** The board's own
  tiles keep the subject's accent color — a board that turned every tile
  gold would just be a differently-colored board, not a spotlight. Gold
  marks the moment a number becomes real: what a tile is worth while she's
  looking at the question, and what she actually won at the end.
- **No new color.** The pair already exists and is already measured for
  contrast (done pips, prep bands) — reusing it keeps the "game show"
  feeling like part of this app's own visual language rather than a
  bolted-on skin.
- **Tile text scales with value** on the board itself (15px at 100 up to
  26px at 1000) — a quiet, non-color way of saying the higher tiles are the
  bigger swing, before she has tapped one.
- `tools/test_ladder.js` gained an assertion that the finish screen's score
  renders in the identical gold (`rgb(242, 202, 99)`) as the in-question
  badge, and its existing "worth" assertion was updated for the badge's new
  markup (`.ladderworth`, text now just "🎯 700" rather than "Worth 700").

### The Trivia Ladder (v156 / Wayfinder v137, both apps)

Chris mocked up a Jeopardy-style game with real cards from both apps as a
standalone Artifact first, to decide whether it was worth building. He
picked a phone-native, solo version: "only the student will play... maybe
just 10 questions... lesson related, or unit quiz to mix it up... fun and
interesting."

**It is a new door, not a new quiz engine.** `SCREENS.ladder` deals up to
ten of a unit's own multiple-choice/analogy questions onto point-valued
tiles (100 up to 1000) she can open in ANY order — the "choose your gamble"
feel Jeopardy has and an ordinary straight-through quiz round doesn't.
Tapping a tile hands the question to the real, completely unmodified quiz
screen (`ctx.ladder:true` on `go('quiz', …)`), which means every existing
tool travels for free: hints, the steps walkthrough, the calculator and
subject sheet, "🌱 Right, but shaky?", "🚩 something wrong with this
question?", passages and graphs. `answer()` itself needed **zero changes**
— it never reads `quizState.i`/`.order`, only the current question's
outcome, so the exact same qstat/miss crediting an ordinary round writes
happens per tile. Because it is untimed, `qstat.plain` credits each tile
the same as any other quiz sighting — **playing the ladder genuinely
finishes the lesson**, not just a side amusement.

- **Two doors, matching Chris's "lesson related, or mix it up."** On the
  unit card, "🎯 Trivia Ladder — play for points" draws from that lesson's
  own bank. On the subject screen, next to Shuffle round, "🎯 Trivia
  Ladder — a mix of everything" calls `buildShuffleUnit()` — the *exact*
  function the Shuffle round already uses — then deals from its
  `_srcUnit`/`_srcQid`-tagged pool, so a mixed miss still lands on the
  right unit's ladder. Both gate on **6+ eligible questions** (order/
  slider/spell kinds are excluded — `pickLadder()` filters them out, since
  this board has no controls for them and reusing the plain-MC screen is
  the whole point); below that a lesson isn't worth a whole board and the
  door simply doesn't render.
- **`pickLadder()` mirrors `pickRound()`'s ranking** (Growth-Zone-owed
  questions last, then least-attempted, then longest-unseen) but slices to
  up to 10 instead of `u.round||QUIZ_ROUND` — a deliberate sibling
  function rather than widening `pickRound()`'s own signature, so the
  ordinary quiz's round-size math is untouched.
- **The displayed "points" are flavor, not a second economy.** The bigger
  numbers make choosing a harder tile feel like a real swing, but real XP
  still follows the exact same rule as everywhere else — 10 per correct,
  the same 50/25 completion bonus at 100%/80%, hints still cost 5. Two
  numbers show at the end on purpose: the in-session points total (never
  saved, resets every play) and the real `+XP` (saved, same ledger as
  everything else).
- **One log, updated every time she returns to the board** — `ladderLog()`,
  matching Sort's and the (retired) Match's own rule: an interrupted
  session keeps whatever it already earned. The one thing NOT durably
  saved if she quits mid-question is that single open tile's contribution
  to the ladder's own summary — its qstat/miss are unaffected either way,
  since `answer()` already wrote them the instant she picked an option, not
  when she taps back to the board.
- **Three small, precisely-scoped guards on shared code**, and nothing
  else in the ordinary quiz path changed: `go()`'s auto-`finishQuiz`-on-
  leave hook, `saveRound()`, and `persistRound()` all skip when
  `quizState.ladder` is set — the ladder handles its own return-to-board
  and its own log, and without these guards each would fire a stray extra
  `log` or try to resume a ladder tile as though it were an ordinary
  sequential round. All ladder-internal navigation passes `{back:true}` so
  the tile↔question shuttling never pollutes `HIST` — the generic back-chip
  still returns cleanly from the board to the subject screen.
- **No check-in, no mood ritual, no roundBand constellation.** This is
  meant to be quick and light — the board itself is the progress picture,
  and check-in is for the readiness-calibration research, which doesn't
  fit a "for fun" ten-tile board.

`tools/test_ladder.js` (same file, both apps) seeds its own 10-question
unit: the door gates on 6+/absent below it, the board deals exactly 10
ascending tiles all open, tapping a tile opens the real quiz screen with
the ladder header and no constellation, a wrong answer writes a real miss
and counts toward the lesson, leaving mid-question keeps the tile open,
finishing shows the tally/points/real-XP and writes exactly one log, Play
again deals a fresh board, the mix-mode door draws from `__shuffle__` with
real source ids, and `modeLabel()` names it for the day view.

### A fuller sky, and "Do now" (v155 / Wayfinder v136, both apps)

Chris liked the starfield in a screenshot from the v154 work and asked for
more of it: "add more stars, make them sprinkled with color." Two small
changes, both `.skyfx`, dark mode only.

- **A 4th twinkle layer.** `.tw`'s shared box-shadow list (the one 3×3px
  element reused via `.t2`/`.t3`'s `transform: translate()+scale()`) doubled
  from 14 points to 28, and a new `.t4` layer was added on its own phase and
  offset — 112 visible points across four layers, up from 42.
- **A minority of the points now carry real color** instead of plain white:
  hot blue-white, cool gold, a rare warm rose, mint, lavender — the same
  variation actual starlight has by temperature, so it reads as a richer sky
  rather than scattered confetti. Roughly one point in five is colored; the
  rest stay white on purpose, or the field stops reading as stars.
- CSS box-shadow already supports a distinct colour per shadow in one list,
  so this needed no new elements — just more entries in the one list every
  layer already shares.

**"Do now"** — a small caps eyebrow above "The daily three" on Today, same
size and weight as a date header (`.eyebrow`, 10.5px). `cardButton()` grew
an optional 4th argument; every other call site is unaffected since the
argument is only ever passed for the daily three's door.

### After the quiz (v154 / Wayfinder v135, both apps)

Chris, having lived with v150's "back to the lesson" behavior: "after a
quiz is completed, we want to go back to the subject page from which they
came in case there is more quizzes or stuff to study." This reverses the
v150 landing rule — a real correction from using it, not a taste call.

- **`finishQuiz`'s modal now opens over the SUBJECT page**, not the
  specific lesson: `go('unit',{classId})` instead of the old
  `lessonHome()`, which used to open the shelf with that lesson's stop
  expanded. Review rounds still land in the Growth Zone and the daily
  three on Today — those are their own destinations, not an ordinary
  lesson quiz, and Chris's note was specifically about "a quiz".
- **`SCREENS.postmood`'s `leave()` simplified to match**: it always
  returns to the subject page for an ordinary round (`ctx.back` still
  wins for review/daily), dropping the old "stay on the lesson unless
  finished-and-missed" logic entirely. A miss no longer redirects her to
  the Growth Zone automatically — it is a tap away in the nav either way,
  and an automatic redirect was exactly what this fix removes.
- **`finishCards` follows the same rule** — flashcards finishing also
  lands on the subject page now, for the same reason: after any one
  activity, the door back to everything else in that subject is the
  useful one.
- **`lessonHome()` is gone** — all three call sites collapsed to a plain
  `go('unit',{classId})`, so there is no longer a function whose whole
  job was routing back into a specific lesson.
- The lesson itself is unaffected: its round status (`quizProgress()`),
  its map stop, and the gold pip when finished are exactly as v150 left
  them — she just isn't returned there automatically. Tapping into the
  bookshelf still opens right where she left off.

`tools/test_ux2.js` was rewritten for the new landing (a finished round's
modal opens over the subject page; the check-in leaves to the subject
page with rounds left AND with a miss AND once the lesson is done — the
lesson's own progress is then re-verified by reopening it, not by being
returned to it).

### Match, removed (v154 / Wayfinder v135, both apps)

Chris: "the matching game... isn't very helpful." Removed outright, not
hidden behind a flag — `SCREENS.match`, `matchState`, `MATCH_PAIRS`,
`MATCH_XP`, `matchCards()`, `matchLead()`, `matchLog()`, `matchDeal()`,
the `🃏 Match — pair the cards` door in `unitCard()`, and the `.mgrid`/
`.mt*` CSS. This was the first of the "low-hanging fruit" games (v145 /
Wayfinder v124) — the daily three, its neighbor from that same batch,
stays; it is a different mechanic (an ordinary quiz round, not a memory
game) and nothing here suggested removing it too.

- **`mixHash` is kept** — it was defined inside Match's block but is load-
  bearing well beyond it: swipe sort's daily deal, `pickRound()`'s
  Growth-Zone-last tie-break, and the plan-of-attack's affirmation swap
  (v151) all seed off it. Moved to its own short standalone definition
  with a comment naming what actually depends on it now.
- **`modeLabel()` keeps its `mode==='match'` case.** Real match sessions
  already exist in the girls' synced gists; removing the label would
  render old day-view entries with no name. Nothing plays a new one, but
  history still reads correctly — the same restraint as the retired
  orientation unit (schema v4 tombstones it; old records are read, never
  rewritten to hide what happened).
- No record type existed solely for Match (`mode:'match'` rode on the
  ordinary `log` type), so there is no migration and no tombstoning to
  do — the feature disappears from the door forward, and past sessions
  stay exactly as they were.

`tools/test_games.js` — the same file in both repos — dropped its Match
assertions and kept the daily-three ones; its header comment says why.

### Bunch the plan (v153 / Wayfinder v134, both apps)

Chris sent a screenshot from River's real Wayfinder: three subjects in
range of a test, so "What to study today" stacked six pieces — a `.plan`
card, then a full-width `🔀 Mixed round` button, repeated three times —
and asked to "bunch subjects". The button now lives **inside** its
subject's own card (`d.appendChild(sh)`, not `root.appendChild(sh)`), so
a ramped subject is one bordered block, not two. Three ramped subjects on
a real test week: six blocks → three.

- **`stopPropagation` on the button's click.** The card itself already
  opens the subject on a tap; nesting the button inside it means a tap on
  the button would otherwise also bubble to the card and re-navigate to
  the subject a beat after the mixed round started. Verified: the button
  alone launches `__shuffle__`, nothing else fires.
- `.rampbtn`'s margin moved from `margin-bottom` (spacing itself off the
  NEXT card, back when it was a sibling) to `.plan .rampbtn{margin-top:
  var(--gap-row)}` — spacing itself off the `why` line above it, inside
  the card it now lives in.
- An unramped subject's card is untouched — the button only ever appends
  when `p.ramp` is true, same as before.

### Font and spacing on the plan (v152 / Wayfinder v133, both apps)

Two small fixes to the perch from v151, both Chris and Kat, both real
bugs rather than taste calls.

- **The companion's line was 15px** (17px only in the affirmation swap
  state), too small for the tab's new lead element. Now **17px in both
  states** — the plan line and the affirmation read at the same size, so
  swapping between them is not also a size jump.
- **The mixed-round button had no bottom margin.** `studyPlan()`'s ramp
  case appends `🔀 Mixed round` directly under a subject's `.plan` card;
  the card supplies the 10px gap ABOVE the button (its own margin-bottom),
  but the button had none below, so the next subject's card sat flush
  against it — "borders on the next shown subject… looks crowded". The
  button now carries `.rampbtn` (`margin-bottom:var(--gap-row)`), the same
  10px every `.plan` card already uses, so a ramp subject reads no denser
  than an ordinary one.

### The plan of attack (v151 / Wayfinder v132, both apps)

Chris, after v150: on Study, replace "Pick up the thread" with the
companion, since it says the same thing, and make it a plan of attack;
remove the affirmations, which the girls were not engaging with, but let
the companion "swap out sometimes" with one.

Study now OPENS on the perch. The companion's line is the thread itself —
`threadTarget()`'s answer (due reviews, then a test inside three days,
then the open lesson, then the top of the plan), said in the companion's
voice — and the perch is the door (`.perch.plan.tap`, `role=button`,
keyboard-reachable, a chevron in the bubble). The thread hero and its
divider are gone; `threadTarget()` stays for the `#thread` home-screen
shortcut. The lesson case is new copy: "You are 2 rounds from finishing
Topic 2 · 2-3 Factored Form. That is the place to start", from
`quizProgress()`, straight into that quiz.

**The affirmation card is gone; the affirmation is not.** Roughly one day
in three (`mixHash('plan:'+date) % 3`, deterministic so it does not
reshuffle on render) the companion says `affirmationFor(date)` instead of
the plan, set in Fraunces (`.perch.plan.aff`) so it reads as a line, not a
task, and it is not a door. **Never over a due review or a close test** —
those are the plan of attack, and the swap only happens when the thread is
a lesson, the plan, or nothing. The research grounding in "The psychology
features" still holds for the pool; what changed is the delivery: a
creature saying it sometimes, not a card with two buttons and XP. The
`affirm` records, their XP in `stats()` and the parent view's "Morning
lines read" row stay as history; nothing writes new ones.

**No companion chosen, same perch.** `companionOf()` returns null when the
companion is off, so the perch falls back to the app's own star (`✦`,
named "Plan of attack") — the plan must never be missing just because a
creature was not picked. The weekly aim sits directly under the perch,
unchanged: it is hers.

`tools/test_plan.js` (same file, both apps): the affirmation card and the
thread divider are gone, Study opens on the perch, a due day says the
thread and taps to the Growth Zone, a swap day with nothing due says the
day's affirmation and is not a door, a plain day says the plan and is,
and the no-companion perch carries the star.

### Practice, then the test (v150 / Wayfinder v131, both apps)

Chris reviewed both apps with Kat and sent nine notes, to be read "as a UX
and UI expert who builds kid learning apps". All nine shipped together,
engine, identical in both apps; every one is a rule, not a preference.

**Status on the doors.** A door says where she is with it, or it is just a
picture. `cardsProgress(u)` is the best single run through the deck
("4 of 13 seen" → "✓ deck done"); `quizProgress(u)` is the quiz in
ROUNDS, because the round is the unit she experiences — 16 questions in
rounds of 5 is four quizzes, and the door reads "Quiz · round 2 of 4 · 7 of
16 questions met · 3 rounds to go" with a bar. Rounds done is floored from
questions met; `pickRound` serves least-practised first, so k clean rounds
meet k×size questions and the count is exact until the lesson is done. A
round she leaves early counts its questions, never itself.

- **`seen` and `deck` ride on cards logs from v150.** Earlier logs kept only
  xp (seen×5, capped at 150), so a run under the cap is recovered exactly
  and one at the cap counts as 30 — a floor, never an invention.
- **"Met" means met in the QUIZ.** Kat's rule, and the biggest change:
  Beat the clock is practice, and a question she has only raced no longer
  moves the map, the shelf count, the gilt spine or the crest. `qstat.plain`
  counts untimed sightings (`answer()` adds one when `!quizState.timed`;
  `gradeGuide()` always adds one) and `unitAttempted()` reads it through
  `qstatPlain()`, which treats a tally written before the field existed as
  all-plain — so nothing already finished un-does, and only clock-only
  attempts made from here on stop counting.

**Practice, then the test.** The unit card has two labelled sections
(`.seclab`): **Practice** — Flashcards and Beat the clock as tiles, then
Match, Sort, Star sky, the Bee — and **Test yourself** — the quiz as one wide
door (`quizDoor()`, `.qdoor`, the `.door` layout with the quiz drawing),
last on the card. The order on the card is the order of the work, and the
quiz is deliberately not a third tile: the thing that finishes a lesson
should not look like one more way to practise it. A finished lesson's door
says "finished ✓" and stays open — another round is review, never a lock.

**The details fold behind the title.** Counts, the time estimate and the
source are grown-up facts; they sat between her and the doors on every
card. The title is now a 44px button (`.ttl`, `aria-expanded`) that opens
`.dtl`. **"What this covers" is gone from her side** (Chris: the kids will
not read it); `SCREENS.brief` stays for the review queue.

**The lesson opens under its own stop.** `topicMap()` takes an `openNode`
and appends it directly after the matching `.stop`, so what was tapped and
what opened are never a screen apart — `SCREENS.shelf` builds the card
first and passes it in. `.tmap>.card` is positioned so it paints over the
spine line. `#shelfopen` and the scroll-into-view from v138 are unchanged.

**After a round, back to the lesson.** `lessonHome(unitId, classId)` opens
a book lesson on its shelf with its own stop open, else the subject screen.
`finishQuiz` lands there (the results modal opens over the next round's
door) and `SCREENS.postmood`'s `leave()` returns there while rounds remain
— **even with a miss**. The Growth Zone is the destination only once the
lesson is finished and something was missed; review rounds and the daily
three keep their own `back`. The results say "Round 1 of 3 · 2 more to
finish the lesson" so the next round is named before she leaves.

**A test prompt is a door to the Growth Zone for its subject.**
`goGrowthFor(cid)` sets `gzFilter` to the subject when it has anything on
the ladder (an empty filter would be a chip for nothing) and opens Growth.
Wired on: Coming up test rows (and exam events carrying a `classId`), the
subject screen's upcoming-tests rows, the brief's ledger test rows
(single-test days carry `cid`), and the runway's head (`.rwhead`, a button
around the eyebrow and heading).

**Today, streamlined; the timetable lives on Study.** Chris: "getting
crowded visually and the monochromatic scheme isn't helping… okay to
remove things with little to no value", and "move the schedule line up in
Today to Study — it looks better and does the same thing".

- **The day's line-up IS the subject list.** Study's tile grid is gone;
  `.period.tap` rows in the day's order (each a button to its subject, the
  live one painted with NOW, the old tile's units/accuracy/goal line as
  `.dt`, the start time as `.tm`) replace it. A subject with no period on
  the shown day — a club here, an off-rotation class in Wayfinder — follows
  the line-up with its days (`daysFor`) or "Club" where the time goes, so
  nothing she studies is ever missing. A day off shows the weekday order
  (Wayfinder: the next school day's) with nothing painted. Registered clubs
  went with it. Breaks and bookends are not subjects and stay off.
- **Today keeps what is about today.** The day card wears the live (or
  about-to-start) class's subject hue (`subj-a`, direction A carried to
  the top of the tab); events are pinned directly under it, and an event
  pinned there is dropped from Coming up rather than said twice. **Early
  release moved onto the day card** (`.erline`, warm) because the pick-up
  row that carried it left with the timetable — never the usual time, "not
  published yet" until the school says. Student hours and tutoring share
  one quiet "Extra help today" card (both keyed on the real weekday; hours
  only on a school day). **"On the horizon" is gone**: the next milestone is
  one quiet Coming up row when within three weeks, and the quarter
  countdown row is not printed at all — the header names the quarter, and
  a number that only counts down is scorekeeping.

Measured (`tools/contrast_ux2.js`, accent × theme): section labels 6.44:1
worst, the door's status line 4.83:1, the done tile's status 5.71:1, the
day card's text and early-release line on the subject wash 6.60:1 and
7.55:1. One trap: `.erline` was first written as a bare class and lost to
`.card p` on specificity — it rendered muted, not warm, and only the probe
noticing the two ratios were identical caught it. It is `.card p.erline`.

`tools/test_ux2.js` (same file, both apps) seeds its own three-lesson
series and walks all of it: the card inside the map under its stop, the
section order, the folded details, a full deck run marking the tile done
(and a pre-v150 log read back from xp), a timed round leaving "0 of 12 met",
a legacy qstat still counting, round 1 → "round 2 of 3" on the door and the
stop, the check-in returning to the lesson despite a miss, the finished
lesson going to Growth, and all three test prompts landing on Growth with
the subject filter set. `test_foldtt.js` now tests the Study line-up;
`test_horizon.js` the folded row; `test_tutoring.js`, `test_clubs.js` and
`test_asl.js` were moved to the new surfaces.

> Stale before this work and left alone: `test_guide.js`'s resume check
> (it reads `order[0]` from a round the v117 resume path restores whole)
> and `test_polish.js` (the retired hero). `test_alg_topic2.js` and
> `test_newcontent.js` were failing since v149 on slider questions (one
> option by contract; no `.opt` to tap) and were fixed here.

### The number line (v149 / Wayfinder v130, both apps)

The fourth game, and the first new QUESTION KIND since analogies. `kind:'slider'`
draws a number line and she drags a marker to where the number belongs;
right means within `line.tol` of `line.ans`. Placing numbers on a line is the
best-evidenced activity there is for number sense, and the same widget does
estimation for physics: guess first, then compute.

**The contract mirrors `spell` everywhere else**, which is what made it
cheap: `opts:[<answer as text>]`, `ans:0`, and a `line` object the engine
reads — `{lo, hi, ans, tol, step?, ticks?, labels?, unit?}`. So misses, qstats,
the day view's `items`, the review queue and the Growth Zone all read the
answer as they read any other question, and a missed slider comes back live
(`missAsQuestion` falls through to the unit for anything with fewer than
four options) with its line intact. `-4` is the off-the-mark sentinel; her
value lives on `quizState.sliderVal` so a hint re-render never moves the
marker; **never served in a timed round** (dragging against a countdown
tests dragging) — the same filter as `spell`.

- **The control is a native range input over a hand-drawn track.** Chrome
  moves a 28px thumb's centre from 14px to width−14px, so every tick,
  label and marker is placed with one `calc()` and the thumb sits exactly on
  the value it reads. Touch-friendly, keyboard-accessible, no library.
- **Place it stays disabled until she has moved the marker.** Starting at
  `lo` and allowing an immediate tap would let a wrong answer happen by
  accident.
- **The answered view shows both markers**, hers and the answer, and says
  "You put it at 0.77 · it belongs at 0.65" — the gap is the lesson, so it
  is drawn rather than described.
- **Tolerance is a content decision and the checker polices it**: `0 < tol <
  a quarter of the line`, and `step` never coarser than twice `tol`. River's
  hundredths questions zoom the line (0.3 to 0.4) so a thumb-width on a
  phone is never the difference between right and wrong.
- `check_content.py` validates the line; `unit_common.slider()` authors one
  with opts derived from the line and its step's decimals.

**Content, this app**: four estimation questions on `Kinematics 1 · Equations
of Motion` (fallen distance after 2 s, braking distance from 20 m/s, height
of a 15 m/s throw, a sled's speed after 5 s — every answer computed in the
builder, never typed) and three on `Topic 2 · 2-1 Vertex Form` (where the
vertex sits; the sign of h is the whole trap, and placing −3 instead of 3
is visible on a line in a way a wrong option is not). Both files re-draft
once (`libv` bumped). River's twelve-decimal unit is in wayfinder/CLAUDE.md.

> The physics file's ids ran `q1…q18`, not `q0…`, and the first append
> minted a duplicate `q18` — the checker caught it. New ids are minted from
> `max(existing)+1`, never from `len()`.

`tools/test_numberline.js` (same file, both apps) seeds its own three-slider
unit so it never depends on which app's content carries sliders: the timed
filter, the rendered control's bounds and ticks, dragging enabling Place it,
a re-render keeping the marker, the −4 sentinel with her value in the miss
and the day-view item, a within-tolerance hit writing no miss, and the miss
coming back in the Growth Zone as a slider.

**Spot-the-flaw is the last of the cheap tier.** Content-heavy; still on the list.

### `kind:'dress'` (v148 / Wayfinder v127, engine in both apps)

A day she dresses differently for — Picture Day, a Spirit Week theme — is
an event `kind` of its own: it pins on Today with a `Dress` label, never
quiet, and lists in Coming up. Built for River's Cub Hub (see
wayfinder/CLAUDE.md, same section); this app carries the kind with no
content yet. When the upper-school newsletter lists one, it goes in
`CAL.events` like any other event.

### Swipe sort (v146 / Wayfinder v125, both apps)

The third cheap game, and the first that needed authored content. Two
buckets, one card at a time, swipe left or right (or tap a side). The
material is the category judgement itself — observation or inference,
scalar or vector, changed-on-purpose or measured — which is what the tests
actually ask and what a four-option quiz reaches only sideways.

**Sets ride on the unit**: `u.sorts = [{id, title, a, b, items:[{t, k:'a'|'b',
why}]}]`, left is always `a`. So a set drafts, approves and shelves with its
unit, `unitDelta` treats `sorts` as a meta change (re-approval shows only
the changed sets), and `SCREENS.reviewunit` lists every item with its
bucket — nothing reaches her unread. Adding a set to a shipped file bumps
`libv`, so the five units below re-draft once. Rules that are the point:

- **A wrong swipe is information, not a fault.** The card turns, says which
  bucket it belonged in and why, waits for a tap, and goes to the back of the
  pile — the round ends only when every card is in its place. Nothing
  breaks. No buzz on a miss; the right-answer buzz on a hit.
- **Speed is hers.** An elapsed clock, never a countdown.
- **One log** (`mode:'sort'`) updated in place as cards land, so leaving
  keeps what she earned; `correct` is right-first-time, XP flat per
  first-time-right (`SORT_XP` 3), no speed bonus.
- **Never on the review ladder.** A sort item is not a question record and
  never becomes a miss. The quiz owns the ladder.
- **Date-seeded with `mixHash`**, same pile all day, fresh tomorrow;
  "Again" re-salts.
- **An item may not name its own bucket.** `check_content.py` errors on it
  (first word of either label, five letters or more, inside the item
  text) — the sort-set form of the glossed-stem rule. It also requires 6+
  items, 2+ per bucket, unique text, and a `why` on each.
- Bucket plates use `--text` on the accent wash, the pair the chip fix
  settled on; a hit or miss borrows `--good` / `--bad`.

**The first five sets**, each 10–12 fresh items, none lifted from the
unit's own questions:

| App | Unit | Set |
|---|---|---|
| Wayfinder | Quiz 1: Thinking Like a Scientist | Observation or inference? |
| Wayfinder | Quiz 1 Part 2: Measurement | Quantitative or qualitative? |
| Wayfinder | Quiz 1 Part 3: Variables | Changed on purpose, or measured at the end |
| Ad Astra | Kinematics 1 · Describing Motion | Scalar or vector? |
| Ad Astra | Kinematics 1 · Motion Graphs | Which graph is it true of? (position–time / velocity–time) |

The variables set names the experiment inside every item ("Testing whether
salt changes how fast ice melts: the amount of salt…") because the pile
shuffles and a returned card can arrive far from its partner — the
standalone rule, applied to a game. The scalar/vector set mixes named
quantities (velocity, acceleration) with described ones (“she ended up
3 km east of home”) so it tests the concept, not the glossary.

`tools/test_sort.js` (same file, both apps): the door on the card and on
the shelf, the deal, a right tap counting and logging in place, a wrong
tap's verdict/why/Got-it and the card returning to the back, pointer
swipes (a short drag snaps back, a long one sorts), the finish tally at
(n−1)×3 XP with the returned card named, Again reordering, the review
queue showing the set, and `unitDelta` flagging a sorts change.

**Next**: the number line (`kind:'slider'`) needs engine plus content;
spot-the-flaw is content-heavy. Both are still on the list.

### Match, and the daily three (v145 / Wayfinder v124, both apps)

Chris asked for learning games and picked the low-hanging fruit first. Two
shipped together, both engine, both zero-content: they run on the decks and
questions the girls already have. Swipe sort and the number line come next
and need authored content; spot-the-flaw after that.

**Match** (`SCREENS.match`, `matchCards`, `matchDeal`, `matchLog`): terms
and definitions face down in a 3-across grid, find the pairs. A secondary
button under the three mode tiles on any deck with 4+ matchable cards —
Star sky's door, same weight, never a fourth tile (the row is measured for
three). Rules that are the point:

- **One log, updated in place** (`mode:'match'`, `logId` on `matchState`),
  written on every pair found, so leaving early keeps her minutes and XP.
  Star sky's rule. `flips` rides on the log as a number for the day view,
  never as a verdict on screen.
- **A wrong flip is nothing, and it stays up until her next tap.** The first
  build turned a wrong pair back after 750ms; Chris caught it live — the
  second tile "flips over too fast to read it". A timer cannot know how long
  a definition takes to read, so there is none: the pair stays face-up, the
  header says "tap any tile to carry on", and her next tap turns the pair
  back and (if it landed on a fresh tile) brings that tile up in the same
  tap. No penalty, no count of misses, the right-answer buzz `[12,40,12]` on
  a match and silence on a miss — the phone never scolds.
- **Flat XP per pair** (`MATCH_XP` 4, so 24 for a full six), the order of a
  flashcard run, and no speed bonus: racing a memory game teaches nothing.
- **Date-seeded**: the same six all day, a fresh six tomorrow, nothing
  stored. "Play again" re-salts within the day, and the button says which it
  can do — "a fresh six" on a deck of more than six, "same pairs, new places"
  on a deck of exactly six.
- **Ponder cards and picture-only cards are skipped** (a prompt is not a
  definition; the ASL alphabet cannot be matched to text), and the def tile
  shows the def's `**bold lead**` only — term ↔ meaning, not term ↔ paragraph.

> ⚠️ **Seed with `mixHash` (FNV-1a), never `hashStr`.** `hashStr` is a
> polynomial roll: changing the salt in front of a card id adds the same
> constant to every key, so the relative order never changes. The first
> build dealt the identical six for every salt — consecutive ids, at that —
> and `test_games.js` caught it. `mixHash` xor-multiplies, so the salt
> reaches every later character. The daily three's tie-break uses it too.

**The daily three** (`dailyPicks`, `buildDailyUnit`, `dailyDone`,
`dailySquares`, `dailyShareButton`): one tiny fixed ritual on Today, under
the parked-round door and above everything else, because a habit needs a
door that is always in the same place. Three questions, one per subject
where she has approved units, subjects rotating with the date and the
least-practised question winning inside each. Served as an ordinary round
with the synthetic id `__daily__` — so it skips the check-in like a shuffle
round, misses land in the Growth Zone on their REAL unit, qstats credit the
real unit, `realUnit()` keeps it out of save/resume, and `finishQuiz`'s
existing `_srcUnit` pairing settles any laddered question it re-asks.

- **Done is done.** The door becomes a quiet card — "The daily three ·
  done ✦✦✦" — and stops asking. No streak, nothing gated, never more than
  three. A partial round leaves the door up.
- **The completion bonus scales with its length** (3 of 5 → 30, so 60 XP
  for a clean run). Unscaled, a one-minute ritual paid 80 against a full
  quiz round's 65 at 4 of 5, which would quietly cheapen the quiz. Only
  `__daily__` scales; nothing else moved.
- **The share is one plain line** through the Web Share API (the backup
  already uses it), else the clipboard, else a toast: `✦✦✦ Ad Astra · The
  daily three · Sep 2 · done`. It says done, never a score — what goes to
  the family thread is the ritual, not the marks. The results modal shows
  the three squares and the share button above the companion; the
  constellation above already shows which stars lit.
- The quiz's Back and the results/mood return path go to Today for the
  daily, not to a `__all__` unit screen.

`tools/test_games.js` (same file, both apps): the Match door on a rich deck
and its absence on a thin one, 12 face-down 44px tiles, a wrong pair turning
back with nothing logged, a right pair logging in place, a full game keeping
ONE log at 24 XP, Play again dealing a genuinely different six; then the
daily door, three questions from three subjects identical all day and
different tomorrow, the round skipping the check-in, a deliberate miss
landing on its real unit and subject, 20 XP at 2 of 3, three squares and a
share button in the modal, the done card back on Today, and a share line
with no score in it.

> `tools/test_polish.js` fails two checks in BOTH apps on the state before
> this work ("thread hero present", "check-in starts itself") — the hero it
> looks for was retired in v125 / Wayfinder v108. Stale test, not a
> regression; left for a separate pass.

### The Growth Zone, focused (v144 / Wayfinder v123, both apps)

Chris: the Growth Zone had grown large and unappealing, and in test week
there was no way to pick "just maths, and just the recent material that
will be on the test" — which is the smart use of the time. Three changes
to `SCREENS.growth`, engine, identical in both apps.

**Chips scope the WHOLE ladder, not the due card.** They used to live
inside the due card, appear only when due questions spanned more than one
subject, and cover only what was due. Now a row above the card — an
"Everything · N" reset, then subjects ranked by nearest unscored test —
filters both lists and both review doors. Inside a subject a second row
lists its units, ranked **most recently missed first**, which is the honest
proxy for "the recent material". One subject on the ladder needs no chooser
and is implicitly chosen, so its unit chips still appear. The filter is
session-scoped (`gzFilter`), never stored: she picks Algebra, reviews,
comes back and it is still Algebra.

> ⚠️ **Rank units by `on`, never by `updatedAt`.** `put()` re-stamps
> `updatedAt` on every write, so a review round would bounce a weeks-old
> unit back to the top of "recent". `on` is set when the miss is born and
> survives every reschedule (`answer()` keeps `was.on` on a re-miss). The
> first build used `updatedAt` and the test caught the inversion.

**A second door: "Review all N · ahead of time."** Everything in the
filter, due or not — the test-week door. `buildReviewUnit(opt)` gained
`unitId` and `all`; with `all`, due questions still come first, then lowest
box. No new ladder rule was needed: `finishQuiz` already promotes a laddered
question on ANY correct sighting in an ordinary round and resets it on a
miss, so an early review settles through the same code. Verified: two box-3
misses reviewed six days early both cleared. The door renders as the
primary button only when nothing is due, so the daily habit is never
upstaged. The old "📄 Study guide" chip is gone; a guide unit is just a unit
chip wearing 📄.

**Rows fold.** A row is the question (clamped to two lines) and its ladder
bar; a tap on the head (`.mhead`, 44px, `aria-expanded`) opens the answer,
what she chose, the explanation and any graph. Measured on the seeded
screen: folded is under 70% of the fully open height. Inside one subject
the group header is dropped — it would only repeat the chip. Explanations
now go through `richify()`, so a `**bold**` run renders as bold; the old
screen printed the asterisks.

- **The selected chip's text is `--text`, not `--ac-fg`.** The nav's
  `--ac-fg`-on-`--ac-8` pill is fine on the nav; the same pair over the
  light paper measured **4.41:1** with the aqua accent — the wash trap
  `.felt` hit in v84. Wash + accent border carry the selection.
  `tools/contrast_gzchip.js` sweeps accent × sky × theme for the selected
  and unselected chip: worst **12.4:1** here, 13.4:1 in Wayfinder.
- `tools/test_batch6.js`'s Growth section was rewritten to the new
  contract (a chip filters; the primary button then starts the scoped
  round), and its first-action threshold moved from 320px to 380px: the
  chip row above the card is itself a row of actions.
- `tools/test_gzfilter.js` (same file, both apps): seeds two subjects and
  three units with mixed due dates and first-missed dates, and walks the
  reset chip, subject chip, unit ranking, the ahead-of-time door becoming
  primary when nothing is due, the scoped round, the ladder clearing early
  reviews, the filter surviving navigation, the fold ratio, and 44px on
  every chip and row head.

> A probe I wrote first for the chip reported 15:1 and passed. Chrome had
> returned `color(srgb 0.15 0.41 0.37)` and my regex read the floats as
> 0–255. `tools/README.md` already says this; `contrast_batch6.js` already
> parses it. Reuse the parser, do not write a new one.

### Her teacher's sheet, all of it (v143)

`Equations.docx` — the real handout, found in the Physics 8 Drive folder
after v142 shipped the textbook's version. It replaces that transcription
outright, per the `SHEETS` rule that a sheet is *the teacher's own reference
sheet, transcribed*.

**Getting the equations out took parsing, not extraction.** Drive's
`read_file_content` returned only the eight section headings — General /
Kinematics / Newton's Laws / Work and Energy / Impulse and Momentum / Waves
and Light / Electric Circuits / Physical Constants — and nothing between
them, because every equation is an **OMML** expression (`<m:oMath>`), which
Drive's text extractor drops silently. A `.docx` is a zip: downloading it,
unzipping `word/document.xml` and walking the `m:` namespace recovered all
56 expressions exactly (fractions, sub/superscripts, radicals, the `|b|`
delimiter pair), with zero images to render. **If a Word document comes back
as headings with nothing under them, look for OMML before assuming the file
is empty or scanned.**

- **It is the WHOLE YEAR, not kinematics** — Newton's Laws, energy, momentum,
  waves and optics, circuits, constants. All of it ships now rather than
  being held back until her class reaches each unit: it is a reference sheet,
  she has the paper copy already, and gating it would be the app deciding
  what she is allowed to look up.
- **Her notation, not the book's.** The sheet writes `Δx`, `v_i`, `v_f`; the
  textbook writes `d − d₀`, `v₀`, `v`. The transcription keeps hers, and the
  `Notation` block (ours, kept from v142 and now earning its place three
  times over) says the two are the same quantities.
- **The sign of g genuinely conflicts between her two sources, and the sheet
  says so.** Her teacher's sheet builds the minus in — `g = −9.8 m/s² ≈ −10
  m/s²`; the textbook writes `g = +9.80` and puts the minus in the equation.
  Neither is wrong, and a student who mixes them loses marks quietly, so the
  Notation block names both and tells her to use her class's convention.
- **The missing-quantity labels are ours; every equation is hers.** Her five
  kinematics equations map onto missing Δx / missing a (twice — two forms of
  the same relation) / missing `v_f` / missing t, which is exactly how
  `phys-kinematics-equations.json` already teaches choosing between them.
  Labelling is not editing.
- **Two things on the sheet were transcribed as printed rather than
  "corrected".** `Δp = −Δp` is literally what she has on paper — shorthand
  for one object's momentum change being minus the other's, with the
  subscripted `m₂Δv₂ = −m₁Δv₁` on the next line — so the label carries the
  meaning and the equation stays as issued. And `tan θ` is absent from her
  Physical Constants block; it was not added, because a sheet with extras on
  it is no longer the sheet she is holding.
- **Unicode subscripts where they exist, `_x` where they do not** — the
  convention `algeo`'s `A_B`/`P_B` already set. `F_net`, `v_i`, `d_o` and
  `m₁v₁_i` all read cleanly at 390px; verified nothing overflows (`.frow` is
  `flex-direction:column` and wraps).
- Two blocks kept from v142 sit under the teacher's sections and are
  **labelled as the textbook's** in their own headings, so provenance is
  visible on screen rather than only in this file.

`tools/test_phys_ch3.js` now asserts all eight of her section headings, all
five kinematics equations verbatim, a sample from each later unit, the
negative g (and that the textbook's +9.80 is gone), the notation block naming
the g conflict, and that the textbook blocks say they are the textbook's.

### The lesson you meant (v138 / Wayfinder v115, both apps)

Chris asked for a UX review; its top finding was his own report made
precise: picking a lesson on the topic map could open the WRONG one without
anyone noticing, because three screens in a row hid the lesson's identity.
Tapping a map stop gave nearly no feedback at the tap point (`.stop.here`
was a 4px ring of 8%-alpha accent around the pip); the opened card rendered
below the entire map — off-screen on any topic with 5+ lessons, since
`onPick` re-rendered without scrolling; and the check-in screen never named
the unit, so the last screen before the round said nothing about which
lesson was about to be quizzed. Three fixes, all engine, shipped to both
apps together:

- **The opened card scrolls into view on pick.** The card carries
  `id:'shelfopen'`; `onPick` scrolls it into view after the re-render,
  `behavior:'smooth'` gated on `prefers-reduced-motion` like every other
  motion in the app, with a small `scrollMarginTop` so it doesn't kiss the
  viewport edge.
- **The selected map row is unmistakable**: full-row `--ac-8` wash, title in
  `--ac-fg`, and the sub-label steps up from `--faint` to `--muted` — the
  same tint trap `.felt` documented in v84 (`--faint` over `--ac-8` fails
  4.5:1). Measured across all 12 subject palettes × both themes in both
  apps: worst `.t` 6.63:1, worst `.s` 4.95:1 — and the `--muted` step-up was
  load-bearing, not precautionary.
- **The check-in names the unit** — an eyebrow above "Before you start"
  reading `📖 <unit title>`, plus ` · Beat the clock` when timed. The
  screen already carries the subject accent, so it colours itself. Review
  and shuffle rounds still skip the check-in entirely, so this adds no
  friction to the daily habit loop.

`tools/test_shelfpick.js` (same file, both apps) covers all three: a
7-lesson shelf, tapping lesson 5, asserting the row visibly selects (real
computed background, not a pip ring), the page actually scrolled, the opened
card is the tapped lesson's, and the check-in names the unit — with Beat the
clock named only in timed mode.

### Flag this question (v136 / Wayfinder v112, both apps)

Chris asked for a way for the girls to flag a question they think might be
wrong, so he can remove it from the material or explain it to them. Every
answered question (right or wrong, in an ordinary round, a Growth Zone
review, or a shuffle round) gets a quiet "🚩 Something wrong with this
question?" ghost button under its explanation. Tapping it opens a modal with
an optional textarea — say what seems off, or just flag it — and writes one
`flag` record (`{unitId, classId, qid, q, note, date}`). The button then
relabels itself "🚩 Flagged for a grown-up" and disables, so she can't
double-flag the same question, and gets no other feedback: no XP, no
Growth Zone entry, nothing gamified.

- **This is not the Growth Zone.** The Growth Zone is about what SHE knows;
  a flag is about whether the QUESTION ITSELF is right — a typo'd answer key,
  a confusing scenario, a graph that doesn't match its own text. The two
  systems don't touch: flagging changes nothing about her tally, her ladder,
  or her XP.
- **Nothing happens automatically.** A flag only ever surfaces to a
  grown-up; it never edits, hides, or skips the question by itself. The
  parent view gets an accent card ("N questions were flagged") above the
  wellbeing section, leading to `SCREENS.flagged` — same subject-grouped
  layout as the Growth Zone cleanup tool, with the question, her optional
  note in quotes, and two actions: **Remove the question** (filters it out
  of the live unit's `questions[]` for good, and — the one bit of cleanup
  this needs that Growth Zone cleanup didn't — tombstones any existing
  `miss` record for that unit/qid too, so a question pulled for being wrong
  can't keep resurfacing in the Growth Zone from an old snapshotted miss)
  or **Dismiss — it checked out** (just softDeletes the flag, question
  untouched, for when Chris looks and it's actually fine).
- **`_srcUnit`/`_srcClass`/`_srcQid` are used exactly like the "see it again
  tomorrow" 🌱 button already does**, so a flag raised mid-review-round or
  mid-shuffle-round correctly attributes to the real unit and question, not
  a synthetic round id.
- **Excluded on a rescue-round variant** (`q._rescue`) — a variant is a
  sub-field of another question (`q.variant`), not a top-level array entry,
  so there's no clean "remove this" target. If a variant itself is wrong,
  flagging the original question it came from is the door.
- **Not in `PROGRESS_TYPES`.** A flag is a content-correctness signal, not
  her activity — Fresh start leaves it alone, same as units, assessments,
  prefs and roster.
- `tools/test_flag.js` covers the whole loop both ways: flagging a right
  answer and a wrong one, the note saving, the no-double-flag guard, the
  parent card appearing, removing (unit shrinks by exactly one question, the
  matching miss is tombstoned, the flag clears) and dismissing (flag clears,
  question and unit untouched).

### The round, drawn (v89 / Wayfinder v71, both apps)

River asked for something game-like in the quizzes; Chris wanted nothing too
gamey. Two additions came out of a prototype she played first
(`wayfinder/prototype.html`), and both sit on the intrinsic side of the line:
they make effort legible, they never price it.

**The round bar is a constellation.** `roundBand()` replaces the row of `✦`
glyphs with an SVG band: every question is a star, answering lights it and
draws the line to the one before, so a finished round is a shape. Positions
come from `roundPoints()`, seeded by a stable hash of the unit id — a unit
always draws the same shape and different units differ, but nothing is stored
and nothing is collected.

- **A missed question still lights its star**, just dimmer, and its segment
  still draws. Nothing breaks and nothing is taken away — the Sky Map rule.
- **Deliberately UNNAMED.** The Sky Map names constellations and one there
  means a week she showed up five days of seven. A round happens several times
  a day; naming those too would spend the Sky Map's currency.

**The topic map** replaces the shelf's contents list — `topicMap()`, one stop
per part on a left rail, coverage on each, the tapped lesson opening as a full
`unitCard()` **below** the map so the path stays whole while she reads. One
spine, not a path above a duplicate list.

**The crest** (`crestEl()`, `.tcrest`) marks a topic that is genuinely over.

- **`capstone:true` is a content flag, never inferred.** A series with a
  capstone has a defined end — River's maths topics finish on a Topic Review.
  A vocabulary book that gains a lesson a week has no honest "finished", so it
  gets no crest rather than one that could later un-earn itself.
- **Earned by finishing the capstone itself**, so a lesson shipped afterwards
  can never take it back. Verified.
- Not currency: it cannot be spent, traded or bought, and nothing is gated.

**The round, redrawn (v91 / Wayfinder v73, both apps).** Two changes to the
screen she uses most, prototyped in `wayfinder/prototype2.html` before either
was built.

- **One slim tool row, not four stacked buttons.** Hint, Calculator, Sheet and
  Leave were four full-width `.btn-ghost`s under every question — measured at
  ~250px of furniture between her and the next question, now **72px**
  (`.tools`/`.tool`). They share the WIDTH, not the height: every tool still
  renders at 48px, four of them at 83px wide on a 390px screen, nothing
  clipped. The answers are now the only big targets on the screen.
  - **The hint keeps its price on the button** — "Hint −5". She must never buy
    one without being told what it costs.
  - **The sheet reads just "Sheet"** in the row; "DBQ essay rubric" does not
    fit a quarter of the width, and the subject screen still names it in full.
- **The round ends on the shape it drew.** The results modal opened on
  `${pct}%` in 28px Fraunces; it now opens on the finished constellation
  (`roundBand(u,{state,tall:true})`, 104px) with the score as one quiet
  `.tally` line — `4 of 5 · +65 XP · 2 sec`. **The fraction is said once**,
  not in a headline and a message and a box; the percentage is not printed at
  all (the parent view keeps it). The headline names COMPLETION, not the
  score, so it reads the same at 40% as at 100% — Sky Map rules.
  - `roundBand` gained an `opt.state`, so the band can be drawn from a state
    array after `quizState` is gone; `roundState(u)` is the live read. Same
    seed, so it is the shape she watched being drawn.
  - **A missed question still lights its star**, dim, and its segment still
    draws.

Measured across accent × sky × theme after the change: worst `.tool` label
**4.54:1** (Ad Astra) / 5.75:1 (Wayfinder), worst `.tally` 4.94 / 6.19 — all
clear. One trap on the way: `.tool` transitions its `color`, so a probe reading
`getComputedStyle` immediately after flipping the theme gets the INTERPOLATED
value and reports a failure the app does not have (it claimed 3.11:1).
`contrast_tools.js` now disables transitions first and asserts `--muted`
actually tracked the theme.

Three bugs the screenshots caught, all mine: the map's alternating zigzag left
~165px a side at 390px and River's lesson titles wrapped to four lines into the
spine (now a left rail); `.t`/`.s` were spans and ran together on one line
(now `display:block`); and **`.crest` was already the subject-header crest
ring** defined later in the sheet, which forced the block to 52×52 — renamed to
`.tcrest` rather than fought.

### The batch of six (v92 / Wayfinder v74)

Six improvements shipped together; all engine except where marked.

**Growth re-quiz + prioritization.** `buildReviewUnit(opt)` takes an optional
filter — `{classId}` for one subject, `{guide:true}` for questions that came
off a paper study guide. The Growth due card grows chips for both, but only
when the due list spans more than one subject (a one-subject list needs no
chooser), and the guide chip only when guide misses are a strict subset.
Subjects are ranked by **days to the nearest unscored test** (then count);
the same ranking orders the Due/Settling groups, whose headers say "· test in
N days" inside 14. The id stays `__review__` whichever door she uses, so the
ladder settles identically. "Learned for good" moved below the lists — state,
not action. The start button sits directly under the count now (the audit
measured 397px of preamble before the first action).

**Re-approvals show only the difference.** `unitDelta(old, new)` runs inside
`fetchLibrary()` — the ONE moment both copies exist — and its result rides the
re-drafted record as `chg` (ids for kept items, display text for removed ones,
since a removed item has no record left to read). `SCREENS.reviewunit` in chg
mode renders just the changed/new items (expanded), a summary sentence, the
removed list, and a "Show the whole unit" escape; the unit-level blocks
(parent note, summary, objectives) are hidden because they are exactly what
was already read. Approving deletes `chg` with `wasApproved`. In the ordinary
full view, **question rows now collapse to question + correct answer** — the
two things a read-through actually verifies — with options/explanation/
provenance one tap away per item. Cards stay full; they are the substance.

**The update bar.** The service workers **no longer `skipWaiting()` at
install** — a new worker used to take over mid-session the moment it
installed. It now waits; the page shows a dismissible "A new version is
ready" bar (`.swbar`, `offerUpdate()`), and the takeover happens when she
taps Refresh (a `'skip'` message → `skipWaiting()`) or on the next cold
start. The `controllerchange` reload is guarded by `swAccepted`, so nothing
ever yanks a mid-round quiz. Found while testing the swap: **a hung CDN fetch
(fonts) blocks every `<script>` after the stylesheet — the app simply never
finishes loading** on a captive-portal-style connection. The SW's CDN branch
is now bounded: cache, else network for 4s, else `Response.error()` and the
system font stack carries on. `tools/test_swflow.js` runs the whole flow for
real, bumping sw.js on disk and restoring it.

**The exam ramp.** A plan entry gains `ramp` when its subject has an unscored
assessment within 7 days AND 2+ units — inside test week the right work
changes *shape* (interleaved practice across all units; deciding which skill
a question wants is itself the tested skill), not just minutes. Study renders
a "Mixed round — all <subject> units" button under that plan card, and
`threadTarget()` hands the thread to the mixed round inside 3 days — **but
due reviews still outrank it**, always.

**How well you call it (THIS APP ONLY, deliberately).** A Stars card built
from `calibrationPairs()`: her last 10 readiness-vs-score pairs drawn as
hollow (felt) and filled (went) dots, one sentence naming the average gap's
direction. Rules that are the point: needs 4+ pairs so one odd day cannot
masquerade as a pattern; the direction is information about her gut, never a
verdict; second person throughout. Wayfinder keeps calibration parent-side —
9 is young to be handed a self-model chart; revisit if she asks.

**Audit fixes.** Clubs rows stop repeating the standard after-school time
(the audit counted "3:45" printed 25 times) — rows keep what DIFFERS, morning
clubs say so, the detail modal keeps everything. The Settings picker grids
(avatar / companion / celebration) collapse to `.pickrow` rows showing the
current choice — the screen rendered 52 buttons at once; nothing was removed,
only deferred behind one tap.

**tools/ is the pipeline's home now.** The Playwright harness (sweeps,
feature tests, contrast probes, the SW flow test, `serve.js`) and the content
builders + `check_content.py` live in each repo's `tools/`, not in session
scratch space that dies with the container. Never cached — the SW shell is a
fixed list. `tools/README.md` carries the hard-won probe rules (opaque-surface
compositing, transitions-off before reading colours, assert-the-knob-turned,
never wait on `load` across a SW swap).

Two Wayfinder parity gaps found and fixed on the way: its Growth list and its
review queue never rendered a miss's/question's `graph` (Ad Astra's did), and
its review queue didn't `richify()` explanations.

### The polish pass (v93 / Wayfinder v75, both apps)

Friction and look-and-feel, shipped together after the batch of six.

**The fonts live in the repo now** (`fonts/`, three woff2 latin subsets,
~176KB). They register under the SAME family names as before, so no other
CSS changed; they are in the SW SHELL and preloaded. The reason is not
aesthetics: the whole typographic identity used to arrive from Google's CDN
on every cold start, and on a captive-portal-style connection that meant
system fonts (or, before the v92 timeout, an app that never finished
loading). `tools/test_fonts.js` loads the app with EVERY non-localhost
request aborted and asserts all three faces render.

**Friction cuts, all measured behaviors (`tools/test_polish.js`):**
- *Pick up the thread* renders on Today as well as Study — the commonest
  intent of any open no longer costs a tab switch. Same `threadTarget()`,
  strip rules (a door, not a scoreboard).
- **A right answer's feedback card advances the round** (`.explain.go-on`
  clicks the Next button). Wrong answers deliberately do NOT — the
  explanation and walkthrough journey stays.
- **The check-in starts itself** once both taps land — after a 700ms beat
  (room to re-tap a mis-hit; readiness feeds calibration, so a polluted pair
  matters), armed once per visit, and **never on a low mood** — the care
  note and the real option to stop must get their moment. The button stays.
- The parent view says when it last synced — sync failures are swallowed by
  design (offline-first), which is right for her and wrong for a parent
  whose token died quietly.
- The live period row carries a progress line (`.pleft`) — how far through
  the period, white on the painted fill.
- The trusted-device gate skip already existed (a checkbox in the passcode
  modal) — checked before building it twice.

**Look and feel:**
- **The nav's active tab wears a tinted pill**, not just a colour —
  `.nav-btn.on` was the last place colour was the sole signal.
- **Light mode carries the identity now.** The washes were always
  accent-keyed; they sat on near-white paper. The paper itself is tinted per
  app (sea-glass here, blossom-warmed in Wayfinder), raised/line tokens
  follow, wash alphas up. Deeper paper needs deeper ink: `--muted`,
  `--faint`, `--ac-fg` (mix 40%→32%), `--warm`, `--good` were all deepened,
  and `tools/contrast_light.js` measures every reading token against the
  page, the card, the raised surface AND the wash-tinted worst case, per
  accent per sky — worst case after tuning 5.33:1 (here) / 5.49:1
  (Wayfinder). The first cut measured 4.07 and was rejected by the probe.
- **The type scale lost its half-point one-offs**: 9→9.5, 11→11.5, 12→12.5,
  13.5→13, 14.5→14 (31 declarations per app). Micro sizes only round UP;
  nothing a reader relies on shrank more than half a point. Overflow and
  tool-clipping tests re-run after.

**`wayfinder/prototype3.html` — borders → tonal hierarchy — is a PROPOSAL,
not shipped.** The rule it argues: a border means "you can press this";
static cards separate by tone and room instead. Do not apply it to either
app without Chris and the girls choosing it from the prototype, and if it
ships, it ships through the full accent × sky × theme sweep.

### The runway (v94 / Wayfinder v76, both apps)

Today's prime space held generic counters and, briefly, two copies of the same
door. It now answers two questions instead — **what is necessary, and what is
possible, before the next test.** `runway(date)` finds the next unscored
`assess` within 14 days and gathers, for THAT subject: review still due,
lessons still open, and the next student-hours window.

```
BEFORE YOUR MATH QUIZ
Friday · in 3 days
  12  review questions due in Accelerated Math      ›   → review round, that subject only
  14  lessons open · pick up 1-2 Place Value…       ›   → straight into that lesson
  🕐 Student hours Thursdays, 7:00–7:30 am — the last one before it.
```

Rules that are the point:

- **`assess` records only.** School-wide events are not subject-specific, so
  "what is still open in that subject" would be a lie — and benchmark testing
  (Fast Bridge) explicitly has nothing to revise for, so turning it into a
  countdown would provoke exactly the cramming the calendar layer refuses.
- **Name ONE lesson, never a pile.** "14 lessons still open" is the whole book
  restated as a debt. The count stays (it is true) but the words point at the
  next actionable thing — the lesson she was last in, else the first unstarted.
- **`nextHoursBefore()` says when it is the LAST window** before the test.
  Stated, never nagged. Today only counts while its afternoon slot is still
  ahead (`AZ.nowMinutes() < 900`). Gated by `HOURS_START` where the app defines
  one — the `typeof` check covers Ad Astra, which has no gate.
- **Nothing outstanding says so**, rather than rendering empty rows.

**Two redundancies removed at the same time**, both introduced by the v93 hero:

- `threadTarget(date, opt)` now returns a **`kind`** (`due`/`ramp`/`lesson`/
  `plan`) plus `classId`/`unitId`, and takes `opt.skipDue` so a caller that
  already shows the Growth door can ask for the next-best thread. Today renders
  the hero only when it is not repeating the strip tile or the runway's lesson.
  Measured before the fix: the strip said "10 · to review · Growth Zone" and
  the hero directly beneath said "10 questions are back" — same number, same
  destination; with nothing due it was "15m suggested · Theatre" above
  "Start: Theatrical Design", same subject, same destination.
- **The strip's Growth tile yields to the runway's review row** — two review
  counts one screen apart read as a contradiction, not as extra information.
  Growth keeps its nav count badge, so the door never disappears.

**"Before the bell" only fires when a bell is within 45 minutes.** It used to
fire at 4am pointing at a drop-off three hours away — accurate and useless.
Outside that window the card gives the shape of the day ("7 classes today ·
First up: Accelerated Math at 7:40 AM"). Live-class and after-school states are
unchanged. The card is now `.daycard`, because it drops its accent wash when a
runway card is present — two accent-washed cards stacked is two focal points,
and a probe looking for `.card.ac` would otherwise find the wrong one (mine
did).

### Stars, rebuilt (v95 / Wayfinder v77, both apps)

Stars counted **activity** and never said what she **knows**. Measured before:
the streak was printed three times on one screen (header pill, glance tile,
stats row), the level three times, the Growth count twice; and seven of its
rows — Days studied, Study sessions, Questions answered, Focus minutes — were
counters that only go up, cannot be acted on, and read identically after a
great month and a mechanical one.

**"What you have locked in" replaces all of it.** `lockedIn()` groups
`cleared` records by subject. A `cleared` record means a question she once
missed came back five times over three weeks and she got every one — the only
signal in either app that **cannot be farmed by showing up**, which is why it
now leads the tab. Each subject is a chip carrying that subject's colour and
opening it. The empty state explains the bar rather than showing a zero.

**Trophies come home.** `trophies()` collects topic crests already won on a
shelf (`crestWon`) and books already finished in the reading log
(`mode:'readfin'`). Both were earned elsewhere and appeared nowhere on the tab
that is supposed to hold achievements. No new mechanic, nothing storable,
nothing that can be un-won.

**`movement(date)`** prints at most one line: a subject whose accuracy over
the last three weeks beats the three before it by 8+ points, with 15+ answers
on **both** sides so a couple of lucky rounds cannot manufacture a trend. It
names the direction and stops — change, never a grade. Same rule as the
calibration card.

**Badges: earned first, the rest behind one tap.** A grid where more than half
the tiles are greyed "not yet" is the nearest thing to a nag mechanic in
either app, and neither runs a prize economy. Nothing is removed — the button
says how many remain and shows them all.

Net: **1.9 screens → 1.4**, and no number is printed twice. The sky map is
untouched; it was already doing exactly this.

Two traps, both mine, both caught by rendering rather than reading:
`shelvesFor()` returns `{shelves, loose}` and I called `.forEach` on it — the
whole tab threw. And two of my own assertions were wrong before the code was:
`ctx.view` is not the current screen (the global `view` is), and an unscoped
`/bad/i` "grade word" check matches **Bad**ges.

### Vertical rhythm (v97 / Wayfinder v79, both apps)

Chris flagged Today as feeling tight. Measuring it found **seven** different
gaps between sibling blocks, grown one feature at a time: 0, 2, 8, 9, 10, 12,
14, 26. The 2px was the visible one — `.statstrip`'s margin was `14px 0 2px`,
so the strip was glued to the hero card beneath it — and two pairs sat flush
at 0px, including the badge grid against its own "N more to find" button.

**Three tokens now, and every gap on every tab is one of them:**

| token | value | between |
|---|---|---|
| `--gap-row` | 10px | rows of a list — periods, misses, plan rows, options, events |
| `--gap` | 14px | sibling blocks — cards, card buttons, the strip |
| `--gap-sec` | 26px | the air before a section divider |

10px is not arbitrary: it is what the existing `.btn+.btn` rule already
required ("don't crowd tap targets to save vertical space"), so the row scale
settles on the documented floor rather than under it.

`tools/test_rhythm.js` walks Today, Study, Growth and Stars and asserts the
whole screen uses only that scale, so a future one-off gap fails a test rather
than accumulating.

Two things the same screenshot showed, both fixed:

- **The weekday was printed twice on a weekend.** The eyebrow says "Saturday,
  August 15" and the heading said "Saturday" again 40px below. It now says
  **"No school today · Back on Monday"** — the thing a weekend actually wants
  to know.
- **`.opt` had diverged**: 12px in this app, 9px in Wayfinder. The same element
  spaced two different ways. Both now use `--gap-row`.

**The timetable folds on a day off** (v98, THIS APP ONLY). The schedule is
identical every weekday, so on a Saturday it was eleven rows of hypothetical —
measured at 1703px, against 957px folded, so **746px** of the screen was a
schedule that did not apply. It now sits behind "Show the weekday timetable";
`ctx._showTT` opens it, nothing is removed, and a school day is never folded.
**Events still render when it is folded** — a performance or a community
evening on a day off is the opposite of hypothetical.

Deliberately not ported: Wayfinder's schedule ROTATES, so on an off-day it
already shows the next school day's real line-up rather than a generic
timetable. That is news, and folding it would hide something true.

### Direction A — the subject owns the colour (v116 / Wayfinder v94, both apps)

Chris, 2026-08: *"The main pages look too monochromatic... It would be nice for
the right things to be the center of attention."* Three directions were built as
real UI in `ad-astra/prototype-focus.html` and he chose **A**.

The diagnosis: one hue was doing every job — important, interactive, active,
decorative — so it signalled none of them. Under A the accent keeps **one** job,
*the thing you can tap*, and anything that belongs to a subject wears that
subject's own hue instead. Three render sites opt in by adding `subj-a` and
setting `--pc` from `classColor()`: the runway card (always — it is about one
subject's test), the week card (only when `wk.focusCid` resolves), and a Coming
up row (only when the item has a `classId`).

Rules that are the point:

- **A subject hue only ever appears where that subject is the topic.** It is
  never decoration. The three strip tiles (Growth / Reading / Level) deliberately
  keep the accent: they are not subject-bound, and colouring them would be
  exactly the "hue everywhere" problem this replaces.
- **`--pc-fg` is the subject colour as TEXT, exactly as `--ac-fg` is for the
  accent, and for the same reason.** The palette's `g1` values are FILLS,
  designed to sit behind white labels on a subject tile. Used as text they
  measured 4.37:1 for orchid in dark and failed on **all twelve** in light,
  worst 1.60:1. `--pc-fg` lifts 10% toward white in dark and deepens to 42%
  over ink in light: worst case **4.90:1** (orchid, dark) and **5.76:1** (lime,
  light) across every palette in both themes.
- **The 3px rules use `--pc-fg`, never raw `--pc`** — the same call `.row.now`
  already made for `--ac-fg`. Raw `--pc` as a rule measured **1.65:1** in light:
  a hue, not a mark. With `--pc-fg`, 5.98:1. The same upgrade was applied to the
  four pre-existing raw-`--pc` rules (`.rw.lead`, `.lk`, `.tile`, `.plan`);
  painted `.subj` tiles are unaffected — they hide their border by design
  because the fill IS the subject colour.
- **`--pc-fg` must be DECLARED on every element that can carry its own `--pc`.**
  An unregistered custom property resolves its `var()` references on the element
  where it is declared, so a week-card row that overrides `--pc` still inherits
  the CARD's already-computed `--pc-fg` — the lead rows wore the focus subject's
  colour no matter whose door they were. The declaration selector list therefore
  names `.rw.lead`, `.lk`, `.tile` and `.plan` alongside the `subj-a` classes.
- **The week card's doors are not all one subject.** A lesson door can point at
  another class, so the row rule lives on `.rw.lead` (which carries its own
  `--pc`), and the card-wide `.rw` rule is scoped to the runway — whose rows
  really are all the card's subject.
- **`.row.now` still wins over `.row.subj-a`** (later in the sheet, equal
  specificity), and that is correct: accent means "this lands today", subject
  hue means "this subject". Today is a different axis from topic.

Two cascade traps, both real, both caught by rendering rather than reading:

> ⚠️ **`.card.ac` sets the same `background-image` at equal specificity and
> later in the sheet.** The subject gradient written with the other `subj-a`
> rules was silently replaced by the accent one — the eyebrow and rules went
> subject-coloured while the card itself stayed accent. The wash therefore
> lives *after* `.card.ac` and is written `.card.subj-a,.card.ac.subj-a`.

> ⚠️ **That rule must NOT set `background-color`.** `.card.ac.week` and
> `.card.ac.daycard` carry the glass mix that lets the comet through, at the
> same specificity and earlier in the sheet — setting it would quietly make the
> two top cards opaque again.

**Directions B (depth, not hue) and C (one loud thing) were not chosen.**
`prototype-focus.html` stays as the reference; it is a dev artifact, not cached
by the service worker and not linked from the app.

### The batch of four (v118 / Wayfinder v96, both apps)

Four small improvements from the v117 review's idea list, shipped together.

**The resume door on Today.** A round parked earlier today renders as a hero
card — "Pick your round back up · <unit> · N of M answered" — straight back
into the quiz. Rules that are the point:

- **It outranks every suggestion, and the generic hero yields to it** (`pkLive`
  joins the dupe conditions): a half-finished round is not advice, it is her
  own work made findable.
- **Same validity rules as `loadRound`, WITHOUT consuming the save** — today
  only, a real approved unit, matching question fingerprint. The quiz screen
  still owns the actual pickup.
- **The save fires before Next advances**, so an answered question still sits
  at `pk.i` — the door's "questions left" check steps past it the way the
  quiz's own resume does, or it shows for a finished round and tapping it
  starts a fresh one (caught live: "3 of 3 answered" with nothing to resume).
- `saveRound` now stores `classId` (it lived only in nav ctx), so the door can
  route without guessing at `__all__` units.

**The star sky gate is content-shaped, and Latin joined it.** The old gate was
`/wordly wise/i` on the title; now it also needs **≥6 single-word cards**
(`skyCards` filters multi-word terms — 'First declension' or 'C — vacca' are
cards, not words you can say into a microphone), and Latin units qualify.
Measured on the real shelf: Unit 1's eight case names get the game; the
Pronunciation & Greetings unit (3 single-word cards after filtering) rightly
does not. Deliberately NOT opened to science units with single-word terms —
the allowlist stays vocabulary. Belt and braces: the clue line is now run
through `skyBlank` too, so a future def that uses its own word cannot hand
the answer over.

**A right answer buzzes back** — `[12, 40, 12]`, the star sky's win pattern
scaled down. **A miss deliberately gets nothing: the phone never scolds.**

**Growth Zone group headers wear their subject's rule** (`.subjline`,
direction A carried to the screen where she acts on it). Same grammar as a
Coming up row: this colour = this subject, wherever she meets it.

### Signed up, and the club on the day (v99, THIS APP ONLY)

Starring a club and being registered for it were the **same flag**, which is
why Sedona's ASL Club came off the list when she tidied her wishlist — she had
actually signed up for it. They are different facts and now have different
states.

`clubState(id)` reads the one `clubpicks` map that already existed and returns
`'reg'` / `'want'` / `null`. **A stored `true` predates this and reads as
`'want'`** — exactly what it meant when it was written, so nothing migrates.
`setClubState()` writes it; the detail modal gains "✓ I am signed up for this"
below the star, and the clubs screen splits into *You are signed up for* and
*Starred — hoping to join*. The cost total stays on the starred block, where
"if you got all of these" is the question being asked.

**A registered club joins the day it meets**, as an `.evt.club` row after the
last period. Rules that are the point:

- **Only when the day, the time AND the cadence are all genuinely derivable.**
  `weekly*` → every matching weekday from `first`; `bi-weekly` → every 14 days
  from the first matching weekday (which is not always `first` itself);
  **everything else is not placed**. Of 34 clubs, 6 list no time and 3 say
  only "monthly" — a monthly club gives no week, and putting it on a guessed
  one would be the app inventing her afternoon. The signed-up card SAYS how
  many of hers are placed rather than leaving the omission to be noticed.
- **Starred clubs never appear on a day.** A star is a wish; a schedule is a
  claim about what is happening.
- It takes the **quiet plate with an accent left rule** (`.evt.club`), not the
  full accent wash a pinned school event gets — two accent-washed rows on one
  day is two focal points — so the day reads as one of hers among the school's.
- **Folded away with the timetable on a day off**, because a club does not meet
  when there is no school.
- `.st.reg` (green tick) and `.st.want` (accent star) replaced a single
  `.st.done`; the glyph already separates them and the colour only reinforces.

`tools/test_clubs.js` covers the states, the cadence arithmetic over a whole
year, and that nothing vague is ever placed; `tools/contrast_clubs.js` sweeps
the new surfaces across accent × sky × theme (288 samples, worst 6.44:1).

**Real dates beat inferred cadence (v131).** A club may carry **`dates`** —
an explicit array of ISO meeting dates — and when present `clubMeetsOn()`
uses it directly instead of computing from `freq`/`first`. Built for ASL
Club: the teacher's actual remaining-year schedule (ParentSquare, 2026-08)
turned out to be genuinely irregular — a 7-day gap around Veterans Day, a
five-week winter-break gap, and Feb 15 named outright as "NO MEETING"
(which is also Presidents Day on `CAL.closed` — the two independent sources
agree). A pure every-14-days rule from the original `first:'Aug 17'` would
have placed both of those wrong, so the real list wins outright rather than
being reconciled against the cadence math. A date the club is explicitly
**not** meeting is simply left out of the array — never encoded as a rule of
its own. `freq`/`first` stay on the record for the "N of yours are placed"
count and the row's caption text; only placement itself defers to `dates`.

> ⚠️ **`go(screen)` resets `ctx` to `{}`.** Setting `ctx._showTT = true`
> *before* `go('today')` in a test does nothing — the flag has to be set
> *after* the navigation, followed by a plain `render()` (not another `go()`,
> which would reset it again). Caught because the club-row assertion in
> `tools/test_clubs.js` failed even though `clubsOn(date)` was already
> returning the right club — the row itself was folded away with the rest of
> the period list, which has been folded by default since v106.

**"On the horizon" said the same thing twice** (v99 / Wayfinder v80, both
apps), caught in a screenshot of the club work. The card printed the next
milestone and then "Quarter N ends" beneath it — and since every milestone in
both calendars **is** a quarter boundary, those were the same fact and the
same number on **242 of ~290 school days**. The quarter row now renders only
when `ms.date !== q.end`.

> The first version of `tools/test_horizon.js` passed against the unfixed app.
> It regexed `/(\d+) days/` over the card's concatenated text, where "End of
> Quarter 1" + "3 days" reads as "…Quarter 13 days" — so it compared "13 days"
> against "3 days" and saw no duplicate. It reads the `.v` cells now. Reverting
> the fix and watching the test fail is what exposed it; a green test on a bug
> you can see in a screenshot means the test is wrong.

### Paper study guides — two doors (v87 / Wayfinder v69, both apps)

A unit flagged **`guide:true`** mirrors a printout the class handed out, and
gets two doors on its card instead of the usual mode tiles. Built for Sedona's
Test 1 Study Guide (Chris, 2026-08); it is engine, so both apps carry it.

**Door 1 — "I did it on paper."** `SCREENS.guideentry` is a grid of A/B/C/D,
one row per question. Thirty taps instead of thirty quiz screens, because she
has already done the thinking on paper. `gradeGuide()` then writes everything
an ordinary round writes — qstats, misses, one `log` (tagged `paper:true`) —
and hands off to `SCREENS.guidewalk`: what she got wrong, what she put, the
right answer, and the `steps` revealed on demand.

**Door 2 — "Work it here."** The ordinary quiz screen with `guideMode:'work'`:
every question in the authored order, and her place saved after each answer.

**The rescue round** (`__rescue__`, `buildRescueUnit()`): for each missed
question that carries a hand-written **`variant`**, it asks the variant — same
skill, fresh numbers. Synthetic like `__review__`; never stored, never synced.

Rules that are the point:

- **Option order is FIXED on a guide unit.** Everywhere else options shuffle so
  the answer cannot be learned by position (v64). Here they must not: she is
  entering the letter she wrote, and if the app's C is not the paper's C the
  whole mode is a lie. Scoped to `u.guide`; the rescue round shuffles normally,
  because that is practice, not transcription.
- **A blank is a blank, never a wrong answer.** Skipping a question on paper is
  not the same as missing it, and scoring it wrong would put a question she
  never attempted onto the review ladder. The button says how many it will mark.
- **The rescue round never moves the ladder, in either direction.** Answering a
  fresh variant moments after reading the walkthrough is massed practice, not
  spaced retrieval; promoting the box would credit a durability she has not
  shown. `finishQuiz` excludes `__rescue__`, and `answer()` writes no new miss
  for a `_rescue` question. Attempts still count, so the work is visible.
- **`guidepass` is one record per unit** (`guide_<unitId>`), holding
  `{answers:{qid:idx}, submitted}`. In `PROGRESS_TYPES`, so Fresh start clears
  it. The deterministic id means it can never duplicate across devices.
- **Variants are hand-authored and verified**, never generated — a confidently
  wrong rescue question is worse than none. All 30 for Test 1 were re-derived
  independently in the builder's assertions. `check_content.py` enforces that a
  guide unit has a variant on every question, and that each variant is not a
  copy of its original.

Incidental, caught by screenshot: the walkthrough steps were first built out of
`.row`/`.k`/`.v`, which is a label-and-value layout — `.row .v` is
`white-space:nowrap`, so a sentence-long step ran off the side of the screen.
They now use the same `.step` markup the quiz's own walkthrough uses, and
`test_overflow.js` opens every walkthrough at once to keep it that way.

### The Wordly Wise Book 9 shelf (v73)

Sedona's vocabulary lessons ship as `Wordly Wise Book 9 · Lesson N`, so they
shelve as one book. 15 cards (every card carries hand-checked `sp`) and 18
questions each, 3–4 of them analogies. All seven lessons are built.

**Lesson 2's PDF is a pure scan with no text layer** — every text extraction
(Drive's included) returns empty on it. It was read by rendering the pages to
images with `pypdfium2` and reading those. If a source file comes back empty,
render it rather than assuming the file is broken; and never guess a word list
from the lesson numbering.

### Per-unit sitting size (v69 / Wayfinder v57, both apps)

A unit may carry **`round`** — how many questions `pickRound()` serves per
sitting (default `QUIZ_ROUND` = 5). The unit pill reads "one sitting" when
`round >= questions.length`. Built for River's math program (a lesson-a-day
unit serves all ~10 questions in one quiz; a topic review holds a 24-question
pool served 12 at a time), but it is engine, so both apps carry it. Content
knob only — selection order (least-practised, Growth-Zone-last, recency) is
untouched. This app ships the engine with no `round` content yet.

### The learning pass (v65 / Wayfinder v53, both apps)

A code-review-plus-educator sweep. Four engine changes, all rules-compliant:

- **`AZ.shift()` timezone fix.** It built a LOCAL-midnight `Date` and formatted
  it in Arizona time — identical on a Phoenix phone, one day short on any
  device east of Arizona, which silently compressed every review-ladder
  interval. Now pure calendar arithmetic (`Date.UTC` in, ISO slice out).
  Verified across month end, year end, leap day and negative shifts.
- **Recency-aware `pickRound()`.** `qstat.updatedAt` is stamped on every answer,
  so it doubles as last-seen for free. Among equal attempt counts the question
  met longest ago comes back first — spaced retrieval for material she got
  RIGHT, not only for misses (successive relearning, not just error repair).
- **"See it again tomorrow"** (`🌱`, quiz explain block, correct answers only).
  A right answer she is not sure of is hidden shakiness no tally can see. One
  tap writes an ordinary box-0 miss — her call, no XP change, no penalty.
  Hidden in review rounds and when the question is already laddered. This is
  self-flagged fragile knowledge: metacognition plus autonomy, and it must
  never gain a cost or a guilt mechanic.
- **"Depth of understanding"** (parent view). Accuracy split by question level
  (recall / apply / analyze), rendered only with ≥4 attempts on ≥2 levels, with
  one interpretive line when the spread is ≥15 points. Levels are looked up
  from the unit at render time — nothing new is stored.

Plus the pipeline now enforces the shuffle invariant: the generation prompt
forbids positional references outright, and `generateUnit()` drops any question
whose text matches the positional/"of the above" pattern — belt and braces.

**Editing a shipped content file requires bumping its `updatedAt`** or the fix
never propagates: an approval re-stamps the record newer, and merge keeps the
newer copy. Bumping re-drafts the unit on synced devices (approval is part of
the record), so the grown-up re-approves once — say so when you do it.
Since v67/Wayfinder v55, `fetchLibrary()` tags such re-drafts `wasApproved`,
the queue labels them "update to a unit you approved", the toast counts them
separately from genuinely new units, and approving clears the flag. The gate
itself is deliberate and stays: a fix is new content, and nothing reaches her
unread — the marker only makes the second read cheap.

**`libv` — a content version, because timestamps alone were not enough
(v88 / Wayfinder v70).** Bumping `updatedAt` is necessary but NOT sufficient:
approving a unit re-stamps it to the moment of approval, so a fix shipped even
minutes earlier LOSES the merge and vanishes. The toast then says "library
already in sync", which is a lie — the file differs. This bit for real on
2026-08-13: the Test 1 Study Guide's guide flag and 30 variants were shipped,
Chris approved the previous version afterwards, and his approval silently ate
the update.

A shipped unit may now carry **`libv`**, an integer the author bumps whenever
the file's content changes. In `fetchLibrary()`, an incoming unit whose `libv`
beats the local copy's has its stamp lifted just past the local record, so the
ordinary merge does the right thing regardless of when anything was approved.

- **Bump `libv` on every edit to a shipped file**, alongside `updatedAt`. The
  timestamp still matters for ordinary sync; `libv` is what makes a content fix
  immune to the approval race.
- **Tombstones still win.** A discarded unit is skipped outright, so a newer
  `libv` cannot resurrect it; re-shipping one deliberately still means bumping
  `updatedAt` past the discard. Both are covered by `test_tomb_lib.js`.
- Stamp `updatedAt` at **just before now** — newer than anything already
  written, never in the future. The older "hours back, minimum" advice was an
  over-correction from the 18-hours-in-the-FUTURE incident; hours-back is
  actively wrong when the grown-up approved an hour ago.

**Spoken-as coverage:** every Wordly Wise unit now carries `sp` on all cards —
Lessons 2–5 from the book's own pronunciation guides, Lesson 1 hand-authored
(its source is a photo transcription with no guides). Future vocab units
should ship with `sp` from day one.

### How questions should make her think (v63, both apps)

Derived from her actual Physics lab, which Chris supplied **as style context
rather than as material to build** — the point was to calibrate the questions,
not to make a unit out of it. That lab asks: predict forward from your
expression, solve backwards for the other variable, state the *physical
significance* of a slope, say how you knew, reason counterfactually ("if the
car were faster…"), and rank several slopes with ties allowed.

Those moves are now in the generation system prompt in both apps, and
hand-written units should use them too:

- **Interpret, don't just compute.** What does the slope/intercept/rate *mean*
  here, not only what does it equal.
- **Both directions.** If one question predicts an output from an input,
  another solves backwards for the input.
- **Counterfactual.** Change one variable, ask what follows and why.
- **Rank, don't just pick.** Use `kind:'order'` for a strict ranking. It
  **cannot express a tie**, so a genuine tie must be asked as multiple choice
  over candidate rankings.
- **Make her say how she knew.** Prefer options that state a *reason* over
  options that state only an answer.
- **Carry the units.** A rate per second asked about in minutes — the
  conversion is part of the work, not friction to smooth away.

If a teacher's own assignment shows a distinctive question style, that is worth
capturing here the same way. The transferable thing is the *shape of the
thinking*, and it costs nothing to match it.

### The day (v76 / Wayfinder v59, both apps)

`SCREENS.day` — the parent-side answer to "what did she actually do today",
which the weekly aggregates never gave. Reached from a **Today** card at the
top of the parent view; steps back through history a day at a time.

- **`dayReport(date)`** derives everything from existing `log` and `focus`
  records at render time — no new record types, no counters, backfills over
  all history.
- Shows the day's sessions **in order** (each labelled by `modeLabel()`:
  Quiz, Beat the clock, Growth Zone review, Shuffle round, Flashcards,
  Reading, Focus timer), each with its score where it has one, then the same
  day **broken down by subject**, each subject expandable to its own
  sessions.
- **Quizzes carry a score; nothing else does.** A flashcard run has no
  score and inventing one for visual symmetry would be a lie.
- **No clock times, deliberately.** `at` orders the day's sessions and does
  nothing else — when she studied is surveillance flavour, not actionable
  signal (same call as the activity card).
- Mission Control gained a **Today** line, so one parent screen shows both
  girls' current day.

**Redesigned as a dashboard (v78 / Wayfinder v61).** Four stat tiles
(minutes, quizzes, accuracy with a meter, Growth due) → subjects with
accuracy meters → every session → **inside a quiz session, every question
with what she picked**. Each layer is one tap deeper.

- Quiz logs now carry **`items`**: `{c, qt, ch, ca}` per question — right
  flag, question text, what she chose, and the correct answer *only when she
  got it wrong* (when right, the two are the same). Stored as short **text,
  not option indexes**: options shuffle per question and a unit can be edited
  later, so an index would quietly point at the wrong option months on.
  Capped at `QUIZ_ITEM_MAX` (40) so one long round cannot bloat the gist.
- Purely additive — logs written before this keep their scores, render fine,
  and the screen says so rather than pretending the detail is missing.
- **"Open the day" sits directly under the Sandbox row** at the top of the
  grown-up area: it is the screen a parent opens most, so it does not belong
  buried mid-page.
- **The emotion check, per session** (v80 / Wayfinder v63): each quiz's
  readiness and before/after mood, matched to its session by `logId` rather
  than by time, with a compact emoji chip on the session's meta line. The
  card states the **calibration** outright — "Felt ready for 100% · scored
  50%" plus one interpretive line — because the GAP is the whole point of
  the readiness rating, not the number. A pre-quiz mood of 1–2 adds the same
  gentle-check-in note the all-time card uses. Sessions with no check-in
  (she skipped it, or it was flashcards) simply do not appear.
- **Growth Zone due, per subject**, renders on the day screen — but only on
  TODAY. "Due" is a current state, not something that was true on a past
  date; showing it under an old day would be a plain lie.

**One day, one list (v84 / Wayfinder v66).** A UX pass measured the screen
rather than reading it: an ordinary evening rendered **18 cards over 3.7
screens**, with `67%` printed six times and the same interpretive sentence
printed twice, word for word. It had grown into three complete inventories of
the same sessions — By subject, Session by session, How she felt — sorted three
ways, leaving a parent to assemble the meaning. Now **7 cards over 2.0
screens**, and no duplicated sentence.

- **One spine.** Sessions live in a single card as rows, each opening to
  *everything* about that session — its questions and its emotion check
  together. "How she felt" is gone as a section; it was naming the quiz a
  second time in order to exist.
- **`ctx.dayView`** toggles that one list between `order` and `subject`
  (chips, default `order`). Subject mode groups the SAME session objects under
  `daySubjectHead()` — so the drill-down stays one tap from either view, and
  `rep.sessions.indexOf(s)` keeps the open session open across the toggle.
- **`daySignals(rep)` → "Worth a word"**, the layer that was missing: at most
  **two** things a parent might actually raise, each linking to its session.
  Ranked wellbeing-first (low mood → stopped early → big negative calibration
  gap → weak subject → beat-her-own-expectation). The rules are the point and
  do not relax: it describes a SESSION, never her; no verdict language; good
  news is eligible; capped at two so it can never become a list of faults;
  and when nothing stands out it SAYS so, because an ordinary evening is
  information too.
- **The interpretive line prints only when `|gap| > 15`.** Printing it under
  every quiz is what turned it into wallpaper.
- **Rows with nothing underneath are not buttons.** They used to render as
  disabled buttons identical to live ones — half the boxes were inert. Dead
  buttons went 2 → 0.
- **Misses first, and by default misses only** (`ctx.allQ`). An open
  18-question quiz showed 18 rows; what a parent acts on is the handful she
  got wrong, and the confirmations buried them. It now shows 6, captioned
  "6 missed of 18" with "Show all 18" beside it. The count is ALWAYS stated,
  so nothing is hidden silently, and a perfect round says "All 4 right"
  rather than rendering four rows of agreement. `allQ` rides the
  order/subject chips but is deliberately dropped when a DIFFERENT session is
  opened, so every session starts at misses-first.
- `.felt` lays `--ac-8` over the card, which is the tint trap: `--faint`
  measured **4.30:1** there in dark and now uses `--muted` (worst case 4.69:1
  across all accents, both themes). The probe that caught it had to be
  hardened first — routing the accent through `prefs()` silently did nothing,
  so it reported one ratio twelve times and called it a pass.
- Incidental, found by the smoke test: `.back-chip` was `min-height:40px`
  against the stated 44px minimum, on a control that appears on nearly every
  screen.

**Tap targets (v86 / Wayfinder v68).** A sweep of every screen in both apps —
seeded and on a fresh install — found `.btn-sm` at `min-height:40px`, the last
control class under the stated minimum. It carries *Show the answer* (tutor),
*Reset to defaults* (setup), and in the parent view *Turn on*, *Add score*, the
score button itself and *Show what she was told*. Now `var(--tap)`. Together
with the `.back-chip` fix, **no button in either app renders under 44px on any
screen.** The one remaining disabled button — *Start the quiz* on the check-in
— is correct: it enables once both taps are made, which was verified rather
than assumed.

### Leaving a quiz part-way (v77 / Wayfinder v60, both apps)

A round she abandons is logged as **the questions she actually answered** —
never as the full round with the rest counted wrong. `finishQuiz(u, partial)`
takes the flag; `go()` calls it when navigating away from the quiz view with
at least one answer on `quizState.seen`.

- **It never counted unanswered questions wrong** — before this, quitting
  wrote no log at all. The bug was the other way round: her answers already
  updated `qstat` and the Growth Zone as they happened, but with no `log` the
  session left no minutes, no XP, no streak or sky-map day, and nothing in
  the day view. Real work vanished.
- `total` = `quizState.seen.length` on a partial round, so accuracy is over
  what she answered.
- **No completion or speed bonus** on a short round — per-question XP only.
  Finishing is what those bonuses are for.
- `quizState.logged` makes a round loggable exactly once; `quizState` is
  cleared afterwards so returning starts a fresh round rather than resuming
  a logged one.
- **The "Exit quiz" button had to be fixed too** (v78): it nulled `quizState`
  before navigating, so the `go()` hook never saw the round and the most
  common way of leaving was the one that still lost the work. It now logs
  the partial round first, then clears.
- Everything else in `finishQuiz` already judged only `askedThisRound`, so
  the miss ladder, qstats and badges settle correctly on a short round.
- The day view labels it "Quiz · stopped early". That is parent-side
  information, not a mark against her — her own screens say nothing.
- **A resumed round's clock excludes the parked gap (v117 / Wayfinder v95).**
  `seconds` is `now − quizState.start`, and the saved round carried `start`
  verbatim — so a round parked at 8am and resumed at 6pm logged ten hours of
  "study" into the day view and the parent's weekly minutes. `saveRound` now
  stores `elapsed` and the resume path rebases `start = now − elapsed`. A save
  from an older client has no `elapsed` and restarts the clock at zero —
  undercounting is the safe direction.
- **Closing or backgrounding the app mid-round (v83 / Wayfinder v65).** The
  navigation hooks above only fire on in-app navigation or the Exit button.
  On a phone the commonest way a quiz ends is none of those — she switches
  apps, locks the screen, or the PWA is killed. `persistRound()` now runs on
  `visibilitychange` (hidden) and `pagehide` and writes the round's log at
  that moment. `put()` writes through to localStorage synchronously, which is
  what makes it survive; sync happens on next launch.
  - It deliberately does **not** settle the ladder or clear `quizState` — a
    quick app-switch must not cost her the round she is in.
  - `quizState.logId` keeps it to ONE record: coming back and finishing
    updates that same log in place rather than adding a second.
  - `quizState.settled` (not `logged`) now guards the ladder, so the two
    concerns are separate: the log may be written many times, the ladder
    exactly once.
  - `beforeunload` is deliberately unused — mobile browsers fire it
    unreliably.

### Teach it back, the weekly aim, and the activity view (v66 / Wayfinder v54, both apps)

Three additions from the educator review, approved by Chris 2026-08-09.

**Teach it back** (`teach` records, postmood screen). After a quiz of 80%+ on
4+ questions, the check-in screen offers one optional textarea: explain the
trickiest idea in your own words. Saved verbatim (keyed `teach_<logId>` so a
log can only ever produce one), surfaced in the parent view under "In her own
words", quoted exactly. Rules that are the point: never required, never
graded, and deliberately **no XP** — explaining is its own payoff and pricing
it would cheapen it (the app says so in its own copy). In `PROGRESS_TYPES`.

**The weekly aim** (`prefs.intent = {text, week, done}`). One small self-set
goal, entered on Study, keyed to `AZ.weekStart()` so it dissolves every
Monday. Tracked by nothing except her own tap on Done. It appears in exactly
two places: her Study tab, and one quiet line in the parent activity card
("marked done by her"). Self-set proximal goals beat assigned ones for
commitment — and the moment this gains a consequence it stops working, so it
must never gain one.

**Activity, last 7 days** (parent view). This week against last, per mode:
active days, minutes, quiz rounds, flashcard runs, focus minutes, reading
minutes — each with "(was N)" — plus "Where the week went" (top subjects by
minutes). All derived from existing `log`/`focus` records at render time;
nothing new is stored. Time-of-day patterns were considered and deliberately
left out: that is surveillance flavour, not actionable signal.

### Retired: the orientation unit

"First Week: Rooms & Teachers" was removed in v22 (schema v4 tombstones
`unit-orientation` on migrate). Don't reintroduce boot-generated units.

### An extracurricular subject — ASL (v129, THIS APP ONLY)

Sedona takes American Sign Language through school as an extracurricular
club. She wanted it to get the same study space as a real class — flashcards,
a quiz, its own colour — but it is not a period on her `.ics` timetable, and
it never will be.

**`EXTRACURRICULARS` is a second array, deliberately not folded into
`CLASSES`.** Every raw read of `CLASSES` (the weekday timetable, "before the
bell", "tomorrow starts with…") assumes every entry has a real `start`/`end`
minute and a room, because it is rendering an actual schedule. An
extracurricular has neither. Adding it to `CLASSES` would have put it on the
timetable as a period with a garbage time (`fmtTime(undefined)`), or forced a
fake time onto a club that doesn't meet during the school day — the app
inventing her afternoon, which the clubs feature already refuses to do
elsewhere. Instead `CLASS_BY_ID` and `STUDY_CLASSES` are built from
`CLASSES.concat(EXTRACURRICULARS)`, so ASL exists everywhere a *subject*
needs to exist — Study tiles, the study plan, the tutor, Subject colours, the
Growth Zone, the review queue, focus timer, unit generation — and nowhere a
*period* needs to exist. If you add another extracurricular, it goes in
`EXTRACURRICULARS`, never `CLASSES`.

- **One render site assumed every subject has a period and had to be
  taught otherwise.** `SCREENS.unit`'s eyebrow read
  `` `${fmtTime(c.start)} · ${whereLine(c)}` `` unconditionally — the one
  place a raw `CLASSES`-shaped read leaked into a `STUDY_CLASSES`-only
  screen. It now checks `c.extracurricular` first and prints "Extracurricular"
  instead of a NaN time and an undefined room.
- **`applyTheme()`'s icon-override loop was `CLASSES`-only too**, which
  would have silently ignored her picking a different icon for ASL in
  Subject colours. Now `CLASSES.concat(EXTRACURRICULARS)`.
- Palette: **coral** — the one `SUBJECT_PALETTE` entry no class had claimed.
  Texture: `.pat-asl`, paired dots on the diagonal (two points of contact),
  distinct from Biology's single dot grid.

**ASL is learned by watching a sign, not by reading about one — so the
content never tries to describe a handshape or a movement in words.** A
confidently wrong text description of a physical sign is worse than none,
the same principle that keeps `sp` (spoken-as) hand-authored-only. Instead a
card may carry **`watchUrl`**, rendered as a real button on the back face
(`.watchb`, 44px, opens in a new tab) reading "▶ Watch the sign · \<host\>" —
the hostname is parsed from the URL and printed on the button itself, so
leaving the app is never a surprise. `stopPropagation` keeps the tap from
also flipping the card. Every `watchUrl` in `content/asl-1.json` was found
and verified by search against Signing Savvy (a real ASL video dictionary),
never guessed or pattern-matched from the word.

- **The card's own `def` covers only what the sign MEANS and when you'd use
  it** — never the handshape or motion. The orientation card (`c0`) says
  this rule outright, so it doesn't need re-explaining on every card.
- `unit-asl1` is titled `ASL Club · Class 1`, on purpose — the ` · ` shelves
  it the moment a second class's vocabulary ships, the same convention as
  the Wordly Wise and Algebra shelves.
- Quiz questions test vocabulary — meaning, category, opposite pairs, which
  phrase fits a scenario — never handshape recognition, since there is no
  way to test that without the video itself. All eleven words from Class 1
  are covered, `round:11` (one sitting, matching how the class actually
  runs).
- Ships `status:'draft'` and through `CONTENT_LIBRARY` like everything else
  — nothing about a club exempts it from the review queue.

`tools/test_asl.js` covers the split: ASL renders as a Study tile and a
working subject page, quiz and flashcards (with a working, correctly-hosted
Watch button that doesn't flip the card) — and never appears on the weekday
timetable, with no NaN leaking into the schedule render.

**The review queue didn't show the video either (v129 follow-up).** Chris
caught this live: the parent review screen listed each card's term and
definition — including the sentence "watch the linked video" — with nothing
actually clickable. `watchNode(card, linkClass)` is now the one function
both render sites (the flashcard face, the parent review row) call for a
card's video affordance, so a fix to one can never again miss the other.

**Inline embeds, ready for verified video ids (v130).** YouTube itself is
unreachable from this environment's tooling (WebFetch and even a raw
`curl` both get network-policy-blocked for `youtube.com`), so a real
per-word video could not be sourced and verified the way the Signing Savvy
links were — never guess a video id or trust a search-result title alone
for her app. `watchNode()` now branches: a card carrying **`embedId`** (a
YouTube video id, hand-verified before it ships — same bar as `watchUrl`)
embeds inline via `youtube-nocookie.com` in a responsive `.vidwrap`, no new
tab; a card with only `watchUrl` keeps the external link. The capability
shipped ahead of the content on purpose, so wiring in real ids later is a
one-line change per card, not an engine change.

### The manual alphabet (v130, THIS APP ONLY)

Fingerspelling is the one part of ASL a STATIC IMAGE can teach honestly —
unlike a moving sign, there is no motion to misrepresent, so unlike
`watchUrl`/`embedId` this needed no video and no click-through. `unit-asl-alpha`
("ASL Club · Alphabet") ships 27 cards (one orientation card + all 26
letters), each showing its handshape via a new card field, **`imgUrl`**,
rendered inline by `signImgNode()` — the same shared-function pattern
`watchNode()` set: both the flashcard face and the parent review row call it,
so the review screen shows the actual picture rather than describing one.

- **The images are Wikimedia Commons' `Sign_language_<LETTER>.svg` series**
  — the same public-domain illustrations used in Wikipedia's "American
  manual alphabet" article across many language editions — addressed via
  the stable `Special:FilePath/<filename>` redirect, so no hash-path needed
  guessing. Existence and the public-domain tag were confirmed for all 26
  letters by search before any of them shipped; I did not invent or
  pattern-guess a single filename.
- **Unlike Signing Savvy, hotlinking Commons media is the intended use** —
  the whole point of the license. This is why the alphabet embeds directly
  and the vocabulary signs still only link out: one is a freely-licensed
  static reference, the other is a commercial video dictionary's paid
  content, and those two things get different treatment on purpose.
- **`def` never describes a handshape in words**, same rule as the
  vocabulary cards — the image is the entire answer. J and Z each say
  outright that they trace a small motion the image can't show, rather than
  silently presenting a static picture as the whole story.
- **A unit with zero questions is a real, general case now, not an
  `own`-deck special case.** `unitCard()` used to render a Quiz and Beat-the-
  clock tile unconditionally — harmless before because the only
  zero-question units were `own:true` decks, which bypass `unitCard()`
  entirely through `ownCardsCard()`. The alphabet is an ordinary draft unit
  with `questions:[]`, and would have gotten a Quiz tile that opened onto
  nothing. Both tiles are now gated on `u.questions.length`, and the pill
  reads "reference only" instead of "0 questions · one sitting".
- **`finishCards()`'s no-quiz message now says the right thing for the right
  reason.** It used to say "You wrote these" unconditionally when a deck had
  no questions — true for her own cards, false for a reference deck she
  didn't write. Now checks `u.own` and picks the honest sentence.
- Shelves onto the same "ASL Club" spine as Class 1, via the ordinary
  ` · ` title convention — no new mechanism.

`tools/test_asl.js` covers all of it: the image renders and points at the
real Commons URL, the deck offers Flashcards only, the pill says "reference
only", and finishing the deck neither claims she wrote the cards nor offers
a quiz that isn't there.

---

## Visual language

Aquamarine is the *app's* colour (chrome, buttons, accents, and whatever she picks
in Personalize). **Each subject owns its own colour and texture** so the app never
reads as one flat wash of teal — that was direct feedback and it matters.

Since v22 this goes further: **any screen with a subject context (unit, cards,
quiz, focus, brief) overrides `--ac` on `#screen`** with the class palette's
`g1`, so buttons, progress bars, and eyebrows all wear the subject's colour while
she studies it. The derived tints (`--ac-8/14/25`, `--ac-fg`) are re-mixed on
`#screen` in CSS — if you add a new derived accent var, re-mix it there too or
subject screens won't pick it up.

Layout: flashcard **terms are centered, definitions left-aligned** (ruled-page
read); stacked buttons keep ≥10px between them (`.btn+.btn` rule) — don't crowd
tap targets to save vertical space.

**Versioning:** `APP_VERSION` in index.html ('vNN · one-to-three words') is shown
at the bottom of Settings and MUST be bumped together with `sw.js`
`CACHE_VERSION` on every deploy — same number, matching summary.

`CLASSES` carries `color`, `g1`, `g2` per subject; `paint(node, cls)` adds
`.subj .pat-<id>` and sets the CSS custom properties. Textures are pure CSS:
graph paper (Algebra), ruled paper with a red margin (English), cell dots
(Biology), orbit arcs (Physics), columns (History), a Greek key (Latin), curtain
stripes (Theatre). Applied to subject tiles, flashcard faces, and the current
period row.

> ⚠️ **The pattern layers live in `background-image`, so any later rule using the
> `background` shorthand silently wipes them.** This bit twice. `.face` and
> `.face.back` are therefore written as `:not(.subj)`. If you add a component
> that can be painted, use `background-color`, or scope the plain background with
> `:not(.subj)`.

**the student chose "Studio"** from `prototype.html` (which also holds Field Notes and
Aurora, rendered as real UI). That decision is made — don't re-litigate it. The
prototype file stays as a reference; it is a dev artifact, not cached by the
service worker and not linked from the app.

**She picks each subject's colour** in Settings → Subject colours, from the
twelve options in `SUBJECT_PALETTE`. `CLASSES[].pal` is only the default;
`palOf(cls)` resolves her override from `prefs().subjectColors` first. Never read
a hardcoded colour off a class — go through `palOf()` or `classColor()`.

Every palette entry is a mid-tone → deep pair, and `.subj::after` lays a
**bottom scrim** under the text. That combination is what keeps labels readable
on any hue. If you add a palette option, keep it in that tonal range and check
white text over it — bold is fine, unreadable is not.

### Personalization (v27, both apps)

Everything here lives on `prefs` (synced, no new record types) and is **free
and flat** — nothing unlockable, ever. Cosmetics must never become rewards;
that would turn identity into a grind economy, the exact mechanic these apps
refuse. All of it holds the existing contrast bar.

- **Skies** (`prefs.sky`, `SKIES`, `[data-sky=…]` CSS): alternate canvas
  washes. Only `--wash-1/2` change — `--ink` and every text colour stay put,
  so the contrast measurements hold under every sky. Sky rosters are identity
  and differ per app.
- **Celebration styles** (`prefs.fx`, `FX_STYLES`, `celebrate()`): confetti,
  stars, petals, bubbles, quiet glow. Same triggers, same rules; "quiet"
  exists because confetti can turn cringe overnight at 13 and opting down
  should cost nothing.
- **Subject icons** (`prefs.subjectIcons`, `ICON_CHOICES`): picked in the
  subject-colour modal. `applyTheme()` writes the override onto the class
  objects themselves (`baseIcon` keeps the default recoverable), so every
  render site picks it up without knowing the feature exists.
- **Badge pins** (`prefs.pins`): up to three EARNED badges featured at the
  top of Stars. Curation of display only — no new mechanics.
- **Companion extras**: pool lines may carry `{name}` — rendered with the
  roster first name, dropped from the pool when no name is set. `prefs.mline`
  is one line of hers that joins the idle rotation; her words, so the
  curation rules (which bind only our copy) do not apply to it.

## Backups

The in-app "Back up" button uses the **Web Share API** (`navigator.share` with a
file), which on her Pixel opens the Android share sheet so Drive is one tap away.
Desktop falls back to a plain download.

### The Drive copy (v207 / Wayfinder v182, both apps)

Beside that button, `ortiz-drive.js` (the shared Ortiz-apps module — copied
**unchanged** into each repo; fix it at the source, never here) saves a dated
copy of `DATA` — exactly what syncs to the Gist, so no tokens, Gist ID, API key
or passcode hash — to `My Drive › Ortiz App Backups › Ad Astra ›
ad-astra-YYYY-MM-DD.json` whenever it changed. No backend: a `drive.file` token
from Google sign-in, which needs a tap, so with an expired token it raises a
one-tap bar instead. The old "no Google OAuth" rule is lifted for this, on
Chris's instruction.

- **Grown-up devices only.** `driveAllowed()` = passcode set AND "stop asking
  on this device" ticked (`parent_trust`) AND sandbox off. On her phone it is
  false, so the Settings block renders empty, the bar never mounts, no check
  runs and Google's script never loads. Do not loosen this to "in the parent
  view": a parent opening the view once on her phone must not leave Drive
  sign-in behind on it.
- The block sits in the parent view's Backup card; the bar (`#driveBar`) at the
  top of the parent view. `OrtizDrive.check()` runs after every successful
  `Sync.load`/`Sync.save`, plus the module's own boot and visibility checks.
- The saved file is accepted as-is by ⬆ Restore.
- `sw.js` precaches `ortiz-drive.js` and never caches `www.googleapis.com` or
  `accounts.google.com` — a cached Drive folder lookup would go stale silently.

The Drive folder is **Ad Astra Backups**, inside her 8th Grade folder:
`<in the private notes>`. The Setup screen links straight to it.

## The psychology features — read before editing the copy

Three features are deliberately grounded in research rather than vibes. The exact
wording matters; do not "warm them up" into generic encouragement.

**Morning affirmations** (`AFFIRMATIONS`). Built on four findings: growth mindset
(Dweck — praise process and strategy, *never* fixed traits; "you're so smart"
measurably reduces persistence after failure), self-affirmation theory (Cohen &
Sherman — briefly connecting to your own values before an evaluative situation
buffers stress), self-compassion (Neff — permission to struggle predicts more
persistence than self-criticism), and self-determination theory (Deci & Ryan —
autonomy language beats pressure language). Rules that follow from that: no trait
praise, no "you'll ace it", no toxic positivity, no exclamation marks. Pools are
tagged `general` / `test` / `recover` and picked by context — a test within two
days, or recent accuracy under 65%. The pick is **deterministic by date** so it
does not reshuffle on every render.

**Emotion check** (`SCREENS.checkin`, `SCREENS.postmood`). Two taps before every
quiz, one after. The readiness rating is not decoration — it is compared to her
actual score in `calibrationPairs()`, which tells her whether her gut feeling
about being prepared is accurate. That gap ("you felt more ready than this turned
out") is the metacognitive payload of the whole feature. A low mood rating
surfaces a supportive note with an explicit permission to stop; keep that.

**Study-habit guidance** (`HABITS`, and the tutor system prompt). Retrieval
practice, spaced practice, interleaving, sleep, self-explanation. These are the
techniques with the strongest evidence base — do not swap them for study tips
that merely sound good.

## The companion

A creature she picks and names in Settings (`prefs.companion = {sp, nm}`,
synced; `null`/"—" = off, the default). Landed here **at her request**
(2026-08) — it began as Wayfinder-only and the agreed bar for porting it was
her asking. The two apps' companions share rules but **not** roster or copy
(this one is night-sky and ocean, the lines are drier) — identity, not
engine, so do not sync them as parity.

It is a **messenger, not a second voice**: every line comes from the curated
`COMPANION_*` pools or is assembled from `studyPlan()`/`dueMisses()`, never
from the model. Deliberate rules, do not relax: never interrupts (Study perch
and quiz-results modal only), never sad or disappointed (under-80% gets the
`COMPANION_STEADY` pool — calm, dry, forward-looking), process praise only,
no care-and-feeding mechanics, no stored counters, owns no records.

**Species voices** (`COMPANION_VOICES`, v26): a species listed there overrides
the default pools; everyone else falls back. The dragon's voice is hers —
witty, dry, a shade dark, always landing on reassurance. Dark humor about the
QUESTIONS is fine; gloom about HER never is. Same hard rules as the defaults:
no exclamation marks, no trait praise, never sad.

## Voice

the student is sharp and responds to wit and real stakes. Direct, never condescending,
never over-explaining, dry rather than bubbly. The Growth Zone is framed as
information, not a verdict — that framing is load-bearing, don't soften it into
praise.

**Everything she sees is second person.** "Your school day", not "her school
day"; "your subjects", not "the student's subjects". The app talks *to* her, not
*about* her. Third person is correct in exactly two places: the parent view
(the parent reading about her) and the model system prompts. This was explicit
feedback — check any new copy against it.

## Screen layout — who owns what

| Tab | Holds |
|---|---|
| **Today** | The school day: what class is now/next, the full schedule, upcoming tests, on the horizon — plus the three-tile strip (see below). Still **not a dashboard**: no affirmation, no streak, and the strip's numbers exist to be tapped, not admired. |
| **Study** | The daily affirmation with its like/read buttons, "what to study today", subject tiles, and three whole-card buttons: Timer, Tutor, New study set. |
| **Growth** | The Growth Zone: what is due for review today, and everything still settling. Carries a count badge in the nav when anything is due. |
| **Stars** | All the gamification: level bar, streak/minutes/revisit strip, totals, badges. |
| **Settings** | Hers: appearance, accent, per-subject colours, avatar, nickname, motto, focus-timer default, and the door to the grown-up area. |
| **Parent** (passcoded) | Progress and effort, tests and scores, weekly goals, **what she is using** (tutor questions verbatim, timer/quiz/flashcard counts) — *plus* Gist sync, the Anthropic API key, and backup/restore. |

Focus does **not** get its own tab; it is reached from Study.

### School events — the newsletter layer

`CAL.events` holds dated items lifted from the school newsletter. They live in
**code, not the record store**, on purpose: they are identical on every device,
so one deploy updates all four phones and nobody types anything. Per-class tests
stay as `assess` records — those are hers, and only she and a parent know them.

```js
{start:'2026-12-15', end:'2026-12-16', name:'Pre-Comp Exams', icon:'✍️',
 kind:'exam', note:'The dry run for Comps — same shape, lower stakes.'}
```

`end` is optional (a one-day event). Helpers: `eventsOn(date)`,
`upcomingEvents(from, days)`, `earlyReleaseOn(date)`, `whenLabel(from, ev)`.

Three render sites:
- **Pinned above the day's periods** on the Today schedule — styled `.evt`, not
  as a tenth period, because it is not one.
- **"Coming up"**, merged with her own assessments and sorted by date. A
  Mini-Comp and a Friday maths quiz are the same thing to plan around, so
  splitting them into two lists would only hide one.
- **Pick-up row**, when `early:true` — see below.

**`kind` sets the tone, not just the icon.** `exam` gets the study nudge;
`benchmark` says explicitly that there is nothing to revise for, because a
diagnostic that reads like an exam gets crammed for, which is the wrong response;
`celebration` and `community` are things to look forward to; `note` and `early`
render quiet.

**Early release is a correctness issue, not decoration.** The pick-up row is what
a parent plans around, so on an `early:true` day it must never show the usual
time. It falls back to the event's `dismiss` string, or says the time is not
published — the school lists the days but not the times.

**In-progress events stay listed** until their last day (`evEnd(e) >= from`), so
a two-day exam does not vanish from "Coming up" halfway through, and shows
"Day 1 of 2".

**Today gets marked (v79 / Wayfinder v62).** In "Coming up", a row whose item
LANDS today wears `.row.now` — an `--ac-8` tint and a 3px `--ac-fg` rule.
Deliberate boundaries:

- **Only what lands today**: a test dated today, a one-day event today, or a
  multi-day event on its FIRST day. An event already running ("Day 7 of 10")
  stays plain — it is ongoing, not today's business, and if half the list
  lights up the highlight stops meaning anything.
- Day 1 of a multi-day event now reads **"Starts today"** rather than
  "Day 1 of 5", so the highlighted row explains itself.
- The tint and rule only ever REINFORCE a label the row already carries in
  words. Colour is never the sole signal.
- The rule uses `--ac-fg`, not `--ac`: raw accent measured 1.49:1 against the
  tinted row on the light canvas — a hue, not a mark. `--ac-fg` gives 5.06:1
  light and 8.07:1 dark.

`milestones` is now only structural — quarter boundaries, first and last day.
Anything dated and actionable belongs in `events`. Keep them disjoint or the same
item renders twice, once in each list.

### Content review — nothing reaches her unread

Generated units are written with `status:'draft'` and **`units()` filters drafts
out**, so a draft is invisible everywhere on the student side. A unit with no
`status` predates this gate and counts as approved.

- `drafts()` — the queue. Surfaced at the top of the parent view and as a count
  on the Study Material card.
- `SCREENS.review` — the queue list. `SCREENS.reviewunit` — every card and
  question in full, with the correct answer marked.
- Cuts are held in `ctx._cutC` / `ctx._cutQ` and only written on **Approve**, so
  backing out of a half-reviewed unit changes nothing.
- Generating from inside the parent area (`ctx.fromParent`) goes straight to the
  review screen. Generating from her side shows a plain explanation of why it is
  held — the framing is "catching what the model got wrong", never "checking on you".

### The source contract — what a unit owes the family

Every unit built from class material follows one framework, encoded in
`UNIT_SCHEMA` and the system prompt, not left to the model's discretion.

**The original is never altered.** Nothing is written back to Drive — the app has
no write path there and should not gain one. This is an engineering guarantee and
stays out of the UI: a student reading a recap does not need telling that a file
was left alone. Say it here, not on screen.

What the screen does show is the source, by name — `u.srcName`, entered on the
generate screen and rendered by `citeEl()` as a plain "From <file>". With no name
the line is omitted entirely rather than filled with a placeholder sentence.

**Every block declares its origin.** `from:'source'` means the substance is the
teacher's; `from:'added'` means it is our framing, advice or pacing. This is not
a tone convention — it is a schema field, rendered as a badge by `provTag()`:

| | `source` | `added` |
|---|---|---|
| Label | From class material | Study suggestion |
| Covers | facts, definitions, formulas, stated objectives, cards and questions traceable to the material | why-it-matters, study advice, time estimates, memory hooks, inferred objectives |

**Unmarked defaults to `added`, and this direction matters.** `generateUnit()`
coerces any missing or unrecognised flag to `'added'`. Defaulting the other way
would let a dropped field quietly borrow the school's authority, which is the
one failure the whole scheme exists to prevent. The prompt says the same thing:
*if you are unsure which a block is, it is "added"*.

**The blocks**, all required by the schema so a partial unit fails loudly rather
than silently shipping half a briefing:

- `summary` — what the material covers, in her language, naming the source. This
  block stands in for the teacher, so the prompt forbids editorialising in it.
- `why` — why it is worth knowing. Effectively always `added`.
- `objectives[]` — 3–5 "after this you should be able to…", each flagged
  individually: `source` when the material states it, `added` when inferred.
- `parentNote` — one paragraph for a parent who was not in the room, including
  the thing most likely to trip her up. Shown in the review queue and reachable
  later from the parent portal.
- `nextUp` — one line to her plus `minutes`, an honest estimate. The prompt
  explicitly forbids rounding to a comfortable number.

`SCREENS.brief` renders this for her; `SCREENS.reviewunit` renders the same plus
the parent note, with a legend explaining what green means. Units created before
this shipped have none of these fields and degrade to just the cards and quiz —
every render site guards, and no migration backfills them, because marking old
content `source` would be a lie.

### The Sky Map (v29, both apps)

The Stars tab's star chart, made literal: each school week is a named
constellation of seven stars, one per day, lit by any day with a `log` or
`focus` record. `SKY_GOAL` (5) of 7 completes the week and it joins the sky
map (`SCREENS.skymap`). Rules that are the point, not the decoration:

- **Nothing breaks.** A short week stays dim and the next starts fresh — no
  streak-style loss, no negative copy anywhere on the map.
- **Everything is derived** from existing records (`studyDates()` →
  `skyWeek(i)`), so it backfills instantly, syncs for free, and stores no
  counters. Do not add a stored "constellation" record.
- **Stars light for showing up, never for scores**, and they are never
  currency — no redemption, in-app or implied.
- Rosters are identity: this app uses the real sky (`CONSTELLATIONS`, one
  honest line of astronomy each); Wayfinder invents playful ones. Keep the
  lore accurate here and keep the rosters divergent.

### Reference sheets (v54 / Wayfinder v44, both apps)

`SHEETS` maps a `classId` to the teacher's own reference sheet, transcribed —
`{nm, ic, note, sections:[{h, rows:[[label, value]]}]}`. Any subject listed
gets a button on its subject screen AND inside its quizzes, alongside the
calculator (`openSheet(classId)`). This app carries two: the math department's
formula sheet (`algeo`) and the Kinematics Unusual Conversion Factors table
(`physics`). Wayfinder ships the same engine with an empty registry until a
teacher issues River one.

They are **reference, not answers**: they restate facts the class hands out on
paper anyway, so the skill under test (method, setup) is untouched. Don't put
worked examples or solution steps in a sheet.

### Spoken-as cards (v58 / Wayfinder v48, both apps)

A card may carry **`sp`** — a hand-checked respelling of its term. Where it is
present the 🔊 button speaks `sp` instead of `term`, and the respelling also
renders under the term as `.saidas`. Built for Latin, but it earns its keep on
anything where reading a word is not the same as saying it.

- **Shown as well as spoken, always.** A recording alone is a black box she
  cannot check; the printed line is what lets her compare the voice to the page
  and catch it being wrong. Never add `sp` without letting it render.
- **Lowercased on the way to the voice.** CAPS mark stress for the eye, but
  Android TTS reads an all-caps run as an acronym and spells "OO" out loud.
- **`.saidas` carries its own dark plate on a painted face.** The `::after`
  scrim only guards the bottom of the card; the respelling sits mid-face, where
  it measured 2.45:1 over the lighter palettes. With the plate: 6.92:1 worst
  case across all twelve, both themes.
- **Hand-authored only.** `sp` is not in `UNIT_SCHEMA` and the model must not
  invent one — a confidently wrong pronunciation is worse than none. Write it,
  verify it, then ship it.
- **Say what the voice cannot do.** The browser voice has no trill, so the
  Latin R card says so outright rather than teaching her a flat r. If a sound
  is beyond the synthesiser, the content admits it.

### Rubric self-check (v63 / Wayfinder v51, both apps)

A `SHEETS` entry may carry a structured **`rubric`** — `{total, rows:[{k, nm,
max, bands:[{nm, lo, hi, d}]}]}`. Where one is present the sheet modal is
**rendered from it**, so the rubric she reads and the rubric she rates herself
against cannot drift apart, and the subject screen gains a second button:
*Check my work against it* (`SCREENS.selfcheck`).

She rates her own draft band by band, sees a predicted range (sum of the band
lows to the sum of the band highs — the rubric's own arithmetic, not ours), and
saves a `selfcheck` record. A grown-up adds the real score later; the parent
view lists prediction against actual and reports whether she reads her own work
accurately, over-rates it, or is harder on herself than the marker.

Rules that are the point, not the decoration:

- **The app never evaluates her writing.** It has no opinion about her essay and
  must not acquire one. She does the judging; the rubric is the only authority.
  This is what keeps the feature on the right side of doing her homework.
- **"What would move this up" quotes the next band verbatim**, in the teacher's
  words. It never proposes sentences — that would be writing the essay for her.
- **No model call, no API key, offline.** Nothing is sent anywhere.
- **It is the readiness check, applied to essays.** Same metacognitive payload
  as `calibrationPairs()`: the gap between predicted and actual is the product,
  not either number alone. Keep the copy pointed at the gap.
- `selfcheck` is in `PROGRESS_TYPES`, so Fresh start clears it.

Wayfinder ships the whole engine with an empty `SHEETS`, so the button appears
only once a teacher issues River a rubric.

### The Today strip (v51 / Wayfinder v43, both apps)

Three tiles under the day header, each a live number that is really a **door**:
Growth (count due → Growth Zone; when nothing is due, the study plan's top
subject and its minutes → that subject), Reading (minutes this calendar month
→ the reading log), Level (level + XP → Stars).

This bends the old "Today is not a dashboard" rule deliberately, and the
distinction is load-bearing: **stats as navigation, not as scorekeeping.**
Every tile must lead somewhere she can act. If a tile is ever added that only
displays a number, it belongs on Stars instead. The affirmation and streak
stay off Today.

Events in "Coming up" may carry `classId` (Mini-Comps do) or `screen` (the
club registration does); either makes the row tappable. Tests are tappable via
their own `classId`.

### The Bookshelf (v36 / Wayfinder v31, both apps)

Units that belong to a series render on the subject screen as **book spines on
a shelf** (`shelvesFor()`, `spineEl()`, `SCREENS.shelf`); standalone units stay
as ordinary cards below. Rules that are the point:

- **Membership is derived from the title convention `'Series · Part'`**
  (`seriesOf()`; an explicit `u.series` field overrides). Content shelves
  itself — no re-shipping, no migration. Keep the ` · ` separator in series
  unit titles; a title without it stays a loose card deliberately.
- **All state is derived, nothing stored**: a lesson is *done* when every
  question has ≥1 attempt (`unitDone()` via `qstat` coverage — coverage, not
  score); the ribbon marks the most recently touched shelf with unfinished
  lessons; the 🔖 bookmark inside holds the most recently studied unfinished
  lesson. No new record types, no counters.
- **Nothing is ever gated.** The shelf shows state; every lesson opens with a
  tap regardless of order or completion. Do not add locked-until-done.
- **A unit may carry `order`** (v85 / Wayfinder v67) — absent means 0, so
  numbered lessons keep sorting by title (`numeric:true`, so 1-10 lands after
  1-9) and anything tagged falls in behind them. It exists because
  end-of-topic material does not alphabetise into the order the work is done:
  a *Rescue Round* would sort ahead of the *Study Guide* it responds to, and a
  *Topic Review* ahead of both. Content-only knob; every derived thing on the
  shelf is untouched, and a book with no `order` anywhere sorts exactly as it
  did before.
- Spines are a **solid colour** — the series' `SUBJECT_PALETTE` deep (`g2`)
  darkened 15% in `spineEl()`, picked by a stable hash of the series name.
  White labels measure ≥5.3:1 across all twelve. Subject texture on spines
  was tried and rejected as visual noise (Chris, 2026-08) — don't reapply
  `paint()` to them.
- `SCREENS.shelf` is the book's table of contents: one row per lesson, the
  bookmarked (or tapped) lesson expanded as the full `unitCard()`. Rows show
  coverage ("7/15 seen"), never accuracy.

### Mode tiles (v68 / Wayfinder v56, both apps)

The three doors into a unit — Flashcards, Quiz, Beat the clock — are drawn
rather than labelled: a fanned card stack, a marked answer sheet, and a
stopwatch whose hand actually sweeps (`.mhand`, `no-preference` only). Inline
SVG via `createElementNS` (`modeSVG`/`modeTile`), coloured through
`currentColor` = `--ac-fg`, so every subject tints its own set. Two rules:
`background-color` only (shorthand wipes pattern layers), and **text colour is
inherited, never `var(--ink)`** — `--ink` is the page canvas in these apps,
and painting text with it renders invisible labels in light mode (caught by
screenshot, 2026-08-09). Book units still get no clock tile.

### The batch of nine (v39 / Wayfinder v34, both apps)

- **Pick up the thread** (`threadTarget()`): the one-tap resume card at the top
  of Study — due reviews always win, else the most recently touched unfinished
  lesson (straight into a quiz), else the top of the study plan.
- **Home-screen shortcuts**: `manifest.json` `shortcuts` land with a hash
  (`#thread`/`#growth`/`#focus`) consumed once at boot.
- **Suggested tests** (`SUGGESTED_ASSESS`): newsletter-announced tests offered
  in the parent view as one-tap adds. Accepting writes a normal `assess` with
  id `assess_<sug id>`; dismissing tombstones the same id. The suggestion list
  lives in code; the records stay the family's.
- **Shuffle rounds** (`buildShuffleUnit()`, `__shuffle__`): one round of the
  least-practised questions across ALL of a subject's units — interleaving.
  Synthetic like `__review__`, never stored. Question ids are namespaced
  (`unit~q`); `_srcUnit/_srcClass/_srcQid` carry the real identity so qstats,
  misses and ladder promotion land on the original unit. Launches without the
  check-in (habit loop, like review) and is always untimed (`book:true`).
- **Read-aloud** (`say()`): browser SpeechSynthesis on flashcard terms —
  offline, tap-only, never automatic.
- **`kind:'spell'`** questions: type-the-word; the word is `opts[ans]`
  (usually `opts:[word], ans:0` — the 4-option rule is an MC rule). −3 is the
  wrong-spelling sentinel. Excluded from timed rounds. Hand-written content
  only; `generateUnit()`'s 4-option guard drops them from AI output by design.
- **Seasonal sky**: a sky-picker option that resolves to one of the app's real
  skies by the Arizona month (`seasonalSky()`), so it stays wash-only and every
  contrast measurement holds. Mappings are per-app identity.
- **Gilt spines**: a finished book's spine title turns `#f8e7b4`. State, never
  currency.
- **Mission Control**: a parent-view card that fetches the sibling app's gist
  read-only (`SIB_FILE`, per-device `sib_gist` in localStorage, the Setup
  token) and summarizes week minutes, 7-day accuracy, Growth Zone due, drafts
  and the next test. Never merged, never written back — keep it that way.

### The visual pass + reading log (v40 / Wayfinder v35, both apps)

- **Living sky** (`.skyfx`): ambient twinkle plus a rare shooting star
  (Wayfinder) or aurora shimmer (Ad Astra). Dark mode only, hidden under
  `prefers-reduced-motion`, sits behind `#app` (z-index 0 vs 1).
- **Motion**: screens compose in with a 30ms stagger, presses compress 2%,
  bars glide. All inside a `no-preference` media query.
- **Hero moments**: thread card gets `.hero`; modal titles render in Fraunces.
- **Quiz constellation** (`.qstars`): the round bar is now one ✦ per question —
  gold right, dim-but-lit miss (showing up counts; Sky Map rules).
- **Crest rings** on subject headers; **✦ divider motif**; **illustrated empty
  states** (`emptyScene()`, static markup only).
- **Reading log** (`SCREENS.reading`): title + minutes stored as ordinary log
  records — `mode:'read'` (xp = minutes) and `mode:'readfin'` (+50, once per
  title). XP, streak, sky map and weekly minutes derive for free; Fresh start
  clears it. Books render as spines coloured by title hash; finished = gilt.
  **No prize economy on the student side, ever** — real-world celebrations live
  in Mission Control's family-week line (both girls ≥5 active days), parent
  view only, framed as a surprise, never a payout. Do not surface rewards to
  the girls.

**Badge fills are opaque on purpose.** A badge lands on plain cards, accent-washed
cards and review rows; a translucent tint dropped the 10px label under 4.5:1 on
the lighter ones. Measured across all accents in both themes: worst case 4.54:1.

### Photo capture

`shotPicker()` gives two inputs: one with `capture="environment"` (straight to
the camera) and one without (the gallery). `readShot()` downscales to
**1400px on the long edge at JPEG q0.82** on the device before anything is sent —
a phone photo is otherwise mostly wasted tokens, and text stays legible well
below that. Up to `MAX_SHOTS` (6) per unit.

Photos go to Claude as `image` content blocks ahead of the text block, and are
**never stored** — `shotTray` is memory-only and cleared on success or on leaving
the screen. Only the unit they produce is saved, so nothing photographed ever
reaches the Gist.

Because adding a photo re-renders the screen, the form lives in `genForm`
(subject + notes) outside the render. Do not move it back inline.

### Spaced repetition — the miss ladder

A missed question does not clear the moment she gets it right once. Each `miss`
carries a `box` (0–4) and a `due` date, stepped by `scheduleMiss()` along
`BOX_GAPS = [1, 2, 4, 8, 21]` days:

- **Miss it** → `box` resets to 0, back tomorrow. No partial credit for a near miss.
- **Get it right** → `box` moves up one, the gap widens.
- **Right at box 4** → a `cleared` record is written and the `miss` is tombstoned.
  It has survived every interval out to three weeks; that is the bar for "learned".

`dueMisses()` returns everything due today, easiest-forgotten first (lowest box).
`buildReviewUnit()` assembles those into a synthetic unit with `id:'__review__'`,
which the quiz screen loads through `unitFor()` instead of `DATA.records`.

Three things about the review unit are load-bearing:

- It is **never put into `DATA.records`** — it is a view, not content, and syncing
  it would mean syncing a snapshot of a moment.
- `missAsQuestion()` **rewrites each question's `id` to the miss id.** Questions
  are numbered per unit and restart at 1, so a mixed-subject round would collide.
- `answer()` credits the `qstat` tally to the question's **original** unit and
  class via `q._missId`, or the parent view would attribute the work to nothing.

The review round deliberately **skips the readiness check-in**. That question is
about one unit, and this runs most days — friction there would kill the habit.

Existing misses from before this shipped are stamped `box:0, due:today` by the
v3 migration, and `dueMisses()` also treats a missing `due` as due, so nothing
gets stranded.

**The brand block in the header is the way home** (`go('today')`). There are no
back buttons anywhere, so this is the only escape hatch — do not repurpose it.

## Light mode

`prefs.theme` is `auto` | `light` | `dark`. `applyTheme()` resolves `auto`
against `prefers-color-scheme` and always writes an explicit
`document.documentElement.dataset.theme`, so the CSS only ever handles two
states. A `matchMedia` listener re-applies when the system flips and the
preference is `auto`.

**`--ac` vs `--ac-fg`.** `--ac` is the raw accent, used for *fills* (buttons,
bars, borders) and is fine in both modes. `--ac-fg` is the accent as *text* —
identical to `--ac` in dark, deepened to `color-mix(… 40%, #04302a)` in light,
because raw aquamarine on white fails contrast. **Any new accent-coloured text
must use `--ac-fg`.** All six accents were measured at ≥5.2:1 in light and ≥7.3:1
in dark against their surface.

Subject cards keep their saturated fills in both modes by design — they are the
app's colour anchor, and the bottom scrim already guarantees the label contrast.

**`--faint`, `--good`, `--warm` are read, not decoration.** They carry hints,
explanations, correct answers and warnings at 12–13px, so they are held to the
same 4.5:1 bar as body text against **both** the card (`#fff` in light) and the
page (`--ink`). The light values were deepened on 2026-08-02 for exactly this
reason — `--faint` was at 2.66:1. If you lighten any of them for aesthetics,
re-measure both surfaces first.

One trap when measuring: Chrome reports accent-tinted backgrounds as
`color(srgb … / 0.08)`, which naive contrast probes parse as opaque and report
wildly wrong ratios. Measure against the opaque surface underneath instead.

## Tutor

Ordered deliberately: **the ask box first**, then one or two techniques, then the
plan, then past questions.

- **She always gets an answer immediately.** With a key, Claude answers. Without
  one — or if the call fails — `localAnswer()` replies by reading her actual
  numbers and matching the question against keyword groups (forgetting, time,
  focus, tests, understanding), then names the technique that fits. It is not
  pretending to be the model, and the UI says which answered.
- **Every question is recorded either way**, with the answer and a `source` of
  `ai` or `app`, and surfaced verbatim in the parent view. Flagging that she is
  stuck is the point; the AI is an upgrade to the reply, not a precondition.
- `HABITS` entries each carry a `when(ctx)` returning *why it is relevant right
  now* or `null`; `relevantHabits()` shows at most two. Never render the whole
  list — a wall of eight tips is wallpaper.

## Parent view

Behind a passcode in You → Grown-ups. The passcode is a SHA-256 hash in
localStorage, set on first open — there is no default. **This deters a curious
12-year-old; it is not real security and should not be described as such.** It is
per-device by design (it is not a record, so it does not sync).

It shows effort (weekly minutes, 14-day chart, streak, focus time), accuracy by
subject, strong vs shaky questions from `qstat`, mood and calibration trends, real
test scores the parent enters, and weekly per-subject minute goals that feed the study
plan. Deliberately understated in tone so it does not read as surveillance.

### Grades as points, not percentages (v84 / Wayfinder v66, both apps)

An `assess` record now carries **`points`** and **`outOf`** alongside `score`.
Teachers award points — 42 out of 50, not 84% — and making a parent do that
division in their head to type one number threw away the form the grade
actually arrived in. The rubric self-check was already out of `rub.total`;
this brings test and quiz entry in line with it.

- **`score` stays, and stays the derived percentage** (`assessPct()`), so
  every existing reader — study plan, the horizon, the charts — is untouched
  and needs no migration. Purely additive: a record written before this has
  no `points`, and `assessLabel()` falls back to the percentage alone.
- **`outOf` defaults to 100**, so a parent who only knows "84%" enters it
  exactly as before.
- **The percentage is NOT clamped at 100.** Extra credit is real, and
  silently turning 52/50 into 100% would be the app editing the grade.
- `assessLabel()` prints `42/50 · 84%`, but just `84%` when the total is the
  default hundred — a fraction that says nothing the percentage doesn't is
  noise.
- The modal echoes the conversion live as you type, so it is visible rather
  than taken on trust.
- Fixed alongside: `studyPlan()` tested `!a.score` for "not marked yet", so a
  test she scored **zero** on kept driving the plan as though it were still
  upcoming. Now `a.score == null`.

### Sandbox & Fresh start (v23, in BOTH apps)

Two grown-up escape hatches at the bottom of the parent view, added after a
parent's test sessions polluted real stats:

- **Sandbox** — a per-device localStorage flag (`sandbox` — never a record, so it
  never syncs). While on, `saveLocal()` is a no-op and `Sync.save`/`Sync.load`/
  `syncSoon` are blocked, so every write lives in memory only. Turning it off
  (or reloading) reloads clean data from localStorage and discards everything
  done in it. A dashed `--warm` banner rides on every screen while it is on, and
  Push / Pull / Back up / Restore refuse with a toast rather than act on
  discardable in-memory data.
- **Fresh start** — tombstones every record whose type is in `PROGRESS_TYPES`
  (`log, focus, miss, cleared, qstat, mood, ask, badge, affirm`) and pushes, so
  the wipe reaches every synced device and cannot be resurrected by a stale one.
  Units, assessments, prefs and roster are deliberately untouched.

## Study plan

`studyPlan(date)` is rule-based and always works without an API key. It scores
each subject on: days until the next unscored assessment, Growth Zone count,
accuracy under 70%, days since last studied, and progress against the weekly goal.
Top three surface on Today with a concrete minute recommendation. The AI tutor is
a layer *on top* of this, not a replacement — if the key is missing the app still
gives specific advice.

---

## Non-negotiables (these are past bugs, not preferences)

- All DOM via `createElement`/`appendChild`; all events via `addEventListener`.
  **Never** inline `onclick` or `innerHTML` with interpolated data.
- **Never** `alert()`, `confirm()`, or `prompt()` — use `showModal()`.
- Chrome on Android (Pixel) is the mobile target. 44px minimum tap targets,
  `viewport-fit=cover` with safe-area insets, no hover-dependent UI.
- Arizona time via `AZ` for every date operation.
- Fetch-merge-write for every sync; tombstones for every delete.
- Secrets in `localStorage` via the Setup UI, never in source.

---

## Phase 2 — the student

the student is **4th grade at the primary school**, same first/last day
(8/3/2026 – 5/21/2027) but a **different academic calendar PDF** and a schedule
that **rotates by weekday**:

- Fixed daily: Accelerated Math 4 (7:40), English 4 (9:30), Recess, Lunch,
  Science 4 (12:00), History 4 (1:50)
- Rotating 8:35 slot: Musical Theatre (M), Visual Arts (Tu), Computer Enrichment
  (W), PE Martial Arts (Th), Engineering & Technology (F)
- Rotating 11:05 and 12:55 slots vary similarly; Thursday has Study Hall

That means `CLASSES` must become **keyed by weekday** for the student. The cleanest fork
is: copy this repo, replace `STUDENT` / `CLASSES` / `CAL`, change the theme, and
leave the record store, sync, badge engine, and study screens untouched.

Her Drive folder also has a 4th-grade supply list and the CPS academic calendar.

**Open question for the parent:** two separate apps (current plan) vs. one app with a
profile picker. Two apps means two themes and two home-screen icons — better for
the kids. One app means one deploy and one Gist — better for maintenance.

---

## Deploy

Live on GitHub Pages under the `ortizzle` account; deploy is a `git push` to the
Pages branch via `gh`.

**Deploy at the end of every build, without asking (Chris, 2026-10-15):**
*"Always deploy since I still approve each lesson before it's published."* Every
unit ships as `status:'draft'`, so pushing to `main` puts nothing in front of
either girl; his review queue is the gate, and asking first only adds a round
trip. Run the tests, commit to the working branch, push it to `main`, confirm
the Pages build succeeded, and then tell him what landed and what to approve. **Bump `CACHE_VERSION` in `sw.js` on every deploy** —
mobile Chrome caches hard, and a stale service worker will serve the old app
indefinitely. Hard-refresh or append `?v=N` when verifying.
