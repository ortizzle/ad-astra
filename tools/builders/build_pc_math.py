# Algebra & Geometry II — Pre-Comp Review: three fresh practice tests.
#
# Sources (her Drive "8th Grade PreComp Review" folder):
#   26-27_AG2_enVision_Review_All_PC_Topics.pdf  the class's Pre-Comp study guide: a
#       contents page and the publisher's Topic Reviews. 21 of its 22 pages are scans
#       with no text layer, so every page was rendered and read as an image.
#   Study Guide 6.pdf        the class's Test 6 study guide (rigid motions, similar
#       triangles, geometric mean, shadow and mirror problems). Free response with a
#       key; all 30 key answers were re-derived and match. Used for calibration and
#       for the recap cards, never transcribed.
#   ExamView SG Test 1b.pdf  the SAME paper already shipped as unit-sgt1
#       ("Topic 1 · Test 1 Study Guide"), so no second guide unit is built.
#   Formula Sheet.pdf        transcribed to tools/builders/pc_math_formula_sheet.json.
#
# What the contents page says Pre-Comp assesses (and so what these tests cover):
#   A2 Topic 1 (all)  · Geometry Topic 1 (1-7 and 1-8 only) · Geometry Topic 7 ·
#   Geometry Topic 8 (8-1 and 8-2 only) · A2 Topic 7 (7-1 to 7-3) · A2 Topic 8 (8-1) ·
#   A2 Topic 3.  "A2 Topic 2 Review (not assessed on PC)". Topic 4 is not listed.
#
# Each test carries 24 questions in the same proportions: A2 Topic 1 6, Geometry 1 2,
# Geometry 7 4, Geometry 8 2, A2 Topic 7 3, A2 Topic 8 1, A2 Topic 3 6 — roughly the
# number of lessons each topic contributes. Levels run 8/8/8.
#
# EVERY numeric or algebraic answer is computed here and asserted before it is
# written; every wrong option is a named slip, asserted NOT equal to the answer.
# None of the review's or the study guide's own numbers is reused.
import math, json, io, os, time
import sympy as sp
from unit_common import card, q, build, REPO
import topic4_common as A          # algebra display strings (x, ², ³ …)
import topic7_common as T          # trig display strings (π, √, °)

PI = math.pi
pi = sp.pi
x = A.x
SRC = 'AG2 enVision Review, All Pre-Comp Topics (Drive)'
SOURCE = 'Algebra & Geometry II Pre-Comp study guide (enVision Topic Reviews) and the Test 6 study guide'


def _rhs(s):
    return s.split('=', 1)[1] if '=' in s else s


def alg(ans, wrongs, expr):
    """Algebraic options: the answer equals expr, no wrong option does.
    A leading "g(x) =" is display only and is stripped before parsing."""
    A.same(_rhs(ans), expr)
    for w in wrongs:
        A.differs(_rhs(w), expr)


def num(ans, wrongs, val, tol=1e-9):
    assert abs(ans - val) <= tol, ('ANSWER', ans, val)
    for w in wrongs:
        assert abs(w - val) > tol, ('DISTRACTOR EQUALS ANSWER', w, val)


def trig(ans, wrongs, expr):
    T.same(ans, expr)
    for w in wrongs:
        T.differs(w, expr)


def d2(p, q_):
    return (p[0] - q_[0]) ** 2 + (p[1] - q_[1]) ** 2


def right_at(P, Q_, R):
    """Assert the angle at Q_ is 90 degrees."""
    v1 = (P[0] - Q_[0], P[1] - Q_[1]); v2 = (R[0] - Q_[0], R[1] - Q_[1])
    assert abs(v1[0] * v2[0] + v1[1] * v2[1]) < 1e-9, ('NOT RIGHT', P, Q_, R)


def shape(P, labels, w, extra=(), gx=1, gy=1, lx=None, ly=None, geo=False):
    """A polygon on graph paper: closed polyline, labelled vertices. geo=True marks a
    pure diagram whose lengths come from the stem: finish() lifts it off the origin and
    drops the tick numbers, which would otherwise collide with vertex labels."""
    ser = [{'type': 'pts', 'pts': [list(p) for p in P] + [list(P[0])]}] + list(extra)
    g = {'w': list(w), 'square': True, 'gx': gx, 'gy': gy, 'series': ser, 'xl': 'x', 'yl': 'y',
         'pts': [{'x': p[0], 'y': p[1], 'label': L, 'pos': ps} for p, (L, ps) in zip(P, labels)]}
    if lx: g['lx'] = lx
    if ly: g['ly'] = ly
    if geo: g['_geo'] = True
    return g


def _lift(g):
    gx, gy = g['gx'], g['gy']
    P = [p for ser in g['series'] for p in ser['pts']] + [[p['x'], p['y']] for p in g.get('pts', [])]
    dx, dy = gx - min(p[0] for p in P), gy - min(p[1] for p in P)
    for ser in g['series']:
        ser['pts'] = [[round(a + dx, 4), round(b + dy, 4)] for a, b in ser['pts']]
    for p in g.get('pts', []):
        p['x'] = round(p['x'] + dx, 4); p['y'] = round(p['y'] + dy, 4)
    P = [p for ser in g['series'] for p in ser['pts']]
    X1, Y1 = max(p[0] for p in P) + gx, max(p[1] for p in P) + gy
    # match renderGraph's plot box (248 × 158) so `square` never widens below zero
    asp = 248 / 158
    if X1 / Y1 > asp: Y1 = X1 / asp
    else: X1 = Y1 * asp
    g['w'] = [0, round(X1, 4), 0, round(Y1, 4)]
    g['lx'] = g['ly'] = 1000
    del g['_geo']


def table(title, head, rows, note=None, hl=None, rowHead=True):
    t = {'title': title, 'head': head, 'rows': rows, 'rowHead': rowHead}
    if note: t['note'] = note
    if hl: t['hl'] = hl
    return {'table': t}


def finish(path, n):
    """build() stamps quarter 1 and status 'draft'. These ship LIVE (the parent's
    standing instruction for class-material study sets): no status at all."""
    fp = os.path.join(REPO, path)
    d = json.load(io.open(fp, encoding='utf-8'))
    for u in d['records'].values():
        for o in u['cards'] + u['questions']:
            if o.get('graph', {}).get('_geo'):
                _lift(o['graph'])
        u['quarter'] = 2
        u.pop('status', None)
        u['prep'] = True
        u['precomp'] = True
        u['libv'] = 1
        u['round'] = n
        assert len(u['questions']) == n
    io.open(fp, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))


NOTE_COMMON = (
    'Built from the class Pre-Comp study guide (the enVision Topic Reviews packet) and the Test 6 study guide, '
    'both read page by page as images because the packet is a scan. Its contents page says Pre-Comp assesses '
    'Algebra 2 Topic 1, Geometry Topic 1 (lessons 1-7 and 1-8 only), Geometry Topic 7, Geometry Topic 8 (8-1 and '
    '8-2), Algebra 2 Topic 7 (7-1 to 7-3), Algebra 2 Topic 8 (8-1) and Algebra 2 Topic 3; Topic 2 is marked "not '
    'assessed on PC" and Topic 4 is not listed, so neither is tested here. Every question is new: fresh numbers and '
    'scenarios, none copied from the packet. Three things worth a grown-up\'s eye. (1) The contents page lists '
    '"A2 Topic 7 Review (7-1 through 7-3)", but the pages printed under it are an Algebra 1 Topic 7 review '
    '("Polynomials and Factoring": adding, multiplying and special products), not the Algebra 2 trigonometry '
    'Topic 7 she has just studied. These tests cover both: trig questions from her Topic 7, and the polynomial '
    'operations, which Algebra 2 Topic 3 assesses anyway. Worth asking the teacher which Topic 7 is meant. '
    '(2) Algebra 2 Topic 8-1 (inverse trig and solving trig equations) is on the list but no lesson material for '
    'it is in Drive and the app has no unit for it; one question per test and a recap card cover the packet\'s '
    'own quick review. (3) The geometry topics have no units in the app at all, so these tests are her first '
    'geometry practice here; the Test 6 study guide\'s key was re-derived and all 30 answers match. The ExamView '
    'Test 1b study guide in the same folder is the paper already on her shelf as the Topic 1 Test 1 Study Guide.')

# ======================================================================= TEST 1
C, Q = [], []

# ---- recap cards: Algebra 2 Topic 1 and the two Geometry 1 proof lessons
card(C, 'Domain, range and zeros',
     "**Domain is every x the function uses; range is every y it reaches; a zero is an x where y = 0.**"
     "\n• Read a restricted graph from its endpoints AND its turning point."
     "\n• Between zeros the function keeps one sign: positive above the x-axis, negative below.",
     hint='Domain runs left to right, range bottom to top.')
C[-1]['graph'] = {'w': [-4, 6, -2, 4], 'square': True, 'gx': 1, 'gy': 1, 'lx': 2, 'ly': 2,
                  'series': [{'type': 'abs', 'a': -1, 'h': 1, 'k': 2, 'dom': [-3, 5]}],
                  'pts': [{'x': -3, 'y': -2, 'label': '(−3, −2)', 'pos': 'nw'},
                          {'x': 5, 'y': -2, 'label': '(5, −2)', 'pos': 'ne'},
                          {'x': 1, 'y': 2, 'label': '(1, 2)', 'pos': 'ne'}]}

card(C, 'Average rate of change',
     "**The slope between two points of the graph: [f(b) − f(a)] ÷ (b − a).**"
     "\n• A line has the same rate on every interval; a curve does not."
     "\n• Different rates on different intervals is the sign of a nonlinear function.",
     eq='[f(b) − f(a)] / (b − a)', hint='Rise over run, between the two ends of the interval.')

card(C, 'Transformations of f',
     "**y = a·f(x − h) + k moves f right h, up k, stretches it by |a|, and flips it if a < 0.**"
     "\n• Inside the brackets moves sideways and runs opposite to its sign: f(x + 4) moves LEFT 4."
     "\n• Outside moves up or down with its sign.",
     eq='y = a·f(x − h) + k', hint='Inside lies, outside tells the truth.')
C[-1]['graph'] = table('What each number does', ['Change', 'Effect on the graph'],
                       [['f(x) + k', 'up k (down if k < 0)'], ['f(x − h)', 'right h (left if h < 0)'],
                        ['a·f(x), |a| > 1', 'vertical stretch'], ['a·f(x), 0 < |a| < 1', 'vertical compression'],
                        ['−f(x)', 'reflect across the x-axis'], ['f(−x)', 'reflect across the y-axis']])

card(C, 'Piecewise-defined function',
     "**A function made of different rules on different intervals of x.**"
     "\n• To evaluate, find the interval the x belongs to FIRST, then use only that rule."
     "\n• Watch the boundary: ≤ or < decides which piece owns the endpoint.",
     hint='Which interval is x in? That picks the rule.')
C[-1]['graph'] = {'w': [-5, 5, -2, 6], 'square': True, 'gx': 1, 'gy': 1, 'lx': 2, 'ly': 2,
                  'series': [{'type': 'line', 'm': 1, 'b': 4, 'dom': [-5, -1]},
                             {'type': 'line', 'm': 0, 'b': 1, 'dom': [-1, 4.8]}]}

card(C, 'Step function',
     "**A piecewise function that is constant on each interval, so its graph looks like stairs.**"
     "\n• Charges by the hour, or part of an hour, are step functions: 2 h 5 min is billed as 3 hours."
     "\n• Each step has one closed end and one open end.",
     hint='Every part of an interval costs the whole step.')

card(C, 'Arithmetic sequence',
     "**Each term adds the same common difference d: aₙ = a₁ + (n − 1)d.**"
     "\n• Recursive form: a₁ given, aₙ = aₙ₋₁ + d."
     "\n• The first term gets ZERO d's added, which is why it is n − 1, not n.",
     eq='aₙ = a₁ + (n − 1)d', hint='Start, then add d one time fewer than the term number.')

card(C, 'Arithmetic series',
     "**The sum of n terms is n times the average of the first and last: Sₙ = n(a₁ + aₙ)/2.**"
     "\n• Find aₙ first with the explicit formula."
     "\n• Forgetting to halve doubles the answer.",
     eq='Sₙ = n(a₁ + aₙ) / 2', hint='Number of terms × average of the ends.')

card(C, 'Solving by graphing',
     "**Graph each side as its own function; the x-values where the graphs cross solve the equation.**"
     "\n• For an inequality, read where one graph sits above (or below) the other."
     "\n• Check every crossing by substituting it back.",
     hint='Two sides, two graphs, read the crossings.')
C[-1]['graph'] = {'w': [-2, 6, -1, 5], 'square': True, 'gx': 1, 'gy': 1,
                  'series': [{'type': 'abs', 'a': 1, 'h': 2, 'k': 0}, {'type': 'line', 'm': 0, 'b': 2}],
                  'pts': [{'x': 0, 'y': 2, 'label': 'x = 0', 'pos': 'ne'}, {'x': 4, 'y': 2, 'label': 'x = 4', 'pos': 'nw'}]}

card(C, 'Linear systems',
     "**The solution is the point that makes BOTH equations true: where the lines cross.**"
     "\n• Substitution or elimination gets it exactly; check it in both equations."
     "\n• Same slope, different intercept: no solution. Same line: infinitely many.",
     hint='One point, both equations.')

card(C, 'Vertical angles',
     "**Vertical angles are congruent: the opposite angles where two lines cross have equal measures.**"
     "\n• Set the two expressions EQUAL, solve, then substitute to get the angle."
     "\n• Adjacent angles at the crossing are a linear pair instead, and add to 180°.",
     hint='Across from each other: equal. Next to each other: add to 180°.')

card(C, 'Linear pair and supplements',
     "**Two angles forming a straight line add to 180°; angles supplementary to the same angle are congruent.**"
     "\n• Complementary angles add to 90°."
     "\n• The Congruent Supplements Theorem is the reason in many short proofs.",
     hint='Straight line, 180°.')

card(C, 'Angle Addition Postulate',
     "**If point W is inside ∠TUV, then m∠TUW + m∠WUV = m∠TUV.**"
     "\n• Segment Addition is the same idea for lengths: GH + HJ = GJ."
     "\n• It is how a right angle split in two turns into an equation.",
     hint='The parts add up to the whole.')

card(C, 'Two-column proof',
     "**Each line is a statement with a reason: a given, a definition, a postulate or a theorem.**"
     "\n• Start from the givens; end on exactly what you were asked to prove."
     "\n• Algebra steps take algebra reasons (Subtraction Property, Division Property).",
     hint='Every statement needs a because.')

