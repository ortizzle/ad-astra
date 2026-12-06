# -*- coding: utf-8 -*-
"""Physics 8 · Pre-Comp Review: three fresh practice tests and the class's
review packet as a paper-entry guide.

SOURCES (Drive, Physics 8 › PreComp Review, read 12/6):
  * PreComp+Breakdown+2026-2027.pdf  the school's blueprint. Weights per topic:
      1 Experimental Design   lab skills 0-5%
      2 1D Kinematics          motion basics 5-10, kinematic equations 5-10,
                               graphical analysis 5-15
      3 2D Kinematics          trig 0-10, vectors 5-10, projectile motion 10-20
      4 Dynamics               types of forces 5-10, gravity and NLUG 5-10,
                               N1L 5-10, N3L 5-10, N2L in 1D 5-15, N2L in 2D 5-15
    Momentum and impulse are NOT on the blueprint, so no practice-test item
    asks about them (the study guide does; a card covers it).
  * PreComp+Objectives.pdf  the learning objectives (M = mandatory, R =
    recommended, PC = Pre-Comp). The recap cards on each practice test follow
    its sections.
  * PreComp+Study+Guide.pdf  free response (vocabulary matching, a
    quantities chart, fill-in blanks, graph and free-response problems). Not
    multiple choice, so it is turned into cards on the review-packet unit.
  * Pre-Comprehensive+Review.pdf  53 numbered multiple-choice items with
    an answer key. Rendered with pypdfium2 and read page by page (it has graphs
    and force diagrams the text layer cannot carry). Transcribed here as a
    guide:true unit in the paper's option order, with paperNo on every row.

KEY CHECK. Every one of the 47 printed key letters was re-derived below and
all agree. Other paper problems, flagged in the parentNote rather than smoothed over:
  * Numbers 18, 20, 25, 27, 29 and 39 are not on the paper, though the key
    lists letters for them. The grid skips them (paperNo).
  * #53 prints only options A-C; the key says D. D is added here as "F/9"
    (the inverse-square answer) and tagged adapted.
  * #12 and #13 lean on #11's graph, and #21 on #19's plane. Each stem here
    restates what it needs and carries its own copy of the graph.
  * #40 and #41 are force diagrams renderGraph cannot draw (no arrowheads), so
    the stems describe each arrow in words; #52's four curves are redrawn.

Every number in every practice test is computed here and asserted before it is
written, and every wrong option is a named slip asserted to differ from the
answer. g = 9.8 m/s² throughout (the objectives say g = 9.8 m/s² = 9.8 N/kg).
FORBID keeps the packet's and the study guide's distinctive numbers out of
every practice-test stem and option.

All four units ship LIVE (no status), per the standing instruction for
class-material study sets.
"""
import io, json, math, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from unit_common import card, q, _balance, REPO, POSREF

G = 9.8
STAMP = int(time.time() * 1000) - 3 * 3600 * 1000
S = lambda d: math.sin(math.radians(d))
C_ = lambda d: math.cos(math.radians(d))
T_ = lambda d: math.tan(math.radians(d))

def fm(v, dp):
    s = ('{:,.%df}' % dp).format(v)
    return s.replace('-', '−')

def close(a, b, tol=1e-9): return abs(a - b) < tol

def nq(Q, lv, text, vals, dps, unit, hint, steps, main, tip, graph=None, frm='source'):
    """Numeric MC. vals[0] is the answer, vals[1:] three named slips."""
    if isinstance(dps, int): dps = [dps] * 4
    for s in vals[1:]: assert not close(s, vals[0]), (text, vals)
    opts = [fm(v, d) + (' ' + unit if unit else '') for v, d in zip(vals, dps)]
    assert len(set(opts)) == 4, opts
    q(Q, lv, text, opts, 0, hint, steps, main, tip, frm=frm)
    if graph: Q[-1]['graph'] = graph

def tq(Q, lv, text, opts, hint, steps, main, tip, graph=None, frm='source'):
    """Text MC: opts[0] is the answer."""
    assert len(opts) == 4 and len(set(opts)) == 4, opts
    q(Q, lv, text, opts, 0, hint, steps, main, tip, frm=frm)
    if graph: Q[-1]['graph'] = graph

def oq(Q, lv, text, seq, hint, steps, main, tip):
    assert len(seq) == 4 and len(set(seq)) == 4
    q(Q, lv, text, seq, 0, hint, steps, main, tip, kind='order')

def cd(C, term, d, hint=None, eq=None, frm='source', graph=None):
    card(C, term, d, hint=hint, eq=eq, frm=frm)
    if graph: C[-1]['graph'] = graph

def line(pts, xl='Time (s)', yl='Position (m)', w=None, gx=None, gy=None, marks=None):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    g = {'w': w or [0, max(xs), min(0, min(ys)), max(ys)],
         'series': [{'type': 'pts', 'pts': [list(p) for p in pts]}], 'xl': xl, 'yl': yl}
    if gx: g['gx'] = gx
    if gy: g['gy'] = gy
    if marks: g['pts'] = marks
    return g

def area(pts, t0, t1):
    """Signed area under a piecewise-linear v-t graph from t0 to t1."""
    tot = 0.0
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        lo, hi = max(xa, t0), min(xb, t1)
        if hi <= lo or xb == xa: continue
        f = lambda x: ya + (yb - ya) * (x - xa) / (xb - xa)
        tot += (f(lo) + f(hi)) / 2 * (hi - lo)
    return tot

FORBID = re.compile(
    r'(?<![\d.])(52 m/s|88\.3|1365|14\.7 m/s²|60 miles|1650 N|12\.5 m/s²|40\.8 N|0\.04 N|'
    r'2100 kg|700 kg|300 N/m|100 N/m|150 N|64 N|1500 N|68 m/s|42 m/s|37°|35°|1\.6 m/s²|'
    r'500 kg|1000 N|70 N|50 kg|45\.7|84 kg|875|0\.3 m/s²|12 kg|4 kg box|15 N|20°)')

# =============================================================================
# PRACTICE TEST 1
# =============================================================================
C1, Q1 = [], []

# ---- recap cards: lab skills, units, 1D kinematics, graphs
cd(C1, 'Independent, dependent and controlled variables',
   '**The independent variable is what you change on purpose; the dependent variable is what you measure.**\n'
   '• Controlled variables are kept the same so only one thing changes at a time.\n'
   '• In "How does X affect Y?", X is independent and Y is dependent.',
   hint='I change it, then the Data responds.')
cd(C1, 'A testable hypothesis',
   '**A prediction you can check with a measurement: "If I change X, then Y will …"**\n'
   '• It names both variables and a direction.\n'
   '• Opinions ("best", "fun") cannot be measured, so they are not hypotheses.',
   hint='If you cannot measure it, you cannot test it.')
cd(C1, 'Trials, error and reliability',
   '**Repeat each trial several times and average, so one bad run cannot decide the result.**\n'
   '• Name a real source of error (reaction time, friction, reading a scale) and a fix for it.\n'
   '• Measured quantities come from an instrument; calculated ones come from a formula.')
cd(C1, 'Fundamental and derived SI units',
   '**Base units stand alone (kg, m, s, A, K, mol, cd); derived units are built from them.**\n'
   '• newton: N = kg·m/s²\n• joule: J = N·m = kg·m²/s²\n• watt: W = J/s = kg·m²/s³',
   eq='1 N = 1 kg·m/s²', hint='Build each from its defining equation: F = ma, W = Fd, P = W/t.')
cd(C1, 'Distance and displacement',
   '**Distance is the total path (a scalar); displacement is the straight-line change in position, with a direction (a vector).**\n'
   '• Walk 5 m east then 5 m west: distance 10 m, displacement 0 m.',
   eq='Δx = x_f − x_i')
cd(C1, 'Speed and velocity',
   '**Speed is distance ÷ time; velocity is displacement ÷ time, with a direction.**\n'
   '• A full lap has a large average speed but zero average velocity.',
   eq='v_avg = Δx / Δt')
cd(C1, 'Acceleration and its direction',
   '**Acceleration is the rate of change of velocity: a = Δv / Δt.**\n'
   '• Same direction as the velocity → speeding up.\n'
   '• Opposite direction to the velocity → slowing down.\n'
   '• Negative acceleration does not mean "moving backward".',
   eq='a = (v_f − v_i) / t', hint='Same signs speed up; opposite signs slow down.')
cd(C1, 'Constant velocity or accelerating?',
   '**Constant velocity means equal displacements in equal times, in a straight line.**\n'
   '• Data: the position changes by the same amount every second.\n'
   '• Speeding up, slowing down or turning are all acceleration.')
cd(C1, 'The three kinematic equations',
   '**Pick the equation that leaves out the one quantity the problem never mentions.**\n'
   '• v_f = v_i + at (no Δx)\n• Δx = v_i t + ½at² (no v_f)\n• v_f² = v_i² + 2aΔx (no t)',
   eq='v_f = v_i + at   ·   Δx = v_i t + ½at²   ·   v_f² = v_i² + 2aΔx',
   hint='List v_i, v_f, a, t, Δx. Cross out the missing one.')
cd(C1, 'Slope on a motion graph',
   '**Slope of a position–time graph is velocity; slope of a velocity–time graph is acceleration.**\n'
   '• Positive slope, negative slope or zero slope each mean something: forward, backward, at rest (p–t).\n'
   '• Slope = rise ÷ run, with the units of the y-axis over the x-axis.')
cd(C1, 'Area under a motion graph',
   '**Area under a velocity–time graph is displacement; area under an acceleration–time graph is change in velocity.**\n'
   '• Split the shape into rectangles and triangles and add.\n'
   '• Area below the time axis counts as negative.',
   graph=line([(0, 0), (4, 8), (10, 8)], yl='Velocity (m/s)', gx=2, gy=2,
               marks=[{'x': 2, 'y': 4, 'label': 'triangle'}, {'x': 7, 'y': 4, 'label': 'rectangle'}]))
cd(C1, 'Units of slope and area',
   '**Units of slope = y-units ÷ x-units; units of area = y-units × x-units.**\n'
   '• v–t slope: (m/s) ÷ s = m/s²\n• v–t area: (m/s) × s = m\n• a–t area: (m/s²) × s = m/s')
cd(C1, 'Reading a position–time graph',
   '**Flat means at rest; a straight slope means constant velocity; a curve means the velocity is changing.**\n'
   '• Steeper = faster. Sloping down = moving in the negative direction.',
   graph=line([(0, 0), (3, 9), (6, 9), (9, 0)], gx=1, gy=3))
cd(C1, 'Free fall near Earth',
   '**A falling object speeds up by 9.8 m/s every second, downward (g = 9.8 m/s²).**\n'
   '• From rest: v = gt and Δy = ½gt².\n• Ignoring air, every mass falls with the same acceleration.')

# ---- questions
tq(Q1, 1, 'A student tests whether raising a ramp higher changes how long a cart takes to reach the bottom. She times five runs at each height. What is the dependent variable?',
   ['The time the cart takes to reach the bottom', 'The height of the ramp', 'The mass of the cart', 'The number of runs at each height'],
   'Which quantity does she read off the stopwatch?',
   ['The question is "Does ramp height change the time?"', 'She chooses the height, so height is independent.', 'She measures the time, so time is dependent.'],
   '**The time is dependent: it is what she measures.** The height is what she changes, the cart\'s mass is kept the same (controlled), and the number of runs is part of the procedure.',
   'In "Does X change Y?", Y is the dependent variable.', frm='added')
tq(Q1, 1, 'Which combination of SI base units equals one newton?',
   ['kg·m/s²', 'kg·m/s', 'kg·m²/s²', 'kg/s²'],
   'Start from F = ma.',
   ['F = ma, so a newton is a kilogram times an acceleration.', 'Acceleration is in m/s².', 'So 1 N = 1 kg·m/s².'],
   '**1 N = 1 kg·m/s², straight from F = ma.** kg·m/s is momentum, kg·m²/s² is a joule (force × distance), and kg/s² has lost the meter.',
   'Build a derived unit from its defining equation.')
v3 = 70 / 34; s3a = 170 / 34; s3b = 120 / 34
assert fm(v3, 1) == '2.1' and fm(s3a, 1) == '5.0' and fm(s3b, 1) == '3.5'
tq(Q1, 2, 'A runner jogs 120 m east, then turns and jogs 50 m west. The whole run takes 34 s. What is her average velocity?',
   ['2.1 m/s east', '5.0 m/s east', '3.5 m/s east', '2.1 m/s west'],
   'Velocity uses displacement, not distance.',
   ['Displacement = 120 m east − 50 m west = 70 m east.', 'Average velocity = 70 m ÷ 34 s ≈ 2.1 m/s.', 'She ends up east of the start, so the direction is east.'],
   '**2.1 m/s east: 70 m of displacement in 34 s.** 5.0 m/s uses the 170 m distance (that is average speed), 3.5 m/s ignores the trip back, and "west" has the direction backwards.',
   'Distance → speed. Displacement → velocity.')
tq(Q1, 2, 'A cart moves in the negative direction and its speed is increasing. What is the sign of its acceleration?',
   ['Negative', 'Positive', 'Zero', 'It cannot be known without numbers'],
   'Speeding up means the acceleration points the same way as the velocity.',
   ['The velocity is negative.', 'Speeding up means acceleration and velocity point the same way.', 'So the acceleration is negative too.'],
   '**Negative: speeding up means the acceleration has the same sign as the velocity.** "Positive because it is speeding up" is the common slip. A negative acceleration only means "slowing down" when the velocity is positive.',
   'Same signs: speeding up. Opposite signs: slowing down.')
tq(Q1, 2, 'A sled starts at 3.0 m/s, accelerates at 0.80 m/s² and slides 25 m. Which equation finds its final speed in one step?',
   ['v_f² = v_i² + 2aΔx', 'v_f = v_i + at', 'Δx = v_i t + ½at²', 'a = Δv / Δt'],
   'Which quantity is never mentioned?',
   ['Given: v_i, a and Δx. Wanted: v_f.', 'The time t is never mentioned.', 'The equation without t is v_f² = v_i² + 2aΔx.'],
   '**v_f² = v_i² + 2aΔx is the only one without time.** Each of the others needs t, which the problem never gives.',
   'Cross out the missing quantity, then pick the equation that does not use it.')
v6 = math.sqrt(2.0**2 + 2 * 1.5 * 18)
nq(Q1, 2, 'A skateboarder moving at 2.0 m/s accelerates at 1.5 m/s² over 18 m. What is her final speed?',
   [v6, math.sqrt(2 * 1.5 * 18), 2.0**2 + 2 * 1.5 * 18, math.sqrt(2.0**2 + 1.5 * 18)], 1, 'm/s',
   'No time is given: use v_f² = v_i² + 2aΔx.',
   ['v_f² = (2.0)² + 2(1.5)(18) = 4 + 54 = 58', 'v_f = √58', 'v_f ≈ 7.6 m/s'],
   '**About 7.6 m/s.** 7.3 m/s forgets her starting speed, 58.0 forgets the square root, and 5.6 m/s drops the 2 in 2aΔx.',
   'Square root last: the equation gives v_f², not v_f.')
assert fm(v6, 1) == '7.6'
PT1 = [(0, 2), (4, 14), (8, 14), (12, 0)]
nq(Q1, 2, 'Using the position–time graph shown, what is the object\'s velocity from 0 s to 4 s?',
   [(14 - 2) / 4, 14 / 4, 14 - 2, 4 / 12], [1, 1, 1, 2], 'm/s',
   'Slope = change in position ÷ change in time.',
   ['At 0 s the position is 2 m; at 4 s it is 14 m.', 'Δx = 14 − 2 = 12 m over Δt = 4 s.', 'v = 12 ÷ 4 = 3.0 m/s.'],
   '**3.0 m/s, the slope.** 3.5 m/s divides the final position by the time (it forgets the 2 m start), 12.0 is just the rise, and 0.33 is run over rise.',
   'Slope uses the CHANGE in position, not the position.', graph=line(PT1, gx=2, gy=2))
tq(Q1, 2, 'During which interval on the position–time graph shown is the object moving in the negative direction?',
   ['8 s to 12 s', '0 s to 4 s', '4 s to 8 s', 'It never moves in the negative direction'],
   'Look for the segment that slopes downward.',
   ['0–4 s slopes up: positive direction.', '4–8 s is flat: at rest.', '8–12 s slopes down: negative direction.'],
   '**8 s to 12 s, where the line slopes down.** Position is falling back toward zero, so the velocity is negative. The flat 4–8 s stretch is rest, not reverse.',
   'A downward slope on a position graph means negative velocity.', graph=line(PT1, gx=2, gy=2))
VT1 = [(0, 0), (4, 12), (10, 12), (14, 0)]
d9 = area(VT1, 0, 14); assert close(d9, 120)
nq(Q1, 3, 'What is the object\'s displacement from 0 s to 14 s on the velocity–time graph shown?',
   [d9, 12 * 14, 12 * 6, area(VT1, 0, 10)], 0, 'm',
   'Displacement is the area under the line: two triangles and a rectangle.',
   ['0–4 s: triangle ½ × 4 × 12 = 24 m.', '4–10 s: rectangle 6 × 12 = 72 m.', '10–14 s: triangle ½ × 4 × 12 = 24 m.', 'Total: 24 + 72 + 24 = 120 m.'],
   '**120 m.** 168 m treats the whole thing as one rectangle, 72 m keeps only the rectangle, and 96 m forgets the last triangle.',
   'Area under v–t = displacement. Break it into simple shapes.', graph=line(VT1, yl='Velocity (m/s)', gx=2, gy=2))
nq(Q1, 2, 'What is the object\'s acceleration from 10 s to 14 s on the velocity–time graph shown?',
   [(0 - 12) / 4, 12 / 4, -4 / 12, 12], [1, 1, 2, 1], 'm/s²',
   'Slope of v–t = acceleration. Watch the sign.',
   ['At 10 s, v = 12 m/s; at 14 s, v = 0 m/s.', 'Δv = 0 − 12 = −12 m/s over 4 s.', 'a = −12 ÷ 4 = −3.0 m/s².'],
   '**−3.0 m/s²: the line slopes down, so it is slowing.** +3.0 loses the sign, −0.33 is run over rise, and 12 is a velocity read off the graph, not a slope.',
   'Down-sloping v–t line: negative acceleration.', graph=line(VT1, yl='Velocity (m/s)', gx=2, gy=2))
tq(Q1, 1, 'What are the units of the slope of a velocity–time graph whose axes are in m/s and s?',
   ['m/s²', 'm/s', 'm', 'm·s'],
   'Slope = y-units ÷ x-units.',
   ['y-axis: m/s. x-axis: s.', '(m/s) ÷ s = m/s².', 'That is the unit of acceleration.'],
   '**m/s², the unit of acceleration.** Multiplying instead (m/s × s = m) gives the unit of the AREA, which is displacement.',
   'Slope divides the units; area multiplies them.')
h12 = 6.0 * S(22)
nq(Q1, 2, 'A ramp is 6.0 m long and makes a 22° angle with the floor. How high is the top of the ramp above the floor?',
   [h12, 6.0 * C_(22), 6.0 * T_(22), 6.0 / S(22)], 1, 'm',
   'The ramp is the hypotenuse; the height is opposite the angle.',
   ['Opposite = hypotenuse × sin θ.', 'h = 6.0 × sin 22°', 'h ≈ 2.2 m'],
   '**About 2.2 m, using sine.** 5.6 m uses cosine (that is the ramp\'s floor length), 2.4 m uses tangent, and 16.0 m divides by the sine.',
   'SOH: sine links the opposite side and the hypotenuse.')
assert fm(h12, 1) == '2.2'
r13 = math.hypot(9, 12); assert close(r13, 15)
nq(Q1, 2, 'A hiker walks 9 km north and then 12 km east. What is the magnitude of her displacement?',
   [r13, 21, 3, (9 + 12) / 2], [0, 0, 0, 1], 'km',
   'The two legs are perpendicular: use the Pythagorean theorem.',
   ['The legs meet at a right angle.', 'R² = 9² + 12² = 81 + 144 = 225', 'R = √225 = 15 km'],
   '**15 km.** 21 km adds the legs (that is the distance walked), 3 km subtracts them, and 10.5 km averages them.',
   'Perpendicular vectors add by Pythagoras, never by plain addition.',
   graph={'w': [0, 14, 0, 11], 'gx': 2, 'gy': 2, 'square': True, 'xl': 'East (km)', 'yl': 'North (km)',
          'series': [{'type': 'pts', 'pts': [[0, 0], [0, 9], [12, 9]]}, {'type': 'pts', 'pts': [[0, 0], [12, 9]]}],
          'pts': [{'x': 0, 'y': 9, 'label': 'turn', 'pos': 'ne'}, {'x': 12, 'y': 9, 'label': 'end', 'pos': 'se'}]})
a14 = math.degrees(math.atan(8 / 5))
assert fm(a14, 0) == '58' and fm(math.degrees(math.atan(5 / 8)), 0) == '32' and fm(math.degrees(math.acos(5 / 8)), 0) == '51'
tq(Q1, 3, 'A drone flies with components of 5.0 m/s east and 8.0 m/s north. What is the direction of its velocity?',
   ['58° north of east', '32° north of east', '51° north of east', '58° south of east'],
   'tan θ = opposite ÷ adjacent, measured from the east axis.',
   ['Measured from east, the north component is opposite the angle.', 'tan θ = 8.0 ÷ 5.0 = 1.6', 'θ = tan⁻¹(1.6) ≈ 58° north of east.'],
   '**58° north of east.** 32° puts the east component on top (it is the angle from north), 51° uses cos⁻¹(5/8) as if 8 were the hypotenuse, and "south" points the wrong way.',
   'Name the axis you measured from, or the angle means nothing.')
t15 = math.sqrt(2 * 1.8 / G); r15 = 3.5 * t15
nq(Q1, 2, 'A marble rolls off a 1.8 m high shelf at 3.5 m/s. How far from the foot of the shelf does it land? (Ignore air resistance.)',
   [r15, 3.5 * (2 * 1.8 / G), 3.5 / t15, 3.5 * 1.8], 1, 'm',
   'Find the fall time from the height first.',
   ['It leaves horizontally, so vertically it starts from rest.', '1.8 = ½(9.8)t², so t = √(3.6 ÷ 9.8) ≈ 0.61 s.', 'Range = 3.5 m/s × 0.61 s ≈ 2.1 m.'],
   '**About 2.1 m.** 1.3 m forgets the square root on the time, 5.8 m divides the speed by the time, and 6.3 m multiplies the speed by the height.',
   'Vertical gives the time; horizontal uses it.')
assert fm(r15, 1) == '2.1'
vx16 = 18 * C_(40)
tq(Q1, 2, 'A soccer ball is kicked at 18 m/s, 40° above the horizontal. Ignoring air resistance, what is its velocity at the very top of its path?',
   ['%s m/s, horizontal' % fm(vx16, 1), '0 m/s', '18.0 m/s, horizontal', '%s m/s, horizontal' % fm(18 * S(40), 1)],
   'At the top only the vertical part is zero.',
   ['At the peak the vertical velocity is 0.', 'The horizontal velocity never changes: 18 cos 40°.', '18 × cos 40° ≈ 13.8 m/s, pointing horizontally.'],
   '**%s m/s, horizontal.** "0 m/s" forgets that the ball is still moving sideways, 18.0 m/s ignores the angle, and %s m/s uses sine (the vertical part, which is the part that is zero).' % (fm(vx16, 1), fm(18 * S(40), 1)),
   'At the peak: v_y = 0, v_x unchanged.')
assert fm(vx16, 1) == '13.8'
t17 = 2 * 26 * S(50) / G; assert fm(t17, 2) == '4.06'
r17 = 26 * C_(50) * 4.06
nq(Q1, 3, 'A ball is launched at 26 m/s, 50° above the horizontal, and lands at launch height 4.06 s later. How far away does it land?',
   [r17, 26 * 4.06, 26 * S(50) * 4.06, 26 * C_(50) * 4.06 / 2], 1, 'm',
   'Range = horizontal velocity × time in the air.',
   ['v_x = 26 cos 50° ≈ 16.7 m/s.', 'It keeps that horizontal speed for the whole 4.06 s.', 'Range ≈ 16.7 × 4.06 ≈ 67.9 m.'],
   '**About 67.9 m.** 105.6 m uses the full 26 m/s as if it were horizontal, 80.9 m uses the vertical component, and 33.9 m uses only the time to the top.',
   'Only v_x carries the ball sideways, and it carries it for the whole flight.')
assert fm(r17, 1) == '67.9'
f18 = 0.35 * 20 * G
nq(Q1, 2, 'A worker pushes a 20 kg crate across a floor at constant speed. The coefficient of kinetic friction is 0.35. How large is the friction force?',
   [f18, 0.35 * 20, 20 * G, 20 * G / 0.35], 1, 'N',
   'Ff = μFn, and on a level floor Fn equals the weight.',
   ['Fn = mg = 20 × 9.8 = 196 N.', 'Ff = μFn = 0.35 × 196', 'Ff = 68.6 N.'],
   '**68.6 N.** 7.0 N multiplies μ by the mass instead of the normal force, 196.0 N is the weight, and 560.0 N divides by μ.',
   'Friction uses the normal force in newtons, never the mass.')
k19 = 3.6 / 0.08; assert close(k19, 45)
nq(Q1, 2, 'A spring is stretched by hanging weights. Using the data in the table, what is its spring constant?',
   [k19, 3.6 / 8, 2 / 0.9, 0.02 / 0.9], [0, 2, 1, 3], 'N/m',
   'k = F ÷ x, with x in meters.',
   ['Take one row: 3.6 N at 8 cm.', '8 cm = 0.08 m.', 'k = 3.6 ÷ 0.08 = 45 N/m (every row gives the same).'],
   '**45 N/m.** 0.45 N/m leaves the stretch in centimeters, and 2.2 and 0.022 divide stretch by force (upside down).',
   'Convert centimeters to meters before dividing.',
   graph={'table': {'title': 'Spring stretch data', 'head': ['Stretch (cm)', 'Force (N)'],
                    'rows': [['2', '0.9'], ['4', '1.8'], ['6', '2.7'], ['8', '3.6']]}})
assert fm(k19, 0) == '45'
tq(Q1, 3, 'Two moons attract each other with a gravitational force F. If the mass of one moon doubled and the distance between them tripled, what would the force become?',
   ['2F/9', '2F/3', '6F', 'F/9'],
   'Mass multiplies the force; distance divides it SQUARED.',
   ['Doubling one mass doubles F: × 2.', 'Tripling the distance divides F by 3² = 9.', 'New force = 2F ÷ 9 = 2F/9.'],
   '**2F/9.** 2F/3 forgets to square the distance, 6F multiplies by the distance, and F/9 forgets the doubled mass.',
   'Inverse SQUARE: 3 times the distance is one ninth the force.')
tq(Q1, 1, 'A hockey puck slides across smooth ice at a constant velocity. Ignoring friction, what is the net force on the puck?',
   ['Zero, so its velocity stays the same', 'A forward force equal to its motion', 'A small forward force that slowly runs out', 'Its weight, pushing it forward'],
   'Constant velocity means no change in motion.',
   ['Its velocity is not changing.', 'By Newton\'s first law, an unchanged velocity needs no net force.', 'So the net force is zero.'],
   '**Zero.** Nothing is needed to keep it moving; a force would change its velocity. The "forward force" answers are the old idea that motion needs a push.',
   'Motion does not need a force. A CHANGE in motion does.')
a23 = 90 / 45
nq(Q1, 3, 'A 45 kg skater pushes a 60 kg skater with a 90 N force on frictionless ice. What is the acceleration of the 45 kg skater?',
   [a23, 90 / 60, 0, 90 / 105], [1, 1, 0, 2], 'm/s²',
   'By the third law, she feels 90 N pushing back on her.',
   ['Third law: the 60 kg skater pushes back on her with 90 N.', 'a = F ÷ m = 90 ÷ 45.', 'a = 2.0 m/s² (backward).'],
   '**2.0 m/s².** 1.5 m/s² is the other skater\'s acceleration, 0 forgets that the pusher is pushed back, and 0.86 divides by both masses.',
   'Equal forces, but the lighter skater accelerates more.')
a24 = (120 - 45) / 30
nq(Q1, 2, 'A 30 kg sled is pulled forward with 120 N while friction acts backward with 45 N. What is its acceleration?',
   [a24, 120 / 30, (120 + 45) / 30, 120 - 45], 1, 'm/s²',
   'Net force first, then a = F_net ÷ m.',
   ['F_net = 120 − 45 = 75 N forward.', 'a = 75 ÷ 30', 'a = 2.5 m/s²'],
   '**2.5 m/s².** 4.0 ignores friction, 5.5 adds the forces, and 75.0 is the net force, not the acceleration.',
   'Opposite forces subtract.')
a25 = math.hypot(40, 30) / 10
nq(Q1, 3, 'Two forces act on a 10 kg cart, as listed in the table. What is the magnitude of its acceleration?',
   [a25, 70 / 10, 10 / 10, math.hypot(40, 30)], 1, 'm/s²',
   'Add the components, combine with Pythagoras, then divide by the mass.',
   ['Net x = 40 N, net y = 30 N.', 'F_net = √(40² + 30²) = 50 N.', 'a = 50 ÷ 10 = 5.0 m/s².'],
   '**5.0 m/s².** 7.0 adds the forces as if they pointed the same way, 1.0 subtracts them, and 50.0 is the net force.',
   'Perpendicular forces: Pythagoras, then F = ma.',
   graph={'table': {'title': 'Forces on the cart', 'head': ['Force', 'x (east)', 'y (north)'],
                    'rows': [['F₁', '40 N', '0 N'], ['F₂', '0 N', '30 N'], ['Net', '?', '?']], 'rowHead': True}})
oq(Q1, 1, 'Put the steps of an experiment in order.',
   ['Write a testable hypothesis', 'Identify the variables and plan several trials',
    'Collect and record the data', 'Graph the data and draw a conclusion'],
   'You cannot plan trials before you know what you are testing.',
   ['The hypothesis says what is being tested.', 'The plan names the variables and the number of trials.', 'Then data, then a graph and a conclusion.'],
   '**Hypothesis, plan, data, conclusion.** The conclusion judges the hypothesis, so it must come last.',
   'Every step needs the one before it.', )

# =============================================================================
# PRACTICE TEST 2
# =============================================================================
C2, Q2 = [], []
cd(C2, 'SOH CAH TOA',
   '**sin θ = opposite ÷ hypotenuse; cos θ = adjacent ÷ hypotenuse; tan θ = opposite ÷ adjacent.**\n'
   '• Pick the one that links the side you know and the side you want.',
   eq='sin θ = opp/hyp   cos θ = adj/hyp   tan θ = opp/adj', hint='Some Old Hippie Caught Another Hippie Tripping On Acid.')
cd(C2, 'Naming the sides',
   '**The hypotenuse is opposite the right angle; the opposite side faces θ; the adjacent side touches θ.**\n'
   '• Opposite and adjacent swap if you switch to the other acute angle.')
cd(C2, 'Calculator check',
   '**Your calculator must be in degrees: cos 60° should give 0.5.**\n'
   '• A radian-mode answer looks like a real number, which is why it is easy to miss.')
cd(C2, 'Vectors and scalars',
   '**A vector has a size and a direction; a scalar has only a size.**\n'
   '• Vectors: displacement, velocity, acceleration, force.\n• Scalars: distance, speed, time, mass.')
cd(C2, 'Components',
   '**A component is the part of a vector along one direction.**\n'
   '• x = A cos θ and y = A sin θ, when θ is measured from the x-axis.',
   eq='A_x = A cos θ   A_y = A sin θ',
   graph={'w': [0, 10, 0, 7], 'gx': 2, 'gy': 1, 'square': True, 'xl': 'x', 'yl': 'y',
          'series': [{'type': 'pts', 'pts': [[0, 0], [8, 6]]}, {'type': 'pts', 'pts': [[0, 0], [8, 0], [8, 6]]}],
          'pts': [{'x': 8, 'y': 6, 'label': 'A'}, {'x': 4, 'y': 0, 'label': 'A_x', 'pos': 'se'}]})
cd(C2, 'Resultant from components',
   '**Magnitude = √(x² + y²); direction = tan⁻¹(y ÷ x), measured from the x-axis.**\n'
   '• Always say which axis the angle is measured from.',
   eq='R = √(R_x² + R_y²)   θ = tan⁻¹(R_y / R_x)')
cd(C2, 'Independent components',
   '**Horizontal and vertical motions happen at the same time but do not affect each other.**\n'
   '• A sideways push does not change how fast something falls.')
cd(C2, 'Ideal projectile motion',
   '**After launch, only gravity acts (no air resistance), so the path is a parabola.**\n'
   '• Horizontal: constant velocity, no acceleration.\n• Vertical: acceleration 9.8 m/s² downward the whole time.',
   graph={'w': [0, 40, 0, 12], 'gx': 5, 'gy': 2, 'xl': 'Horizontal distance (m)', 'yl': 'Height (m)',
          'series': [{'type': 'parabola', 'a': -0.04, 'h': 20, 'k': 10, 'dom': [4.19, 35.81]}]})
cd(C2, 'At the top of the path',
   '**At the peak the vertical velocity is zero, but the horizontal velocity is unchanged.**\n'
   '• The acceleration at the top is still 9.8 m/s² downward, not zero.')
cd(C2, 'Symmetric flight',
   '**Landing at launch height: time up equals time down, and it lands at the launch speed, angled below the horizontal.**\n'
   '• Time to the top is half the time in the air.')
cd(C2, 'Horizontal launch recipe',
   '**Use the height to find the time, then use the time for the range.**\n'
   '• Δy = ½gt² (it starts with zero vertical velocity)\n• range = v_x t\n• landing speed = √(v_x² + v_y²), with v_y = gt',
   eq='Δy = ½gt²   ·   Δx = v_x t')
cd(C2, 'Angled launch recipe',
   '**Split the launch velocity first: v_x = v cos θ, v_y = v sin θ.**\n'
   '• time in air = 2v_y ÷ g\n• maximum height = v_y² ÷ 2g\n• range = v_x × time in air',
   eq='t = 2v sin θ / g   ·   h = (v sin θ)² / 2g   ·   R = v cos θ · t')

tq(Q2, 2, 'A student times a ball dropped from a balcony once with a stopwatch. Which change would most improve the reliability of her result?',
   ['Repeat the drop several times and average the times', 'Use a heavier ball', 'Drop it from a lower balcony', 'Write the single time to more decimal places'],
   'Reliability means one odd run cannot decide the answer.',
   ['A single stopwatch time includes her reaction time.', 'Repeating and averaging lets errors in different directions cancel.', 'More decimal places on one time does not make it more trustworthy.'],
   '**Repeat and average.** A heavier ball or a lower balcony changes the experiment rather than the reliability, and more decimal places on one reading only pretends to be precise.',
   'More trials, then average.', frm='added')