card(C, 'Indirect proof',
     "**Assume the opposite of what you want to prove, reason until you contradict a given or a known fact, then conclude the opposite of the assumption.**"
     "\n• Proving the contrapositive (if not q, then not p) is the same idea."
     "\n• The assumption negates the CONCLUSION, never a given.",
     hint='Suppose it is false and watch it break.')

# ---- questions
# Q1 range of a restricted absolute value (A2 1-1)
f1 = lambda v: -abs(v - 1) + 3
assert f1(-3) == -1 and f1(5) == -1 and f1(1) == 3
q(Q, 1, 'The function f(x) = −|x − 1| + 3 is graphed for −3 ≤ x ≤ 5 only. What is its range?',
  ['−1 ≤ y ≤ 3', '−3 ≤ y ≤ 5', 'y ≤ 3', '1 ≤ y ≤ 3'], 0,
  'Find the highest point, then the lowest point on the piece that is drawn.',
  ['The vertex (1, 3) is the highest point.', 'f(−3) = −4 + 3 = −1 and f(5) = −4 + 3 = −1.',
   'Nothing drawn goes below −1 or above 3.', 'Range: −1 ≤ y ≤ 3.'],
  '**−1 ≤ y ≤ 3.** The top is the vertex and the bottom is where the drawn piece stops. −3 ≤ y ≤ 5 is the domain read as the range, y ≤ 3 ignores that the graph stops at its endpoints, and 1 ≤ y ≤ 3 uses the vertex\'s x as a y.',
  'Range comes from heights, so look up and down, not left and right.')
Q[-1]['graph'] = {'w': [-4, 6, -2, 4], 'square': True, 'gx': 1, 'gy': 1, 'lx': 2, 'ly': 2,
                  'series': [{'type': 'abs', 'a': -1, 'h': 1, 'k': 3, 'dom': [-3, 5]}],
                  'pts': [{'x': -3, 'y': -1}, {'x': 5, 'y': -1}]}

# Q2 build a transformation (A2 1-2)
alg('g(x) = −½(x − 3)² + 4', ['g(x) = −½(x + 3)² + 4', 'g(x) = −2(x − 3)² + 4', 'g(x) = ½(x − 3)² + 4'],
    -sp.Rational(1, 2) * (x - 3) ** 2 + 4)
q(Q, 2, 'f(x) = x². Function g is f reflected across the x-axis, compressed vertically by a factor of ½, then translated 3 units right and 4 units up. Which is g?',
  ['g(x) = −½(x − 3)² + 4', 'g(x) = −½(x + 3)² + 4', 'g(x) = −2(x − 3)² + 4', 'g(x) = ½(x − 3)² + 4'], 0,
  'Write it as a·f(x − h) + k and decide each of a, h and k.',
  ['Reflection across the x-axis makes a negative.', 'Compression by ½ makes |a| = ½, so a = −½.',
   'Right 3 means h = 3, so the bracket is (x − 3).', 'Up 4 means k = 4: g(x) = −½(x − 3)² + 4.'],
  '**g(x) = −½(x − 3)² + 4.** (x + 3) moves left, not right; −2 is a stretch, not a compression; and ½ without the minus forgets the reflection.',
  'Right h shows up as x − h inside the bracket.')

# Q3 evaluate a piecewise function at its boundary (A2 1-3)
def f3(v):
    if v < -1: return 2 * v + 5
    if v <= 2: return v * v - 3
    return 7 - v
assert f3(-1) == -2 and f3(3) == 4
s3 = f3(-1) + f3(3)
num(s3, [(2 * -1 + 5) + f3(3), f3(-1) + (3 * 3 - 3), (7 - -1) + (7 - 3)], 2)
q(Q, 2, 'f(x) = 2x + 5 when x < −1; f(x) = x² − 3 when −1 ≤ x ≤ 2; f(x) = 7 − x when x > 2. What is f(−1) + f(3)?',
  ['2', '7', '4', '12'], 0,
  'Decide which piece owns x = −1 and which owns x = 3 before you substitute.',
  ['x = −1 satisfies −1 ≤ x ≤ 2, so use x² − 3: f(−1) = 1 − 3 = −2.', 'x = 3 satisfies x > 2, so use 7 − x: f(3) = 4.',
   'Add: −2 + 4 = 2.'],
  '**2.** The boundary −1 belongs to the middle piece because of its ≤. 7 comes from putting −1 into the first piece, 4 from putting 3 into the middle piece, and 12 from using 7 − x for both.',
  'The inequality sign at a boundary decides which piece owns it.')
Q[-1]['graph'] = {'w': [-4, 6, -4, 7], 'square': True, 'gx': 1, 'gy': 1, 'lx': 2, 'ly': 2,
                  'series': [{'type': 'line', 'm': 2, 'b': 5, 'dom': [-4, -1]},
                             {'type': 'parabola', 'a': 1, 'h': 0, 'k': -3, 'dom': [-1, 2]},
                             {'type': 'line', 'm': -1, 'b': 7, 'dom': [2, 6]}]}