tq(Q2, 1, 'Which of these is an SI base (fundamental) unit?',
   ['kilogram', 'newton', 'joule', 'watt'],
   'Base units are not built from other units.',
   ['A newton is kg·m/s².', 'A joule is kg·m²/s², a watt is kg·m²/s³.', 'The kilogram stands alone.'],
   '**The kilogram.** Newtons, joules and watts are derived units: each is built from kilograms, meters and seconds.',
   'If it can be written in kg, m and s, it is derived.')
tq(Q2, 1, 'Which of these is a velocity?',
   ['25 m/s north', '25 m/s', '25 m north', '25 m/s²'],
   'A velocity is a speed with a direction.',
   ['Velocity has units of m/s.', 'It is a vector, so it needs a direction.', 'Only one option has both.'],
   '**25 m/s north.** "25 m/s" is a speed with no direction, "25 m north" is a displacement, and m/s² is an acceleration.',
   'Speed + direction = velocity.')
tq(Q2, 2, 'The table shows the positions of four objects, measured once a second. Which object moves at constant velocity?',
   ['Object A', 'Object B', 'Object C', 'Object D'],
   'Constant velocity means the same change in position every second.',
   ['A gains 3 m every second.', 'B gains 1, 3, 5, 7 m: speeding up.', 'C gains less and less: slowing. D stops and starts.'],
   '**Object A: it moves 3 m every second.** B is speeding up, C is slowing down, and D keeps stopping, so none of those has a constant velocity.',
   'Check the CHANGE between columns, not the positions themselves.',
   graph={'table': {'title': 'Position (m) at each time', 'head': ['Object', '0 s', '1 s', '2 s', '3 s', '4 s'],
                    'rows': [['A', '0', '3', '6', '9', '12'], ['B', '0', '1', '4', '9', '16'],
                             ['C', '0', '4', '6', '7', '7.5'], ['D', '0', '2', '2', '6', '6']], 'rowHead': True}})
t5 = (22 - 6) / 2.5
nq(Q2, 2, 'A bus slows from 22 m/s to 6 m/s, slowing at a steady 2.5 m/s². How long does this take?',
   [t5, (22 + 6) / 2.5, 16 * 2.5, 22 / 2.5], 1, 's',
   'Rearrange v_f = v_i + at for t.',
   ['a = −2.5 m/s² because it is slowing.', 't = (v_f − v_i) ÷ a = (6 − 22) ÷ (−2.5)', 't = 6.4 s'],
   '**6.4 s.** 11.2 s adds the speeds, 40.0 multiplies instead of dividing, and 8.8 s is the time to stop completely from 22 m/s.',
   'Rearrange first, then substitute.')
d6 = 0.5 * G * 2.4**2
nq(Q2, 2, 'A stone is dropped from rest off a bridge and hits the water 2.4 s later. How high is the bridge? (Ignore air resistance.)',
   [d6, G * 2.4, G * 2.4**2, 0.5 * G * 2.4], 1, 'm',
   'From rest: Δy = ½gt².',
   ['v_i = 0, a = 9.8 m/s², t = 2.4 s.', 'Δy = ½(9.8)(2.4)²', 'Δy ≈ 28.2 m'],
   '**About 28.2 m.** 23.5 is the landing SPEED in m/s, 56.4 m forgets the ½, and 11.8 m forgets to square the time.',
   'Square the time before you halve.')
assert fm(d6, 1) == '28.2'
tq(Q2, 2, 'Which description matches the velocity–time graph shown?',
   ['It moves forward at a steady 8 m/s, then slows to a stop', 'It stands still, then moves backward',
    'It speeds up, then stops suddenly', 'It moves forward, then turns and moves backward'],
   'This is a VELOCITY graph: a flat line means constant velocity, not rest.',
   ['0–6 s: v stays at 8 m/s, steady motion forward.', '6–10 s: v falls to 0, slowing down.', 'v never goes below zero, so it never reverses.'],
   '**Forward at a steady 8 m/s, then slowing to a stop.** "Stands still, then backward" reads it as a position graph, and "turns around" would need the line to cross below zero.',
   'Before you read a motion graph, read its y-axis.',
   graph=line([(0, 8), (6, 8), (10, 0)], yl='Velocity (m/s)', w=[0, 10, 0, 10], gx=2, gy=2))
VT2 = [(0, 5), (4, 5), (4, -3), (8, -3)]
d8 = area(VT2, 0, 8); assert close(d8, 8)
nq(Q2, 3, 'Using the velocity–time graph shown, what is the object\'s displacement from 0 s to 8 s?',
   [d8, 5 * 4 + 3 * 4, 5 * 4, -3 * 4], 0, 'm',
   'Area below the time axis counts as negative.',
   ['0–4 s: 5 × 4 = +20 m.', '4–8 s: −3 × 4 = −12 m.', 'Displacement = 20 − 12 = 8 m.'],
   '**8 m.** 32 m adds both areas as positive (that is the distance traveled), 20 m stops at 4 s, and −12 m keeps only the backward part.',
   'Above the axis: forward. Below: backward. Add with signs.',
   graph=line(VT2, yl='Velocity (m/s)', w=[0, 8, -4, 6], gx=1, gy=2))
dv9 = 2 * 5
nq(Q2, 3, 'An acceleration–time graph shows 2 m/s² from 0 s to 5 s and 0 m/s² from 5 s to 8 s. What is the change in velocity from 0 s to 8 s?',
   [dv9, 2 * 8, 0.5 * 2 * 25, 2 / 5], 1, 'm/s',
   'Area under an a–t graph is the change in velocity.',
   ['0–5 s: 2 × 5 = 10 m/s.', '5–8 s: 0 × 3 = 0 m/s.', 'Total change: 10 m/s.'],
   '**10.0 m/s.** 16.0 keeps the 2 m/s² running all 8 s, 25.0 is a displacement formula, and 0.4 divides instead of multiplying.',
   'a–t area: (m/s²) × s = m/s.',
   graph=line([(0, 2), (5, 2), (5, 0), (8, 0)], yl='Acceleration (m/s²)', w=[0, 8, 0, 3], gx=1, gy=1))
L10 = 4.5 / S(70)
nq(Q2, 2, 'A ladder leans against a wall and reaches 4.5 m up it. The ladder makes a 70° angle with the ground. How long is the ladder?',
   [L10, 4.5 * S(70), 4.5 / C_(70), 4.5 * T_(70)], 1, 'm',
   'The wall height is opposite the 70° angle; the ladder is the hypotenuse.',
   ['sin 70° = 4.5 ÷ L', 'L = 4.5 ÷ sin 70°', 'L ≈ 4.8 m'],
   '**About 4.8 m.** 4.2 m multiplies by sin 70° (the unknown is on the bottom, so divide), 13.2 m uses cosine, and 12.4 m uses tangent.',
   'Unknown in the denominator: divide.')
assert fm(L10, 1) == '4.8'
vx11 = 240 * C_(28)
nq(Q2, 2, 'A plane flies at 240 km/h on a heading 28° north of east. What is the east component of its velocity?',
   [vx11, 240 * S(28), 240, 240 / C_(28)], 0, 'km/h',
   'The east component is adjacent to the 28° angle.',
   ['Adjacent = hypotenuse × cos θ.', 'v_east = 240 × cos 28°', 'v_east ≈ 212 km/h'],
   '**About 212 km/h.** 113 km/h is the north component (sine), 240 km/h is the whole speed, and 272 km/h divides by the cosine.',
   'Angle measured from east: cosine gives east.')
tq(Q2, 2, 'A boat heads straight across a river at 4 m/s while the current carries it downstream at 3 m/s. How does the current affect the time it takes to cross?',
   ['It does not change the crossing time', 'It makes the crossing take longer', 'It makes the crossing quicker', 'It stops the boat from reaching the other side'],
   'Across and downstream are perpendicular directions.',
   ['The crossing time depends only on the across speed and the river width.', 'The current is perpendicular to that direction.', 'Perpendicular components are independent.'],
   '**No change.** The current moves the boat downstream (it lands farther down the bank), but it does nothing to its speed across.',
   'Perpendicular motions do not affect each other.')
vy13 = G * 1.5; v13 = math.hypot(9.0, vy13)
nq(Q2, 3, 'A ball is thrown horizontally off a cliff at 9.0 m/s and is in the air for 1.5 s. How fast is it moving just before it lands? (Ignore air resistance.)',
   [v13, 9.0 + vy13, vy13, 9.0], 1, 'm/s',
   'Find the vertical velocity, then combine with Pythagoras.',
   ['v_x stays 9.0 m/s.', 'v_y = gt = 9.8 × 1.5 = 14.7 m/s downward.', 'v = √(9.0² + 14.7²) ≈ 17.2 m/s.'],
   '**About 17.2 m/s.** 23.7 adds the components as if they were in line, 14.7 is only the vertical part, and 9.0 assumes it never sped up.',
   'Perpendicular components combine by Pythagoras.')
assert fm(v13, 1) == '17.2'
tq(Q2, 1, 'A ball is thrown upward at an angle. Ignoring air resistance, what is its acceleration at the highest point?',
   ['9.8 m/s² downward', 'Zero', '9.8 m/s² upward', '9.8 m/s² horizontally'],
   'Gravity does not switch off at the top.',
   ['Only gravity acts during the flight.', 'Gravity points down, with g = 9.8 m/s².', 'That stays true at the top, where only v_y is zero.'],
   '**9.8 m/s² downward.** "Zero" mixes up velocity and acceleration: the vertical VELOCITY is zero at the top, but it is still changing.',
   'Zero velocity is not zero acceleration.')
vy15 = 30 * S(55); h15 = vy15**2 / (2 * G)
nq(Q2, 3, 'A ball is launched at 30 m/s, 55° above the horizontal, and lands at launch height. What is its maximum height above the launch point?',
   [h15, 30**2 / (2 * G), (30 * C_(55))**2 / (2 * G), vy15**2 / G], 1, 'm',
   'Only the vertical component decides the height.',
   ['v_y = 30 sin 55° ≈ 24.6 m/s.', 'At the top v_y = 0, so h = v_y² ÷ 2g.', 'h = 24.6² ÷ 19.6 ≈ 30.8 m.'],
   '**About 30.8 m.** 45.9 m uses the full 30 m/s, 15.1 m uses the horizontal component, and 61.6 m drops the 2 in 2g.',
   'Height comes from v_y alone.')
assert fm(h15, 1) == '30.8'
oq(Q2, 2, 'A ball rolls off a table. Put the steps for finding how far from the table it lands in order.',
   ['Note that it starts with zero vertical velocity and falls the table\'s height',
    'Solve Δy = ½gt² for the time in the air', 'Use that same time for the horizontal motion',
    'Multiply the horizontal speed by the time to get the range'],
   'The time links the two directions, so it must be found first.',
   ['Vertical facts first: v_y starts at 0, Δy is the height.', 'The vertical equation gives the time.', 'The time is shared, so the horizontal distance is v_x times it.'],
   '**Vertical facts, time, share the time, range.** The range needs the time, and only the vertical motion can give it.',
   'Time is the bridge between vertical and horizontal.')
N17 = 6 * G + 15.5
nq(Q2, 2, 'A 6.0 kg box sits on a table while a hand presses straight down on it with 15.5 N. What is the normal force from the table?',
   [N17, 6 * G, 6 * G - 15.5, 15.5], 1, 'N',
   'The table must hold up the weight AND the push.',
   ['Weight = 6.0 × 9.8 = 58.8 N down.', 'Push = 15.5 N down.', 'At rest: Fn = 58.8 + 15.5 = 74.3 N up.'],
   '**74.3 N.** 58.8 N ignores the hand, 43.3 N subtracts the push as if it were upward, and 15.5 N is only the push.',
   'The normal force balances everything pressing the box down.')
T18 = 2.5 * G
nq(Q2, 1, 'A 2.5 kg lamp hangs at rest from a single chain. What is the tension in the chain?',
   [T18, 2.5, T18 / 2, 2.5 / G], [1, 1, 1, 2], 'N',
   'At rest, the tension balances the weight.',
   ['Weight = mg = 2.5 × 9.8.', 'Weight = 24.5 N down.', 'The lamp is in equilibrium, so T = 24.5 N up.'],
   '**24.5 N.** 2.5 N uses the mass as a force, 12.3 N halves it as if two chains shared it, and 0.26 N divides by g.',
   'Hanging still: tension = weight.')
g19 = 55.5 / 15; assert close(g19, 3.7)
nq(Q2, 2, 'A 15 kg rock weighs 55.5 N on another world. What is the gravitational field strength there?',
   [g19, 15 * 55.5, 15 / 55.5, G], [1, 1, 2, 1], 'N/kg',
   'g = weight ÷ mass.',
   ['Fg = mg, so g = Fg ÷ m.', 'g = 55.5 ÷ 15', 'g = 3.7 N/kg (the same as 3.7 m/s²)'],
   '**3.7 N/kg.** 832.5 multiplies, 0.27 divides the wrong way, and 9.8 is Earth\'s value, which does not apply there.',
   'Field strength = force per kilogram.')
tq(Q2, 3, 'A 2 kg rock and a 10 kg rock are dropped together with no air resistance. Why do they hit the ground at the same time?',
   ['More pull on the heavier rock, but matching extra inertia',
    'Gravity pulls on both rocks with exactly the same force',
    'Mass has no effect at all on the pull of gravity',
    'The heavier rock falls faster, though only very slightly'],
   'Think about force ÷ mass for each rock.',
   ['The 10 kg rock feels five times the force (Fg = mg).', 'It also has five times the mass to accelerate.', 'Force ÷ mass = 9.8 m/s² for both.'],
   '**More pull, but exactly as much more inertia.** The forces are NOT equal (98 N against 19.6 N), and mass does affect the pull; it just cancels when you divide by mass to get the acceleration.',
   'a = F ÷ m: both grow together, so a stays at g.')
tq(Q2, 2, 'Which has more inertia: a 1,200 kg car parked at the curb, or a 60 kg cyclist riding at 10 m/s?',
   ['The car, because it has more mass', 'The cyclist, because she is moving', 'They have the same inertia', 'Neither: inertia only exists when an object is moving'],
   'Inertia depends on one thing only.',
   ['Inertia is resistance to a change in motion.', 'It is measured by mass, not speed.', '1,200 kg is far more than 60 kg.'],
   '**The car.** Inertia is mass, so it does not matter that the car is still. A parked car is much harder to get moving than a cyclist is to stop.',
   'More mass, more inertia. Speed has nothing to do with it.')
tq(Q2, 2, 'A book rests on a table. The Earth pulls the book down with its weight. What is the reaction force to that pull?',
   ['The book pulls the Earth up', 'The table pushes the book up', 'The book pushes down on the table', 'The table pulls the Earth up'],
   'Swap the two objects in "Earth pulls book".',
   ['Action: the Earth pulls the book down.', 'Reaction: swap the objects and reverse the direction.', 'The book pulls the Earth up, with the same size force.'],
   '**The book pulls the Earth up.** The table\'s push on the book is equal and opposite to the weight, but it acts on the SAME object, so it is a balancing force, not a third-law pair.',
   'A third-law pair always acts on two different objects.')
f23 = 2400 - 1500
nq(Q2, 3, 'A car drives at constant velocity. The engine pushes it forward with 2,400 N, air drag pushes back with 1,500 N, and road friction also pushes back. How large is the road friction?',
   [f23, 2400 + 1500, 2400, 0], 0, 'N',
   'Constant velocity: the forces balance.',
   ['Constant velocity → F_net = 0.', 'Forward = backward: 2,400 = 1,500 + friction.', 'Friction = 900 N.'],
   '**900 N.** 3,900 N adds the forces, 2,400 N forgets the drag, and 0 N assumes nothing else pushes back.',
   'Dynamic equilibrium: forward forces = backward forces.')
a24b = 50 * C_(25) / 8
nq(Q2, 3, 'An 8.0 kg cart on a frictionless floor is pulled by a rope with 50 N of tension at 25° above the horizontal. What is its horizontal acceleration?',
   [a24b, 50 / 8, 50 * S(25) / 8, 50 * C_(25)], 1, 'm/s²',
   'Only the horizontal component of the pull accelerates it sideways.',
   ['F_x = 50 cos 25° ≈ 45.3 N.', 'No friction, so F_net = 45.3 N.', 'a = 45.3 ÷ 8.0 ≈ 5.7 m/s².'],
   '**About 5.7 m/s².** 6.3 uses the whole 50 N, 2.6 uses the vertical component, and 45.3 is the horizontal force itself.',
   'Resolve the angled force, then use F = ma along the motion.')
assert fm(a24b, 1) == '5.7'

# =============================================================================
# PRACTICE TEST 3
# =============================================================================
C3, Q3 = [], []
cd(C3, 'Normal force',
   '**The push of a surface, perpendicular to the surface.**\n'
   '• On a level floor at rest with nothing else pressing, Fn = mg.\n• An extra push down raises Fn; an upward pull lowers it.')
cd(C3, 'Tension',
   '**The pull of a string, rope, cable or chain, along its length.**\n'
   '• A mass hanging still from one rope: T = mg.\n• Ropes at an angle balance weight with their vertical components.')
cd(C3, 'Friction',
   '**The force between two surfaces sliding (or trying to slide) past each other, opposing the motion.**\n'
   '• μ has no units.', eq='F_f = μF_n')
cd(C3, "Hooke's law",
   '**A spring pulls back with a force proportional to its stretch, opposite to the stretch.**\n'
   '• k is the slope of a force–extension graph (force on the y-axis).\n• Stretch in meters, not centimeters.',
   eq='F_s = kx', graph=line([(0, 0), (0.1, 3), (0.2, 6)], xl='Extension (m)', yl='Force (N)', w=[0, 0.2, 0, 7], gx=0.05, gy=1))
cd(C3, 'Weight',
   '**Weight is the force of gravity on a mass: Fg = mg.**\n'
   '• Near Earth g = 9.8 m/s² = 9.8 N/kg.\n• Measured in newtons, not kilograms.', eq='F_g = mg')
cd(C3, 'Mass and weight',
   '**Mass is the amount of matter and never changes with location; weight changes with g.**\n'
   '• Mass also measures inertia: resistance to a change in motion.\n• A 60 kg astronaut is 60 kg on Earth, on the Moon and in space.')
cd(C3, 'Gravitational field and force',
   '**The field g is force per kilogram at a place; the force is what acts on a particular mass there.**\n'
   '• g = Fg ÷ m.\n• Field strength and the acceleration of falling are the same number: 9.8 N/kg = 9.8 m/s².')
cd(C3, "Newton's law of universal gravitation",
   '**Every pair of masses attracts, with a force proportional to both masses and to 1 ÷ distance².**\n'
   '• Double a mass → double F. Double the distance → F ÷ 4. Triple it → F ÷ 9.\n• The two objects pull on each other equally.',
   eq='F_G = G m₁m₂ / r²   (G = 6.67 × 10⁻¹¹ N·m²/kg²)')
cd(C3, "Newton's first law",
   '**An object keeps its velocity (including zero) unless an unbalanced force acts on it.**\n'
   '• Motion does not need a force; a change in motion does.\n• Inertia: more mass, more resistance to change.')
cd(C3, 'Net force',
   '**The vector sum of every force on the object.**\n'
   '• Zero net force → constant velocity (or rest).\n• Nonzero net force → acceleration in the direction of the net force.')
cd(C3, 'Static and dynamic equilibrium',
   '**Both mean zero net force: static is at rest, dynamic is moving at constant velocity.**\n'
   '• A crate dragged at steady speed is in dynamic equilibrium.')
cd(C3, "Newton's third law",
   '**Forces come in pairs: equal in size, opposite in direction, at the same time, on DIFFERENT objects.**\n'
   '• Because they act on different objects, they never cancel each other.\n• Equal forces, but the smaller mass gets the larger acceleration (a = F/m).')
cd(C3, "Newton's second law",
   '**Acceleration equals net force divided by mass, in the direction of the net force.**\n'
   '• More net force → more acceleration. More mass → less.', eq='a = F_net / m')
cd(C3, 'System and free body diagram',
   '**Pick ONE object, then draw only the forces acting ON it, as arrows from its center.**\n'
   '• Forces it exerts on other things do not go on its diagram.\n• Label each arrow: Fg, Fn, T, Ff, F_app.')
cd(C3, 'Forces in two dimensions',
   '**Break each angled force into x and y components, add each column, then combine.**\n'
   '• A component table keeps the columns straight.\n• Equilibrium in 2D: the x total AND the y total are both zero.',
   graph={'table': {'head': ['Force', 'x', 'y'], 'rows': [['F₁', 'F₁ cos θ', 'F₁ sin θ'], ['F₂', '…', '…'], ['Net', 'Σx', 'Σy']], 'rowHead': True}})
cd(C3, 'Inclined planes',
   '**Split gravity into a part along the slope (mg sin θ) and a part into the slope (mg cos θ).**\n'
   '• On a frictionless slope a = g sin θ.\n• The normal force equals mg cos θ, less than the weight.',
   eq='F_∥ = mg sin θ   F_⊥ = mg cos θ')

tq(Q3, 1, 'A class is testing a foam-dart launcher. Which of these is a testable hypothesis?',
   ['If the launch angle increases from 15° to 45°, the dart will travel farther',
    'Foam-dart launchers are the most interesting thing to study',
    'The best launcher is the one built most carefully',
    'Darts should always be launched safely'],
   'A hypothesis predicts a measurable result of a change.',
   ['It must name what is changed and what is measured.', 'Opinions and rules cannot be measured.', 'Only one option predicts a measurable result.'],
   '**The launch-angle prediction.** It names the change (angle) and the measurement (distance). "Most interesting" and "best" are opinions, and "launched safely" is a rule.',
   'If … then …, with something you can measure.', frm='added')
tq(Q3, 2, 'Power is work divided by time, and work is force times distance. Which base units equal one watt?',
   ['kg·m²/s³', 'kg·m²/s²', 'kg·m/s²', 'kg·m/s³'],
   'Build it: N, then J, then W.',
   ['N = kg·m/s².', 'J = N·m = kg·m²/s².', 'W = J/s = kg·m²/s³.'],
   '**kg·m²/s³.** kg·m²/s² is a joule (no division by time yet), kg·m/s² is a newton, and kg·m/s³ has lost a meter.',
   'Each step adds one unit: ×m for work, ÷s for power.')
tq(Q3, 2, 'A runner finishes exactly one lap of a 400 m track in 80 s, ending where she started. What is her average velocity for the lap?',
   ['0 m/s', '5.0 m/s', '0.20 m/s', '2.5 m/s'],
   'Velocity uses displacement.',
   ['She ends where she started.', 'Displacement = 0 m.', 'Average velocity = 0 ÷ 80 = 0 m/s.'],
   '**0 m/s.** 5.0 m/s is her average SPEED (400 m ÷ 80 s), 0.20 is time over distance, and 2.5 m/s uses half a lap.',
   'Back where you started: zero displacement, zero average velocity.')
tq(Q3, 3, 'An elevator moves downward and slows down as it arrives at the ground floor. Which way does its acceleration point?',
   ['Up', 'Down', 'There is no acceleration', 'Sideways'],
   'Slowing down means acceleration opposite to the velocity.',
   ['The velocity points down.', 'It is slowing, so the acceleration points the other way.', 'Acceleration points up.'],
   '**Up.** "Down" follows the motion instead of the change in motion, and a slowing elevator is definitely accelerating.',
   'Slowing: acceleration opposite to velocity.')
d5 = 0.5 * 1.2 * 9**2
nq(Q3, 2, 'A cyclist starts from rest and accelerates at 1.2 m/s² for 9.0 s. How far does she travel?',
   [d5, 1.2 * 9**2, 1.2 * 9, 0.5 * 1.2 * 9], 1, 'm',
   'From rest: Δx = ½at².',
   ['v_i = 0, so Δx = ½at².', 'Δx = ½(1.2)(9.0)²', 'Δx = 48.6 m'],
   '**48.6 m.** 97.2 m forgets the ½, 10.8 is her final speed in m/s, and 5.4 m forgets to square the time.',
   'From rest the v_i t term drops out.')
d6b = 24**2 / (2 * 6.0)
nq(Q3, 3, 'A car moving at 24 m/s brakes with a steady deceleration of 6.0 m/s². How far does it travel before stopping?',
   [d6b, 24**2 / 6.0, 24 / 6.0, 24 * 6.0], 1, 'm',
   'No time is given: use v_f² = v_i² + 2aΔx with v_f = 0.',
   ['0 = 24² + 2(−6.0)Δx', 'Δx = 576 ÷ 12', 'Δx = 48.0 m'],
   '**48.0 m.** 96.0 m drops the 2, 4.0 is the stopping TIME in seconds, and 144.0 multiplies speed by deceleration.',
   'Stopping distance: v² ÷ 2a.')
PT3 = [(0, 10), (3, 10), (7, -6), (10, -6)]
tq(Q3, 2, 'Using the position–time graph shown, what is the object\'s displacement from 0 s to 10 s?',
   ['−16 m', '16 m', '−6 m', '4 m'],
   'Displacement = final position − starting position.',
   ['At 0 s it is at +10 m.', 'At 10 s it is at −6 m.', 'Δx = −6 − 10 = −16 m.'],
   '**−16 m.** 16 m drops the direction, −6 m is just the final position, and 4 m subtracts the numbers without their signs.',
   'Final minus initial, signs included.', graph=line(PT3, w=[0, 10, -8, 12], gx=1, gy=2))
assert -6 - 10 == -16
tq(Q3, 3, 'A ball is thrown straight up and caught at the same height. Taking up as positive, what does its velocity–time graph look like?',
   ['A straight line sloping down through zero', 'A V shape touching zero at the top',
    'A flat horizontal line above zero', 'An upside-down V peaking at the top'],
   'The acceleration is the same −9.8 m/s² the whole time.',
   ['Constant acceleration → constant slope → a straight line.', 'The slope is −9.8, so the line slopes down.', 'v is positive going up, zero at the top, negative coming down.'],
   '**A straight line sloping down through zero.** The V shapes plot SPEED, not velocity, and a flat line would mean no acceleration.',
   'Constant acceleration is a straight line on a v–t graph.')
tq(Q3, 1, 'On a position–time graph, what does a curve that gets steeper and steeper show?',
   ['The object is speeding up', 'The object is slowing down', 'The object moves at constant velocity', 'The object is at rest'],
   'Steepness is speed.',
   ['Slope of a p–t graph is velocity.', 'A steeper slope means a larger velocity.', 'Getting steeper means the velocity is growing.'],
   '**Speeding up.** A curve flattening out would be slowing down, a straight line is constant velocity, and a flat line is rest.',
   'Steeper and steeper: faster and faster.')
tq(Q3, 2, 'The velocity–time graph shown rises from 2 m/s to 14 m/s over the first 4 s, then stays level. Which acceleration–time graph matches it?',
   ['3 m/s² from 0 s to 4 s, then 0', '14 m/s² from 0 s to 4 s, then 0', '3 m/s² the whole time', '0 from 0 s to 4 s, then 3 m/s²'],
   'Acceleration is the slope of each segment.',
   ['0–4 s slope = (14 − 2) ÷ 4 = 3 m/s².', 'After 4 s the line is flat: slope 0.', 'So a = 3 m/s², then 0.'],
   '**3 m/s², then 0.** 14 reads the velocity instead of the slope, "the whole time" ignores the flat part, and "0, then 3" has the two parts in the wrong order.',
   'a–t graph = the slope of the v–t graph, segment by segment.',
   graph=line([(0, 2), (4, 14), (8, 14)], yl='Velocity (m/s)', w=[0, 8, 0, 16], gx=1, gy=2))
assert (14 - 2) / 4 == 3
tq(Q3, 1, 'In a right triangle, which side is the hypotenuse?',
   ['The side across from the right angle', 'The side touching the angle θ', 'The side across from the angle θ', 'The shortest side'],
   'It is always the longest side.',
   ['The hypotenuse faces the 90° angle.', 'The adjacent side touches θ; the opposite side faces θ.', 'The hypotenuse is always the longest.'],
   '**The side across from the right angle.** The side touching θ is adjacent and the side facing θ is opposite. The hypotenuse is never the shortest.',
   'Find the square corner; the hypotenuse is across from it.')
r12 = math.hypot(7, 24); assert close(r12, 25)
nq(Q3, 2, 'Two forces act on a box: 7 N east and 24 N north. What is the magnitude of the net force?',
   [r12, 31, 17, 7**2 + 24**2], 0, 'N',
   'Perpendicular forces: Pythagoras.',
   ['F² = 7² + 24² = 49 + 576 = 625', 'F = √625', 'F = 25 N'],
   '**25 N.** 31 N adds them, 17 N subtracts them, and 625 forgets the square root.',
   'Never add perpendicular vectors straight.',
   graph={'w': [0, 10, 0, 26], 'gx': 2, 'gy': 4, 'xl': 'East (N)', 'yl': 'North (N)',
          'series': [{'type': 'pts', 'pts': [[0, 0], [7, 0], [7, 24]]}, {'type': 'pts', 'pts': [[0, 0], [7, 24]]}]})
tq(Q3, 1, 'Which list contains only vector quantities?',
   ['displacement, velocity, acceleration', 'distance, speed, time', 'displacement, speed, mass', 'velocity, distance, acceleration'],
   'Each quantity must carry a direction.',
   ['Distance, speed, time and mass have no direction.', 'Displacement, velocity and acceleration all do.', 'Only one list avoids every scalar.'],
   '**Displacement, velocity, acceleration.** Every other list slips in at least one scalar: distance, speed, time or mass.',
   'If "which way?" makes no sense for it, it is a scalar.')
r14 = 14 * 0.65
nq(Q3, 2, 'A dart leaves a launcher horizontally at 14 m/s and is in the air for 0.65 s. How far does it travel horizontally?',
   [r14, 0.5 * G * 0.65**2, 14 / 0.65, 14 * 0.65 / 2], 1, 'm',
   'Horizontal velocity stays constant.',
   ['Δx = v_x × t', 'Δx = 14 × 0.65', 'Δx = 9.1 m'],
   '**9.1 m.** 2.1 m is how far it DROPS, 21.5 divides instead of multiplying, and 4.6 m uses half the time.',
   'Horizontal: distance = speed × time, no acceleration.')
tq(Q3, 2, 'A ball is launched at 20 m/s, 60° above the horizontal, and lands at launch height. Ignoring air resistance, what is its velocity just before it lands?',
   ['20 m/s, 60° below the horizontal', '20 m/s, 60° above the horizontal', '10 m/s, horizontal', '0 m/s'],
   'The flight is symmetric.',
   ['v_x = 20 cos 60° = 10 m/s the whole way.', 'v_y starts at +17.3 m/s and returns to −17.3 m/s.', 'Same speed as launch, angled down instead of up.'],
   '**20 m/s, 60° below the horizontal.** "Above" forgets it is falling, 10 m/s is only the horizontal part, and 0 m/s confuses landing with the peak.',
   'Symmetric path: same speed out, same speed back, mirrored angle.')
t16 = 2 * 25 * S(38) / G
nq(Q3, 3, 'A ball is kicked at 25 m/s, 38° above the horizontal, and lands at launch height. How long is it in the air?',
   [t16, t16 / 2, 2 * 25 * C_(38) / G, 2 * 25 / G], 2, 's',
   'Use only the vertical component: t = 2v_y ÷ g.',
   ['v_y = 25 sin 38° ≈ 15.4 m/s.', 'Time to the top = v_y ÷ g ≈ 1.57 s.', 'Time in air = 2 × 1.57 ≈ 3.14 s.'],
   '**About 3.14 s.** 1.57 s is only the trip up, 4.02 s uses the horizontal component, and 5.10 s ignores the angle.',
   'Up and down take equal time: double the time to the top.')
assert fm(t16, 2) == '3.14'
tq(Q3, 1, 'A lamp hangs at rest from a cord. Which forces act ON the lamp?',
   ['Its weight down and the cord\'s tension up', 'Only its weight', 'Tension up and a normal force up', 'Weight down, tension up and friction sideways'],
   'Only list what pulls or pushes on the lamp itself.',
   ['Gravity pulls the lamp down: its weight.', 'The cord pulls it up: tension.', 'Nothing touches it to give a normal force or friction.'],
   '**Weight and tension.** "Only its weight" would make it fall, a normal force needs a surface, and friction needs sliding.',
   'At rest: the arrows on the diagram balance.')
x18 = 2.0 * G / 250
nq(Q3, 2, 'A 2.0 kg mass hangs still from a spring with k = 250 N/m. How far does the spring stretch?',
   [x18, 2.0 / 250, 250 / (2.0 * G), 250 * 2.0 * G], [3, 3, 1, 0], 'm',
   'The spring force equals the weight: kx = mg.',
   ['Weight = 2.0 × 9.8 = 19.6 N.', 'x = F ÷ k = 19.6 ÷ 250', 'x ≈ 0.078 m (7.8 cm)'],
   '**About 0.078 m.** 0.008 m uses the mass instead of the weight, 12.8 divides k by the force, and 4,900 multiplies.',
   'Spring force = weight, then x = F ÷ k.')
assert fm(x18, 3) == '0.078'
F19 = 6.67e-11 * 60 * 80 / 0.5**2
def sci(v):
    e = math.floor(math.log10(abs(v))); m = v / 10**e
    sup = str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹')
    return '%.1f × 10%s N' % (m, str(e).translate(sup))
opts19 = [sci(F19), sci(6.67e-11 * 60 * 80 / 0.5), sci(6.67e-11 * 60 * 80), sci(6.67e-11 * 60 * 80 * 0.5**2)]
assert opts19[0] == '1.3 × 10⁻⁶ N' and len(set(opts19)) == 4
tq(Q3, 3, 'Two people, 60 kg and 80 kg, stand 0.50 m apart. Using G = 6.67 × 10⁻¹¹ N·m²/kg², what is the gravitational force between them?',
   opts19, 'F = G m₁m₂ ÷ r², and square the distance.',
   ['m₁m₂ = 60 × 80 = 4,800 kg².', 'r² = 0.50² = 0.25 m².', 'F = 6.67 × 10⁻¹¹ × 4,800 ÷ 0.25 ≈ 1.3 × 10⁻⁶ N.'],
   '**About 1.3 × 10⁻⁶ N.** 6.4 × 10⁻⁷ forgets to square r, 3.2 × 10⁻⁷ forgets r altogether, and 8.0 × 10⁻⁸ multiplies by r² instead of dividing.',
   'Tiny, which is why you never feel the pull of the person next to you.')
tq(Q3, 2, 'Which of these objects has a nonzero net force acting on it?',
   ['A car going around a curve at a steady 15 m/s', 'A car parked on a level street',
    'A skydiver falling at a steady terminal speed', 'A box sliding at constant velocity on frictionless ice'],
   'Look for a change in speed OR direction.',
   ['A parked car and the steady skydiver have constant velocity.', 'The sliding box has constant velocity too.', 'The car on the curve keeps changing direction, so it is accelerating.'],
   '**The car on the curve.** Its speed is steady, but its direction changes, so its velocity changes and a net force must act. The other three are all in equilibrium.',
   'Changing direction is a change in velocity.')