# Q4 arithmetic series (A2 1-4)
a1, d, n = -4, 3, 20
an = a1 + (n - 1) * d
S = n * (a1 + an) // 2
assert an == 53 and S == 490 and S == sum(a1 + k * d for k in range(n))
num(S, [an, n * (a1 + (a1 + n * d)) // 2, n * (a1 + an)], 490)
q(Q, 2, 'An arithmetic sequence starts −4, −1, 2, 5, … What is the sum of its first 20 terms?',
  ['490', '53', '520', '980'], 0,
  'Find the 20th term, then use Sₙ = n(a₁ + aₙ)/2.',
  ['d = −1 − (−4) = 3.', 'a₂₀ = −4 + 19·3 = 53.', 'S₂₀ = 20(−4 + 53)/2 = 10·49 = 490.'],
  '**490.** 53 is only the 20th term; 520 adds 20 differences instead of 19; 980 forgets to divide by 2.',
  'There are n − 1 gaps between the first and the nth term.')

# Q5 inequality solved by graphing (A2 1-5)
xr = sp.Symbol('xr', real=True)
xs = sp.solve(sp.Eq(sp.Abs(xr - 2), xr / 2 + 1), xr)
assert set(xs) == {sp.Rational(2, 3), 6}
for t, want in ((0, True), (1, False), (5, False), (7, True), (-1, True)):
    assert (abs(t - 2) > t / 2 + 1) == want
q(Q, 3, 'For which x is |x − 2| > ½x + 1? The two sides are graphed.',
  ['x < 2/3 or x > 6', '2/3 < x < 6', 'x > 6 only', 'x < −2/3 or x > 6'], 0,
  'Find where the V crosses the line, then where the V is ABOVE it.',
  ['Right branch: x − 2 = ½x + 1 gives x = 6.', 'Left branch: 2 − x = ½x + 1 gives 1 = 1.5x, so x = 2/3.',
   'The V is above the line outside the two crossings.', 'x < 2/3 or x > 6.'],
  '**x < 2/3 or x > 6.** Between the crossings the line is on top, so 2/3 < x < 6 solves the reverse inequality. "x > 6 only" forgets the left branch, and −2/3 is a sign slip on that branch.',
  'For >, keep the x-values where the first graph sits above the second.')
Q[-1]['graph'] = {'w': [-2, 8, -1, 6], 'square': True, 'gx': 1, 'gy': 1, 'lx': 2, 'ly': 2,
                  'series': [{'type': 'abs', 'a': 1, 'h': 2, 'k': 0}, {'type': 'line', 'm': 0.5, 'b': 1}]}

# Q6 linear system (A2 1-6)
sol = sp.solve([3 * sp.Symbol('X') - 2 * sp.Symbol('Y') - 16, sp.Symbol('X') + 4 * sp.Symbol('Y') + 4])
assert sol == {sp.Symbol('X'): 4, sp.Symbol('Y'): -2}
for (px, py) in ((-2, 4), (4, 2), (6, 1)):
    assert not (3 * px - 2 * py == 16 and px + 4 * py == -4)
assert 3 * 6 - 2 * 1 == 16          # (6, 1) satisfies only the first equation
q(Q, 1, 'Solve the system 3x − 2y = 16 and x + 4y = −4.',
  ['(4, −2)', '(−2, 4)', '(4, 2)', '(6, 1)'], 0,
  'Solve the second equation for x and substitute.',
  ['x = −4 − 4y.', '3(−4 − 4y) − 2y = 16, so −12 − 14y = 16.', 'y = −2, then x = −4 + 8 = 4.',
   'Check: 3(4) − 2(−2) = 16 and 4 + 4(−2) = −4.'],
  '**(4, −2).** (−2, 4) swaps the coordinates, (4, 2) drops the sign of y, and (6, 1) works in the first equation only, which is why both must be checked.',
  'A solution has to satisfy every equation, not just one.')

# Q7 vertical angles (G 1-7)
xv = sp.solve(sp.Eq(5 * x - 18, 3 * x + 22), x)[0]
ang = 5 * xv - 18
xs_ = sp.solve(sp.Eq(5 * x - 18 + 3 * x + 22, 180), x)[0]
assert xv == 20 and ang == 82 and 180 - ang == 98 and 5 * xs_ - 18 == 92
q(Q, 1, 'Two lines cross. A pair of vertical angles measure (5x − 18)° and (3x + 22)°. What is the measure of each of those two angles?',
  ['82°', '20°', '98°', '92°'], 0,
  'Vertical angles are congruent, so set the expressions equal.',
  ['5x − 18 = 3x + 22.', '2x = 40, so x = 20.', '5(20) − 18 = 82, and 3(20) + 22 = 82.'],
  '**82°.** 20 is x, not the angle; 98° is the supplement, the angle next to it; 92° comes from treating the vertical angles as a linear pair (adding to 180).',
  'Solve for x, then substitute — the question asks for the angle.')

# Q8 indirect proof, first step (G 1-8)
q(Q, 2, 'Given: m∠1 + m∠2 = 180 and m∠1 = 115. You want to prove indirectly that ∠2 is not a right angle. What does the proof assume first?',
  ['∠2 is a right angle', '∠2 is not a right angle', '∠1 is a right angle', 'm∠1 + m∠2 ≠ 180'], 0,
  'An indirect proof starts by assuming the conclusion is false.',
  ['The conclusion is "∠2 is not a right angle".', 'Its opposite is "∠2 is a right angle".',
   'Then m∠2 = 90, so m∠1 = 90, contradicting m∠1 = 115.', 'So the assumption fails: ∠2 is not a right angle.'],
  '**Assume ∠2 is a right angle.** Assuming "not a right angle" is assuming what you are trying to prove; ∠1 is not the angle in question; and a given is never negated.',
  'Negate the conclusion, never the givens.')

# Q9 dilation about a point that is not the origin (G 7-1)
Cc, Ap, k = (1, 2), (-2, 6), 3
Ad = (Cc[0] + k * (Ap[0] - Cc[0]), Cc[1] + k * (Ap[1] - Cc[1]))
assert Ad == (-8, 14)
for w in ((k * Ap[0], k * Ap[1]), (k * Ap[0] + Cc[0], k * Ap[1] + Cc[1]),
          (Ap[0] + k * (Cc[0] - Ap[0]), Ap[1] + k * (Cc[1] - Ap[1]))):
    assert w != Ad
assert (k * Ap[0], k * Ap[1]) == (-6, 18) and (k * Ap[0] + Cc[0], k * Ap[1] + Cc[1]) == (-5, 20)
assert (Ap[0] + k * (Cc[0] - Ap[0]), Ap[1] + k * (Cc[1] - Ap[1])) == (7, -6)
q(Q, 3, 'Point A(−2, 6) is dilated by a scale factor of 3 with center C(1, 2). Where is A′?',
  ['(−8, 14)', '(−6, 18)', '(−5, 20)', '(7, −6)'], 0,
  'Measure from the center to A, triple that, and measure it again from the center.',
  ['From C to A: x changes by −3, y by +4.', 'Triple it: −9 and +12.', 'Add to the center: (1 − 9, 2 + 12) = (−8, 14).'],
  '**(−8, 14).** (−6, 18) dilates about the origin instead of C; (−5, 20) triples A and then adds the center; (7, −6) measures from A toward the center, the wrong direction.',
  'Away from a center that is not the origin: subtract the center, scale, add it back.')
Q[-1]['graph'] = {'w': [-3, 3, 0, 8], 'square': True, 'gx': 1, 'gy': 1, 'lx': 2, 'ly': 2,
                  'series': [{'type': 'pts', 'pts': [[1, 2], [-2, 6]]}],
                  'pts': [{'x': -2, 'y': 6, 'label': 'A', 'pos': 'nw'}, {'x': 1, 'y': 2, 'label': 'C', 'pos': 'se'}]}

# Q10 AA similarity (G 7-3)
assert 180 - 48 - 71 == 61
q(Q, 1, 'One triangle has angles of 48° and 71°. Another has angles of 71° and 61°. Are the triangles similar?',
  ['Yes, by AA: both have 48°, 61° and 71°', 'No, only one pair of angles matches', 'Yes, by SAS similarity', 'No, the angles are listed in a different order'], 0,
  'Find the missing angle in the first triangle.',
  ['The first triangle\'s third angle is 180 − 48 − 71 = 61°.', 'Both triangles have a 71° angle and a 61° angle.',
   'Two pairs of congruent angles is enough: AA similarity.'],
  '**Yes, by AA.** The third angle shows the triangles share all three angles. "Only one pair" stops before finding it, SAS needs side lengths that were never given, and the order angles are listed in does not matter.',
  'Two angles fix the third, so two matching angles are enough.')

# Q11 geometric mean: altitude to the hypotenuse (G 7-4)
Pa, Pb, Pc, Pd = (0, 0), (20, 0), (4, 8), (4, 0)
right_at(Pa, Pc, Pb); right_at(Pc, Pd, Pa)
h = sp.sqrt(4 * 16)
num(float(h), [10, 64, float(sp.sqrt(20))], 8)
q(Q, 2, 'In right △ABC the right angle is at C, and the altitude CD splits hypotenuse AB into AD = 4 and DB = 16. How long is CD?',
  ['8', '10', '64', '2√5'], 0,
  'The altitude is the geometric mean of the two pieces of the hypotenuse.',
  ['CD² = AD · DB.', 'CD² = 4 · 16 = 64.', 'CD = 8.'],
  '**8.** The geometric mean of 4 and 16 is √64. 10 is their ordinary average, 64 forgets the square root, and 2√5 = √20 adds the pieces instead of multiplying them.',
  'Altitude to the hypotenuse: altitude² = piece × piece.')
Q[-1]['graph'] = shape([Pa, Pb, Pc], [('A', 'sw'), ('B', 'se'), ('C', 'ne')], [-1, 21, -2, 10], geo=True,
                       extra=[{'type': 'pts', 'pts': [[4, 8], [4, 0]]}], gx=2, gy=2, lx=4, ly=4)
Q[-1]['graph']['pts'].append({'x': 4, 'y': 0, 'label': 'D', 'pos': 'se'})

# Q12 shadows (G 7-5)
hp = 1.6 * (9 + 3) / 3
num(hp, [1.6 * 9 / 3, 1.6 * 3 / 12, 12 * 3 / 1.6], 6.4)
q(Q, 3, 'A student 1.6 m tall stands 9 m from a flagpole, exactly where the tip of her shadow meets the tip of the pole\'s shadow. Her shadow is 3 m long. How tall is the pole?',
  ['6.4 m', '4.8 m', '0.4 m', '22.5 m'], 0,
  'Two similar right triangles share the shadow tip. Use whole shadows.',
  ['Her triangle: height 1.6, shadow 3.', 'The pole\'s shadow is 9 + 3 = 12 m.', 'h/12 = 1.6/3.', 'h = 12 × 1.6 ÷ 3 = 6.4 m.'],
  '**6.4 m.** 4.8 m uses the 9 m gap instead of the pole\'s whole 12 m shadow; 0.4 m turns the ratio upside down; 22.5 m pairs a height with a shadow across the proportion.',
  'Match height to height and shadow to shadow.')

# Q13 Pythagorean theorem (G 8-1)
assert 9 ** 2 + 40 ** 2 == 41 ** 2
num(41, [49, round(math.sqrt(40 ** 2 - 9 ** 2), 1), 1681], 41)
assert abs(math.sqrt(1519) - 39.0) < 0.05
q(Q, 1, 'A right triangle has legs 9 cm and 40 cm. How long is its hypotenuse?',
  ['41 cm', '49 cm', 'about 39.0 cm', '1,681 cm'], 0,
  'a² + b² = c².',
  ['9² + 40² = 81 + 1,600 = 1,681.', 'c = √1,681 = 41.'],
  '**41 cm.** 49 adds the legs without squaring; about 39.0 subtracts the squares, which finds a leg; 1,681 is c², not c.',
  'Square, add, then take the square root.')
Q[-1]['steps'].append('9, 40, 41 is a Pythagorean triple.')

# Q14 angle of elevation (G 8-2)
hb = 60 * math.tan(math.radians(35))
assert round(hb) == 42
for w in (60 * math.sin(math.radians(35)), 60 * math.cos(math.radians(35)), 60 / math.tan(math.radians(35))):
    assert round(w) != 42
assert [round(60 * math.sin(math.radians(35))), round(60 * math.cos(math.radians(35))), round(60 / math.tan(math.radians(35)))] == [34, 49, 86]
q(Q, 2, 'From a point on level ground 60 m from the base of a building, the angle of elevation to the top is 35°. About how tall is the building?',
  ['42 m', '34 m', '49 m', '86 m'], 0,
  'The height is opposite the 35° angle and the 60 m is adjacent.',
  ['Opposite and adjacent: use tangent.', 'tan 35° = h / 60.', 'h = 60 tan 35° ≈ 42.0.', 'About 42 m.'],
  '**42 m.** 34 m uses sine, which needs the hypotenuse; 49 m uses cosine; 86 m divides by tan 35° instead of multiplying.',
  'Label opposite, adjacent and hypotenuse before choosing the ratio.')

# Q15 degrees to radians (A2 7-1)
trig('5π/4', ['4π/5', '5π/8', '5π/2'], T.R(225))
q(Q, 1, 'What is 225° in radians?',
  ['5π/4', '4π/5', '5π/8', '5π/2'], 0,
  'Multiply by π/180 and simplify.',
  ['225 · π/180 = 225π/180.', 'Divide top and bottom by 45: 5π/4.'],
  '**5π/4.** 4π/5 is the fraction upside down, 5π/8 divides by 360 instead of 180, and 5π/2 divides by 90.',
  '180° is π radians.')
Q[-1]['steps'].append('Check: 5π/4 is π plus a quarter of π, so 180° + 45° = 225°.')

# Q16 exact value (A2 7-2)
trig('−√3/2', ['√3/2', '−1/2', '−√2/2'], sp.cos(5 * pi / 6))
q(Q, 1, 'What is the exact value of cos(5π/6)?',
  ['−√3/2', '√3/2', '−1/2', '−√2/2'], 0,
  'Reference angle first, then the sign from the quadrant.',
  ['5π/6 is in Quadrant II.', 'Its reference angle is π − 5π/6 = π/6.', 'cos(π/6) = √3/2, and cosine is negative in Quadrant II.', 'cos(5π/6) = −√3/2.'],
  '**−√3/2.** √3/2 forgets the Quadrant II sign; −1/2 uses the sine of π/6, mixing up sine and cosine; −√2/2 belongs to a π/4 reference angle.',
  'Size from the reference angle, sign from the quadrant.')

# Q17 amplitude, period, midline with a vertical shift (A2 7-3, her 7-3 homework's shape)
cv = {'f': 'cos', 'a': 3, 'b': 2, 'k': -1}
T.on_curve(cv, 0, 2); T.on_curve(cv, PI / 2, -4); T.on_curve(cv, PI, 2)
assert (2 - (-4)) / 2 == 3 and (2 + -4) / 2 == -1
q(Q, 3, 'What are the amplitude, period and midline of the function graphed, y = 3 cos 2x − 1?',
  ['Amplitude 3, period π, midline y = −1', 'Amplitude 3, period 4π, midline y = −1',
   'Amplitude 4, period π, midline y = 0', 'Amplitude 6, period π, midline y = −1'], 0,
  'Amplitude is |a|, period is 2π ÷ b, and the midline is y = k.',
  ['The graph tops out at 2 and bottoms out at −4.', 'Midline: halfway, (2 + (−4))/2 = −1, which is k.',
   'Amplitude: from the midline to a peak, 2 − (−1) = 3.', 'Period: 2π ÷ 2 = π.'],
  '**Amplitude 3, period π, midline y = −1.** 4π multiplies by b instead of dividing; amplitude 4 measures from the x-axis to the top instead of from the midline; 6 is the whole height from bottom to top, which is twice the amplitude.',
  'With a vertical shift, measure amplitude from the midline, not the x-axis.')
Q[-1]['graph'] = T.tg([cv], [-0.3, 2 * PI + 0.3, -4.6, 2.6], gy=1, ly=2, lx=PI)

# Q18 solve a trig equation with an inverse (A2 8-1)
sols = sp.solveset(sp.Eq(4 * sp.sin(x) + 1, 2 * sp.sin(x) + 2), x, sp.Interval.Ropen(0, 2 * pi))
assert set(sols) == {pi / 6, 5 * pi / 6}
q(Q, 2, 'Solve 4 sin x + 1 = 2 sin x + 2 for 0 ≤ x < 2π.',
  ['x = π/6 and x = 5π/6', 'x = π/6 only', 'x = π/6 and x = 7π/6', 'x = π/3 and x = 2π/3'], 0,
  'Get sin x alone, then find EVERY angle in one turn with that sine.',
  ['2 sin x = 1, so sin x = 1/2.', 'sin⁻¹(1/2) = π/6.', 'Sine is also positive in Quadrant II: π − π/6 = 5π/6.', 'x = π/6 and 5π/6.'],
  '**π/6 and 5π/6.** The inverse key gives only π/6; 7π/6 is in Quadrant III, where sine is negative; π/3 and 2π/3 are where sin x = √3/2.',
  'The inverse gives one angle; the unit circle gives the rest.')

# Q19 end behavior (A2 3-1)
q(Q, 1, 'What is the end behavior of f(x) = −2x⁵ + 3x² − 7?',
  ['As x → −∞, y → +∞; as x → +∞, y → −∞', 'As x → −∞, y → −∞; as x → +∞, y → +∞',
   'As x → −∞, y → −∞; as x → +∞, y → −∞', 'As x → −∞, y → +∞; as x → +∞, y → +∞'], 0,
  'Only the leading term −2x⁵ decides the ends.',
  ['Degree 5 is odd: the ends point opposite ways.', 'The leading coefficient −2 is negative: the right end falls.',
   'So the left end rises.'],
  '**Up on the left, down on the right.** Up-right would need a positive leading coefficient; both ends the same way would need an even degree.',
  'Odd degree: opposite ends. Negative leading coefficient: falls to the right.')
_f = -2 * x ** 5 + 3 * x ** 2 - 7
assert sp.limit(_f, x, sp.oo) == -sp.oo and sp.limit(_f, x, -sp.oo) == sp.oo

# Q20 remainder theorem (A2 3-4)
P20 = x ** 4 - 3 * x ** 3 + 2 * x - 5
r = P20.subs(x, -2)
assert r == 31 and sp.rem(P20, x + 2) == 31
num(31, [P20.subs(x, 2), (x ** 3 - 3 * x ** 2 + 2 * x - 5).subs(x, -2), -16 + 24 - 4 - 5], 31)
assert P20.subs(x, 2) == -9 and (x ** 3 - 3 * x ** 2 + 2 * x - 5).subs(x, -2) == -29
q(Q, 2, 'What is the remainder when x⁴ − 3x³ + 2x − 5 is divided by x + 2?',
  ['31', '−9', '−29', '−1'], 0,
  'Remainder Theorem: the remainder is f(−2).',
  ['Dividing by x + 2 means evaluating at x = −2.', 'f(−2) = 16 − 3(−8) + 2(−2) − 5.', '= 16 + 24 − 4 − 5 = 31.'],
  '**31.** −9 is f(2), the sign of the divisor flipped; −29 leaves out the 0 placeholder for the missing x² term in synthetic division; −1 treats (−2)⁴ as −16.',
  'Divide by x − c, evaluate at c. Here c = −2.')

# Q21 binomial theorem coefficient (A2 3-3)
coef = sp.Poly(sp.expand((2 * x - 3) ** 4), x).coeff_monomial(x ** 2)
assert coef == 216 and sp.binomial(4, 2) * 2 ** 2 * 9 == 216
num(216, [-216, 3 * 4 * 9, 4 * 9], 216)
q(Q, 3, 'What is the coefficient of x² in the expansion of (2x − 3)⁴?',
  ['216', '−216', '108', '36'], 0,
  'The x² term is C(4, 2)(2x)²(−3)².',
  ['Row 4 of Pascal\'s Triangle is 1, 4, 6, 4, 1: the x² term uses 6.', '(2x)² = 4x² and (−3)² = 9.',
   '6 · 4 · 9 = 216.'],
  '**216.** The minus disappears because −3 is squared; 108 uses 3 from the wrong row of Pascal\'s Triangle; 36 forgets the 6 entirely.',
  'Raise BOTH parts of each term to their powers, signs included.')

# Q22 zeros from one known zero (A2 3-5)
P22 = x ** 3 - 2 * x ** 2 - 5 * x + 6
quo, rem = sp.div(P22, x - 1)
assert rem == 0 and sp.expand(quo - (x ** 2 - x - 6)) == 0 and set(sp.solve(quo, x)) == {-2, 3}
for pair in ((2, -3), (-1, 6), (1, 6)):
    assert set(pair) != {-2, 3}
assert sp.expand((x + 1) * (x - 6)) != sp.expand(quo)
q(Q, 3, 'f(x) = x³ − 2x² − 5x + 6 has a zero at x = 1. What are its other zeros?',
  ['−2 and 3', '2 and −3', '−1 and 6', '1 and 6'], 0,
  'Divide by x − 1, then factor the quadratic that is left.',
  ['Synthetic division by 1: coefficients 1, −1, −6, remainder 0.', 'The quotient is x² − x − 6.', 'x² − x − 6 = (x + 2)(x − 3).', 'The other zeros are −2 and 3.'],
  '**−2 and 3.** 2 and −3 read the factors\' signs as the zeros; −1 and 6 factors the quotient as (x + 1)(x − 6), which multiplies to x² − 5x − 6; 1 and 6 just reuse numbers from the problem.',
  'A factor (x + 2) means the zero x = −2.')

# Q23 conjugate roots (A2 3-6)
q(Q, 3, 'A polynomial with rational coefficients has zeros 2 − √3 and 4i. Which numbers must also be zeros?',
  ['2 + √3 and −4i', '−2 + √3 and −4i', '2 + √3 only', '−2 − √3 and 4'], 0,
  'Irrational and imaginary zeros come in conjugate pairs.',
  ['The conjugate of 2 − √3 flips only the radical\'s sign: 2 + √3.', 'The conjugate of 4i (that is, 0 + 4i) is −4i.',
   'So 2 + √3 and −4i must be zeros too.'],
  '**2 + √3 and −4i.** −2 + √3 negates the whole number, which a conjugate never does; "2 + √3 only" forgets that imaginary zeros pair up too; −2 − √3 and 4 are not conjugates of anything given.',
  'A conjugate changes the sign of the radical or the i part only.')
_p = sp.expand((x - (2 - sp.sqrt(3))) * (x - (2 + sp.sqrt(3))) * (x - 4 * sp.I) * (x + 4 * sp.I))
assert all(c.is_rational for c in sp.Poly(_p, x).all_coeffs())

# Q24 sum of cubes (A2 3-3)
alg('(3x + 2)(9x² − 6x + 4)', ['(3x + 2)(9x² + 6x + 4)', '(3x + 2)(9x² − 12x + 4)', '(3x − 2)(9x² + 6x + 4)'],
    27 * x ** 3 + 8)
q(Q, 3, 'Which is the factored form of 27x³ + 8?',
  ['(3x + 2)(9x² − 6x + 4)', '(3x + 2)(9x² + 6x + 4)', '(3x + 2)(9x² − 12x + 4)', '(3x − 2)(9x² + 6x + 4)'], 0,
  'Sum of cubes: a³ + b³ = (a + b)(a² − ab + b²).',
  ['27x³ = (3x)³ and 8 = 2³, so a = 3x and b = 2.', 'a + b = 3x + 2.', 'a² − ab + b² = 9x² − 6x + 4.'],
  '**(3x + 2)(9x² − 6x + 4).** The middle sign is minus for a sum; −12x is the middle of a squared binomial, which has a 2 the cubes pattern does not; (3x − 2)(9x² + 6x + 4) is the difference-of-cubes pattern, which multiplies to 27x³ − 8.',
  'Same sign, opposite sign, always plus: SOAP.')

build('ad-astra', C, Q, 'unit-pc-alg-1', 'Pre-Comp Review · Practice Test 1', 'algeo',
      'A full mixed practice test in the proportions of the Pre-Comp study guide: Algebra 2 Topic 1 (domain and range, '
      'transformations, piecewise functions, arithmetic series, solving by graphing, linear systems), the Geometry '
      'proof lessons (vertical angles, indirect proof), similarity, the Pythagorean Theorem and trig ratios, '
      'radians and the unit circle, sinusoid graphs, an inverse-trig equation, and polynomials. The cards recap '
      'Algebra 2 Topic 1 and the two proof lessons.',
      'Pre-Comp asks every topic since August in one sitting; practising them mixed is the honest rehearsal, '
      'because the first step on the real paper is recognising which skill a question wants.',
      [('Find domain, range, zeros and intervals of a function from its equation or graph', 'source'),
       ('Write and interpret transformations y = a·f(x − h) + k', 'source'),
       ('Evaluate piecewise functions and sum arithmetic series', 'source'),
       ('Solve equations, inequalities and systems, including by graphing', 'source'),
       ('Use vertical angles and indirect proof in short geometry arguments', 'source'),
       ('Apply similarity, the Pythagorean Theorem, trig ratios and polynomial theorems', 'source')],
      NOTE_COMMON + ' Practice Test 1 cards recap Algebra 2 Topic 1 and Geometry lessons 1-7 and 1-8.',
      ('One sitting, untimed, like the real thing; then read the walkthrough on every miss.', 45),
      'content/pc-math-1.json', SRC, SOURCE, offset_hours=3)
finish('content/pc-math-1.json', 24)

# ======================================================================= TEST 2
C, Q = [], []

# ---- recap cards: the Geometry topics (7 and 8) and the Test 6 study guide
card(C, 'Dilation',
     "**A dilation with center C and scale factor k sends every point X to X′ on ray CX with CX′ = k · CX.**"
     "\n• Centered at the origin: (x, y) → (kx, ky)."
     "\n• k > 1 enlarges, 0 < k < 1 reduces; the center is its own image.",
     eq='(x, y) → (kx, ky)', hint='Same direction from the center, k times as far.')
C[-1]['graph'] = shape([(1, 1), (3, 1), (1, 2)], [('A', 'sw'), ('B', 'se'), ('C', 'nw')], [0, 7, 0, 5],
                       extra=[{'type': 'pts', 'pts': [[2, 2], [6, 2], [2, 4], [2, 2]]}])
for P, L, ps in (((2, 2), 'A′', 'sw'), ((6, 2), 'B′', 'se'), ((2, 4), 'C′', 'nw')):
    C[-1]['graph']['pts'].append({'x': P[0], 'y': P[1], 'label': L, 'pos': ps})

card(C, 'Dilation about another center',
     "**Subtract the center, multiply by k, add the center back.**"
     "\n• A(4, 3), factor 2, center (−1, 5): the move from the center is (5, −2), doubled (10, −4), so A′ = (9, 1)."
     "\n• Using the origin by mistake is the commonest slip.",
     hint='Measure from the center, not from the origin.')
assert (-1 + 2 * 5, 5 + 2 * -2) == (9, 1)

card(C, 'Rigid motions on coordinates',
     "**Reflections, rotations and translations move a figure without changing its size or shape.**"
     "\n• Each has a coordinate rule; the table lists the ones on the study guide."
     "\n• Counterclockwise is the positive direction for a rotation.",
     hint='Rigid means size and shape stay the same.')
C[-1]['graph'] = table('Coordinate rules', ['Motion', 'Rule'],
                       [['Reflect across the x-axis', '(x, y) → (x, −y)'], ['Reflect across the y-axis', '(x, y) → (−x, y)'],
                        ['Reflect across y = x', '(x, y) → (y, x)'], ['Rotate 90° counterclockwise', '(x, y) → (−y, x)'],
                        ['Rotate 180°', '(x, y) → (−x, −y)'], ['Rotate 90° clockwise', '(x, y) → (y, −x)']])
_p = (2, -5)
assert (-_p[1], _p[0]) == (5, 2) and (_p[1], -_p[0]) == (-5, -2)

card(C, 'Similarity transformation',
     "**A dilation combined with one or more rigid motions; two figures are similar if one maps onto the other this way.**"
     "\n• Similar figures: equal corresponding angles, proportional corresponding sides."
     "\n• The scale factor is image length ÷ original length.",
     hint='Rigid motions plus one dilation.')

card(C, 'Proving triangles similar',
     "**AA, SSS or SAS similarity: two angle pairs, three proportional side pairs, or two proportional sides with the angle between them.**"
     "\n• For SAS the congruent angle must be the INCLUDED angle."
     "\n• Two angles are enough because they fix the third.",
     hint='AA is the shortcut you will use most.')

card(C, 'Side-Splitter Theorem',
     "**A line parallel to one side of a triangle cuts the other two sides proportionally.**"
     "\n• If ST ∥ QR in △PQR, then PS/SQ = PT/TR."
     "\n• Compare piece to piece on BOTH sides, never piece to whole on one side.",
     hint='Parallel line, proportional pieces.')

card(C, 'Right-triangle similarity',
     "**The altitude to the hypotenuse makes two smaller triangles, each similar to the original and to each other.**"
     "\n• Altitude² = (one hypotenuse piece)(the other piece)."
     "\n• Leg² = (the hypotenuse piece next to it)(the whole hypotenuse).",
     hint='Altitude: piece × piece. Leg: its piece × whole.')
C[-1]['graph'] = shape([(0, 0), (10, 0), (1, 3)], [('A', 'sw'), ('B', 'se'), ('C', 'nw')], [-1, 11, -1, 4], geo=True,
                       extra=[{'type': 'pts', 'pts': [[1, 3], [1, 0]]}])
C[-1]['graph']['pts'].append({'x': 1, 'y': 0, 'label': 'D', 'pos': 'se'})
right_at((0, 0), (1, 3), (10, 0)); assert 3 ** 2 == 1 * 9

card(C, 'Geometric mean',
     "**The geometric mean of a and b is √(ab).**"
     "\n• Of 4 and 9 it is 6; of 3 and 12 it is 6 as well."
     "\n• It is NOT the ordinary average (a + b)/2.",
     eq='√(ab)', hint='Multiply, then square root.')

card(C, 'Indirect measurement',
     "**Shadows and mirrors make similar right triangles, so a proportion finds a height you cannot reach.**"
     "\n• Shadows: height/shadow is the same for both objects at the same moment."
     "\n• Mirror: your height/your distance to the mirror = object\'s height/its distance to the mirror.",
     hint='Height to height, ground to ground.')

card(C, 'Pythagorean Theorem',
     "**In a right triangle, a² + b² = c², with c the hypotenuse opposite the right angle.**"
     "\n• Finding a leg: subtract, c² − a² = b²."
     "\n• If a² + b² = c² holds, the triangle is right (the converse).",
     eq='a² + b² = c²', hint='The hypotenuse is always the longest side.')

card(C, 'Pythagorean triples',
     "**Three whole numbers with a² + b² = c²: 3-4-5, 5-12-13, 8-15-17, 7-24-25 and their multiples.**"
     "\n• 6-8-10 and 9-12-15 are 3-4-5 scaled."
     "\n• Recognising one saves the square root.",
     hint='Spot the triple, skip the arithmetic.')
for a_, b_, c_ in ((3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)):
    assert a_ * a_ + b_ * b_ == c_ * c_

card(C, 'Trig ratios: SOH-CAH-TOA',
     "**sin A = opposite/hypotenuse, cos A = adjacent/hypotenuse, tan A = opposite/adjacent.**"
     "\n• Opposite and adjacent depend on WHICH acute angle you stand at."
     "\n• To find an angle, use the inverse key: A = tan⁻¹(opposite/adjacent).",
     hint='SOH-CAH-TOA.')
C[-1]['graph'] = shape([(0, 0), (4, 0), (4, 3)], [('A', 'sw'), ('C', 'se'), ('B', 'ne')], [-1, 5, -1, 4], geo=True)

card(C, 'Elevation and depression',
     "**Both are measured from the HORIZONTAL up (elevation) or down (depression) to the line of sight.**"
     "\n• The angle of depression from the top equals the angle of elevation from the bottom (alternate interior angles)."
     "\n• Draw the right triangle, then pick the ratio.",
     hint='Always from the horizontal.')

card(C, 'Test 6 study guide answers',
     "**Its key checks out: all 30 answers were re-derived and match.**"
     "\n• It covers rigid motions, dilations, similar-triangle lengths, geometric mean and shadow and mirror problems."
     "\n• Work it on paper first; these cards and this test are extra.",
     hint='The paper is the homework; this is extra.', frm='added')

# ---- questions
# Q1 arithmetic explicit formula (A2 1-4)
nn = sp.Symbol('n')
seq = [17, 11, 5, -1]
f_ok = lambda m: 23 - 6 * m
assert [f_ok(m) for m in range(1, 5)] == seq
for w in (lambda m: 17 - 6 * m, lambda m: 17 + 6 * (m - 1), lambda m: -6 + 17 * (m - 1)):
    assert [w(m) for m in range(1, 5)] != seq
q(Q, 1, 'Which explicit formula gives the sequence 17, 11, 5, −1, …?',
  ['aₙ = 23 − 6n', 'aₙ = 17 − 6n', 'aₙ = 17 + 6(n − 1)', 'aₙ = −6 + 17(n − 1)'], 0,
  'Find d, then use aₙ = a₁ + (n − 1)d and simplify.',
  ['d = 11 − 17 = −6.', 'aₙ = 17 + (n − 1)(−6).', '= 17 − 6n + 6 = 23 − 6n.', 'Check n = 1: 23 − 6 = 17.'],
  '**aₙ = 23 − 6n.** 17 − 6n gives 11 as the first term (it adds n differences, not n − 1); +6 has the wrong sign of d; −6 + 17(n − 1) swaps a₁ and d.',
  'Always test n = 1 in your formula.')

# Q2 where a function is positive, from its graph (A2 1-1)
g2 = lambda v: -2 * abs(v + 3) + 4
assert g2(-5) == 0 and g2(-1) == 0 and g2(-3) == 4 and g2(-4) > 0 and g2(0) < 0 and g2(-6) < 0
q(Q, 2, 'The function f(x) = −2|x + 3| + 4 is graphed. On what interval is f(x) positive?',
  ['−5 < x < −1', 'x < −5 or x > −1', '−3 < x < 4', '1 < x < 5'], 0,
  'Find the zeros, then see where the graph is above the x-axis.',
  ['Zeros: −2|x + 3| + 4 = 0 gives |x + 3| = 2.', 'x + 3 = 2 or x + 3 = −2, so x = −1 or x = −5.',
   'The graph peaks at (−3, 4) between them, so it is above the axis there.', 'Positive for −5 < x < −1.'],
  '**−5 < x < −1.** Outside the zeros the graph is below the axis, so that is where it is negative; −3 < x < 4 pairs the vertex\'s x with its y; 1 < x < 5 flips the signs of the zeros.',
  'Positive means above the x-axis: read between the zeros.')
Q[-1]['graph'] = {'w': [-7, 2, -3, 5], 'square': True, 'gx': 1, 'gy': 1, 'lx': 2, 'ly': 2,
                  'series': [{'type': 'abs', 'a': -2, 'h': -3, 'k': 4}]}

# Q3 describe a transformation (A2 1-2)
q(Q, 1, 'How does the graph of g(x) = |x + 5| − 2 compare with the graph of f(x) = |x|?',
  ['Shifted 5 left and 2 down', 'Shifted 5 right and 2 down', 'Shifted 5 left and 2 up', 'Shifted 2 left and 5 down'], 0,
  'Inside the bars moves left or right, opposite to its sign; outside moves up or down with its sign.',
  ['x + 5 = x − (−5): h = −5, which is 5 LEFT.', '− 2 outside: k = −2, which is 2 DOWN.', 'The vertex moves from (0, 0) to (−5, −2).'],
  '**5 left and 2 down.** "5 right" reads the plus inside the bars as rightward; "2 up" flips the outside sign; "2 left and 5 down" swaps which number goes where.',
  'Check with the vertex: where does (0, 0) go?')

# Q4 step function (A2 1-3)
import math as _m
cost = lambda hrs: 4 + 2.5 * (_m.ceil(hrs) - 1)
t4 = 3 + 10 / 60
num(cost(t4), [4 + 2.5 * 2, 4 + 2.5 * 4, 2.5 * 4], 11.5)
q(Q, 2, 'A garage charges $4 for the first hour or part of an hour, then $2.50 for each additional hour or part of an hour. What does parking for 3 hours 10 minutes cost?',
  ['$11.50', '$9.00', '$14.00', '$10.00'], 0,
  '3 hours 10 minutes is billed as 4 started hours.',
  ['Any part of an hour counts as a whole hour: 4 hours.', 'First hour: $4.', 'Three additional hours: 3 × $2.50 = $7.50.', 'Total $11.50.'],
  '**$11.50.** $9.00 drops the extra 10 minutes; $14.00 charges the first hour again at the extra rate; $10.00 bills all 4 hours at $2.50.',
  'Step functions round UP to the next step when any part is used.')
_brk = 99
Q[-1]['graph'] = {'w': [0, 5, 0, 14], 'gx': 1, 'gy': 2, 'ly': 4, 'xl': 'hours', 'yl': 'dollars',
                  'series': [{'type': 'pts', 'pts': [[0.02, 4], [1, 4], [1.5, _brk], [1.02, 6.5], [2, 6.5], [2.5, _brk],
                                                      [2.02, 9], [3, 9], [3.5, _brk], [3.02, 11.5], [4, 11.5], [4.5, _brk],
                                                      [4.02, 14], [4.98, 14]]}],
                  'pts': [{'x': 1, 'y': 4}, {'x': 2, 'y': 6.5}, {'x': 3, 'y': 9}, {'x': 4, 'y': 11.5}]}

# Q5 system word problem (A2 1-6)
aa, ss = sp.symbols('aa ss')
sol5 = sp.solve([aa + ss - 380, 12 * aa + 7 * ss - 3660], [aa, ss])
assert sol5 == {aa: 200, ss: 180}
num(180, [200, 190, 305], 180); assert 3660 / 12 == 305
q(Q, 3, 'A theater sold 380 tickets for $3,660. Adult tickets cost $12 and student tickets $7. How many student tickets were sold?',
  ['180', '200', '190', '305'], 0,
  'One equation counts tickets, the other counts dollars.',
  ['a + s = 380 and 12a + 7s = 3,660.', 'Substitute a = 380 − s: 4,560 − 12s + 7s = 3,660.', '−5s = −900, so s = 180.', 'Check: a = 200, and 12(200) + 7(180) = 3,660.'],
  '**180.** 200 is the number of ADULT tickets; 190 splits the tickets evenly, which ignores the money; 305 divides the takings by the adult price as if every ticket were an adult ticket.',
  'Answer the variable the question asks about.')

# Q6 quadratic-linear inequality by graphing (A2 1-5)
sol6 = sp.solve_univariate_inequality(-x ** 2 + 4 >= x + 2, x, relational=False)
assert sol6 == sp.Interval(-2, 1)
q(Q, 3, 'Both sides of −x² + 4 ≥ x + 2 are graphed. For which x is the inequality true?',
  ['−2 ≤ x ≤ 1', 'x ≤ −2 or x ≥ 1', '−1 ≤ x ≤ 2', 'x ≥ 1 only'], 0,
  'Find where the curve and the line cross, then where the curve is on top.',
  ['−x² + 4 = x + 2 gives x² + x − 2 = 0.', '(x + 2)(x − 1) = 0: the graphs cross at x = −2 and x = 1.',
   'Between them the parabola is above the line.', 'Solution: −2 ≤ x ≤ 1.'],
  '**−2 ≤ x ≤ 1.** Outside the crossings the line is on top, which solves the reverse inequality; −1 ≤ x ≤ 2 flips both signs of the factors; "x ≥ 1 only" reads one crossing as a boundary in one direction.',
  'For ≥, keep where the left side\'s graph is on or above the right side\'s.')
Q[-1]['graph'] = {'w': [-4, 3, -3, 5], 'square': True, 'gx': 1, 'gy': 1,
                  'series': [{'type': 'parabola', 'a': -1, 'h': 0, 'k': 4}, {'type': 'line', 'm': 1, 'b': 2}]}

# Q7 linear pair (G 1-7)
x7 = sp.solve(sp.Eq(4 * x + 12 + 2 * x - 6, 180), x)[0]
x7c = sp.solve(sp.Eq(4 * x + 12 + 2 * x - 6, 90), x)[0]
assert x7 == 29 and 2 * x7 - 6 == 52 and 4 * x7 + 12 == 128 and 2 * x7c - 6 == 22
q(Q, 1, '∠ABD and ∠DBC form a linear pair, with m∠ABD = (4x + 12)° and m∠DBC = (2x − 6)°. What is m∠DBC?',
  ['52°', '29°', '128°', '22°'], 0,
  'A linear pair adds to 180°.',
  ['(4x + 12) + (2x − 6) = 180.', '6x + 6 = 180, so x = 29.', 'm∠DBC = 2(29) − 6 = 52°.'],
  '**52°.** 29 is x; 128° is the OTHER angle of the pair; 22° comes from treating the angles as complementary (90°).',
  'Linear pair: 180°. Complementary: 90°.')

# Q8 order the steps of an indirect proof (G 1-8)
assert 5 * 4 + 3 == 23
q(Q, 2, 'Put the steps of this indirect proof in order. Given: 5x + 3 ≠ 23. Prove: x ≠ 4.',
  ['Assume x = 4.', 'Then 5x + 3 = 5(4) + 3 = 23.', 'This contradicts the given, 5x + 3 ≠ 23.', 'So the assumption is false, and x ≠ 4.'], 0,
  'Start by assuming the opposite of what you are proving.',
  ['Assume the negation of the conclusion: x = 4.', 'Follow it: 5(4) + 3 = 23.', 'That clashes with the given.', 'So the assumption fails and x ≠ 4.'],
  '**Assume, follow, contradict, conclude.** Every indirect proof runs in this order; the contradiction must come before the conclusion it justifies.',
  'The conclusion is the last line, never the first.', kind='order')

# Q9 scale factor from coordinates (G 7-1)
k9 = sp.Rational(4, 6)
assert k9 * 6 == 4 and k9 * -9 == -6
q(Q, 1, 'A dilation centered at the origin maps (6, −9) to (4, −6). What is the scale factor?',
  ['2/3', '3/2', '−2', '1/3'], 0,
  'Image coordinate ÷ original coordinate.',
  ['4 ÷ 6 = 2/3.', '−6 ÷ −9 = 2/3, which agrees.', 'Scale factor 2/3: a reduction.'],
  '**2/3.** 3/2 divides the wrong way (original ÷ image); −2 subtracts the coordinates; 1/3 is a guess that does not send 6 to 4.',
  'k = new ÷ old. Under 1 means the figure shrank.')

# Q10 side-splitter (G 7-5)
TR = sp.Rational(12 * 6, 8)
assert TR == 9 and sp.Rational(12 * 8, 6) == 16
num(9, [16, 21, 10], 9)
q(Q, 2, 'In △PQR, segment ST is parallel to QR, with S on PQ and T on PR. PS = 8, SQ = 6 and PT = 12. How long is TR?',
  ['9', '16', '21', '10'], 0,
  'Side-Splitter: PS/SQ = PT/TR.',
  ['8/6 = 12/TR.', 'Cross-multiply: 8 · TR = 72.', 'TR = 9.'],
  '**9.** 16 sets up 8/6 = TR/12, mismatching the pieces; 21 is all of PR; 10 adds the 2-unit difference between PS and SQ to... nothing in the theorem.',
  'Top piece over bottom piece, on both sides.')
Q[-1]['graph'] = shape([(0, 0), (14, 0), (4, 7)], [('Q', 'sw'), ('R', 'se'), ('P', 'nw')], [-1, 15, -1, 8], geo=True,
                       extra=[{'type': 'pts', 'pts': [[4 + (0 - 4) * 8 / 14, 7 - 7 * 8 / 14], [4 + (14 - 4) * 8 / 14, 7 - 7 * 8 / 14]]}],
                       gx=1, gy=1, lx=4, ly=4)
for P, L, ps in (((4 - 4 * 8 / 14, 3), 'S', 'nw'), ((4 + 10 * 8 / 14, 3), 'T', 'ne')):
    Q[-1]['graph']['pts'].append({'x': round(P[0], 4), 'y': P[1], 'label': L, 'pos': ps})
Q[-1]['steps'][2] = 'TR = 72 ÷ 8 = 9.'
Q[-1]['ex']['main'] = ('**9.** 16 sets up 8/6 = TR/12, which pairs the pieces the wrong way; 21 is all of PR, '
                       'the whole side; 10 adds the 2-unit gap between PS and SQ to PT\'s 8, which no proportion does.')

# Q11 leg as a geometric mean (G 7-4)
leg = sp.sqrt(5 * 20)
assert leg == 10 and sp.sqrt(5 * 15) == 5 * sp.sqrt(3) and sp.sqrt(15 * 20) == 10 * sp.sqrt(3)
q(Q, 3, 'In right △ABC the right angle is at C. Altitude CD splits hypotenuse AB into AD = 5 and DB = 15. How long is leg AC?',
  ['10', '5√3', '10√3', '20'], 0,
  'A leg is the geometric mean of the hypotenuse piece next to it and the whole hypotenuse.',
  ['AC is next to AD = 5.', 'The whole hypotenuse is 5 + 15 = 20.', 'AC² = 5 · 20 = 100.', 'AC = 10.'],
  '**10.** 5√3 = √75 multiplies the two pieces, which gives the altitude CD; 10√3 = √300 is the OTHER leg, BC; 20 is the hypotenuse itself.',
  'Altitude: piece × piece. Leg: its own piece × whole.')
Pa, Pb, Pc, Pd = (0, 0), (20, 0), (5, float(sp.sqrt(75))), (5, 0)
right_at(Pa, Pc, Pb)
Q[-1]['graph'] = shape([Pa, Pb, (5, round(Pc[1], 4))], [('A', 'sw'), ('B', 'se'), ('C', 'ne')], [-1, 21, -2, 10], geo=True,
                       extra=[{'type': 'pts', 'pts': [[5, round(Pc[1], 4)], [5, 0]]}], gx=2, gy=2, lx=4, ly=4)
Q[-1]['graph']['pts'].append({'x': 5, 'y': 0, 'label': 'D', 'pos': 'se'})

# Q12 identify a similarity transformation (G 7-2)
src = [(1, 1), (3, 1), (1, 4)]
img = [(-2, -2), (-6, -2), (-2, -8)]
rot180 = lambda p, k_: (-k_ * p[0], -k_ * p[1])
assert [rot180(p, 2) for p in src] == img
assert [(2 * p[0], -2 * p[1]) for p in src] != img and [(-2 * p[0], 2 * p[1]) for p in src] != img
assert [rot180(p, sp.Rational(1, 2)) for p in src] != img
q(Q, 3, '△ABC with A(1, 1), B(3, 1), C(1, 4) maps to A′(−2, −2), B′(−6, −2), C′(−2, −8). Which similarity transformation does this?',
  ['Dilation by 2 about the origin, then a 180° rotation', 'Dilation by 2 about the origin, then a reflection across the x-axis',
   'Dilation by 2 about the origin, then a reflection across the y-axis', 'Dilation by ½ about the origin, then a 180° rotation'], 0,
  'Compare each image point with 2 times its original.',
  ['Doubling A gives (2, 2); the image is (−2, −2).', 'Both coordinates changed sign: that is a 180° rotation, (x, y) → (−x, −y).',
   'Check B: 2B = (6, 2), rotated (−6, −2). Check C: (2, 8) → (−2, −8).'],
  '**Dilate by 2, then rotate 180°.** A reflection across the x-axis changes only y\'s sign, giving (2, −2); across the y-axis only x\'s, giving (−2, 2); a factor of ½ would shrink the triangle when it grew.',
  'Both signs flipped = 180° rotation; one sign flipped = a reflection.')
Q[-1]['graph'] = shape(src, [('A', 'nw'), ('B', 'ne'), ('C', 'ne')], [-8, 4, -10, 6],
                       extra=[{'type': 'pts', 'pts': [list(p) for p in img] + [list(img[0])]}], lx=2, ly=2)
for P, L, ps in zip(img, ('A′', 'B′', 'C′'), ('nw', 'sw', 'sw')):
    Q[-1]['graph']['pts'].append({'x': P[0], 'y': P[1], 'label': L, 'pos': ps})

# Q13 trig ratio (G 8-2)
assert 7 ** 2 + 24 ** 2 == 25 ** 2
trig('7/25', ['24/25', '7/24', '25/7'], sp.Rational(7, 25))
q(Q, 1, 'Right △ABC has its right angle at C, with BC = 7, AC = 24 and AB = 25. What is sin A?',
  ['7/25', '24/25', '7/24', '25/7'], 0,
  'Sine is opposite over hypotenuse, seen from angle A.',
  ['From A, the opposite side is BC = 7.', 'The hypotenuse is AB = 25.', 'sin A = 7/25.'],
  '**7/25.** 24/25 is cos A (adjacent over hypotenuse); 7/24 is tan A; 25/7 is the ratio upside down, csc A.',
  'SOH: sine is opposite over hypotenuse.')
Q[-1]['graph'] = shape([(0, 0), (24, 0), (24, 7)], [('A', 'sw'), ('C', 'se'), ('B', 'ne')], [-2, 26, -2, 9], gx=2, gy=2, lx=8, ly=4, geo=True)

# Q14 find an angle with an inverse ratio (G 8-2)
th = math.degrees(math.asin(5.2 / 6))
assert round(th) == 60 and round(math.degrees(math.acos(5.2 / 6))) == 30 and round(math.degrees(math.atan(5.2 / 6))) == 41
assert round(5.2 / 6, 2) == 0.87
q(Q, 3, 'A 6 m ladder leans against a wall and reaches 5.2 m up it. To the nearest degree, what angle does the ladder make with the ground?',
  ['60°', '30°', '41°', 'about 0.87'], 0,
  'The ladder is the hypotenuse; the height up the wall is opposite the ground angle.',
  ['Opposite = 5.2, hypotenuse = 6: use sine.', 'sin θ = 5.2/6 ≈ 0.867.', 'θ = sin⁻¹(0.867) ≈ 60.1°.', 'About 60°.'],
  '**60°.** 30° uses cosine, which finds the angle at the TOP of the ladder; 41° uses tangent, treating the ladder as a leg; 0.87 stops at the ratio without the inverse key.',
  'To find an angle, finish with sin⁻¹, cos⁻¹ or tan⁻¹.')

# Q15 coterminal (A2 7-1)
assert (250 - (-110)) % 360 == 0
for w in (110, 70, -250):
    assert (w - (-110)) % 360 != 0
q(Q, 1, 'Which angle is coterminal with −110°?',
  ['250°', '110°', '70°', '−250°'], 0,
  'Add 360°.',
  ['−110° + 360° = 250°.', 'Both end in Quadrant III, on the same ray.'],
  '**250°.** 110° drops the sign and lands in Quadrant II; 70° is the reference angle; −250° turns the wrong way and ends at 110°.',
  'Coterminal angles differ by a whole number of 360° turns.')
Q[-1]['steps'].append('Coterminal angles differ by a multiple of 360°, and 250 − (−110) = 360.')

# Q16 arc length (A2 7-1)
s16 = 9 * T.R(140)
trig('7π', ['1260', '14π', '7π/9'], s16)
q(Q, 2, 'A circle has radius 9 in. How long is the arc cut off by a central angle of 140°?',
  ['7π in.', '1,260 in.', '14π in.', '7π/9 in.'], 0,
  's = rθ, with θ in radians.',
  ['140° = 140π/180 = 7π/9.', 's = 9 · 7π/9.', 's = 7π in., about 22.0 in.'],
  '**7π in.** 1,260 multiplies by degrees; 14π uses the diameter for r; 7π/9 is the angle in radians, forgetting the radius.',
  'Convert to radians before using s = rθ.')

# Q17 match a reflected, shifted sine (A2 7-3)
cv2 = {'f': 'sin', 'a': -2, 'k': 1}
T.on_curve(cv2, PI / 2, -1); T.on_curve(cv2, 3 * PI / 2, 3); T.on_curve(cv2, 0, 1)
q(Q, 3, 'Which equation matches the function graphed?',
  ['y = −2 sin x + 1', 'y = 2 sin x + 1', 'y = −2 cos x + 1', 'y = −2 sin x − 1'], 0,
  'Find the midline, the amplitude, and what happens just right of x = 0.',
  ['Max 3 and min −1: midline y = 1, amplitude 2.', 'At x = 0 the graph is ON the midline: a sine.',
   'It goes DOWN first, to −1 at π/2: a is negative.', 'y = −2 sin x + 1.'],
  '**y = −2 sin x + 1.** 2 sin x + 1 rises first; a cosine would start at a peak or a trough, not on the midline; −2 sin x − 1 has its midline at y = −1.',
  'Starts on the midline → sine. Goes down first → a < 0.')
Q[-1]['graph'] = T.tg([cv2], [-0.3, 2 * PI + 0.3, -1.6, 3.6], gy=1, lx=PI)

# Q18 inverse tangent (A2 8-1)
trig('−π/3', ['2π/3', '−π/6', 'π/3'], sp.atan(-sp.sqrt(3)))
q(Q, 2, 'What is tan⁻¹(−√3)?',
  ['−π/3', '2π/3', '−π/6', 'π/3'], 0,
  'tan⁻¹ only returns angles between −π/2 and π/2.',
  ['tan(π/3) = √3.', 'tan is negative below the x-axis in that range.', 'tan⁻¹(−√3) = −π/3.'],
  '**−π/3.** 2π/3 has tangent −√3 too, but it lies outside tan⁻¹\'s range; −π/6 has tangent −√3/3; π/3 loses the sign.',
  'An inverse trig function gives exactly one angle, from its restricted range.')

# Q19 even or odd, from a graph (A2 3-7)
pe = x ** 4 - 5 * x ** 2 + 2
assert sp.expand(pe.subs(x, -x) - pe) == 0
q(Q, 1, 'The function f(x) = x⁴ − 5x² + 2 is graphed. Is it even, odd or neither?',
  ['Even: symmetric about the y-axis', 'Odd: symmetric about the origin', 'Neither: it has no symmetry', 'Even: symmetric about the x-axis'], 0,
  'Fold along the y-axis, or check f(−x).',
  ['f(−x) = (−x)⁴ − 5(−x)² + 2.', '= x⁴ − 5x² + 2 = f(x).', 'f(−x) = f(x): even, a mirror image across the y-axis.'],
  '**Even.** Odd would need f(−x) = −f(x), a half-turn around the origin; it does have symmetry; and a function can never be symmetric about the x-axis, which would fail the vertical line test.',
  'Every exponent even (a constant counts as x⁰) → even function.')
Q[-1]['graph'] = {'w': [-3, 3, -6, 6], 'gx': 1, 'gy': 1, 'ly': 2, 'series': [{'type': 'poly', 'c': [1, 0, -5, 0, 2]}]}

# Q20 multiply polynomials (A2 3-2)
alg('2x³ + 5x² − 14x + 3', ['2x³ + 5x² − 14x − 3', '2x³ + 8x² − 14x + 3', '2x³ + 5x² + 10x + 3'],
    (2 * x - 3) * (x ** 2 + 4 * x - 1))
q(Q, 1, 'What is (2x − 3)(x² + 4x − 1) in standard form?',
  ['2x³ + 5x² − 14x + 3', '2x³ + 5x² − 14x − 3', '2x³ + 8x² − 14x + 3', '2x³ + 5x² + 10x + 3'], 0,
  'Distribute 2x, then distribute −3, then combine like terms.',
  ['2x(x² + 4x − 1) = 2x³ + 8x² − 2x.', '−3(x² + 4x − 1) = −3x² − 12x + 3.', 'Combine: 2x³ + 5x² − 14x + 3.'],
  '**2x³ + 5x² − 14x + 3.** −3 times −1 is +3, not −3; 8x² forgets the −3x²; +10x adds −2x and +12x where both should be negative.',
  'Distribute the sign along with the number.')

# Q21 synthetic division (A2 3-4)
q21, r21 = sp.div(3 * x ** 3 - 5 * x ** 2 + x + 7, x - 2)
assert sp.expand(q21 - (3 * x ** 2 + x + 3)) == 0 and r21 == 13
q21b, r21b = sp.div(3 * x ** 3 - 5 * x ** 2 + x + 7, x + 2)
assert sp.expand(q21b - (3 * x ** 2 - 11 * x + 23)) == 0 and r21b == -39
q(Q, 2, 'Divide 3x³ − 5x² + x + 7 by x − 2. What are the quotient and remainder?',
  ['3x² + x + 3, remainder 13', '3x² − 11x + 23, remainder −39', '3x² + x + 3, remainder 7', '3x³ + x² + 3x, remainder 13'], 0,
  'Synthetic division with 2, the zero of x − 2.',
  ['Coefficients 3, −5, 1, 7; bring down 3.', '3·2 = 6, −5 + 6 = 1; 1·2 = 2, 1 + 2 = 3; 3·2 = 6, 7 + 6 = 13.',
   'Quotient 3x² + x + 3, remainder 13.'],
  '**3x² + x + 3, remainder 13.** −11x and −39 come from dividing with −2; a remainder of 7 just copies the constant term; 3x³ forgets that the quotient\'s degree drops by one.',
  'Dividing by x − 2 uses +2 in synthetic division.')

# Q22 rational root theorem (A2 3-6)
pq = {sp.Rational(s_ * p_, q__) for p_ in (1, 2, 3, 6) for q__ in (1, 2) for s_ in (1, -1)}
assert sp.Rational(2, 3) not in pq and {sp.Rational(3, 2), 6, sp.Rational(1, 2)} <= pq
q(Q, 2, 'By the Rational Root Theorem, which number is NOT a possible rational root of 2x³ − x² + 4x − 6?',
  ['2/3', '3/2', '6', '1/2'], 0,
  'Possible roots are ±(factor of 6) ÷ (factor of 2).',
  ['Factors of the constant 6: 1, 2, 3, 6.', 'Factors of the leading coefficient 2: 1, 2.', 'Candidates: ±1, ±2, ±3, ±6, ±1/2, ±3/2.', '2/3 has the 3 in the denominator: not on the list.'],
  '**2/3.** It puts a factor of the constant in the denominator, the theorem upside down. 3/2, 6 and 1/2 are all on the list (being possible does not mean they ARE roots).',
  'Constant on top, leading coefficient on the bottom.')

# Q23 equation from zeros and multiplicity, read off a graph (A2 3-5)
ok23 = sp.expand((x + 1) * (x - 2) ** 2)
assert ok23 == x ** 3 - 3 * x ** 2 + 4
alg('x³ − 3x² + 4', ['x³ + 3x² − 4', 'x² − x − 2', 'x³ − 5x² + 8x − 4'], ok23)
assert sp.expand((x - 1) * (x + 2) ** 2) == x ** 3 + 3 * x ** 2 - 4 and sp.expand((x - 1) * (x - 2) ** 2) == x ** 3 - 5 * x ** 2 + 8 * x - 4
q(Q, 3, 'The cubic graphed has leading coefficient 1. It crosses the x-axis at −1 and only touches it at 2. Which is its equation?',
  ['y = x³ − 3x² + 4', 'y = x³ + 3x² − 4', 'y = x² − x − 2', 'y = x³ − 5x² + 8x − 4'], 0,
  'A touch means an even multiplicity, so x − 2 appears twice.',
  ['Crossing at −1: factor (x + 1).', 'Touching at 2: factor (x − 2)².', 'y = (x + 1)(x − 2)² = (x + 1)(x² − 4x + 4).', '= x³ − 3x² + 4.'],
  '**y = x³ − 3x² + 4.** x³ + 3x² − 4 is (x − 1)(x + 2)², the zeros\' signs flipped; x² − x − 2 ignores the double zero; x³ − 5x² + 8x − 4 is (x − 1)(x − 2)², which crosses at 1, not −1.',
  'Touch and turn: even multiplicity. Cross: odd.')
Q[-1]['graph'] = {'w': [-2, 4, -4, 6], 'square': True, 'gx': 1, 'gy': 1, 'lx': 2, 'ly': 2, 'series': [{'type': 'poly', 'c': [1, -3, 0, 4]}]}

# Q24 transformations of a polynomial (A2 3-7)
q(Q, 3, 'How does g(x) = 2(x + 3)⁴ − 5 compare with the parent function f(x) = x⁴?',
  ['Stretched vertically by 2, shifted 3 left and 5 down', 'Stretched vertically by 2, shifted 3 right and 5 down',
   'Compressed vertically by ½, shifted 3 left and 5 down', 'Stretched vertically by 2, shifted 5 left and 3 down'], 0,
  'Read a, h and k from g(x) = a·f(x − h) + k.',
  ['a = 2: a vertical stretch by a factor of 2.', 'x + 3 = x − (−3): h = −3, 3 units LEFT.', 'k = −5: 5 units down.'],
  '**Stretched by 2, 3 left, 5 down.** "3 right" misreads the sign inside; a factor of 2 stretches rather than compresses; "5 left and 3 down" swaps h and k.',
  'The same a, h, k rules work for every parent function.')

build('ad-astra', C, Q, 'unit-pc-alg-2', 'Pre-Comp Review · Practice Test 2', 'algeo',
      'A second full mixed practice test, every number fresh: sequences, sign intervals, transformations, a step '
      'function, a ticket system, a quadratic-linear inequality, a linear pair, an indirect proof to put in order, '
      'dilations and similarity transformations, the Side-Splitter Theorem, right-triangle similarity, trig ratios, '
      'radians and arcs, a sinusoid to identify, an inverse tangent, and polynomials. The cards recap the geometry '
      'topics and the Test 6 study guide.',
      'A second full sitting shows whether last time\'s slips are fixed; the geometry cards are the study sheet for '
      'the topics the app had not covered before.',
      [('Use explicit formulas, sign intervals and transformations of functions', 'source'),
       ('Model with step functions and linear systems', 'source'),
       ('Use dilations, similarity criteria, the Side-Splitter Theorem and geometric means', 'source'),
       ('Find sides and angles of right triangles with the Pythagorean Theorem and trig ratios', 'source'),
       ('Read sinusoids and inverse trig values', 'source'),
       ('Multiply and divide polynomials and use the Rational Root Theorem', 'source')],
      NOTE_COMMON + ' Practice Test 2 cards recap Geometry Topics 7 and 8 and the coordinate rules from the Test 6 study guide.',
      ('One sitting, untimed; then read the walkthrough on every miss.', 45),
      'content/pc-math-2.json', SRC, SOURCE, offset_hours=3)
finish('content/pc-math-2.json', 24)

# ======================================================================= TEST 3
C, Q = [], []

# ---- recap cards: Algebra 2 Topic 3 (polynomials), Topic 7 (trig) and Topic 8-1
card(C, 'End behavior',
     "**The leading term alone decides where the ends of a polynomial graph point.**"
     "\n• Even degree: both ends the same way. Odd degree: opposite ways."
     "\n• Positive leading coefficient: the right end rises.",
     hint='Degree picks same or opposite; the sign picks up or down on the right.')
C[-1]['graph'] = table('Where the ends point', ['', 'Leading coefficient +', 'Leading coefficient −'],
                       [['Even degree', 'up, up', 'down, down'], ['Odd degree', 'down, up', 'up, down']],
                       note='Read each pair left end, right end.')

card(C, 'Zeros and multiplicity',
     "**A zero of odd multiplicity crosses the x-axis; a zero of even multiplicity touches it and turns.**"
     "\n• (x − 2)² gives a double zero at 2: the graph bounces there."
     "\n• A degree-n polynomial has at most n − 1 turning points.",
     hint='Odd crosses, even bounces.')
C[-1]['graph'] = {'w': [-3, 3, -3, 5], 'square': True, 'gx': 1, 'gy': 1,
                  'series': [{'type': 'poly', 'c': [1, 1, -1, -1]}],
                  'pts': [{'x': -1, 'y': 0, 'label': 'touches: (x + 1)²', 'pos': 'nw'}, {'x': 1, 'y': 0, 'label': 'crosses', 'pos': 'ne'}]}
assert sp.expand((x + 1) ** 2 * (x - 1)) == x ** 3 + x ** 2 - x - 1

card(C, 'Adding and multiplying polynomials',
     "**Add or subtract by combining like terms; multiply by distributing every term to every term.**"
     "\n• Subtracting: change the sign of EVERY term in the second polynomial."
     "\n• Polynomials are closed under addition, subtraction and multiplication.",
     hint='Every term times every term.')

card(C, 'Special products',
     "**(a + b)² = a² + 2ab + b², (a − b)² = a² − 2ab + b², (a + b)(a − b) = a² − b².**"
     "\n• Forgetting the middle 2ab is the commonest slip."
     "\n• The difference of squares has no middle term at all.",
     hint='Square, double the product, square.')

card(C, 'Sum and difference of cubes',
     "**a³ + b³ = (a + b)(a² − ab + b²) and a³ − b³ = (a − b)(a² + ab + b²).**"
     "\n• SOAP: Same sign, Opposite sign, Always Positive."
     "\n• 64x³ − 1 = (4x − 1)(16x² + 4x + 1).",
     hint='SOAP.')
assert sp.expand((4 * x - 1) * (16 * x ** 2 + 4 * x + 1)) == 64 * x ** 3 - 1

card(C, 'Binomial Theorem',
     "**(a + b)ⁿ expands with the coefficients from row n of Pascal\'s Triangle, a\'s powers falling and b\'s rising.**"
     "\n• Row 4: 1, 4, 6, 4, 1. Row 5: 1, 5, 10, 10, 5, 1."
     "\n• Raise every part of a term, including its sign and its number.",
     hint='Pascal for the numbers, powers that add to n.')

card(C, 'Synthetic division',
     "**Divide by x − c using only coefficients: bring down, multiply by c, add, repeat.**"
     "\n• Write a 0 for every missing power."
     "\n• Dividing by x + 3 uses c = −3.",
     hint='Bring down, multiply, add.')

card(C, 'Remainder and Factor Theorems',
     "**Dividing f(x) by x − c leaves remainder f(c); x − c is a factor exactly when f(c) = 0.**"
     "\n• So evaluating is a shortcut for dividing."
     "\n• A zero at c and a factor x − c are the same fact.",
     hint='Remainder = f(c).')

card(C, 'Rational Root Theorem',
     "**Every rational root has the form ± (factor of the constant) ÷ (factor of the leading coefficient).**"
     "\n• It lists candidates; test them with synthetic division."
     "\n• Once one root is found, factor the smaller quotient.",
     hint='Constant over leading.')

card(C, 'Conjugate roots and the Fundamental Theorem',
     "**A degree-n polynomial has exactly n roots counting multiplicity; with rational coefficients, a + √b and a + bi come with their conjugates.**"
     "\n• If 3 − √2 is a root, so is 3 + √2. If 5i is a root, so is −5i."
     "\n• Complex roots of real polynomials always pair up.",
     hint='Radicals and i come in pairs.')

card(C, 'Transformations of polynomials',
     "**g(x) = a·f(x − h) + k stretches, flips and shifts a polynomial exactly as it does any function.**"
     "\n• Even function: f(−x) = f(x), symmetric about the y-axis."
     "\n• Odd function: f(−x) = −f(x), symmetric about the origin.",
     hint='Same a, h, k rules as Topic 1.')

card(C, 'Reciprocal trig functions',
     "**csc θ = 1/sin θ, sec θ = 1/cos θ, cot θ = 1/tan θ.**"
     "\n• Given one ratio in Quadrant I, draw the right triangle, find the third side, then read any ratio."
     "\n• csc θ = 13/5 means sin θ = 5/13, so the triangle is 5-12-13.",
     hint='Flip the one it pairs with: sec with cos, csc with sin.')

card(C, 'Sinusoids with a vertical shift',
     "**y = a sin bx + k: amplitude |a|, period 2π/|b|, midline y = k, range k − |a| to k + |a|.**"
     "\n• The shift k moves the midline; the amplitude is measured from it."
     "\n• y = 3 sin x + 1 runs from −2 to 4.",
     eq='y = a sin bx + k', hint='Midline first, then swing |a| above and below it.')
_c = {'f': 'sin', 'a': 3, 'k': 1}
T.on_curve(_c, PI / 2, 4); T.on_curve(_c, 3 * PI / 2, -2)
C[-1]['graph'] = T.tg([_c], [-0.3, 2 * PI + 0.3, -2.6, 4.6], gy=1, lx=PI,
                      pts=[{'x': round(PI / 2, 4), 'y': 4, 'label': 'max 4', 'pos': 'ne'},
                           {'x': round(3 * PI / 2, 4), 'y': -2, 'label': 'min −2', 'pos': 'se'}])

card(C, 'Inverse trig functions',
     "**sin⁻¹ and tan⁻¹ return angles from −π/2 to π/2; cos⁻¹ returns angles from 0 to π.**"
     "\n• The range is restricted so that each input gives exactly one angle."
     "\n• cos⁻¹(−1/2) = 2π/3, not −π/3.",
     hint='One answer each, from a fixed range.')
assert sp.acos(-sp.Rational(1, 2)) == 2 * pi / 3

card(C, 'Solving trig equations',
     "**Isolate the trig function, use the inverse for one angle, then use the unit circle for every other angle in the interval.**"
     "\n• Sine repeats its value in Quadrants I and II (positive) or III and IV (negative)."
     "\n• Tangent repeats every π.",
     hint='Isolate, invert, then find the partner angle.')

# ---- questions
# Q1 domain and range of a segment (A2 1-1)
q(Q, 1, 'The function graphed is a line segment from (−4, 5) to (2, −1), endpoints included. What are its domain and range?',
  ['Domain [−4, 2], range [−1, 5]', 'Domain [−1, 5], range [−4, 2]', 'Domain (−4, 2), range (−1, 5)', 'Domain [−4, 5], range [−1, 2]'], 0,
  'Domain uses the x-values, range the y-values; closed endpoints use brackets.',
  ['x runs from −4 to 2: domain [−4, 2].', 'y runs from −1 to 5: range [−1, 5].', 'Both endpoints are included, so square brackets.'],
  '**Domain [−4, 2], range [−1, 5].** Domain [−1, 5] swaps x and y; parentheses would leave out endpoints that are drawn solid; [−4, 5] pairs one point\'s x with its own y.',
  'Square bracket = included, parenthesis = not.')
Q[-1]['graph'] = {'w': [-5, 3, -2, 6], 'square': True, 'gx': 1, 'gy': 1, 'lx': 2, 'ly': 2,
                  'series': [{'type': 'line', 'm': -1, 'b': 1, 'dom': [-4, 2]}], 'pts': [{'x': -4, 'y': 5}, {'x': 2, 'y': -1}]}
assert -1 * -4 + 1 == 5 and -1 * 2 + 1 == -1

# Q2 average rate of change (A2 1-1)
f2 = lambda v: v * v - 3 * v
rate = sp.Rational(f2(4) - f2(1), 3)
assert rate == 2 and f2(4) - f2(1) == 6
num(2, [6, 0.5, f2(4)], 2)
q(Q, 2, 'What is the average rate of change of f(x) = x² − 3x over the interval [1, 4]?',
  ['2', '6', '1/2', '4'], 0,
  '[f(4) − f(1)] ÷ (4 − 1).',
  ['f(4) = 16 − 12 = 4.', 'f(1) = 1 − 3 = −2.', '[4 − (−2)] ÷ 3 = 6 ÷ 3 = 2.'],
  '**2.** 6 is the change in f without dividing by the change in x; 1/2 divides the wrong way; 4 is just f(4).',
  'Rate of change = change in y ÷ change in x.')

# Q3 transformation from a table (A2 1-2)
tb = {1: -2, 3: 4, 5: 7, 7: 10}
g3 = tb[3 + 2] - 1
num(g3, [tb[1] - 1, tb[3] - 1, tb[5] + 1], 6)
q(Q, 2, 'Function f is given by the table. If g(x) = f(x + 2) − 1, what is g(3)?',
  ['6', '−3', '3', '8'], 0,
  'g(3) needs f at 3 + 2.',
  ['g(3) = f(3 + 2) − 1 = f(5) − 1.', 'From the table, f(5) = 7.', 'g(3) = 7 − 1 = 6.'],
  '**6.** −3 uses f(1), moving the input the wrong way; 3 ignores the + 2 and uses f(3); 8 adds the 1 instead of subtracting it.',
  'Work out the input first, then read the table.')
Q[-1]['graph'] = table('Values of f', ['x', '1', '3', '5', '7'], [['f(x)', '−2', '4', '7', '10']])

# Q4 arithmetic series in context (A2 1-4)
seats = sum(18 + 3 * k for k in range(25))
assert seats == 1350 and 18 + 24 * 3 == 90
num(1350, [90, 2700, 18 * 25], 1350)
q(Q, 3, 'An auditorium has 25 rows. The first row has 18 seats and each row has 3 more seats than the row in front of it. How many seats are there in all?',
  ['1,350', '90', '2,700', '450'], 0,
  'Find the last row, then use Sₙ = n(a₁ + aₙ)/2.',
  ['a₂₅ = 18 + 24 · 3 = 90.', 'S₂₅ = 25(18 + 90)/2.', '= 25 · 54 = 1,350.'],
  '**1,350.** 90 is only the back row; 2,700 forgets to halve; 450 gives every row 18 seats.',
  'The sum is the number of rows times the average row.')

# Q5 number of solutions (A2 1-6)
assert sp.simplify(6 * x - 2 * (3 * x - 4) - 8) == 0
q(Q, 1, 'How many solutions does the system y = 3x − 4 and 6x − 2y = 8 have?',
  ['Infinitely many', 'Exactly one point', 'No solution', 'Exactly two points'], 0,
  'Substitute and see what is left.',
  ['6x − 2(3x − 4) = 8.', '6x − 6x + 8 = 8, so 8 = 8: always true.', 'Both equations are the same line, y = 3x − 4.'],
  '**Infinitely many.** A true statement with no variable left means the lines coincide. "None" would leave a false statement like 0 = 5; two straight lines can never meet exactly twice.',
  'Always true → same line. Never true → parallel.')

# Q6 solve by graphing with extraneous roots (A2 1-5)
r_right = [(5 + math.sqrt(13)) / 2, (5 - math.sqrt(13)) / 2]
r_left = [(3 + math.sqrt(13)) / 2, (3 - math.sqrt(13)) / 2]
good = [v for v in r_right if v >= 2] + [v for v in r_left if v < 2]
assert [round(v, 2) for v in sorted(good)] == [-0.30, 4.30]
for v in good:
    assert abs(v * v - 4 * v + 1 - abs(v - 2)) < 1e-9
assert abs(0.70 ** 2 - 4 * 0.70 + 1 - abs(0.70 - 2)) > 0.1
q(Q, 3, 'The two sides of x² − 4x + 1 = |x − 2| are graphed. What are the solutions, to the nearest hundredth?',
  ['x ≈ −0.30 and x ≈ 4.30', 'x ≈ 0.70 and x ≈ 4.30', 'x ≈ 3.30 and x ≈ 4.30', 'x ≈ −0.30, 0.70, 3.30 and 4.30'], 0,
  'Solve each branch of the absolute value, then keep only roots on that branch\'s side of 2.',
  ['x ≥ 2: x² − 4x + 1 = x − 2 gives x² − 5x + 3 = 0, x ≈ 4.30 or 0.70. Keep 4.30.',
   'x < 2: x² − 4x + 1 = 2 − x gives x² − 3x − 1 = 0, x ≈ 3.30 or −0.30. Keep −0.30.',
   'The graphs cross twice, at x ≈ −0.30 and x ≈ 4.30.'],
  '**x ≈ −0.30 and x ≈ 4.30.** 0.70 and 3.30 solve the branch equations but lie on the wrong side of 2, so they are extraneous; the graph shows only two crossings.',
  'Check every algebraic root against the graph or the original equation.')
Q[-1]['graph'] = {'w': [-2, 6, -4, 6], 'square': True, 'gx': 1, 'gy': 1, 'ly': 2,
                  'series': [{'type': 'parabola', 'a': 1, 'h': 2, 'k': -3}, {'type': 'abs', 'a': 1, 'h': 2, 'k': 0}]}

# Q7 contrapositive (G 1-8: proving the contrapositive)
q(Q, 1, 'An indirect proof can prove the contrapositive instead. What is the contrapositive of "If two angles are vertical angles, then they are congruent"?',
  ['If two angles are not congruent, then they are not vertical angles.', 'If two angles are congruent, then they are vertical angles.',
   'If two angles are not vertical angles, then they are not congruent.', 'If two angles are congruent, then they are not vertical angles.'], 0,
  'Swap the hypothesis and conclusion AND negate both.',
  ['Conditional: if p (vertical), then q (congruent).', 'Contrapositive: if not q, then not p.', 'If not congruent, then not vertical angles.'],
  '**If not congruent, then not vertical.** "If congruent, then vertical" is the converse (swapped, not negated), "if not vertical, then not congruent" is the inverse (negated, not swapped), and "if congruent, then not vertical" is neither. Only the contrapositive is always true when the original is.',
  'Contrapositive = swap + negate.')

# Q8 reason in a proof (G 1-7)
assert sp.solve(sp.Eq(3 * x + 6 + 5 * x - 4, 90), x) == [11]
q(Q, 2, 'Given: m∠TUV = 90, point W is inside ∠TUV, m∠TUW = (3x + 6)° and m∠WUV = (5x − 4)°. In a proof that x = 11, which reason justifies m∠TUW + m∠WUV = m∠TUV?',
  ['Angle Addition Postulate', 'Vertical Angles Theorem', 'Linear Pair Postulate', 'Congruent Supplements Theorem'], 0,
  'The two smaller angles fill the larger angle.',
  ['W is inside ∠TUV, so the two parts make up the whole: Angle Addition.', 'Then (3x + 6) + (5x − 4) = 90.', '8x + 2 = 90, so x = 11.'],
  '**Angle Addition Postulate.** No lines cross, so there are no vertical angles; a linear pair adds to 180°, not 90°; no supplements are involved.',
  'Parts adding to a whole: Angle (or Segment) Addition.')

# Q9 similar triangles, scale factor (G 7-2)
k9 = sp.Rational(10, 6)
assert 12 * k9 == 20 and sp.Rational(12 * 6, 10) == sp.Rational(36, 5) and 9 * k9 == 15
q(Q, 1, 'A triangle has sides 6, 9 and 12. A similar triangle has a shortest side of 10. How long is its longest side?',
  ['20', '16', '7.2', '15'], 0,
  'Scale factor = 10 ÷ 6.',
  ['Shortest to shortest: k = 10/6 = 5/3.', 'Longest to longest: multiply 12 by the same k.', 'Longest side: 12 · 5/3 = 20.'],
  '**20.** 16 adds 4 (the difference 10 − 6) instead of multiplying; 7.2 uses the scale factor upside down; 15 is the MIDDLE side, 9 · 5/3.',
  'Similar figures multiply, they never add.')

# Q10 SAS similarity: included angle (G 7-3)
assert sp.Rational(10, 4) == sp.Rational(15, 6)
q(Q, 3, 'In △ABC and △DEF, AB = 4, AC = 6, DE = 10 and DF = 15. Which extra fact proves △ABC ~ △DEF?',
  ['∠A ≅ ∠D', '∠B ≅ ∠E', '∠C ≅ ∠F', 'BC = EF'], 0,
  'The sides are proportional; SAS needs the angle BETWEEN them.',
  ['10/4 = 2.5 and 15/6 = 2.5: two pairs of sides are proportional.', 'Those sides meet at A and at D.', 'So the included angles are ∠A and ∠D: ∠A ≅ ∠D gives SAS similarity.'],
  '**∠A ≅ ∠D.** ∠B or ∠C is not between the given sides, so it proves nothing (side-side-angle); BC = EF would make the third pair\'s ratio 1, which contradicts 2.5.',
  'For SAS, the angle must be the one the two sides form.')

# Q11 mirror problem (G 7-5)
h11 = 1.5 * 15 / 2.5
num(h11, [15 * 2.5 / 1.5, 1.5 * (15 + 2.5) / 2.5, 15 + 1.5], 9)
q(Q, 3, 'A mirror lies on the ground 15 m from a tree. A girl whose eyes are 1.5 m high stands 2.5 m from the mirror on the other side and just sees the treetop in it. How tall is the tree?',
  ['9 m', '25 m', '10.5 m', '16.5 m'], 0,
  'The mirror makes two similar right triangles: height over distance to the mirror.',
  ['Her triangle: 1.5 high, 2.5 from the mirror.', 'The tree\'s: h high, 15 from the mirror.', 'h/15 = 1.5/2.5 = 0.6.', 'h = 9 m.'],
  '**9 m.** 25 m flips her ratio; 10.5 m uses the whole 17.5 m ground distance for the tree; 16.5 m just adds two numbers.',
  'Each height pairs with its own distance to the mirror.')

# Q12 geometric mean: find a hypotenuse piece (G 7-4)
other = sp.Rational(6 * 6, 4)
assert other == 9
num(9, [2, 24, 10], 9)
q(Q, 2, 'In a right triangle, the altitude to the hypotenuse is 6, and it cuts off a piece of the hypotenuse 4 long. How long is the other piece?',
  ['9', '2', '24', '10'], 0,
  'altitude² = piece × piece.',
  ['6² = 4 · p.', '36 = 4p.', 'p = 9.'],
  '**9.** 2 subtracts; 24 multiplies 6 by 4; 10 adds 6 and 4.',
  'The altitude is the geometric mean of the two pieces.')

# Q13 Pythagorean triple (G 8-1)
assert 8 ** 2 + 15 ** 2 == 17 ** 2
for a_, b_, c_ in ((6, 8, 12), (5, 12, 14), (7, 24, 26)):
    assert a_ * a_ + b_ * b_ != c_ * c_
q(Q, 1, 'Which set of side lengths forms a right triangle?',
  ['8, 15, 17', '6, 8, 12', '5, 12, 14', '7, 24, 26'], 0,
  'Check a² + b² = c² with the largest number as c.',
  ['64 + 225 = 289 = 17².', '36 + 64 = 100, not 144.', '25 + 144 = 169, not 196; 49 + 576 = 625, not 676.'],
  '**8, 15, 17.** The others each change the hypotenuse of a real triple (6-8-10, 5-12-13, 7-24-25), so their squares no longer add up.',
  'Know 3-4-5, 5-12-13, 8-15-17, 7-24-25.')

# Q14 trig in a right triangle (G 8-2)
yz = 24 * math.tan(math.radians(32))
assert round(yz, 1) == 15.0
others = [24 * math.sin(math.radians(32)), 24 * math.cos(math.radians(32)), 24 / math.tan(math.radians(32))]
assert [round(v, 1) for v in others] == [12.7, 20.4, 38.4]
q(Q, 3, 'Right △XYZ has its right angle at Z. XZ = 24 and m∠X = 32°. To the nearest tenth, how long is YZ?',
  ['15.0', '12.7', '20.4', '38.4'], 0,
  'From X, YZ is opposite and XZ is adjacent.',
  ['Opposite over adjacent: tangent.', 'tan 32° = YZ / 24.', 'YZ = 24 tan 32° ≈ 15.0.'],
  '**15.0.** 12.7 uses sine, but 24 is a leg, not the hypotenuse; 20.4 uses cosine; 38.4 divides by tan 32°.',
  'Name the sides from the angle you are given.')
Q[-1]['graph'] = shape([(0, 0), (24, 0), (24, round(yz, 4))], [('X', 'sw'), ('Z', 'se'), ('Y', 'ne')], [-2, 26, -2, 17], gx=2, gy=2, lx=8, ly=8, geo=True)

# Q15 reference angle (A2 7-2)
trig('π/3', ['2π/3', 'π/6', '7π/3'], 4 * pi / 3 - pi)
q(Q, 1, 'What is the reference angle of 4π/3?',
  ['π/3', '2π/3', 'π/6', '7π/3'], 0,
  '4π/3 is in Quadrant III: subtract π.',
  ['π < 4π/3 < 3π/2: Quadrant III.', 'Reference angle = 4π/3 − π.', '= π/3.'],
  '**π/3.** 2π/3 uses π − θ, the Quadrant II rule; π/6 is 30°, not 60°; 7π/3 adds a turn instead of measuring to the x-axis.',
  'Reference angles are acute and measured to the x-axis.')

# Q16 reciprocal ratios from one given ratio (A2 7-2; her 7-3 homework asks this)
sec16 = sp.Rational(13, 12)
assert 5 ** 2 + 12 ** 2 == 13 ** 2
trig('13/12', ['12/13', '5/13', '5/12'], sec16)
q(Q, 2, 'Angle θ is in Quadrant I and csc θ = 13/5. What is sec θ?',
  ['13/12', '12/13', '5/13', '5/12'], 0,
  'csc θ = 13/5 means sin θ = 5/13. Find the missing side.',
  ['sin θ = 5/13: opposite 5, hypotenuse 13.', 'Adjacent = √(169 − 25) = 12.', 'cos θ = 12/13, so sec θ = 13/12.'],
  '**13/12.** 12/13 is cos θ, one step short; 5/13 is sin θ; 5/12 is tan θ.',
  'sec pairs with cos: flip cos.')

# Q17 sinusoid model with a vertical shift (A2 7-3)
mx, mn = 20 + 25, -20 + 25
per17 = 2 * pi / (pi / 4)
assert (mx, mn) == (45, 5) and per17 == 8 and pi / (pi / 4) == 4
q(Q, 3, 'A Ferris wheel seat\'s height is h(t) = −20 cos(πt/4) + 25 meters, t in minutes. What is the greatest height, and how long is one full turn?',
  ['45 m; 8 min', '25 m; 8 min', '45 m; 4 min', '40 m; 8 min'], 0,
  'Max = midline + amplitude; period = 2π ÷ b.',
  ['Midline 25, amplitude 20.', 'Greatest height 25 + 20 = 45 m.', 'Period: 2π ÷ (π/4) = 8 minutes.'],
  '**45 m; 8 min.** 25 m is the midline, the axle height; 4 min divides π instead of 2π by b; 40 m is the wheel\'s diameter, the top measured from the bottom of the swing.',
  'Max = k + |a|. The minus sign only changes where the ride starts.')

# Q18 order the steps for a trig equation (A2 8-1)
sols18 = sp.solveset(sp.Eq(3 * sp.tan(x) + 3, 0), x, sp.Interval.Ropen(0, 2 * pi))
assert set(sols18) == {3 * pi / 4, 7 * pi / 4} and sp.atan(-1) == -pi / 4
q(Q, 2, 'Put the steps for solving 3 tan x + 3 = 0, 0 ≤ x < 2π, in order.',
  ['Isolate the tangent: tan x = −1.', 'Use the inverse: tan⁻¹(−1) = −π/4.', 'Tangent repeats every π: −π/4 + π = 3π/4.', 'Add π again: 7π/4. So x = 3π/4 or 7π/4.'], 0,
  'Isolate, invert, then use the period to land in the interval.',
  ['Subtract 3 and divide by 3: tan x = −1.', 'tan⁻¹ gives −π/4, which is outside 0 ≤ x < 2π.', 'Adding π gives 3π/4; adding π again gives 7π/4.'],
  '**Isolate, invert, shift by the period.** The inverse key\'s −π/4 is a real solution of tan x = −1 but not in the interval, so it is moved by π until it is.',
  'Tangent\'s period is π, so its solutions are π apart.', kind='order')

# Q19 end behavior to equation (A2 3-1)
for e_, want in ((-2 * x ** 4 + x ** 3 + 5, (-sp.oo, -sp.oo)), (2 * x ** 4 - x ** 3 + 5, (sp.oo, sp.oo)),
                 (-2 * x ** 3 + x ** 2 + 5, (sp.oo, -sp.oo)), (x ** 3 - 4 * x, (-sp.oo, sp.oo))):
    assert (sp.limit(e_, x, -sp.oo), sp.limit(e_, x, sp.oo)) == want
q(Q, 1, 'As x → −∞, f(x) → −∞, and as x → +∞, f(x) → −∞. Which could be f?',
  ['f(x) = −2x⁴ + x³ + 5', 'f(x) = 2x⁴ − x³ + 5', 'f(x) = −2x³ + x² + 5', 'f(x) = x³ − 4x'], 0,
  'Both ends down: even degree, negative leading coefficient.',
  ['Both ends the same way → even degree.', 'Both down → negative leading coefficient.', 'Only −2x⁴ + x³ + 5 leads with a negative even-degree term.'],
  '**f(x) = −2x⁴ + x³ + 5.** 2x⁴ − x³ + 5 has both ends up; −2x³ + x² + 5 rises on the left; x³ − 4x falls on the left and rises on the right.',
  'Look only at the leading term.')

# Q20 square of a binomial (A2 3-3)
alg('16x² − 40xy + 25y²', ['16x² + 25y²', '16x² − 20xy + 25y²', '16x² − 40xy − 25y²'], (4 * x - 5 * A.y) ** 2)
q(Q, 1, 'What is (4x − 5y)² in standard form?',
  ['16x² − 40xy + 25y²', '16x² + 25y²', '16x² − 20xy + 25y²', '16x² − 40xy − 25y²'], 0,
  '(a − b)² = a² − 2ab + b².',
  ['a² = 16x².', '2ab = 2 · 4x · 5y = 40xy, subtracted.', 'b² = 25y², positive.'],
  '**16x² − 40xy + 25y².** Squaring each term drops the middle; −20xy forgets the 2; −25y² gives a square a negative sign.',
  'A squared binomial has three terms, and the last is always positive.')

# Q21 factor theorem (A2 3-4)
P21 = x ** 3 + 2 * x ** 2 - 5 * x - 6
assert P21.subs(x, -3) == 0 and P21.subs(x, 3) == 24 and sp.rem(P21, x + 3) == 0
q(Q, 2, 'Is x + 3 a factor of x³ + 2x² − 5x − 6?',
  ['Yes, because f(−3) = 0', 'No, because f(3) = 24', 'No, because the remainder is −6', 'Yes, because 3 divides −6'], 0,
  'Factor Theorem: x + 3 is a factor exactly when f(−3) = 0.',
  ['x + 3 = x − (−3), so test −3.', 'f(−3) = −27 + 18 + 15 − 6.', '= 0, so x + 3 is a factor.'],
  '**Yes, f(−3) = 0.** f(3) tests x − 3, not x + 3; −6 is the constant term, not the remainder; a constant\'s divisors only list candidates, they prove nothing.',
  'x + c is tested at −c.')

# Q22 all roots of a cubic (A2 3-6)
rts = sp.solve(x ** 3 - 8, x)
assert set(rts) == {2, -1 + sp.sqrt(3) * sp.I, -1 - sp.sqrt(3) * sp.I}
assert set(sp.solve(x ** 3 + 8, x)) == {-2, 1 + sp.sqrt(3) * sp.I, 1 - sp.sqrt(3) * sp.I}
q(Q, 3, 'What are all the roots of x³ − 8 = 0?',
  ['2, −1 + i√3, −1 − i√3', '2 only', '2, 1 + i√3, 1 − i√3', '−2, 1 + i√3, 1 − i√3'], 0,
  'Difference of cubes, then the Quadratic Formula on the second factor.',
  ['x³ − 8 = (x − 2)(x² + 2x + 4).', 'x = 2 from the first factor.', 'x² + 2x + 4 = 0: x = (−2 ± √(4 − 16))/2 = −1 ± i√3.'],
  '**2, −1 + i√3, −1 − i√3.** A cubic has three roots, so "2 only" stops early; 1 ± i√3 drops the minus from −b; −2 and 1 ± i√3 are the roots of x³ + 8.',
  'Degree 3 → three roots, counting complex ones.')

# Q23 volume application (A2 3-6)
V = x * (x + 1) * (x + 4) - 84
assert [r_ for r_ in sp.solve(V, x) if r_.is_real] == [3]
assert 2 * 6 * 7 == 84 and 3 * 4 * 6 != 84 and 4 * 5 * 8 != 84
q(Q, 3, 'A box\'s dimensions are x, x + 1 and x + 4 inches, and its volume is 84 in³. What are its dimensions?',
  ['3 in. by 4 in. by 7 in.', '2 in. by 6 in. by 7 in.', '3 in. by 4 in. by 6 in.', '4 in. by 5 in. by 8 in.'], 0,
  'Solve x(x + 1)(x + 4) = 84, then substitute x back.',
  ['x³ + 5x² + 4x − 84 = 0.', 'Try 3: 27 + 45 + 12 − 84 = 0, so x = 3.', 'The quotient x² + 8x + 28 has no real zeros.', 'Dimensions 3, 4 and 7 inches.'],
  '**3 by 4 by 7.** 2 by 6 by 7 also makes 84 but is not x, x + 1, x + 4; 3 by 4 by 6 adds 3, not 4; 4 by 5 by 8 uses x = 4, which gives 160.',
  'Answer with the dimensions, not just x.')

# Q24 shifting a polynomial moves its zeros (A2 3-7)
gz = sp.solve((x - 3) ** 3 - 4 * (x - 3), x)
assert set(gz) == {1, 3, 5}
q(Q, 2, 'f(x) = x³ − 4x is graphed; its zeros are −2, 0 and 2. What are the zeros of g(x) = f(x − 3)?',
  ['1, 3 and 5', '−5, −3 and −1', '−6, 0 and 6', '−2, 0 and 2'], 0,
  'f(x − 3) moves the graph 3 units right, zeros included.',
  ['x − 3 inside: a shift 3 units RIGHT.', 'Each zero moves right 3: −2 → 1, 0 → 3, 2 → 5.', 'Zeros of g: 1, 3 and 5.'],
  '**1, 3 and 5.** −5, −3, −1 shifts left; −6, 0, 6 multiplies the zeros by 3; −2, 0, 2 forgets the shift.',
  'Every point moves, zeros included.')
Q[-1]['graph'] = {'w': [-3, 3, -4, 4], 'square': True, 'gx': 1, 'gy': 1, 'series': [{'type': 'poly', 'c': [1, 0, -4, 0]}]}

build('ad-astra', C, Q, 'unit-pc-alg-3', 'Pre-Comp Review · Practice Test 3', 'algeo',
      'A third full mixed practice test: domain and range, average rate of change, a transformation from a table, '
      'an arithmetic series, a system with infinitely many solutions, extraneous roots seen on a graph, the '
      'contrapositive and a proof reason, similarity and geometric means, a triple and a trig ratio, reference '
      'angles and reciprocal ratios, a Ferris wheel model, a trig equation to put in order, and polynomials. The '
      'cards recap Algebra 2 Topics 3, 7 and 8-1.',
      'The third sitting is the closest rehearsal: if this one goes well, the patterns are stuck; if not, the '
      'Growth Zone now holds exactly what to fix.',
      [('Read domain, range and average rate of change', 'source'),
       ('Solve systems and equations, and reject extraneous roots', 'source'),
       ('Use contrapositives and proof reasons', 'source'),
       ('Solve similarity, geometric-mean and right-triangle problems', 'source'),
       ('Use reference angles, reciprocal ratios, sinusoid models and inverse trig', 'source'),
       ('Factor, divide, expand and find all roots of polynomials', 'source')],
      NOTE_COMMON + ' Practice Test 3 cards recap Algebra 2 Topic 3 (polynomials), Topic 7 (trig) and 8-1 (inverse trig).',
      ('One sitting, untimed; then read the walkthrough on every miss.', 45),
      'content/pc-math-3.json', SRC, SOURCE, offset_hours=3)
finish('content/pc-math-3.json', 24)