tq(Q3, 3, 'A 7.0 kg bowling ball hits a 1.5 kg pin. Which statement about the collision is true?',
   ['The forces are equal, and the pin\'s acceleration is about 4.7 times the ball\'s',
    'The ball pushes harder on the pin than the pin pushes on the ball',
    'The forces are equal, so the accelerations are equal too',
    'The pin pushes harder, because it ends up moving faster'],
   'Third law for the forces, second law for the accelerations.',
   ['Third law: the two forces are equal in size.', 'a = F ÷ m, so the smaller mass accelerates more.', 'Ratio = 7.0 ÷ 1.5 ≈ 4.7.'],
   '**Equal forces; the pin accelerates about 4.7 times as much.** Equal forces do not mean equal accelerations, and neither object pushes harder than the other.',
   'Same force, different masses, different accelerations.')
assert fm(7.0 / 1.5, 1) == '4.7'
a22 = (650 - 55 * G) / 55
nq(Q3, 3, 'A rope lifts a 55 kg crate with a tension of 650 N. What is the crate\'s acceleration?',
   [a22, 650 / 55, (650 + 55 * G) / 55, G], 1, 'm/s²',
   'Weight pulls down while the rope pulls up.',
   ['Weight = 55 × 9.8 = 539 N down.', 'F_net = 650 − 539 = 111 N up.', 'a = 111 ÷ 55 ≈ 2.0 m/s² up.'],
   '**About 2.0 m/s² upward.** 11.8 ignores the weight, 21.6 adds the weight to the tension, and 9.8 is free fall.',
   'Up forces minus down forces, then divide by mass.')
assert fm(a22, 1) == '2.0'
r23 = math.hypot(12, 16); assert close(r23, 20)
nq(Q3, 3, 'A ring is pulled by 12 N east and 16 N north. What size third force keeps the ring in equilibrium?',
   [r23, 12 + 16, 16 - 12, (12 + 16) / 2], 0, 'N',
   'The third force must cancel the resultant of the first two.',
   ['Resultant of the two = √(12² + 16²) = 20 N, pointing northeast.', 'Equilibrium needs an equal and opposite force.', 'So 20 N, pointing southwest.'],
   '**20 N.** 28 N adds the forces straight, 4 N subtracts them, and 14 N averages them.',
   'The balancing force is the resultant, reversed.',
   graph={'table': {'title': 'Forces on the ring', 'head': ['Force', 'x (east)', 'y (north)'],
                    'rows': [['F₁', '12 N', '0 N'], ['F₂', '0 N', '16 N'], ['F₃', '?', '?'], ['Total', '0 N', '0 N']], 'rowHead': True}})
a24c = G * S(25)
nq(Q3, 3, 'A box slides down a frictionless ramp tilted 25° above the horizontal. What is its acceleration along the ramp?',
   [a24c, G * C_(25), G, G * T_(25)], 1, 'm/s²',
   'Only the part of gravity along the slope accelerates it.',
   ['Along the slope: mg sin 25°.', 'a = g sin 25° (the mass cancels).', 'a = 9.8 × 0.423 ≈ 4.1 m/s².'],
   '**About 4.1 m/s².** 8.9 uses cosine (the part pushing into the ramp), 9.8 is free fall, and 4.6 uses tangent.',
   'Down a frictionless slope: a = g sin θ.')
assert fm(a24c, 1) == '4.1'
# rank: A m,m at r = F; B 2m,m at r = 2F; C m,m at 2r = F/4; D 3m,m at r = 3F
rk = {'A': 1, 'B': 2, 'C': 0.25, 'D': 3}
assert sorted(rk, key=lambda k: -rk[k]) == ['D', 'B', 'A', 'C']
oq(Q3, 3, 'Rank these pairs of objects by the gravitational force between them, strongest first.',
   ['Masses 3m and m, distance r', 'Masses 2m and m, distance r', 'Masses m and m, distance r', 'Masses m and m, distance 2r'],
   'Compare each to the m-and-m pair at distance r, which has force F.',
   ['3m and m at r: 3F.', '2m and m at r: 2F. m and m at r: F.', 'm and m at 2r: F ÷ 2² = F/4.'],
   '**3F, 2F, F, F/4.** Doubling the distance divides the force by four, so that pair is weakest even though its masses match the third pair\'s.',
   'Mass multiplies; distance divides twice.')

# =============================================================================
# REVIEW PACKET (guide)
# =============================================================================
KEY = {1: 'A', 2: 'B', 3: 'C', 4: 'D', 5: 'A', 6: 'B', 7: 'C', 8: 'D', 9: 'A', 10: 'B',
       11: 'C', 12: 'D', 13: 'A', 14: 'B', 15: 'C', 16: 'D', 17: 'A', 18: 'B', 19: 'C', 20: 'D',
       21: 'A', 22: 'B', 23: 'C', 24: 'D', 25: 'A', 26: 'B', 27: 'C', 28: 'D', 29: 'A', 30: 'B',
       31: 'C', 32: 'D', 33: 'A', 34: 'B', 35: 'C', 36: 'D', 37: 'A', 38: 'B', 39: 'C', 40: 'B',
       41: 'D', 42: 'A', 43: 'B', 44: 'C', 45: 'D', 46: 'A', 47: 'B', 48: 'C', 49: 'D', 50: 'A',
       51: 'B', 52: 'C', 53: 'D'}
ON_PAPER = [n for n in range(1, 54) if n not in (18, 20, 25, 27, 29, 39)]
LV = {n: 1 for n in ON_PAPER}
LV.update({n: 2 for n in (1, 4, 5, 8, 9, 11, 12, 15, 16, 22, 23, 32, 33, 36, 40, 41, 42, 44, 46, 47, 49, 50, 53)})
LV.update({n: 3 for n in (10, 13, 17, 21, 24, 30, 35, 43, 45, 48, 51, 52)})

GC, GQ = [], []
def var(text, opts, ans, hint, steps, main, graph=None):
    assert len(opts) == 4 and len(set(opts)) == 4 and 0 <= ans < 4
    assert 3 <= len(steps) <= 6 and main.startswith('**')
    v = {'q': text, 'opts': opts, 'ans': ans, 'hint': hint, 'steps': steps, 'ex': {'main': main}}
    if graph: v['graph'] = graph
    return v

def gq(num, text, opts, letter, hint, steps, main, tip, variant, graph=None, frm='source'):
    assert letter == KEY[num], (num, letter, KEY[num])
    assert len(opts) == 4 and len(set(opts)) == 4
    assert 3 <= len(steps) <= 6 and main.startswith('**')
    x = {'id': 'q%d' % num, 'paperNo': num, 'lv': LV[num], 'from': frm, 'kind': 'mc',
         'q': 'Review #%d — %s' % (num, text), 'opts': opts, 'ans': 'ABCD'.index(letter),
         'hint': hint, 'steps': steps, 'ex': {'main': main, 'tip': tip}, 'variant': variant}
    if graph: x['graph'] = graph
    GQ.append(x)

def numopt(o):
    return float(re.sub(r'[^\d.\-]', '', o.replace('−', '-').replace(',', '').split(' ')[0]))

def check_num(opts, letter, value, dp):
    assert abs(numopt(opts['ABCD'.index(letter)]) - round(value, dp)) < 10**-dp * 0.51, (opts, value)

# ---- 1. Measurement and units
o = ['26.8 m/s', '134 m/s', '6000 m/s', '5869 m/s']; check_num(o, 'A', 60 * 1609 / 3600, 1)
v1 = 45 * 1609 / 3600
gq(1, 'Express a speed of 60 miles per hour in meters per second (1 mile = 1609 m).', o, 'A',
   'Miles to meters on top, hours to seconds on the bottom.',
   ['60 mi × 1609 m/mi = 96,540 m.', '1 h = 3600 s.', '96,540 m ÷ 3600 s ≈ 26.8 m/s.'],
   '**26.8 m/s.** Convert the distance and the time, then divide. 5869 m/s forgets to convert the hours.',
   'Write the units on every factor so they cancel.',
   var('Express 45 miles per hour in meters per second (1 mile = 1609 m).',
       ['%.1f m/s' % v1, '1207 m/s', '100.7 m/s', '72.4 m/s'], 0,
       'Meters per mile on top, seconds per hour on the bottom.',
       ['45 × 1609 = 72,405 m.', '1 h = 3600 s.', '72,405 ÷ 3600 ≈ 20.1 m/s.'],
       '**About 20.1 m/s.** 1207 m/s divides by 60 (minutes, not seconds), 100.7 flips the conversion, and 72.4 is kilometers per hour.'))
assert '%.1f' % v1 == '20.1' and round(45 * 1609 / 60) == 1207 and round(45 * 3600 / 1609, 1) == 100.7 and round(45 * 1.609, 1) == 72.4
gq(2, 'Using decimal metric prefixes, how many MB make up 1 GB?', ['100', '1000', '10', '1,000,000'], 'B',
   'Giga is 10⁹; mega is 10⁶.',
   ['G = 10⁹, M = 10⁶.', '10⁹ ÷ 10⁶ = 10³.', 'So 1 GB = 1000 MB.'],
   '**1000.** Each step up the ladder (kilo, mega, giga) is a factor of 1000.',
   'k, M, G: each is 1000 times the one before.',
   var('How many grams are in 2.5 kg?', ['2500', '250', '25,000', '0.0025'], 0,
       'Kilo means 1000.',
       ['1 kg = 1000 g.', '2.5 × 1000 = 2500.', 'So 2.5 kg = 2500 g.'],
       '**2500 g.** Going to a smaller unit makes the number bigger; 0.0025 divides by 1000 instead.'))
gq(3, 'Which measurement unit is an SI base unit?', ['joule', 'newton', 'ampere', 'coulomb'], 'C',
   'Which one is not built from others?',
   ['A joule is kg·m²/s² and a newton is kg·m/s².', 'A coulomb is an ampere-second.', 'The ampere is one of the seven base units.'],
   '**The ampere.** The joule, newton and coulomb are all derived from base units.',
   'The seven base units: kg, m, s, A, K, mol, cd.',
   var('Which of these is an SI base unit?', ['kelvin', 'watt', 'pascal', 'volt'], 0,
       'Temperature has its own base unit.',
       ['A watt is kg·m²/s³.', 'Pascals and volts are also built from other units.', 'The kelvin is a base unit.'],
       '**The kelvin.** Watts, pascals and volts are all derived.'))
gq(4, 'A length measures 300 millimeters. Express it in meters.', ['3', '30', '0.03', '0.3'], 'D',
   '1000 mm make 1 m.',
   ['1 m = 1000 mm.', '300 ÷ 1000 = 0.3.', 'So 300 mm = 0.3 m.'],
   '**0.3 m.** A bigger unit means a smaller number; 3 and 30 divide by too little.',
   'Milli means one thousandth.',
   var('A rod is 4500 cm long. Express its length in meters.', ['45', '450', '4.5', '0.45'], 0,
       '100 cm make 1 m.',
       ['1 m = 100 cm.', '4500 ÷ 100 = 45.', 'So 4500 cm = 45 m.'],
       '**45 m.** 4.5 divides by 1000, as if the length were in millimeters.'))
# ---- 2. Motion and kinematics
G5 = [(0, 0), (5, 10), (15, 10), (25, 5)]
sl5 = {'0–5 s': 10 / 5, '5–15 s': 0, '15–25 s': -5 / 10}; assert max(sl5, key=lambda k: abs(sl5[k])) == '0–5 s'
GV5 = [(0, 12), (6, 12), (10, 0), (20, 6)]
gq(5, 'On the velocity–time plot shown, which interval has the largest magnitude of acceleration?',
   ['0–5 s', '5–15 s', '15–25 s', '0–25 s'], 'A',
   'Acceleration is the slope; look for the steepest segment.',
   ['0–5 s: 10 ÷ 5 = 2 m/s².', '5–15 s: flat, 0. 15–25 s: −5 ÷ 10 = −0.5 m/s².', 'The steepest is 0–5 s.'],
   '**0–5 s, slope 2 m/s².** 15–25 s slopes down, but only at 0.5 m/s².',
   'Steepest slope, largest acceleration, whichever way it slopes.',
   var('On the velocity–time graph shown, which interval has the largest magnitude of acceleration?',
       ['6–10 s', '0–6 s', '10–20 s', '0–20 s'], 0,
       'Compare the steepness of each segment.',
       ['0–6 s: flat, 0.', '6–10 s: −12 ÷ 4 = −3 m/s².', '10–20 s: 6 ÷ 10 = 0.6 m/s².'],
       '**6–10 s, at 3 m/s² in size.** A downward slope still counts; magnitude ignores the sign.',
       graph=line(GV5, yl='Velocity (m/s)', w=[0, 20, 0, 14], gx=2, gy=2)),
   graph=line(G5, yl='Velocity (m/s)', w=[0, 25, 0, 15], gx=5, gy=5))
gq(6, 'Which motion has zero acceleration?',
   ['A car speeding up', 'A car traveling straight at steady speed', 'A car braking', 'A car rounding a bend at steady speed'], 'B',
   'Zero acceleration means the velocity does not change at all.',
   ['Speeding up and braking change the speed.', 'Rounding a bend changes the direction.', 'Only straight and steady keeps the velocity the same.'],
   '**Straight at steady speed.** A bend at steady speed still changes the direction, so it is acceleration.',
   'Velocity is speed AND direction.',
   var('Which of these has zero acceleration?',
       ['A train on a straight track at a steady 30 m/s', 'A ball at the top of its throw', 'A bus pulling away from a stop', 'A carousel horse circling at steady speed'], 0,
       'Is the velocity changing in any way?',
       ['The ball at the top is still accelerating at 9.8 m/s².', 'The bus speeds up; the horse changes direction.', 'The train keeps the same speed and direction.'],
       '**The train.** The ball at its peak has zero velocity but not zero acceleration.'))
gq(7, 'What feature of a position–time plot shows that an object is stationary?',
   ['A curved segment', 'A crossing of the time axis', 'A horizontal segment', 'A steep straight segment'], 'C',
   'Stationary means the position does not change.',
   ['Slope of position–time is velocity.', 'Stationary means velocity 0.', 'Zero slope is a horizontal segment.'],
   '**A horizontal segment.** Crossing the time axis only means it passes the origin.',
   'Flat position line: at rest.',
   var('On a position–time graph, what shows an object moving away from the origin at constant velocity?',
       ['A straight line sloping upward', 'A horizontal line', 'A curve that gets steeper', 'A vertical line'], 0,
       'Constant velocity means constant slope.',
       ['Constant slope is a straight line.', 'Moving away (positive) means it slopes up.', 'A curve means the velocity is changing.'],
       '**A straight upward line.** A horizontal line is rest, and a vertical line would need infinite speed.'))
o = ['10 m/s', '20 m/s', '0 m/s', '25 m/s']; check_num(o, 'D', 5 * 5, 0)
gq(8, 'Starting from rest, a vehicle accelerates at 5 m/s² for 5 s. Find its final speed.', o, 'D',
   'v_f = v_i + at.',
   ['v_i = 0.', 'v_f = 0 + (5)(5)', 'v_f = 25 m/s'],
   '**25 m/s.** It gains 5 m/s every second for 5 seconds.',
   'From rest: v = at.',
   var('Starting from rest, a scooter accelerates at 3 m/s² for 7 s. Find its final speed.',
       ['21 m/s', '10 m/s', '73.5 m/s', '0.43 m/s'], 0,
       'v_f = v_i + at, with v_i = 0.',
       ['v_f = 0 + (3)(7)', 'v_f = 21 m/s', 'It gains 3 m/s each second for 7 seconds.'],
       '**21 m/s.** 10 adds the numbers, 73.5 is the distance formula, and 0.43 divides.'))
assert 0.5 * 3 * 49 == 73.5
gq(9, 'A vehicle travels west while its speed decreases. Identify the directions of velocity and acceleration, respectively.',
   ['west, east', 'east, west', 'west, west', 'east, east'], 'A',
   'Slowing down: acceleration opposite to velocity.',
   ['Velocity points the way it moves: west.', 'Slowing means acceleration points the other way.', 'So acceleration points east.'],
   '**West, east.** "West, west" would make it speed up.',
   'Slowing: opposite directions.',
   var('A cart moves north while its speed increases. What are the directions of its velocity and acceleration, respectively?',
       ['north, north', 'north, south', 'south, north', 'south, south'], 0,
       'Speeding up: acceleration along the velocity.',
       ['Velocity: north, the way it moves.', 'Speeding up means acceleration in the same direction.', 'Acceleration: north.'],
       '**North, north.** "North, south" would make it slow down.'))
o = ['5.2 m', '17.9 m', '26.8 m', '4.2 m']; check_num(o, 'B', (25**2 - 10**2) / (2 * 14.7), 1)
gq(10, 'A bus slows from 25 m/s to 10 m/s with acceleration magnitude 14.7 m/s². Find the distance traveled while braking.', o, 'B',
   'No time given: v_f² = v_i² + 2aΔx.',
   ['10² = 25² + 2(−14.7)Δx', 'Δx = (625 − 100) ÷ 29.4', 'Δx ≈ 17.9 m'],
   '**17.9 m.** Use a = −14.7 because it is slowing, then solve for Δx.',
   'Slowing: put the acceleration in as negative.',
   var('A train slows from 30 m/s to 12 m/s with a deceleration of 4.5 m/s². How far does it travel while slowing?',
       ['84 m', '36 m', '168 m', '116 m'], 0,
       'No time given: use v_f² = v_i² + 2aΔx.',
       ['12² = 30² + 2(−4.5)Δx', 'Δx = (900 − 144) ÷ 9', 'Δx = 84 m'],
       '**84 m.** 36 m squares the difference instead of taking the difference of squares, 168 m drops the 2, and 116 m adds the squares.'))
assert (900 - 144) / 9 == 84 and (30 - 12)**2 / 9 == 36 and round(756 / 4.5) == 168 and round((900 + 144) / 9) == 116
G11 = [(0, 6), (4, 6), (8, -2), (10, -2), (16, -5), (20, 5)]
GV11 = [(0, -6), (3, -6), (6, 3), (12, 3), (16, 5)]
g11 = line(G11, yl='Velocity (m/s)', w=[0, 20, -10, 10], gx=2, gy=2)
gv11 = line(GV11, yl='Velocity (m/s)', w=[0, 16, -8, 8], gx=2, gy=2)
gq(11, 'Use the velocity–time graph shown. During which interval is speed greatest?',
   ['4–8 s', '10–16 s', '0–4 s', '16–20 s'], 'C',
   'Speed is the size of the velocity, ignoring the sign.',
   ['0–4 s: speed 6 m/s the whole time.', '10–16 s reaches 5 m/s only at the end; 16–20 s reaches 5 only at the end.', '0–4 s has the greatest speed.'],
   '**0–4 s, a steady 6 m/s.** Below the axis counts too, but −5 m/s is still slower than 6 m/s.',
   'Speed: how far from the time axis, above or below.',
   var('Using the velocity–time graph shown, during which interval is the speed greatest?',
       ['0–3 s', '3–6 s', '6–12 s', '12–16 s'], 0,
       'Speed is the distance from the time axis.',
       ['0–3 s: speed 6 m/s.', '6–12 s: 3 m/s. 12–16 s: up to 5 m/s.', '0–3 s is greatest, even though it is below the axis.'],
       '**0–3 s, 6 m/s backward.** A negative velocity still has a speed.', graph=gv11),
   graph=g11, frm='source')
gq(12, 'On the velocity–time graph shown, at which listed time does the object reverse direction?',
   ['4 s', '10 s', '16 s', '7 s'], 'D',
   'It reverses where the velocity crosses zero.',
   ['From 4 s to 8 s, v falls from 6 to −2: slope −2 m/s².', 'v = 0 when 6 − 2(t − 4) = 0, so t = 7 s.', 'At 7 s the velocity changes sign.'],
   '**7 s, where the line crosses zero.** At 16 s the speed is largest backward, but it does not reverse until 18 s.',
   'Reversal = crossing the time axis on a v–t graph.',
   var('On the velocity–time graph shown, at which time does the object reverse direction?',
       ['5 s', '3 s', '6 s', '12 s'], 0,
       'Find where v crosses zero.',
       ['From 3 s to 6 s, v rises from −6 to 3: slope 3 m/s².', '−6 + 3(t − 3) = 0 gives t = 5 s.', 'At 5 s the velocity changes sign.'],
       '**5 s.** At 3 s it only starts to slow; at 6 s it is already moving forward.', graph=gv11),
   graph=g11)
assert 6 - 2 * (7 - 4) == 0 and -6 + 3 * (5 - 3) == 0
d13 = area(G11, 0, 7); assert close(d13, 33)
dv13 = area(GV11, 0, 5); assert close(dv13, -24)
gq(13, 'Using the velocity–time graph shown, determine the displacement from 0 to 7 s.',
   ['33 m', '15 m', '36 m', '7.5 m'], 'A',
   'Area under the line from 0 to 7 s.',
   ['0–4 s: rectangle 4 × 6 = 24 m.', '4–7 s: triangle ½ × 3 × 6 = 9 m.', 'Total: 33 m.'],
   '**33 m.** The line reaches zero at 7 s, so the second piece is a triangle.',
   'Rectangles and triangles, then add.',
   var('Using the velocity–time graph shown, what is the displacement from 0 s to 5 s?',
       ['−24 m', '24 m', '−18 m', '−22.5 m'], 0,
       'Below the axis counts as negative.',
       ['0–3 s: 3 × (−6) = −18 m.', '3–5 s: triangle ½ × 2 × (−6) = −6 m.', 'Total: −24 m.'],
       '**−24 m.** 24 m drops the sign, −18 m stops at 3 s, and −22.5 m runs on to 6 s.', graph=gv11),
   graph=g11)
assert close(area(GV11, 0, 6), -22.5)
gq(14, 'What physical quantity is represented by the slope of a position–time graph?',
   ['acceleration', 'velocity', 'distance', 'time'], 'B',
   'Slope = rise over run = Δx ÷ Δt.',
   ['Rise is change in position.', 'Run is change in time.', 'Δx ÷ Δt is velocity.'],
   '**Velocity.** Acceleration is the slope of a velocity–time graph.',
   'p–t slope: velocity. v–t slope: acceleration.',
   var('What quantity is represented by the area under a velocity–time graph?',
       ['displacement', 'acceleration', 'velocity', 'time'], 0,
       'Area = (m/s) × s.',
       ['Area multiplies the y-units by the x-units.', '(m/s) × s = m.', 'That is displacement.'],
       '**Displacement.** Acceleration is the SLOPE of the same graph.'))
o = ['13 m/s', '17 m/s', '3 m/s', '27 m/s']; check_num(o, 'C', 15 - 2 * 6, 0)
gq(15, 'A car initially travels at 15 m/s and decelerates at 2 m/s² for 6 s. What is its final speed?', o, 'C',
   'Decelerating: a = −2 m/s².',
   ['v_f = v_i + at', 'v_f = 15 + (−2)(6)', 'v_f = 3 m/s'],
   '**3 m/s.** 27 m/s adds the change instead of subtracting it.',
   'Deceleration: subtract.',
   var('A cyclist moving at 28 m/s decelerates at 3.5 m/s² for 5 s. What is her final speed?',
       ['10.5 m/s', '45.5 m/s', '17.5 m/s', '8.0 m/s'], 0,
       'a = −3.5 m/s² because she slows.',
       ['v_f = 28 + (−3.5)(5)', 'v_f = 28 − 17.5', 'v_f = 10.5 m/s'],
       '**10.5 m/s.** 45.5 adds, 17.5 is the change in speed, and 8.0 is the time to stop.'))
o = ['52 m', '104 m', '5.3 m', '138 m']; check_num(o, 'D', 52**2 / (2 * G), 0)
gq(16, 'An object is thrown vertically upward at 52 m/s. How far above its launch point does it rise?', o, 'D',
   'At the top v = 0.',
   ['0 = 52² + 2(−9.8)Δy', 'Δy = 2704 ÷ 19.6', 'Δy ≈ 138 m'],
   '**About 138 m.** Use v_f = 0 at the top and a = −9.8 m/s².',
   'Height = v² ÷ 2g.',
   var('A ball is thrown straight up at 21 m/s. How high above the launch point does it rise?',
       ['22.5 m', '45.0 m', '2.14 m', '21.0 m'], 0,
       'At the top v_f = 0.',
       ['0 = 21² − 2(9.8)Δy', 'Δy = 441 ÷ 19.6', 'Δy = 22.5 m'],
       '**22.5 m.** 45.0 m drops the 2, and 2.14 is the time to the top in seconds.'))
assert 441 / 19.6 == 22.5 and round(21 / 9.8, 2) == 2.14
o = ['5.56 m/s²', '2.78 m/s²', '1.39 m/s²', '6.67 m/s²']; check_num(o, 'A', 2 * 4 / 1.2**2, 2)
gq(17, 'On another planet, a stone falls from rest through 4 m in 1.2 s. Determine local gravitational acceleration.', o, 'A',
   'From rest: Δy = ½gt², so g = 2Δy ÷ t².',
   ['4 = ½g(1.2)²', 'g = 8 ÷ 1.44', 'g ≈ 5.56 m/s²'],
   '**5.56 m/s².** 2.78 forgets the 2, and 6.67 divides by t instead of t².',
   'Solve for g: multiply by 2, divide by t².',
   var('On a moon, a dropped wrench falls 9.0 m from rest in 2.5 s. What is the gravitational acceleration there?',
       ['2.88 m/s²', '1.44 m/s²', '3.60 m/s²', '7.20 m/s²'], 0,
       'g = 2Δy ÷ t².',
       ['9.0 = ½g(2.5)²', 'g = 18 ÷ 6.25', 'g = 2.88 m/s²'],
       '**2.88 m/s².** 1.44 forgets the 2, 3.60 is Δy ÷ t, and 7.20 is 2Δy ÷ t (no square).'))
assert 18 / 6.25 == 2.88
gq(19, 'A plane starts from rest and reaches 88.3 m/s over a runway distance of 1365 m. Which quantity is not supplied or implied?',
   ['initial speed', 'final speed', 'elapsed time', 'displacement'], 'C',
   '"Starts from rest" supplies one of them.',
   ['Initial speed: 0 (from rest).', 'Final speed: 88.3 m/s. Displacement: 1365 m.', 'Time is never given.'],
   '**Elapsed time.** "From rest" quietly gives the initial speed.',
   'Missing quantity → the equation without it: v_f² = v_i² + 2aΔx.',
   var('A sprinter starts at 1.5 m/s and accelerates at 2.4 m/s² for 3.0 s. Which quantity is not supplied?',
       ['displacement', 'initial speed', 'acceleration', 'elapsed time'], 0,
       'List v_i, v_f, a, t and Δx.',
       ['v_i = 1.5 m/s, a = 2.4 m/s², t = 3.0 s.', 'v_f is not given, but it is what you could find.', 'Distance is never mentioned: displacement is missing too, and is the one not supplied here among the options.'],
       '**Displacement.** Initial speed, acceleration and time are all stated.'))
o = ['2.86 m/s²', '6.47 m/s²', '15.46 m/s²', '52.25 m/s²']; check_num(o, 'A', 88.3**2 / (2 * 1365), 2)
gq(21, 'A plane starts from rest and reaches 88.3 m/s over a runway distance of 1365 m. Calculate its acceleration, assuming it is constant.', o, 'A',
   'No time: v_f² = v_i² + 2aΔx.',
   ['88.3² = 0 + 2a(1365)', 'a = 7796.9 ÷ 2730', 'a ≈ 2.86 m/s²'],
   '**2.86 m/s².** On the paper this item says "that plane", leaning on #19; the facts are restated here.',
   'Solve for a: divide v² by 2Δx.',
   var('A jet starts from rest and reaches 72 m/s over 960 m of runway. What is its acceleration, assuming it is constant?',
       ['2.70 m/s²', '5.40 m/s²', '0.075 m/s²', '13.3 m/s²'], 0,
       'a = v_f² ÷ 2Δx from rest.',
       ['72² = 2a(960)', 'a = 5184 ÷ 1920', 'a = 2.70 m/s²'],
       '**2.70 m/s².** 5.40 drops the 2, 0.075 is v ÷ Δx, and 13.3 is Δx ÷ v.'))
assert 5184 / 1920 == 2.7 and round(960 / 72, 1) == 13.3
o = ['24 m/s', '27 m/s', '15 m/s', '0.25 m/s']; check_num(o, 'B', 3 + 2 * 12, 0)
gq(22, 'An object initially moving at 3 m/s gains 2 m/s of speed each second for 12 s. Find its final speed.', o, 'B',
   'v_f = v_i + at.',
   ['a = 2 m/s², t = 12 s.', 'Gain = 2 × 12 = 24 m/s.', 'v_f = 3 + 24 = 27 m/s.'],
   '**27 m/s.** 24 m/s forgets the starting 3 m/s.',
   'Do not drop the starting speed.',
   var('A cart moving at 5 m/s gains 1.5 m/s of speed every second for 8 s. What is its final speed?',
       ['17 m/s', '12 m/s', '6.5 m/s', '0.19 m/s'], 0,
       'Start speed plus the gain.',
       ['Gain = 1.5 × 8 = 12 m/s.', 'v_f = 5 + 12', 'v_f = 17 m/s'],
       '**17 m/s.** 12 m/s is only the gain, and 6.5 adds a single second\'s worth.'))
G23 = [(0, -4), (1, -1), (2, 2), (3, 8), (4, 14), (5, 20), (6, 12), (7, 4), (8, 20), (9, 20), (10, 20)]
flat = [(a[0], b[0]) for a, b in zip(G23, G23[1:]) if a[1] == b[1]]; assert flat == [(8, 9), (9, 10)]
G23v = [(0, 0), (2, 6), (5, 6), (7, -2), (9, 4)]
gq(23, 'During which interval on the position–time graph shown is velocity zero?',
   ['0–2 s', '2–5 s', '8–10 s', '5–7 s'], 'C',
   'Zero velocity is a flat (horizontal) stretch.',
   ['0–2 s and 2–5 s slope upward.', '5–7 s falls from 20 m to 4 m: moving backward.', '8–10 s stays at 20 m: velocity zero.'],
   '**8–10 s, the only flat stretch.** Over 5–7 s the position falls by 16 m, so the object is moving fast, just backward.',
   'Flat line on a position graph: velocity zero.',
   var('During which interval on the position–time graph shown is the velocity zero?',
       ['2–5 s', '0–2 s', '5–7 s', '7–9 s'], 0,
       'Look for the flat stretch.',
       ['0–2 s rises, 5–7 s falls, 7–9 s rises.', '2–5 s stays at 6 m.', 'Flat means velocity zero.'],
       '**2–5 s.** A steep fall is fast backward motion, not rest.',
       graph=line(G23v, w=[0, 9, -4, 8], gx=1, gy=2)),
   graph=line(G23, w=[0, 12, -6, 22], gx=2, gy=2))
G24 = [(0, 0), (10, 60), (15, 60), (30, 0), (40, -40), (55, 0)]
d24 = area(G24, 20, 40); assert close(d24, 0)
G24v = [(0, 8), (6, 8), (10, 0), (14, -8)]
d24v = area(G24v, 0, 14); assert close(d24v, 48)
gq(24, 'Determine the displacement from 20 min to 40 min on the velocity–time graph shown (velocity in m/min).',
   ['400 m', '−200 m', '200 m', '0 m'], 'D',
   'Area above the axis minus area below it.',
   ['At 20 min, v = 40 m/min; it reaches 0 at 30 min.', '20–30 min: ½ × 10 × 40 = +200 m.', '30–40 min: ½ × 10 × (−40) = −200 m. Total: 0 m.'],
   '**0 m.** It travels 200 m forward and 200 m back; 400 m is the distance, not the displacement.',
   'Displacement adds areas with their signs.',
   var('Using the velocity–time graph shown, what is the displacement from 0 s to 14 s?',
       ['48 m', '80 m', '64 m', '32 m'], 0,
       'Area above the axis is positive, below is negative.',
       ['0–6 s: 6 × 8 = 48 m.', '6–10 s: +16 m. 10–14 s: −16 m.', 'Total: 48 m.'],
       '**48 m.** 80 m adds everything as positive (distance), 64 m forgets the negative part, and 32 m subtracts the wrong piece.',
       graph=line(G24v, yl='Velocity (m/s)', w=[0, 14, -10, 10], gx=2, gy=2)),
   graph=line(G24, xl='Time (min)', yl='Velocity (m/min)', w=[0, 55, -40, 80], gx=10, gy=20))
assert 48 + 16 + 16 == 80 and 48 + 16 == 64
# ---- 3. Forces and Newton's laws
gq(26, 'What condition must hold for an object in equilibrium?',
   ['Its weight is zero', 'Its net force is zero', 'Its speed is zero', 'Its forces are unbalanced'], 'B',
   'Equilibrium is about the forces, not the speed.',
   ['Equilibrium means balanced forces.', 'Balanced forces sum to zero.', 'It may still be moving at constant velocity.'],
   '**Net force zero.** Speed zero is only static equilibrium; dynamic equilibrium moves.',
   'Equilibrium: ΣF = 0.',
   var('An object is in dynamic equilibrium. Which must be true?',
       ['Constant velocity and zero net force', 'Rest, with a nonzero net force', 'Steady speeding up from a net force', 'A single force acting on it alone'], 0,
       'Dynamic means moving.',
       ['Equilibrium: net force zero.', 'Dynamic: it is moving.', 'Zero net force while moving means constant velocity.'],
       '**Constant velocity, zero net force.** "At rest" is static equilibrium.'))
gq(28, 'Exactly one nonzero force acts on an object. What must be true?',
   ['It is stationary', 'Its velocity is constant', 'It is in equilibrium', 'It has nonzero acceleration'], 'D',
   'One force has nothing to balance it.',
   ['A single force cannot cancel itself.', 'So the net force is not zero.', 'A net force produces acceleration.'],
   '**Nonzero acceleration.** With nothing to balance it, the force must change the motion.',
   'Unbalanced force → acceleration.',
   var('The forces on a cart are balanced. What must be true of its velocity?',
       ['It stays constant, maybe zero', 'It must be exactly zero', 'It must keep increasing', 'It must keep decreasing'], 0,
       'Balanced forces: no change in motion.',
       ['Balanced means net force zero.', 'Zero net force means zero acceleration.', 'So the velocity does not change.'],
       '**It stays constant.** It might be zero, but a moving cart keeps moving too.'))
o = ['750 N east', '250 N west', '500 N west', '750 N west']
assert 1000 - 500 * 1.5 == 250
gq(30, 'A 500 kg car is pushed east with 1000 N and accelerates east at 1.5 m/s². Determine friction.', o, 'B',
   'Find the net force from F = ma first.',
   ['F_net = 500 × 1.5 = 750 N east.', 'Push − friction = 750 N.', 'Friction = 1000 − 750 = 250 N, pointing west.'],
   '**250 N west.** 750 N is the net force, not the friction.',
   'Net force = applied − friction.',
   var('An 800 kg car is pushed east with 2,000 N and accelerates east at 1.8 m/s². What is the friction force?',
       ['560 N west', '1,440 N west', '560 N east', '3,440 N west'], 0,
       'F_net = ma, then subtract.',
       ['F_net = 800 × 1.8 = 1,440 N east.', 'Friction = 2,000 − 1,440 = 560 N.', 'It opposes the motion: west.'],
       '**560 N west.** 1,440 N is the net force, and friction cannot point the way it moves.'))
assert 2000 - 800 * 1.8 == 560
gq(31, 'Which example illustrates equilibrium?',
   ['A falling rock', 'A runner braking', 'A crate moving up a ramp at constant velocity', 'A car turning at steady speed'], 'C',
   'Equilibrium needs constant velocity.',
   ['The rock speeds up, the runner slows.', 'The turning car changes direction.', 'The crate has constant velocity: zero net force.'],
   '**The crate at constant velocity.** Moving is fine; changing velocity is not.',
   'Constant velocity is equilibrium.',
   var('Which of these is in equilibrium?',
       ['A lamp hanging still from the ceiling', 'A ball at the top of its throw', 'A cyclist speeding up downhill', 'A satellite circling Earth at steady speed'], 0,
       'Zero acceleration?',
       ['The ball at its peak still accelerates down.', 'The cyclist speeds up; the satellite changes direction.', 'The lamp stays still: zero net force.'],
       '**The hanging lamp.** The ball at the top is momentarily still but not in equilibrium.'))
gq(32, 'A car of mass M pushes on a truck of mass 4M with force magnitude F during a collision. What force magnitude does the truck exert on the car?',
   ['4F', '2F', 'F/4', 'F'], 'D',
   'Third law.',
   ['Car on truck and truck on car are a third-law pair.', 'Pairs are equal in size.', 'So the truck pushes on the car with F.'],
   '**F.** The masses decide the accelerations, not the forces.',
   'Third-law pairs are always equal.',
   var('A 60 kg skater pushes a 30 kg skater with 120 N. How large is the force the 30 kg skater exerts on the 60 kg skater?',
       ['120 N', '60 N', '240 N', '0 N'], 0,
       'Third-law pair.',
       ['The two pushes are a third-law pair.', 'They are equal in size.', 'So 120 N.'],
       '**120 N.** Different masses change the accelerations, not the forces.'))
o = ['1 m/s² left', '1 m/s² right', '4 m/s² left', '4 m/s² right']; assert (60 - 2 * 50) / 40 == -1
gq(33, 'A 40 kg block experiences 60 N rightward and two 50 N leftward forces. Find its acceleration.', o, 'A',
   'Add the forces with signs.',
   ['Right: +60 N. Left: −100 N.', 'F_net = −40 N (40 N left).', 'a = 40 ÷ 40 = 1 m/s² left.'],
   '**1 m/s² left.** Both leftward forces count.',
   'Sum every force before dividing.',
   var('A 25 kg block has 90 N pushing right, and 30 N and 20 N pushing left. What is its acceleration?',
       ['1.6 m/s² right', '1.6 m/s² left', '5.6 m/s² right', '3.6 m/s² right'], 0,
       'Net force first.',
       ['Left total: 50 N.', 'F_net = 90 − 50 = 40 N right.', 'a = 40 ÷ 25 = 1.6 m/s² right.'],
       '**1.6 m/s² right.** 5.6 adds every force, and 3.6 ignores the left pushes.'))
assert 40 / 25 == 1.6 and 140 / 25 == 5.6 and 90 / 25 == 3.6
gq(34, 'Which statement correctly describes an action–reaction pair?',
   ['Both forces act on one object', 'The forces act on different objects', 'One occurs before the other', 'The forces point in the same direction'], 'B',
   'A pair is two objects pushing on each other.',
   ['A on B, and B on A.', 'Equal, opposite, simultaneous.', 'Always on different objects.'],
   '**Different objects.** That is why a pair never cancels.',
   'Pairs: equal, opposite, simultaneous, on different objects.',
   var('Which is NOT true of a third-law force pair?',
       ['The two forces act on the same object', 'The two forces are equal in size', 'They point in opposite directions', 'They happen at the same time'], 0,
       'Recall the four properties.',
       ['Equal size: true.', 'Opposite directions and simultaneous: true.', 'Same object: false; they act on different objects.'],
       '**Acting on the same object** is what a pair never does.'))
o = ['0.11', '0.41', '0.31', '0.71']; check_num(o, 'C', (70 - 10 * 4) / (10 * G), 2)
gq(35, 'A 10 kg crate accelerates at 4 m/s² under a horizontal push of 70 N. Find the kinetic friction coefficient.', o, 'C',
   'Net force from F = ma, then friction, then μ.',
   ['F_net = 10 × 4 = 40 N.', 'Friction = 70 − 40 = 30 N.', 'μ = 30 ÷ (10 × 9.8) ≈ 0.31.'],
   '**0.31.** μ divides friction by the normal force, not by the push.',
   'μ = Ff ÷ Fn.',
   var('A 15 kg crate accelerates at 2.0 m/s² under a 60 N horizontal push. What is the coefficient of kinetic friction?',
       ['0.20', '0.41', '0.61', '2.0'], 0,
       'Friction = push − ma; μ = Ff ÷ mg.',
       ['ma = 15 × 2.0 = 30 N.', 'Friction = 60 − 30 = 30 N.', 'μ = 30 ÷ 147 ≈ 0.20.'],
       '**About 0.20.** 0.41 uses the whole push, 0.61 adds ma, and 2.0 divides friction by the mass.'))
assert round(30 / 147, 2) == 0.2 and round(60 / 147, 2) == 0.41 and round(90 / 147, 2) == 0.61
o = ['490 N', '122.5 N', '980 N', '245 N']; check_num(o, 'D', 50 * G / 2, 1)
gq(36, 'Two identical vertical cables share the weight of a stationary 50 kg crate equally. Find the tension in either cable.', o, 'D',
   'Weight first, then share it.',
   ['Weight = 50 × 9.8 = 490 N.', 'Two cables share it equally.', 'Each: 245 N.'],
   '**245 N.** 490 N is the whole weight.',
   'Hanging still: the tensions add up to the weight.',
   var('Three identical vertical cables share the weight of a hanging 36 kg sign equally. What is the tension in each?',
       ['117.6 N', '352.8 N', '176.4 N', '12.0 N'], 0,
       'Weight ÷ 3.',
       ['Weight = 36 × 9.8 = 352.8 N.', 'Three cables share it.', 'Each: 117.6 N.'],
       '**117.6 N.** 352.8 N is the whole weight, 176.4 N splits it two ways, and 12.0 shares the mass.'))
assert close(36 * G / 3, 117.6) and close(36 * G / 2, 176.4)
gq(37, 'A stationary block is pushed rightward on a rough floor. Which forces form a third-law pair?',
   ['Floor friction on block and block friction on floor', 'Weight and normal force on block', 'Push and friction on block', 'Weight and push on block'], 'A',
   'A pair names the same two objects, swapped.',
   ['Floor on block, block on floor: two objects, swapped.', 'Weight and normal force both act on the block.', 'So do the push and the friction.'],
   '**Friction on the block and friction on the floor.** Weight and normal force balance, but they act on the same object.',
   'Swap the objects to find the partner.',
   var('A rope pulls a sled forward across the snow. Which forces form a third-law pair?',
       ['The rope pulls the sled forward; the sled pulls the rope backward', 'The rope pulls the sled forward; friction pulls the sled backward',
        "The sled's weight and the snow's normal force on the sled", "The rope's pull and the sled's weight"], 0,
       'Two objects, swapped.',
       ['Rope on sled, sled on rope.', 'The other options pair forces on the same object.', 'Only the first swaps the objects.'],
       '**Rope on sled and sled on rope.** Friction balances the pull, but both act on the sled.'))
gq(38, 'Which law states that interacting bodies exert equal and opposite forces on each other?',
   ['First law', 'Third law', 'Second law', 'Universal gravitation'], 'B',
   'Interactions come in pairs.',
   ['First law: inertia.', 'Second law: F = ma.', 'Third law: equal and opposite pairs.'],
   '**The third law.**',
   '1: inertia. 2: F = ma. 3: pairs.',
   var('Which law says that acceleration equals net force divided by mass?',
       ['Second law', 'First law', 'Third law', 'Universal gravitation'], 0,
       'a = F_net ÷ m.',
       ['First law: inertia.', 'Third law: pairs.', 'Second law: a = F_net ÷ m.'],
       '**The second law.**'))
gq(40, 'In the diagram, identify the arrow representing the normal force. [The diagram shows a block on a ramp: F₁ points straight down, F₂ points out of the ramp, perpendicular to its surface, and F₃ points up along the ramp.]',
   ['F₁', 'F₂', 'F₃', 'None of these'], 'B',
   'The normal force is perpendicular to the surface.',
   ['F₁, straight down, is the weight.', 'F₃, along the ramp, is friction.', 'F₂, perpendicular to the surface, is the normal force.'],
   '**F₂.** "Normal" means perpendicular to the surface, not straight up.',
   'On a ramp the normal force tilts with the ramp.',
   var('A block sits still on a ramp. Arrow P points straight down, arrow Q points up along the ramp surface, and arrow R points out of the ramp, perpendicular to it. Which arrow is the friction force?',
       ['Q', 'P', 'R', 'None of these'], 0,
       'Friction runs along the surface.',
       ['P is the weight.', 'R is the normal force.', 'Q runs along the surface, holding the block from sliding: friction.'],
       '**Q.** Friction acts along the surface, against the way the block would slide.'))
gq(41, 'Which of the four diagrams represents upward acceleration? [A: normal 3 N up, gravity 3 N down, friction 5 N left, applied 5 N right. B: normal 3 N up, gravity 3 N down, friction 5 N left. C: normal 20 N up, gravity 20 N down. D: air 40 N up, gravity 25 N down.]',
   ['A', 'B', 'C', 'D'], 'D',
   'Add the up and down forces in each.',
   ['A and C balance up and down.', 'B balances vertically (its net force is sideways).', 'D: 40 N up − 25 N down = 15 N up.'],
   '**D, with a net 15 N upward.** B accelerates, but to the left.',
   'Net force direction = acceleration direction.',
   var('Which set of forces on a box gives a DOWNWARD acceleration?',
       ['30 N up and 45 N down', '30 N up and 30 N down', '45 N up and 30 N down', '10 N left, 10 N right, 20 N up and 20 N down'], 0,
       'Compare the up and down totals.',
       ['30 up, 45 down: net 15 N down.', '30 and 30 balance; 45 up and 30 down is net up.', 'The last set balances in both directions.'],
       '**30 N up and 45 N down.** Net 15 N down.'))
gq(42, 'A box slides down a 30° incline. Which change increases its downhill net force, assuming it is initially accelerating downhill?',
   ['Increase the slope angle', 'Decrease the slope angle', 'Increase friction coefficient', 'Decrease mass'], 'A',
   'A steeper slope means more of gravity points along it.',
   ['Downhill pull: mg sin θ, which grows with θ.', 'Friction: μmg cos θ, which shrinks with θ.', 'So a steeper slope increases the net force.'],
   '**Increase the angle.** More friction or less mass would reduce the net force.',
   'Steeper: more mg sin θ, less friction.',
   var('A sled is accelerating down a snowy slope. Which change DECREASES its downhill net force?',
       ['Increase the friction coefficient', 'Make the slope steeper', 'Wax the runners to reduce friction', 'Add mass to the sled'], 0,
       'What pushes back up the slope?',
       ['Friction acts up the slope.', 'More friction leaves less net force downhill.', 'Steeper, waxing and more mass all increase it.'],
       '**More friction.** Adding mass scales up both gravity and friction, so the net force grows.'))
o = ['86 N', '123 N', '150 N', '0 N']; check_num(o, 'B', 150 * C_(35), 0)
gq(43, 'A rope pulls a dresser at 150 N, 35° above horizontal. The dresser moves at constant velocity. Find the friction magnitude.', o, 'B',
   'Constant velocity: friction equals the horizontal pull.',
   ['F_x = 150 cos 35° ≈ 123 N.', 'Constant velocity: net horizontal force 0.', 'Friction ≈ 123 N.'],
   '**123 N.** 86 N uses sine (the vertical part).',
   'Only the horizontal component fights friction.',
   var('A rope pulls a trunk with 90 N at 40° above the horizontal, and it slides at constant velocity. What is the friction force?',
       ['69 N', '58 N', '90 N', '0 N'], 0,
       'Friction = the horizontal component.',
       ['F_x = 90 cos 40° ≈ 69 N.', 'Constant velocity: friction balances it.', 'Friction ≈ 69 N.'],
       '**About 69 N.** 58 N uses sine, and 90 N uses the whole pull.'))
assert round(90 * C_(40)) == 69 and round(90 * S(40)) == 58
# ---- 4. Gravitation and springs
o = ['0.63 m/s²', '9.8 m/s²', '1.63 m/s²', '1020 m/s²']; check_num(o, 'C', 40.8 / 25, 2)
gq(44, 'A 25 kg rock weighs 40.8 N on the Moon. Determine the local value of g.', o, 'C',
   'g = weight ÷ mass.',
   ['g = Fg ÷ m', 'g = 40.8 ÷ 25', 'g ≈ 1.63 m/s²'],
   '**1.63 m/s².** 0.63 is the wrong division? No: 25 ÷ 40.8 ≈ 0.61; 0.63 is a near-miss. 1020 multiplies.',
   'Weight per kilogram is g.',
   var('An 18 kg rock weighs 66.6 N on Mars. What is the gravitational acceleration there?',
       ['3.7 m/s²', '0.27 m/s²', '1199 m/s²', '9.8 m/s²'], 0,
       'g = Fg ÷ m.',
       ['g = 66.6 ÷ 18', 'g = 3.7 m/s²', 'That is the same as 3.7 N/kg.'],
       '**3.7 m/s².** 0.27 divides mass by weight, and 1199 multiplies.'))
assert close(66.6 / 18, 3.7) and round(18 * 66.6) == 1199
o = ['132 N', '20,625 N', '16,170 N', '1293.6 N']; check_num(o, 'D', 1650 / 12.5 * G, 1)
gq(45, 'A visitor weighs 1650 N on a planet where g = 12.5 m/s². What would the visitor weigh on Earth?', o, 'D',
   'Find the mass first; it is the same everywhere.',
   ['m = 1650 ÷ 12.5 = 132 kg.', 'Earth weight = 132 × 9.8.', '= 1293.6 N.'],
   '**1293.6 N.** 132 is the mass in kilograms, not a weight.',
   'Mass travels; weight does not.',
   var('A rover weighs 540 N on a planet where g = 4.5 m/s². What would it weigh on Earth?',
       ['1176 N', '120 N', '2430 N', '248 N'], 0,
       'Mass first.',
       ['m = 540 ÷ 4.5 = 120 kg.', 'Earth weight = 120 × 9.8', '= 1176 N.'],
       '**1176 N.** 120 is the mass, 2430 multiplies by 4.5, and 248 divides by Earth\'s g instead.'))
assert close(540 / 4.5 * G, 1176) and round(540 * 4.5 / G) == 248
o = ['1.47 m', '0.15 m', '1.71 m', '2.94 m']; check_num(o, 'A', 3 * G / 20, 2)
gq(46, 'A 3 kg mass hangs motionless from a spring with k = 20 N/m. Find its extension.', o, 'A',
   'kx = mg.',
   ['Weight = 3 × 9.8 = 29.4 N.', 'x = 29.4 ÷ 20', 'x = 1.47 m'],
   '**1.47 m.** 0.15 m uses the mass, not the weight.',
   'Spring force = weight.',
   var('A 2.5 kg mass hangs still from a spring with k = 49 N/m. How far is the spring stretched?',
       ['0.50 m', '0.051 m', '19.6 m', '1,200 m'], 0,
       'x = mg ÷ k.',
       ['Weight = 2.5 × 9.8 = 24.5 N.', 'x = 24.5 ÷ 49', 'x = 0.50 m'],
       '**0.50 m.** 0.051 uses the mass, and 19.6 divides k by the mass.'))
assert close(2.5 * G / 49, 0.5) and round(49 / 2.5, 1) == 19.6
gq(47, 'Two bodies attract with 64 N. What is the attraction if their separation becomes four times larger?',
   ['16 N', '4 N', '32 N', '256 N'], 'B',
   'Inverse square: 4 times farther, 16 times weaker.',
   ['F ∝ 1 ÷ r².', '4² = 16.', '64 ÷ 16 = 4 N.'],
   '**4 N.** 16 N forgets to square the 4.',
   'Distance × k → force ÷ k².',
   var('Two bodies attract with 90 N. What is the force if their separation is halved?',
       ['360 N', '45 N', '180 N', '22.5 N'], 0,
       'Half the distance: (½)² in the bottom.',
       ['F ∝ 1 ÷ r².', 'Halving r divides r² by 4.', 'So F × 4 = 360 N.'],
       '**360 N.** 180 N forgets to square, and 22.5 N goes the wrong way.'))
o = ['0.0133 N', '0.04 N', '0.12 N', '0.36 N']; check_num(o, 'C', 0.04 * 2100 / 700, 2)
gq(48, 'A 700 kg body attracts a 900 kg body with 0.04 N. If the 700 kg body is replaced with 2100 kg body, what is the force of attraction with the 900 kg body?', o, 'C',
   'Force is proportional to each mass.',
   ['2100 ÷ 700 = 3 times the mass.', 'So 3 times the force.', '0.04 × 3 = 0.12 N.'],
   '**0.12 N.** 0.36 squares the factor, which only distance needs.',
   'Mass: multiply. Distance: square, then divide.',
   var('A 400 kg body attracts a 500 kg body with 0.06 N. If the 500 kg body is replaced by a 125 kg body, what is the force?',
       ['0.015 N', '0.24 N', '0.06 N', '0.0038 N'], 0,
       'What fraction of the mass remains?',
       ['125 ÷ 500 = ¼.', 'Force scales with mass: × ¼.', '0.06 ÷ 4 = 0.015 N.'],
       '**0.015 N.** 0.24 multiplies by 4, and 0.0038 squares the factor.'))
assert close(0.06 / 4, 0.015) and close(0.06 / 16, 0.00375)
gq(49, 'If two masses are moved to twice their original separation, how does their gravitational attraction F change?',
   ['2F', 'F/2', '4F', 'F/4'], 'D',
   'Inverse square.',
   ['F ∝ 1 ÷ r².', 'Double r → r² × 4.', 'F becomes F/4.'],
   '**F/4.** F/2 forgets the square.',
   'Twice as far, a quarter of the force.',
   var('If one of two masses is tripled and their separation stays the same, how does the force F change?',
       ['3F', 'F/3', '9F', 'F/9'], 0,
       'Mass is not squared.',
       ['F ∝ m₁m₂.', 'Triple one mass, triple F.', 'F becomes 3F.'],
       '**3F.** 9F squares the mass, which only happens for distance.'))
o = ['1.96 m', '0.98 m', '5 m', '1800 m']; check_num(o, 'A', 60 * G / 300, 2)
gq(50, 'A spring with a constant of 300 N/m supports a stationary 60 kg mass. How far does it stretch?', o, 'A',
   'kx = mg.',
   ['Weight = 60 × 9.8 = 588 N.', 'x = 588 ÷ 300', 'x = 1.96 m'],
   '**1.96 m.** 5 m divides k by the mass, and 1800 multiplies k by the mass.',
   'Force in newtons, then x = F ÷ k.',
   var('A spring with k = 450 N/m supports a stationary 18 kg mass. How far does it stretch?',
       ['0.39 m', '0.040 m', '25 m', '2.55 m'], 0,
       'kx = mg.',
       ['Weight = 18 × 9.8 = 176.4 N.', 'x = 176.4 ÷ 450', 'x ≈ 0.39 m'],
       '**About 0.39 m.** 0.040 uses the mass, 25 divides k by the mass, and 2.55 divides k by the weight.'))
assert round(18 * G / 450, 2) == 0.39 and round(18 / 450, 3) == 0.04 and round(450 / (18 * G), 2) == 2.55
o = ['15 kg', '1.53 kg', '68 kg', '147 kg']; check_num(o, 'B', 100 * (0.40 - 0.25) / G, 2)
gq(51, 'A vertical spring of spring constant 100 N/m is initially 0.25 m long. When a mass is attached to the spring, it becomes 0.40 m long. Find the attached mass.', o, 'B',
   'Use the stretch, not the length.',
   ['x = 0.40 − 0.25 = 0.15 m.', 'F = kx = 100 × 0.15 = 15 N.', 'm = 15 ÷ 9.8 ≈ 1.53 kg.'],
   '**1.53 kg.** 15 is the force in newtons, not the mass.',
   'Stretch = new length − old length.',
   var('A spring with k = 80 N/m is 0.30 m long. With a mass hanging from it, it is 0.42 m long. What is the mass?',
       ['0.98 kg', '9.6 kg', '3.43 kg', '2.45 kg'], 0,
       'x = 0.42 − 0.30.',
       ['x = 0.12 m.', 'F = 80 × 0.12 = 9.6 N.', 'm = 9.6 ÷ 9.8 ≈ 0.98 kg.'],
       '**About 0.98 kg.** 9.6 is the force, 3.43 uses the full length, and 2.45 uses the unstretched length.'))
assert round(9.6 / G, 2) == 0.98 and round(80 * 0.42 / G, 2) == 3.43 and round(80 * 0.30 / G, 2) == 2.45
# #52: the four curves, redrawn. B and D straight through the origin; A levels off; C curves upward.
CU = {'A': [[0, 0], [2, 1.0], [4, 1.9], [5, 2.2], [6, 2.35], [7, 2.4]],
      'B': [[0, 0], [7, 5.25]],
      'C': [[0, 0], [2, 0.6], [3.5, 1.7], [4.5, 3.2], [5.2, 5.0], [5.5, 6.2]],
      'D': [[0, 0], [1.9, 5.7]]}
def linear(pts):
    s = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:])]
    return max(s) - min(s) < 1e-9
assert [k for k in 'ABCD' if not linear(CU[k])] == ['A', 'C']
g52 = {'w': [0, 8, 0, 7], 'gx': 1, 'gy': 1, 'xl': 'Extension', 'yl': 'Force',
       'series': [{'type': 'pts', 'pts': CU[k]} for k in 'ABCD'],
       'pts': [{'x': CU[k][-1][0], 'y': CU[k][-1][1], 'label': k, 'pos': 'ne' if k != 'D' else 'nw'} for k in 'ABCD']}
gq(52, 'Which pair of curves on the force–extension graph shown is inconsistent with Hooke\'s law over the full plotted range?',
   ['B and D', 'A and B', 'A and C', 'C and D'], 'C',
   "Hooke's law is a straight line through the origin.",
   ['B and D are straight lines through the origin: Hooke\'s law.', 'A levels off; C curves upward.', 'A and C are not proportional.'],
   '**A and C.** A steeper line (D) is just a stiffer spring; it still obeys F = kx.',
   'Proportional = straight AND through zero.',
   var("Which spring's data in the table obey Hooke's law over the full range?",
       ['Spring P', 'Spring Q', 'Spring R', 'Spring S'], 0,
       'Look for force rising by the same amount each centimeter.',
       ['P: 0.5 N more each cm, every time.', 'Q rises faster and faster; R levels off.', 'S rises unevenly.'],
       '**Spring P.** Equal steps in force for equal steps in stretch.',
       graph={'table': {'title': 'Force (N) at each stretch', 'head': ['Spring', '1 cm', '2 cm', '3 cm', '4 cm'],
                        'rows': [['P', '0.5', '1.0', '1.5', '2.0'], ['Q', '0.5', '1.2', '2.1', '3.2'],
                                 ['R', '0.8', '1.4', '1.8', '2.0'], ['S', '0.3', '0.9', '1.1', '1.8']], 'rowHead': True}}),
   graph=g52)
gq(53, 'Two masses attract with force F at separation r. What is the force at separation 3r?',
   ['3F', 'F/3', '9F', 'F/9'], 'D',
   'Inverse square: divide by 3².',
   ['F ∝ 1 ÷ r².', '3r → r² × 9.', 'F becomes F/9.'],
   '**F/9.** The paper prints only A to C; the key\'s D is this answer.',
   'Three times as far: a ninth of the force.',
   var('Two masses attract with force F at separation r. What is the force at separation r/2?',
       ['4F', '2F', 'F/4', 'F/2'], 0,
       'Half the distance: r² ÷ 4.',
       ['F ∝ 1 ÷ r².', 'r/2 → r² ÷ 4.', 'F becomes 4F.'],
       '**4F.** 2F forgets the square; F/4 goes the wrong way.'))
assert [x['paperNo'] for x in GQ] == ON_PAPER, [x['paperNo'] for x in GQ]
# #44's explanation: correct the self-doubt in the text.
GQ[[x['paperNo'] for x in GQ].index(44)]['ex']['main'] = ('**1.63 m/s².** Divide the weight by the mass. 0.63 m/s² is a '
    'near-miss, 9.8 m/s² is Earth\'s value, and 1020 multiplies instead of dividing.')

# ---- review-packet cards: the free-response study guide, turned into a study sheet
cd(GC, 'Physical quantities at a glance',
   '**Know each quantity\'s symbol, SI unit, and whether it is a vector.**\n'
   '• Symbols: Δx, v, a, g, F, m.\n• Momentum (kg·m/s) and impulse (N·s) are both vectors; see their own card.',
   graph={'table': {'head': ['Quantity', 'Unit', 'Type'],
                    'rows': [['Displacement', 'm', 'vector'], ['Speed', 'm/s', 'scalar'],
                             ['Velocity', 'm/s', 'vector'], ['Acceleration', 'm/s²', 'vector'],
                             ['Gravity, g', 'm/s²', 'vector'], ['Force', 'N', 'vector'],
                             ['Mass', 'kg', 'scalar']], 'rowHead': True}})
cd(GC, 'Motion vocabulary',
   '**Velocity is speed plus direction; acceleration is the rate of change of velocity.**\n'
   '• Constant velocity: velocity with a constant value.\n• Vector: a value with a direction. Scalar: a value without one.\n• Component: a part of a vector.')
cd(GC, 'Force vocabulary',
   '**Net force is the sum of all the forces, including direction.**\n'
   '• Normal: the support force, perpendicular to a surface.\n• Tension: the pull of a string or rope.\n'
   '• Friction: the force between surfaces sliding past each other.\n• Spring force: from a stretched or compressed spring.')
cd(GC, 'Equilibrium and systems',
   '**Static equilibrium: forces on a stationary object sum to zero. Dynamic: forces on a moving object sum to zero.**\n'
   '• System: all the objects of interest in a problem.')
cd(GC, "Newton's laws in one line each",
   '**1st: objects keep their motion unless an unbalanced force acts. 2nd: F = ma. 3rd: every action force has an equal and opposite reaction.**')
cd(GC, 'Slope and area: fill in the blanks',
   '**The slope of a v–t graph is acceleration; its area is displacement.**\n'
   '• Slope of a p–t graph: velocity.\n• Area under an a–t graph: change in velocity.\n• Action–reaction forces are equal in magnitude and opposite in direction.')
cd(GC, 'Three ways to accelerate',
   '**Speed up, slow down, or change direction.**\n'
   '• Any of the three needs a net (unbalanced) force.', frm='added')
cd(GC, 'Falling on the Moon',
   '**With g = 1.6 m/s², a dropped ball gains 1.6 m/s of speed every second.**\n'
   '• Its displacement each second is bigger than the second before.\n• After 1, 2, 3 s: speeds 1.6, 3.2, 4.8 m/s.', frm='added')
cd(GC, 'An angled hit, by component',
   '**Vertically the ball slows, stops at the top and speeds up downward; horizontally it keeps a constant velocity.**\n'
   '• Vertical acceleration: 9.8 m/s² down the whole time, including at the top.\n• Horizontal acceleration: zero.', frm='added')
cd(GC, 'Naming the reaction force',
   '**Swap the two objects and reverse the direction.**\n'
   '• "Floor pushes person up" → "person pushes floor down", same size.\n'
   '• "Earth pulls person down" → "person pulls Earth up", same size.', frm='added')
cd(GC, 'Free body diagrams from the guide',
   '**A box resting on a table: weight down, normal force up, equal, so it is in equilibrium.**\n'
   '• A falling apple (no air): weight only, so it accelerates at 9.8 m/s² and is not in equilibrium.\n'
   '• Pulled at an angle on a frictionless floor: only the horizontal component accelerates it.', frm='added')
cd(GC, 'Momentum and impulse',
   '**Momentum p = mv; impulse J = FΔt = Δp.**\n'
   '• The study guide asks about these; the Pre-Comp breakdown does not list them as a topic.\n'
   '• Momentum is in kg·m/s and impulse in N·s, the same unit; both are vectors.\n• In a collision the total momentum before equals the total after.', eq='p = mv   J = FΔt = Δp', frm='added')

# =============================================================================
# WRITE
# =============================================================================
def check(Q, C, guide=False):
    bad = []
    for c in C:
        if not c['def'].startswith('**'): bad.append(c['id'] + ' def')
    for x in Q:
        blob = ' '.join([x['q'], x['hint'], x['ex']['main'], x['ex']['tip']] + x['steps'] + x['opts'])
        if not guide and POSREF.search(blob): bad.append(x['id'] + ' posref')
        if re.match(r'^\s*(Review #\d+ — )?(the same|that same|using the same|on the preceding)', x['q'], re.I): bad.append(x['id'] + ' backref')
        if not (3 <= len(x['steps']) <= 6): bad.append(x['id'] + ' steps')
        if x['kind'] == 'mc' and len(x['opts'][x['ans']]) >= 5 and x['opts'][x['ans']] in x['q']: bad.append(x['id'] + ' self-answer')
        if not guide:
            t = ' '.join([x['q']] + x['opts'])
            m = FORBID.search(t)
            if m: bad.append('%s forbidden %s' % (x['id'], m.group(0)))
    assert not bad, bad

def write(uid, path, title, C, Q, summary, why, objs, note, nextup, extra):
    unit = {'id': uid, 'type': 'unit', 'updatedAt': STAMP, 'classId': 'physics', 'quarter': 2,
            'prep': True, 'precomp': True, 'libv': 1, 'title': title,
            'srcName': 'PreComp Objectives, PreComp Breakdown and the Pre-Comprehensive Review (Physics 8, Drive)',
            'source': 'Physics 8 Pre-Comp review materials',
            'summary': {'text': summary, 'from': 'source'}, 'why': {'text': why, 'from': 'added'},
            'objectives': [{'text': t, 'from': f} for t, f in objs],
            'parentNote': {'text': note, 'from': 'added'},
            'nextUp': {'text': nextup[0], 'minutes': nextup[1], 'from': 'added'},
            'cards': C, 'questions': Q}
    unit.update(extra)
    io.open(os.path.join(REPO, path), 'w', encoding='utf-8').write(
        json.dumps({'v': 4, 'records': {uid: unit}}, ensure_ascii=False, indent=1))
    lv = {1: 0, 2: 0, 3: 0}
    for x in Q: lv[x['lv']] += 1
    print('%-26s %2d cards · %2d questions %s' % (path.split('/')[-1], len(C), len(Q), lv))

BLUEPRINT = ('It follows the school\'s Pre-Comp breakdown: lab skills, 1D motion (basics, equations, graphs), '
             '2D motion (trig, vectors, projectiles) and dynamics (types of forces, gravity, the three laws, '
             'N2L in one and two dimensions), with projectiles and Newton\'s second law weighted most. ')
NOTE_PT = ('Fresh practice built for the Pre-Comp (Physics, Wed 12/16) from the school\'s PreComp Breakdown (the '
           'topic weights) and PreComp Objectives (the recap cards follow its sections). Every number is new: none '
           'of the review packet\'s or the study guide\'s own problems is reused, every answer was computed and '
           'checked, and every wrong option is a named slip. g = 9.8 m/s². Momentum and impulse are on the study '
           'guide but not on the breakdown, so no practice item asks about them (a card on the Review Packet unit '
           'covers them). Force diagrams are described in words or given as component tables, because the app\'s '
           'graphs cannot draw arrowheads.')
OBJ_ALL = [('Read slope and area off position, velocity and acceleration graphs.', 'source'),
           ('Choose and use the right kinematic equation.', 'source'),
           ('Resolve vectors with trig and solve horizontal and angled projectiles.', 'source'),
           ("Apply Newton's three laws, gravity and Hooke's law, in one and two dimensions.", 'source')]
SUM = 'A full practice Pre-Comp across the semester. ' + BLUEPRINT

for CC, QQ, n, nm in ((C1, Q1, 1, 'motion, units and the lab'), (C2, Q2, 2, 'vectors, projectiles and forces'), (C3, Q3, 3, 'forces, gravity and the laws')):
    check(QQ, CC)
    _balance(QQ)
    write('unit-phys-pc-t%d' % n, 'content/phys-pc-test%d.json' % n, 'Pre-Comp Review · Practice Test %d' % n,
          CC, QQ, SUM, 'A test-length set of fresh problems is the closest thing to the real exam: it makes you decide '
          'which idea each question wants, not just apply the one you studied last.', OBJ_ALL,
          NOTE_PT + ' This test\'s recap cards cover %s.' % nm,
          ('Treat it like the real test: one sitting, a calculator in degrees mode, and the formula sheet. Then '
           'flip the cards for anything you missed.', 35), {'round': len(QQ)})

check(GQ, GC, guide=True)
NOTE_G = ('The class\'s Pre-Comprehensive Review packet, question for question, in the paper\'s option order, with a '
          'hand-checked fresh variant of every item for the rescue round. All 47 printed key letters were re-derived '
          'and every one agrees. Paper problems worth knowing: numbers 18, 20, 25, 27, 29 and 39 are missing from the packet even '
          'though the key gives letters for them (the entry grid skips them); #53 prints only options A–C while the '
          'key says D, so D is added as F/9 (the inverse-square answer); #12, #13 and #21 lean on the question '
          'before them, so each stem here restates what it needs and carries its own copy of the graph; #40 and #41 '
          'are force diagrams, described in brackets; #52\'s four curves are redrawn. The cards turn the free-response '
          'Study Guide into a study sheet (vocabulary, the quantities chart, the fill-in blanks and the concept '
          'questions). Two things in that guide worth knowing: its page-4 graph is labelled in hours and ft/min while '
          'the questions under it say seconds, and it asks about momentum and impulse, which the Pre-Comp breakdown '
          'does not list. Both files were read for what they ask only.')
write('unit-phys-pc-guide', 'content/phys-pc-review.json', 'Pre-Comp Review · Review Packet', GC, GQ,
      'The class\'s Pre-Comprehensive Review, all 47 printed items: measurement and units, motion and kinematics, '
      'forces and Newton\'s laws, and gravitation and springs.',
      'Working the class\'s own review again, then a fresh version of each item you miss, tells you exactly which '
      'ideas still need a look before Wednesday.',
      [('Convert units and recognize SI base units.', 'source'), ('Read motion graphs and use the kinematic equations.', 'source'),
       ("Apply Newton's laws, including friction and third-law pairs.", 'source'),
       ("Use weight, Hooke's law and the inverse-square law.", 'source')],
      NOTE_G, ('If you worked the packet on paper, enter the letters you circled; otherwise work it here.', 40),
      {'guide': True, 'book': True})
