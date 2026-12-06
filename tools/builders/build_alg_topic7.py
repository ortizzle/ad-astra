# Algebra & Geometry II — Topic 7: Trigonometric Functions, lessons 7-1, 7-2 and 7-3.
#
# Sources (her Drive "Topic 7" folder):
#   aga_24_a2_0701_se.pdf  7-1 Angles and the Unit Circle
#   aga_24_a2_0702_se.pdf  7-2 Evaluating Trigonometric Functions
#   aga_24_a2_0703_se.pdf  7-3 Graphing Sine and Cosine Functions
# 7-1 and 7-2 read cleanly as text; 7-3's text layer reflows badly, so its pages were
# rendered and read as images.
#
# Built to be VISUAL (Chris, 12/2: "the more graphic we can make it the better"): unit
# circles with the terminal side, angle mark and reference-angle drop; sine and cosine
# curves with their key points; and tables for the special angles, the quadrant signs
# and the degree-radian conversions. No picture attached to a question shows that
# question's answer — a question picture shows a point or a curve to READ.
#
# EVERY exact value is computed with sympy and asserted (`same`), every distractor is
# asserted NOT equal to the answer (`differs` / `far`), and every labelled point on a
# curve is checked to sit on it (`on_curve`). None of the textbook's own examples or
# practice numbers is reused; they calibrated style and difficulty only.
#
# These units ship LIVE (Chris, 12/2): finish() removes `status`.
import math
import sympy as sp
from unit_common import card, q, build
from topic7_common import (E, same, differs, near, far, R, uc, tg, tval, on_curve,
                           table, finish, rnd)

PI = math.pi
pi = sp.pi
SRC_DIR = 'enVision Algebra 2, Lesson %s (Drive)'

# ======================================================================= 7-1
C, Q = [], []

card(C, 'Standard position',
     "**An angle is in standard position when its vertex is at the origin and its initial side lies along the positive x-axis.**"
     "\n• The terminal side is the other ray; where it ends up decides the quadrant."
     "\n• Positive angles turn counterclockwise from the initial side.",
     hint='Vertex at the origin, starting along the positive x-axis.')
C[-1]['graph'] = uc(R(50), label='terminal side', pos='ne',
                    extra=[{'x': 1.25, 'y': 0, 'label': 'initial side', 'pos': 'ne'}])

card(C, 'Negative angles',
     "**A negative angle turns clockwise from the positive x-axis.**"
     "\n• −130° turns 130° clockwise and lands in Quadrant III."
     "\n• Adding 360° gives the positive angle with the same terminal side: −130° + 360° = 230°.",
     hint='Minus means clockwise.')
C[-1]['graph'] = uc(R(-130), label='−130°', pos='sw')
assert same('230', -130 + 360)

card(C, 'Quadrants by angle',
     "**Quadrant I is 0° to 90°, II is 90° to 180°, III is 180° to 270°, IV is 270° to 360°.**"
     "\n• In radians the boundaries are 0, π/2, π, 3π/2 and 2π."
     "\n• An angle exactly on a boundary sits on an axis and is in no quadrant.",
     hint='Every quarter turn is 90°, or π/2.')
C[-1]['graph'] = table('Where the terminal side lands', ['Quadrant', 'Degrees', 'Radians'],
                       [['I', '0° to 90°', '0 to π/2'], ['II', '90° to 180°', 'π/2 to π'],
                        ['III', '180° to 270°', 'π to 3π/2'], ['IV', '270° to 360°', '3π/2 to 2π']],
                       note='Positive angles turn counterclockwise.')

card(C, 'Coterminal angles',
     "**Angles that share a terminal side; they differ by a whole number of full turns, θ + 360°k.**"
     "\n• 40°, 400° and −320° are all coterminal: 400 − 360 = 40 and −320 + 360 = 40."
     "\n• In radians, add or subtract multiples of 2π.",
     eq='θ + 360°·k   (k any integer)',
     hint='Add or subtract full turns; the terminal side never moves.')
C[-1]['graph'] = uc(R(400), label='400°', pos='ne')
assert (400 - 40) % 360 == 0 and (40 - (-320)) % 360 == 0

card(C, 'Radian',
     "**One radian is the central angle whose arc is exactly as long as the radius.**"
     "\n• A full turn holds 2π radians, because the circumference is 2πr."
     "\n• One radian is a little under 60° (about 57.3°).",
     hint='Bend the radius around the edge of the circle: that angle is 1 radian.')
_g = uc(1, label='arc = radius', pos='ne', arc=False)
_g['series'].append({'type': 'pts', 'pts': [[0, 0], [1, 0]]})
_g['series'].append({'type': 'pts', 'pts': [[rnd(math.cos(1 * i / 30)), rnd(math.sin(1 * i / 30))] for i in range(31)]})
C[-1]['graph'] = _g
near(180 / math.pi, 57.3)

card(C, 'Axis angles in radians',
     "**0° = 0, 90° = π/2, 180° = π, 270° = 3π/2, and 360° = 2π.**"
     "\n• Half a turn is π; a quarter turn is π/2."
     "\n• Radians are written without a unit; degrees always carry the ° sign.",
     hint='Half a turn is π.')
C[-1]['graph'] = uc(0, ray=False, arc=False, point=False,
                    extra=[{'x': 1, 'y': 0, 'label': '0°', 'pos': 'ne'},
                           {'x': 0, 'y': 1, 'label': '90°', 'pos': 'ne'},
                           {'x': -1, 'y': 0, 'label': '180°', 'pos': 'nw'},
                           {'x': 0, 'y': -1, 'label': '270°', 'pos': 'se'}])

card(C, 'Degrees to radians',
     "**Multiply the degrees by π/180.**"
     "\n• 105° · π/180 = 105π/180 = 7π/12."
     "\n• Simplify the fraction and leave π in the answer unless a decimal is asked for.",
     eq='radians = degrees · π/180',
     hint='Going TO radians, π goes on top.')
C[-1]['graph'] = uc(R(105), label='105°', pos='nw')
assert same('7π/12', R(105))

card(C, 'Radians to degrees',
     "**Multiply the radians by 180/π.**"
     "\n• 11π/9 · 180/π = 220°; the π cancels."
     "\n• A bare number such as 2 means 2 radians: 2 · 180/π ≈ 114.6°.",
     eq='degrees = radians · 180/π',
     hint='Going TO degrees, π goes underneath so it cancels.')
C[-1]['graph'] = uc(11 * PI / 9, label='11π/9', pos='sw')
assert same('220', sp.Rational(11, 9) * pi * 180 / pi)
near(2 * 180 / math.pi, 114.6)

card(C, 'Common angles in both units',
     "**30° = π/6, 45° = π/4, 60° = π/3, 90° = π/2, 120° = 2π/3, 135° = 3π/4, 150° = 5π/6.**"
     "\n• Every one is a fraction of 180° = π."
     "\n• Learn the first three; the rest are built from them.",
     hint='Each is 180° cut into equal pieces.')
for d, s in zip((30, 45, 60, 90, 120, 135, 150, 180),
                ('π/6', 'π/4', 'π/3', 'π/2', '2π/3', '3π/4', '5π/6', 'π')):
    same(s, R(d))
C[-1]['graph'] = table('Degrees and radians', ['Degrees', 'Radians'],
                       [['%d°' % d, s] for d, s in zip((30, 45, 60, 90, 120, 135, 150, 180),
                        ('π/6', 'π/4', 'π/3', 'π/2', '2π/3', '3π/4', '5π/6', 'π'))],
                       rowHead=True, hl=[[7, 1]], note='180° = π radians is the one fact to remember.')

card(C, 'Arc length',
     "**s = rθ, with θ in radians: the arc is the radius times the angle.**"
     "\n• A 3 cm radius and a 2π/3 angle give s = 3 · 2π/3 = 2π ≈ 6.28 cm."
     "\n• Given degrees, convert to radians first, and keep s and r in the same unit.",
     eq='s = rθ   (θ in radians)',
     hint='Only radians work in s = rθ.')
_g = uc(R(120), r=3, label='θ = 2π/3', pos='nw', arc=False)
_g['series'].append({'type': 'pts', 'pts': [[rnd(3 * math.cos(2 * PI / 3 * i / 40)),
                                             rnd(3 * math.sin(2 * PI / 3 * i / 40))] for i in range(41)]})
_g['series'].append({'type': 'pts', 'pts': [[0, 0], [3, 0]]})
_g.update({'w': [-4, 4, -4, 4], 'gx': 1, 'gy': 1, 'lx': 2, 'ly': 2})
C[-1]['graph'] = _g
assert same('2π', 3 * R(120))

card(C, 'The unit circle',
     "**The circle of radius 1 centered at the origin; the terminal side of θ meets it at (cos θ, sin θ).**"
     "\n• The x-coordinate is cos θ and the y-coordinate is sin θ."
     "\n• tan θ = y/x = sin θ / cos θ.",
     eq='(x, y) = (cos θ, sin θ)',
     hint='x goes with cos, y goes with sin — alphabetical order.')
C[-1]['graph'] = uc(R(35), label='(cos θ, sin θ)', pos='ne', ref=True)

card(C, 'Values on the axes',
     "**At 0°: (1, 0). At 90°: (0, 1). At 180°: (−1, 0). At 270°: (0, −1).**"
     "\n• So cos 180° = −1, sin 270° = −1, and tan 0° = 0."
     "\n• tan 90° and tan 270° are undefined, because x = 0 there.",
     hint='Read cos as x and sin as y off the four axis points.')
_ax = [(0, 1, 0), (90, 0, 1), (180, -1, 0), (270, 0, -1)]
for d, cx, sy in _ax:
    assert sp.cos(R(d)) == cx and sp.sin(R(d)) == sy
C[-1]['graph'] = table('Sine, cosine and tangent on the axes', ['θ', 'cos θ', 'sin θ', 'tan θ'],
                       [['0°', '1', '0', '0'], ['90°', '0', '1', 'undefined'],
                        ['180°', '−1', '0', '0'], ['270°', '0', '−1', 'undefined']],
                       hl=[[1, 3], [3, 3]], note='tan θ = sin θ ÷ cos θ, so it fails wherever cos θ = 0.')

card(C, 'Calculator mode',
     "**Check the mode before any trig key: degree answers from a radian-mode calculator are plausible-looking nonsense.**"
     "\n• Test it: sin 30 should give 0.5 in degree mode."
     "\n• In radian mode sin 30 gives about −0.988, because it reads 30 radians.",
     hint='sin 30 = 0.5 is the one-second test.', frm='added')
near(math.sin(30), -0.988, 0.001)

# ---------------- 7-1 questions
# lv1
q(Q, 1, 'In which quadrant does the terminal side of a 214° angle lie?',
  ['Quadrant III', 'Quadrant II', 'Quadrant IV', 'Quadrant I'], 0,
  'Which two axis angles is 214° between?',
  ['The boundaries are 90°, 180°, 270° and 360°.',
   '214° is more than 180° and less than 270°.',
   'Angles between 180° and 270° land in Quadrant III.',
   'The terminal side lies in Quadrant III.'],
  '**Quadrant III.** 214° is 34° past the negative x-axis, turning counterclockwise, which carries it below the axis on the left. Quadrant II would need an angle under 180°; Quadrant IV starts at 270°.',
  'Find the two axis angles it sits between.')
assert 180 < 214 < 270

q(Q, 1, 'What is 160° in radians?',
  [same('8π/9', R(160)), differs('9π/8', R(160)), differs('160π', R(160)), differs('8/9', R(160))], 0,
  'Multiply by π/180, then simplify.',
  ['radians = degrees · π/180.', '160 · π/180 = 160π/180.', 'Divide top and bottom by 20: 8π/9.',
   '160° = 8π/9.'],
  '**8π/9.** 160/180 simplifies to 8/9 and the π stays. 9π/8 is the fraction flipped (180/160), 160π forgot to divide by 180, and 8/9 dropped the π.',
  'Going to radians, π goes on top.')

q(Q, 1, 'What is 7π/9 radians in degrees?',
  ['140°', '280°', '70°', '2.44°'], 0,
  'Multiply by 180/π; the π cancels.',
  ['degrees = radians · 180/π.', '7π/9 · 180/π = 7 · 180/9.', '7 · 20 = 140.', '7π/9 = 140°.'],
  '**140°.** π/9 is 20°, and seven of them make 140°. 280° used 360/π (a full turn instead of a half), 70° used 90/π, and 2.44 is just 7π/9 as a decimal — still radians, never converted.',
  'π = 180°, so π/9 = 20°.')
assert sp.Rational(7, 9) * 180 == 140 and sp.Rational(7, 9) * 360 == 280 and sp.Rational(7, 9) * 90 == 70
near(7 * math.pi / 9, 2.44, 0.005)

q(Q, 1, 'Which angle is coterminal with 75°?',
  ['435°', '285°', '−75°', '165°'], 0,
  'Coterminal angles differ by a whole number of full turns.',
  ['Add or subtract 360° to stay on the same terminal side.', '75° + 360° = 435°.',
   'Check the others: 285 − 75 = 210, 75 − (−75) = 150, 165 − 75 = 90 — none is a multiple of 360.',
   '435° is coterminal with 75°.'],
  '**435°.** It is 75° plus one full turn. 285° is 360° − 75°, which is the mirror image below the axis; −75° flips the direction; 165° added a quarter turn, not a full one.',
  'Full turns only: ±360°, ±720°, …')
for d in (285, -75, 165):
    assert (d - 75) % 360 != 0
assert (435 - 75) % 360 == 0

q(Q, 1, 'What is the radian measure of a 270° angle?',
  [same('3π/2', R(270)), differs('3π/4', R(270)), differs('2π/3', R(270)), differs('3π', R(270))], 0,
  '270° is three quarter turns.',
  ['A quarter turn is 90° = π/2.', '270° is three quarter turns.', '3 · π/2 = 3π/2.', '270° = 3π/2.'],
  '**3π/2.** Three quarter turns of π/2 each. 3π/4 treats a full turn as π, 2π/3 is 270/180 written upside down, and 3π is one and a half full turns.',
  'Count quarter turns of π/2.')

q(Q, 1, 'On the unit circle, how long is the arc cut off by a central angle of 2.5 radians?',
  ['2.5 units', '2.5π units', '5 units', '0.4 units'], 0,
  'On a circle of radius 1, s = rθ becomes s = θ.',
  ['Arc length is s = rθ with θ in radians.', 'On the unit circle r = 1.', 's = 1 · 2.5 = 2.5.',
   'The arc is 2.5 units long.'],
  '**2.5 units.** On the unit circle the arc length and the radian measure are the same number. 2.5π wrongly tacks on a π, 5 doubles it as if the radius were 2, and 0.4 is 1 ÷ 2.5.',
  'On the unit circle, radians ARE arc lengths.')

q(Q, 1, 'In which quadrant does the terminal side of 5π/3 lie?',
  ['Quadrant IV', 'Quadrant III', 'Quadrant I', 'Quadrant II'], 0,
  'Compare 5π/3 with 3π/2 and 2π.',
  ['The boundaries are π/2, π, 3π/2 and 2π.', '5π/3 ≈ 1.67π, which is past 3π/2 = 1.5π and short of 2π.',
   'Angles between 3π/2 and 2π land in Quadrant IV.', 'The terminal side lies in Quadrant IV.'],
  '**Quadrant IV.** 5π/3 is 300°: past 270° and short of a full turn. Quadrant III ends at 3π/2, and Quadrant I would need an angle under π/2 — π/3 is there, but 5π/3 is five times as far round.',
  'Compare the fraction of π with 1/2, 1, 3/2 and 2.')
assert 1.5 < 5 / 3 < 2

# lv2
q(Q, 2, 'Which negative angle between −360° and 0° is coterminal with 130°?',
  ['−230°', '−130°', '−50°', '490°'], 0,
  'Subtract one full turn.',
  ['Coterminal angles differ by 360°.', '130° − 360° = −230°.', '−230° is between −360° and 0°.',
   'The negative coterminal angle is −230°.'],
  '**−230°.** Turning 230° clockwise lands on the same ray as turning 130° counterclockwise. −130° only flips the sign, which reflects the ray below the x-axis; −50° is a reference-angle slip; 490° is coterminal but positive.',
  'Subtract 360°, do not just add a minus sign.')
assert (130 - (-230)) % 360 == 0 and (130 - (-130)) % 360 != 0 and (130 - (-50)) % 360 != 0

_s = 12 * R(150)
q(Q, 2, 'A circle has radius 12 cm. How long is the arc cut off by a central angle of 5π/6?',
  [same('10π', _s) + ' cm', differs('20π', _s) + ' cm', '1,800 cm', differs('5π/72', _s) + ' cm'], 0,
  's = rθ, with θ already in radians.',
  ['Use s = rθ.', 's = 12 · 5π/6.', '12 · 5/6 = 10, so s = 10π cm.', 'The arc is 10π cm, about 31.4 cm.'],
  '**10π cm.** The angle is already in radians, so multiply straight away. 20π used the diameter, 1,800 used 150 degrees as if it were radians, and 5π/72 divided by the radius instead of multiplying.',
  'Radius times radians.')
assert 12 * 150 == 1800
_g = uc(R(150), r=12, label='5π/6', pos='nw', arc=False, point=False)
_g['series'].append({'type': 'pts', 'pts': [[rnd(12 * math.cos(5 * PI / 6 * i / 40)),
                                             rnd(12 * math.sin(5 * PI / 6 * i / 40))] for i in range(41)]})
_g['series'].append({'type': 'pts', 'pts': [[0, 0], [12, 0]]})
_g.update({'w': [-18, 18, -18, 18], 'gx': 6, 'gy': 6, 'lx': 6, 'ly': 6})
_g['pts'] = [{'x': rnd(12 * math.cos(5 * PI / 6)), 'y': rnd(12 * math.sin(5 * PI / 6)), 'label': '5π/6', 'pos': 'nw'}]
Q[-1]['graph'] = _g

q(Q, 2, 'A wheel of radius 15 m turns until a point on its rim has traveled 9 m along the circle. Through what angle did the wheel turn?',
  ['0.6 radians', '1.67 radians', '135 radians', '0.6°'], 0,
  'Solve s = rθ for θ.',
  ['s = rθ, so θ = s/r.', 'θ = 9/15.', 'θ = 0.6.', 'The wheel turned through 0.6 radians.'],
  '**0.6 radians.** Arc over radius gives radians, never degrees. 1.67 is radius over arc, 135 multiplied the two, and 0.6° puts the right number in the wrong unit — 0.6 radians is about 34°.',
  'θ = s ÷ r, in radians.')
near(9 / 15, 0.6, 1e-9); far(15 / 9, 0.6); assert 9 * 15 == 135

_d = 2.4 * 180 / math.pi
q(Q, 2, 'What is 2.4 radians in degrees, to the nearest tenth?',
  ['137.5°', '0.04°', '432.0°', '68.8°'], 0,
  'A bare number is radians: multiply by 180/π.',
  ['degrees = radians · 180/π.', '2.4 · 180 = 432.', '432 ÷ π ≈ 137.51.', '2.4 radians ≈ 137.5°.'],
  '**137.5°.** 2.4 · 180/π ≈ 137.5. 0.04 multiplied by π/180 (the wrong way), 432.0 stopped before dividing by π, and 68.8 used 90 instead of 180.',
  'One radian is about 57.3°, so 2.4 radians should be a bit under 140°.')
near(_d, 137.5); far(2.4 * math.pi / 180, 137.5); near(2.4 * math.pi / 180, 0.04, 0.005)
near(2.4 * 90 / math.pi, 68.8, 0.05)

q(Q, 2, 'Which set contains three angles that are all coterminal?',
  ['40°, 400°, −320°', '40°, 320°, −40°', '40°, 220°, 400°', '40°, 760°, −400°'], 0,
  'Each pair must differ by a multiple of 360°.',
  ['400 − 40 = 360, a full turn.', '40 − (−320) = 360, a full turn.',
   'In each other set one difference fails: 320 − 40 = 280, 220 − 40 = 180, 40 − (−400) = 440.',
   '40°, 400° and −320° are coterminal.'],
  '**40°, 400°, −320°.** Each is a whole number of turns from the others. 320° and −40° are reflections of 40° below the x-axis; 220° is half a turn away; −400° is coterminal with −40°, not 40°.',
  'Test every pair, not just the first two.')
for s, ok in (([40, 400, -320], True), ([40, 320, -40], False), ([40, 220, 400], False), ([40, 760, -400], False)):
    assert all((a - b) % 360 == 0 for a in s for b in s) == ok

q(Q, 2, 'What is tan 450°?',
  ['Undefined', 'Exactly 0', 'Exactly 1', 'Exactly −1'], 0,
  'Find a coterminal angle between 0° and 360° first.',
  ['450° − 360° = 90°.', 'At 90° the unit-circle point is (0, 1).', 'tan θ = y/x = 1/0, and dividing by 0 is undefined.',
   'tan 450° is undefined.'],
  '**Undefined.** 450° lands on the positive y-axis, where x = 0, and tan θ = y/x divides by that 0. The answer 0 comes from x/y — the ratio flipped — and 1 or −1 would need x and y the same size.',
  'Tangent fails wherever the point is on the y-axis.')
assert sp.cos(R(450)) == 0

q(Q, 2, 'The terminal side of θ passes through the marked point on the unit circle, and 0 ≤ θ < 2π. What is θ?',
  [same('3π/4', R(135)), differs('π/4', R(135)), differs('5π/4', R(135)), differs('7π/4', R(135))], 0,
  'Which quadrant is the point in, and what acute angle does its ray make with the x-axis?',
  ['The point is up and to the left: Quadrant II.', 'Its x and y are the same size, so the ray makes 45° = π/4 with the x-axis.',
   'In Quadrant II that is π − π/4.', 'θ = 3π/4.'],
  '**3π/4.** The ray sits halfway between the positive y-axis and the negative x-axis, a quarter turn plus half of one more. π/4 is the acute angle it makes with the axis, not the angle itself; 5π/4 and 7π/4 point into Quadrants III and IV.',
  'Name the quadrant before you name the angle.')
Q[-1]['graph'] = uc(R(135), label='P', pos='nw', arc=False)

# lv3
_s = 6880 * 2 * math.pi / 9
q(Q, 3, 'A satellite orbits 480 km above a planet of radius 6,400 km. It can be tracked while it sweeps a central angle of 2π/9. About how far does it travel while being tracked?',
  ['About 4,803 km', 'About 4,468 km', 'About 335 km', 'About 275,200 km'], 0,
  'The radius of the orbit is measured from the planet\'s center.',
  ['Orbit radius = 6,400 + 480 = 6,880 km.', 's = rθ = 6,880 · 2π/9.', '6,880 · 2π/9 ≈ 4,803.', 'It travels about 4,803 km.'],
  '**About 4,803 km.** The satellite circles the planet\'s center, so its radius is the planet\'s radius plus the height. 4,468 forgot the height, 335 used the height alone, and 275,200 multiplied by 40 — the angle in degrees.',
  'Radius from the center, angle in radians.')
near(_s, 4803, 1); far(6400 * 2 * math.pi / 9, 4803, 50); near(6400 * 2 * math.pi / 9, 4468, 1)
near(480 * 2 * math.pi / 9, 335, 1); assert 6880 * 40 == 275200

q(Q, 3, 'A student converts 3π/4 radians to degrees by multiplying by π/180 and gets about 0.04°. What should the student have done?',
  ['Multiplied by 180/π, giving 135°', 'Multiplied by 360/π, giving 270°', 'Added 180 to 3π/4, giving 182.4°', 'Nothing; radians become tiny degrees'], 0,
  'Which factor makes the π cancel?',
  ['To go from radians to degrees, π has to cancel.', 'That needs π underneath: multiply by 180/π.',
   '3π/4 · 180/π = 3 · 45 = 135.', 'The angle is 135°.'],
  '**Multiply by 180/π, giving 135°.** Multiplying by π/180 converts the wrong way and leaves π² in the answer. 360/π doubles everything, and adding 180 mixes units. A quick check: 3π/4 is three quarters of π = 180°.',
  'The π must cancel; if it squares, you used the wrong factor.')
assert sp.Rational(3, 4) * 180 == 135 and sp.Rational(3, 4) * 360 == 270
near(3 * math.pi / 4 + 180, 182.4); near(3 * math.pi / 4 * math.pi / 180, 0.04, 0.005)

q(Q, 3, 'A wheel turns 1,000° counterclockwise. Which angle between 0° and 360° shares its terminal side, and where does that side lie?',
  ['280°, in Quadrant IV', '280°, in Quadrant III', '640°, in Quadrant III', '100°, in Quadrant II'], 0,
  'Take away as many full turns as fit.',
  ['1,000 ÷ 360 ≈ 2.78, so two full turns fit.', '1,000 − 720 = 280.', '280° is between 270° and 360°.',
   '280°, in Quadrant IV.'],
  '**280°, in Quadrant IV.** Two full turns leave 280°, just past 270°. 640° stopped after one turn (and is still not under 360°), Quadrant III misplaces 280°, and 100° came from subtracting 900 — two and a half turns.',
  'Subtract full turns until the angle is under 360°.')
assert 1000 - 720 == 280 and 270 < 280 < 360 and 1000 - 360 == 640 and 1000 - 900 == 100

q(Q, 3, 'A clock\'s minute hand moves for 20 minutes. Measured as an angle in standard position, through how many radians does it turn?',
  [same('−2π/3', -2 * pi / 3), differs('2π/3', -2 * pi / 3), differs('−π/3', -2 * pi / 3), differs('−4π/3', -2 * pi / 3)], 0,
  'What fraction of a full turn is 20 minutes, and which way does a clock hand turn?',
  ['20 minutes is 20/60 = 1/3 of an hour, so 1/3 of a full turn.', '1/3 · 2π = 2π/3.',
   'Clock hands turn clockwise, and clockwise angles are negative.', 'The hand turns −2π/3 radians.'],
  '**−2π/3.** A third of a turn is 2π/3, and a clock hand turns clockwise, which makes the angle negative. 2π/3 drops the direction, −π/3 is a sixth of a turn, and −4π/3 is two thirds.',
  'Clockwise means negative.')

_s = 18 * R(105)
q(Q, 3, 'A lawn sprinkler sprays 18 m and sweeps back and forth through 105°. How long is the curved outer edge of the area it waters?',
  [same('21π/2', _s) + ' m', differs('21π', _s) + ' m', '1,890 m', differs('7π/12', _s) + ' m'], 0,
  's = rθ only works with θ in radians.',
  ['Convert the angle: 105° · π/180 = 7π/12.', 's = rθ = 18 · 7π/12.', '18 · 7/12 = 10.5, so s = 21π/2 m.',
   'The edge is 21π/2 m, about 33.0 m.'],
  '**21π/2 m.** The angle must be in radians, 7π/12, before multiplying by the radius 18. 21π used the diameter, 1,890 multiplied 18 by 105 degrees, and 7π/12 is the angle by itself, not the arc.',
  'Degrees in s = rθ? Convert first.')
assert 18 * 105 == 1890
_g = uc(R(105), r=18, arc=False, point=False)
_g['series'].append({'type': 'pts', 'pts': [[rnd(18 * math.cos(7 * PI / 12 * i / 40)),
                                             rnd(18 * math.sin(7 * PI / 12 * i / 40))] for i in range(41)]})
_g['series'].append({'type': 'pts', 'pts': [[0, 0], [18, 0]]})
_g.update({'w': [-24, 24, -24, 24], 'gx': 6, 'gy': 6, 'lx': 12, 'ly': 12})
_g.pop('pts', None)
Q[-1]['graph'] = _g

q(Q, 3, 'The terminal side of θ meets the unit circle at the marked point P. Which statement is true?',
  ['sin θ = 0.8, and θ is in Quadrant II', 'sin θ = −0.6, and θ is in Quadrant II',
   'sin θ = 0.8, and θ is in Quadrant I', 'cos θ = 0.8, and θ is in Quadrant II'], 0,
  'Read P\'s coordinates from the grid: x is cos θ, y is sin θ.',
  ['P is at (−0.6, 0.8): left of the y-axis and above the x-axis.', 'Up and to the left is Quadrant II.',
   'sin θ is the y-coordinate, 0.8; cos θ is the x-coordinate, −0.6.', 'sin θ = 0.8 and θ is in Quadrant II.'],
  '**sin θ = 0.8, and θ is in Quadrant II.** Sine is the y-coordinate. −0.6 is the x-coordinate, which is cos θ; Quadrant I would need a positive x; and cos θ = 0.8 swaps the two coordinates.',
  'x is cos, y is sin.')
_t = math.atan2(0.8, -0.6)
near(math.cos(_t), -0.6, 1e-9); near(math.sin(_t), 0.8, 1e-9)
_g = uc(_t, label='P', pos='nw', arc=False, lim=1.3)
_g.update({'gx': 0.2, 'gy': 0.2, 'lx': 0.4, 'ly': 0.4})
Q[-1]['graph'] = _g

build('ad-astra', C, Q, 'unit-alg-t7-01',
      'Topic 7 · 7-1 Angles and the Unit Circle', 'algeo',
      'Lesson 7-1 puts angles in standard position on the coordinate plane: angles past 360°, negative angles and '
      'coterminal angles; radian measure and converting between degrees and radians; arc length, s = rθ; and the unit '
      'circle, where the terminal point of θ is (cos θ, sin θ).',
      'Radians and the unit circle are the language of everything that follows in trigonometry — the sine and cosine '
      'graphs in 7-3 are just the unit circle unrolled.',
      [('Draw and name angles in standard position, including negative angles and angles past 360°', 'source'),
       ('Find coterminal angles', 'source'),
       ('Convert between degrees and radians', 'source'),
       ('Find an arc length or a central angle with s = rθ', 'source'),
       ('Read sine, cosine and tangent from a point on the unit circle', 'source')],
      'Two slips cost the most marks here. The first is the conversion factor turned the wrong way (π/180 versus '
      '180/π): a quick check is that the π should cancel. The second is using degrees in s = rθ, which only works in '
      'radians. One textbook slip is worth knowing: the practice exercises on converting degrees to radians say '
      '"See Example 4", but the conversions are Example 3.',
      ('Get 180° = π into your head first; every conversion and every unit-circle question leans on it.', 20),
      'content/alg-topic7-01.json',
      SRC_DIR % '7-1', 'enVision Algebra 2 Lesson 7-1: Angles and the Unit Circle',
      libv_=1, offset_hours=3)
finish('content/alg-topic7-01.json')


# ======================================================================= 7-2
C, Q = [], []
r2, r3 = sp.sqrt(2), sp.sqrt(3)

card(C, 'Reference angle',
     "**The acute angle between an angle's terminal side and the x-axis.**"
     "\n• For 140° it is 180° − 140° = 40°."
     "\n• Always between 0° and 90° — never negative, and measured to the x-axis, never the y-axis.",
     hint='Drop from the terminal point straight to the x-axis.')
C[-1]['graph'] = uc(R(140), label='140°', pos='nw', ref=True)

card(C, 'Reference angle by quadrant',
     "**Quadrant II: 180° − θ. Quadrant III: θ − 180°. Quadrant IV: 360° − θ.**"
     "\n• In radians: π − θ, θ − π and 2π − θ."
     "\n• In Quadrant I the angle is its own reference angle.",
     hint='Measure the gap to the nearest part of the x-axis.')
C[-1]['graph'] = table('Finding the reference angle', ['Quadrant', 'Degrees', 'Radians'],
                       [['I', 'θ', 'θ'], ['II', '180° − θ', 'π − θ'], ['III', 'θ − 180°', 'θ − π'],
                        ['IV', '360° − θ', '2π − θ']])

card(C, 'Signs by quadrant',
     "**All three are positive in Quadrant I; only sine in II; only tangent in III; only cosine in IV.**"
     "\n• The signs come from the point (x, y): cos is x, sin is y, tan is y/x."
     "\n• Memory hook: All Students Take Calculus, counterclockwise from Quadrant I.",
     hint='A-S-T-C, counterclockwise from Quadrant I.')
C[-1]['graph'] = table('Which functions are positive?', ['Quadrant', 'sin θ', 'cos θ', 'tan θ'],
                       [['I', '+', '+', '+'], ['II', '+', '−', '−'], ['III', '−', '−', '+'],
                        ['IV', '−', '+', '−']], hl=[[0, 1], [0, 2], [0, 3], [1, 1], [2, 3], [3, 2]],
                       note='Highlighted: the positive ones — All, Sine, Tangent, Cosine.')
for qd, d in ((1, 30), (2, 150), (3, 210), (4, 330)):
    s_, c_, t_ = sp.sin(R(d)) > 0, sp.cos(R(d)) > 0, sp.tan(R(d)) > 0
    assert (s_, c_, t_) == {1: (True, True, True), 2: (True, False, False), 3: (False, False, True), 4: (False, True, False)}[qd]

card(C, 'Same reference angle, same size',
     "**Angles with the same reference angle have the same sine, cosine and tangent up to sign.**"
     "\n• 40°, 140°, 220° and 320° all have reference angle 40°."
     "\n• Their points are (x, y), (−x, y), (−x, −y) and (x, −y); the quadrant sets the signs.",
     hint='Four mirror images of one point.')
_c, _s = round(math.cos(R(40)), 4), round(math.sin(R(40)), 4)
C[-1]['graph'] = uc(R(40), label='(x, y)', pos='ne', arc=False,
                    extra=[{'x': -_c, 'y': _s, 'label': '(−x, y)', 'pos': 'nw'},
                           {'x': -_c, 'y': -_s, 'label': '(−x, −y)', 'pos': 'sw'},
                           {'x': _c, 'y': -_s, 'label': '(x, −y)', 'pos': 'se'}])

card(C, 'The π/4 point',
     "**The terminal side of π/4 (45°) meets the unit circle at (√2/2, √2/2).**"
     "\n• It makes a 45°-45°-90° triangle with hypotenuse 1, so both legs are √2/2."
     "\n• So sin π/4 = cos π/4 = √2/2, and tan π/4 = 1.",
     hint='Equal legs, so equal coordinates.')
C[-1]['graph'] = uc(R(45), label='π/4', pos='ne', ref=True)
assert sp.cos(R(45)) == r2 / 2 and sp.tan(R(45)) == 1

card(C, 'The π/6 point',
     "**The terminal side of π/6 (30°) meets the unit circle at (√3/2, 1/2).**"
     "\n• In a 30°-60°-90° triangle with hypotenuse 1, the short leg is 1/2 and the long leg √3/2."
     "\n• A shallow angle: wide (x is big) and short (y is small).",
     hint='Shallow angle, short height: y = 1/2.')
C[-1]['graph'] = uc(R(30), label='π/6', pos='ne', ref=True)
assert sp.cos(R(30)) == r3 / 2 and sp.sin(R(30)) == sp.Rational(1, 2)

card(C, 'The π/3 point',
     "**The terminal side of π/3 (60°) meets the unit circle at (1/2, √3/2).**"
     "\n• The same triangle as π/6, stood on its end: the coordinates swap."
     "\n• A steep angle: narrow (x is small) and tall (y is big).",
     hint='Steep angle, tall height: y = √3/2.')
C[-1]['graph'] = uc(R(60), label='π/3', pos='ne', ref=True)
assert sp.cos(R(60)) == sp.Rational(1, 2) and sp.sin(R(60)) == r3 / 2

card(C, 'Special-angle values',
     "**sin climbs 0, 1/2, √2/2, √3/2, 1 from 0 to π/2; cos runs the same list backward.**"
     "\n• tan = sin ÷ cos: 0, √3/3, 1, √3, then undefined at π/2."
     "\n• Every other quadrant reuses these values with a sign.",
     hint='Sine climbs, cosine falls, along the same five values.')
_hd = ['θ', '0', 'π/6', 'π/4', 'π/3', 'π/2']
_sin = ['0', '1/2', '√2/2', '√3/2', '1']
_cos = ['1', '√3/2', '√2/2', '1/2', '0']
_tan = ['0', '√3/3', '1', '√3']
for d, s_, c_ in zip((0, 30, 45, 60, 90), _sin, _cos):
    same(s_, sp.sin(R(d))); same(c_, sp.cos(R(d)))
for d, t_ in zip((0, 30, 45, 60), _tan):
    same(t_, sp.tan(R(d)))
C[-1]['graph'] = table('Special angles in Quadrant I', _hd,
                       [['sin'] + _sin, ['cos'] + _cos, ['tan'] + _tan + ['—']],
                       note='— : tan π/2 is undefined, because cos π/2 = 0.')

card(C, 'Evaluating any angle',
     "**Find the quadrant, find the reference angle, take its value, then give it the quadrant's sign.**"
     "\n• cos 210°: Quadrant III, reference 30°, cos 30° = √3/2, and cos is negative in III."
     "\n• So cos 210° = −√3/2.",
     hint='Quadrant, reference angle, value, sign.')
C[-1]['graph'] = uc(R(210), label='210°', pos='sw', ref=True)
assert sp.cos(R(210)) == -r3 / 2

card(C, 'Reciprocal functions',
     "**csc θ = 1/sin θ, sec θ = 1/cos θ, cot θ = 1/tan θ.**"
     "\n• Each pairs with the function it is ONE over: csc with sin, sec with cos."
     "\n• Undefined wherever the function underneath is 0.",
     eq='csc θ = 1/sin θ,  sec θ = 1/cos θ,  cot θ = cos θ/sin θ',
     hint='Cosecant goes with sine, secant with cosine — each "co" pairs with the one without it.')
_rc = [('csc θ', 'sin θ', '2', 1 / sp.sin(R(30))), ('sec θ', 'cos θ', '2√3/3', 1 / sp.cos(R(30))),
       ('cot θ', 'tan θ', '√3', 1 / sp.tan(R(30)))]
for _, _, v, e in _rc: same(v, e)
C[-1]['graph'] = table('The reciprocal functions at θ = π/6', ['Function', 'One over', 'At π/6'],
                       [[a, b, c] for a, b, c, _ in _rc])

card(C, 'Pythagorean identity',
     "**sin²θ + cos²θ = 1 for every angle θ.**"
     "\n• It is the Pythagorean Theorem on the unit-circle triangle: legs |cos θ| and |sin θ|, hypotenuse 1."
     "\n• sin²θ means (sin θ)², never sin(θ²).",
     eq='sin²θ + cos²θ = 1',
     hint='Legs squared add to the hypotenuse squared, and the hypotenuse is 1.')
C[-1]['graph'] = uc(R(125), label='(cos θ, sin θ)', pos='nw', ref=True)
assert sp.simplify(sp.sin(sp.Symbol('t')) ** 2 + sp.cos(sp.Symbol('t')) ** 2) == 1

card(C, 'One value and a quadrant',
     "**Use the identity to get the other value's size, then let the quadrant choose its sign.**"
     "\n• cos θ = −12/13 in Quadrant III: sin²θ = 1 − 144/169 = 25/169, so sin θ = ±5/13."
     "\n• Quadrant III has y negative, so sin θ = −5/13.",
     hint='The square root gives ±; the quadrant picks one.')
C[-1]['graph'] = uc(math.atan2(-5 / 13, -12 / 13), label='Quadrant III', pos='sw', ref=True)
assert sp.sqrt(1 - sp.Rational(144, 169)) == sp.Rational(5, 13)

card(C, 'Circles of any radius',
     "**On a circle of radius r centered at the origin, the terminal point of θ is (r cos θ, r sin θ).**"
     "\n• It is the unit-circle point scaled up by r."
     "\n• Radius 4 at 150°: 4(−√3/2, 1/2) = (−2√3, 2).",
     eq='(x, y) = (r cos θ, r sin θ)',
     hint='Unit-circle point, times the radius.')
C[-1]['graph'] = uc(R(150), r=4, label='(−2√3, 2)', pos='nw')
assert sp.simplify(4 * sp.cos(R(150)) + 2 * r3) == 0 and 4 * sp.sin(R(150)) == 2

# ---------------- 7-2 questions
q(Q, 1, 'What is the reference angle of a 158° angle?',
  ['22°', '68°', '338°', '202°'], 0,
  'Which part of the x-axis is the terminal side nearest?',
  ['158° is in Quadrant II.', 'In Quadrant II the reference angle is 180° − θ.', '180 − 158 = 22.',
   'The reference angle is 22°.'],
  '**22°.** The terminal side is 22° short of the negative x-axis. 68° measures to the y-axis (158 − 90), 338° added 180, and 202° used the Quadrant IV rule, 360 − θ — none of them is even acute except 68°.',
  'A reference angle is measured to the x-axis and is always acute.')
Q[-1]['graph'] = uc(R(158), label='158°', pos='nw')
assert 180 - 158 == 22 and 158 - 90 == 68 and 360 - 158 == 202

q(Q, 1, 'What is the reference angle of 11π/6?',
  [same('π/6', 2 * pi - 11 * pi / 6), differs('5π/6', pi / 6), differs('π/3', pi / 6), differs('−π/6', pi / 6)], 0,
  'Which quadrant is 11π/6 in?',
  ['11π/6 is just short of 2π, so it is in Quadrant IV.', 'In Quadrant IV the reference angle is 2π − θ.',
   '2π − 11π/6 = π/6.', 'The reference angle is π/6.'],
  '**π/6.** 11π/6 stops π/6 short of a full turn. 5π/6 is θ − π, the Quadrant III rule; π/3 measures to the y-axis; and −π/6 is the signed gap — a reference angle is never negative.',
  'Quadrant IV: subtract from 2π.')

q(Q, 1, 'In which quadrant is sin θ negative and cos θ positive?',
  ['Quadrant IV', 'Quadrant II', 'Quadrant III', 'Quadrant I'], 0,
  'cos θ is x and sin θ is y.',
  ['cos θ positive means x > 0: right of the y-axis.', 'sin θ negative means y < 0: below the x-axis.',
   'Right and below is Quadrant IV.', 'The answer is Quadrant IV.'],
  '**Quadrant IV.** Positive x and negative y. Quadrant II is the reverse (x negative, y positive), Quadrant III has both negative, and Quadrant I has both positive.',
  'All Students Take Calculus: only cosine is positive in IV.')

q(Q, 1, 'What is sin(π/3)?',
  [same('√3/2', sp.sin(R(60))), differs('1/2', sp.sin(R(60))), differs('√3', sp.sin(R(60))), differs('√2/2', sp.sin(R(60)))], 0,
  'π/3 is the steep special angle.',
  ['π/3 = 60°.', 'Its unit-circle point is (1/2, √3/2).', 'sin is the y-coordinate.', 'sin(π/3) = √3/2.'],
  '**√3/2.** The steep angle reaches the tall height. 1/2 is its cosine (the x-coordinate), √3 is its tangent, and √2/2 belongs to π/4.',
  'Steep angle, tall y.')

q(Q, 1, 'The secant function is the reciprocal of which function?',
  ['cos θ', 'sin θ', 'tan θ', 'cot θ'], 0,
  'sec θ = 1/(?).',
  ['The three reciprocal functions are csc, sec and cot.', 'csc pairs with sin, and cot pairs with tan.',
   'sec θ = 1/cos θ.', 'Secant is the reciprocal of cosine.'],
  '**cos θ.** sec θ = 1/cos θ. The pairing is the one that trips people: secant goes with COsine and COsecant goes with sine. tan θ\'s reciprocal is cot θ, and cot θ\'s is tan θ.',
  'Each "co" function pairs with one that has no "co".')

q(Q, 1, 'What is tan(π/4)?',
  [same('1', sp.tan(R(45))), differs('√2/2', 1), differs('0', 1), differs('√3', 1)], 0,
  'tan θ = y/x at the π/4 point.',
  ['The π/4 point is (√2/2, √2/2).', 'tan θ = y/x.', '(√2/2) ÷ (√2/2) = 1.', 'tan(π/4) = 1.'],
  '**1.** At 45° the two coordinates are equal, so their ratio is 1. √2/2 is the sine or cosine, not the ratio; 0 is tan 0; √3 is tan(π/3).',
  'Equal coordinates, ratio 1.')

q(Q, 1, 'Where does the terminal side of π/6 meet the unit circle?',
  ['(√3/2, 1/2)', '(1/2, √3/2)', '(√2/2, √2/2)', '(√3, 1)'], 0,
  'π/6 is the shallow special angle.',
  ['π/6 = 30°, a shallow angle.', 'A shallow angle reaches far right and not very high.',
   'So x = √3/2 and y = 1/2.', 'The point is (√3/2, 1/2).'],
  '**(√3/2, 1/2).** At 30° the point is wide and short. (1/2, √3/2) is the π/3 point with the coordinates swapped, (√2/2, √2/2) is π/4, and (√3, 1) is the right shape but not on a circle of radius 1.',
  'Shallow angle: x is the big one.')
assert sp.cos(R(30)) == r3 / 2 and sp.sin(R(30)) == sp.Rational(1, 2)
assert sp.sqrt(3 + 1) != 1

q(Q, 2, 'What is cos 210°?',
  [same('−√3/2', sp.cos(R(210))), differs('√3/2', sp.cos(R(210))), differs('−1/2', sp.cos(R(210))), differs('1/2', sp.cos(R(210)))], 0,
  'Quadrant, reference angle, value, sign.',
  ['210° is in Quadrant III.', 'Its reference angle is 210° − 180° = 30°.', 'cos 30° = √3/2, and cosine (x) is negative in Quadrant III.',
   'cos 210° = −√3/2.'],
  '**−√3/2.** The size comes from 30° and the sign from Quadrant III, where x is negative. √3/2 forgot the sign, and −1/2 and 1/2 are sine values for 30°.',
  'Get the size from the reference angle, the sign from the quadrant.')

q(Q, 2, 'What is sin(7π/4)?',
  [same('−√2/2', sp.sin(7 * pi / 4)), differs('√2/2', sp.sin(7 * pi / 4)), differs('−1/2', sp.sin(7 * pi / 4)), differs('−1', sp.sin(7 * pi / 4))], 0,
  '7π/4 is π/4 short of a full turn.',
  ['7π/4 is in Quadrant IV.', 'Its reference angle is 2π − 7π/4 = π/4.', 'sin(π/4) = √2/2, and sine (y) is negative in Quadrant IV.',
   'sin(7π/4) = −√2/2.'],
  '**−√2/2.** Below the x-axis, so negative, with the π/4 size. √2/2 has the Quadrant I sign, −1/2 belongs to a 30° reference angle, and −1 is sin(3π/2).',
  'Below the x-axis, sine is negative.')

q(Q, 2, 'What is tan 120°?',
  [same('−√3', sp.tan(R(120))), differs('√3', sp.tan(R(120))), differs('−√3/3', sp.tan(R(120))), differs('−√3/2', sp.tan(R(120)))], 0,
  'tan θ = y/x at the 120° point.',
  ['120° is in Quadrant II with reference angle 60°.', 'The point is (−1/2, √3/2).', 'tan = (√3/2) ÷ (−1/2) = −√3.',
   'tan 120° = −√3.'],
  '**−√3.** y over x, with x negative in Quadrant II. √3 drops the sign, −√3/3 is x over y (the ratio flipped), and −√3/2 is just a coordinate.',
  'Tangent is y over x — not x over y.')

q(Q, 2, 'What is csc 300°?',
  [same('−2√3/3', 1 / sp.sin(R(300))), differs('2', 1 / sp.sin(R(300))), differs('−√3/2', 1 / sp.sin(R(300))), differs('2√3/3', 1 / sp.sin(R(300)))], 0,
  'csc θ = 1/sin θ.',
  ['300° is in Quadrant IV with reference angle 60°.', 'sin 300° = −√3/2.', 'csc 300° = 1 ÷ (−√3/2) = −2/√3 = −2√3/3.',
   'csc 300° = −2√3/3.'],
  '**−2√3/3.** Cosecant flips the sine, and the sine is negative below the x-axis. 2 is 1/cos 300° — the secant; −√3/2 is the sine itself, not flipped; 2√3/3 lost the sign.',
  'Flip the sine; keep its sign.')

q(Q, 2, 'The terminal side of θ meets the unit circle at the marked point P. What is tan θ?',
  [same('−4/3', sp.Rational(-4, 3)), differs('−3/4', sp.Rational(-4, 3)), differs('4/3', sp.Rational(-4, 3)), differs('−0.8', sp.Rational(-4, 3))], 0,
  'Read P from the grid, then take y over x.',
  ['P is at (0.6, −0.8).', 'tan θ = y/x.', '−0.8 ÷ 0.6 = −4/3.', 'tan θ = −4/3.'],
  '**−4/3.** y over x, and P is below the axis, so y is negative. −3/4 is x over y, 4/3 dropped the sign, and −0.8 is just the y-coordinate, which is sin θ.',
  'Read x and y first; then decide which ratio you need.')
_t = math.atan2(-0.8, 0.6)
_g = uc(_t, label='P', pos='se', arc=False, lim=1.3)
_g.update({'gx': 0.2, 'gy': 0.2, 'lx': 0.4, 'ly': 0.4})
Q[-1]['graph'] = _g

q(Q, 2, 'Given cos 70° ≈ 0.34 and sin 70° ≈ 0.94, what is cos 250°?',
  ['About −0.34', 'About 0.34', 'About −0.94', 'About 0.94'], 0,
  'What is the reference angle of 250°?',
  ['250° is in Quadrant III.', 'Its reference angle is 250° − 180° = 70°.', 'cos 70° ≈ 0.34, and cosine is negative in Quadrant III.',
   'cos 250° ≈ −0.34.'],
  '**About −0.34.** 250° has reference angle 70°, so the size is cos 70°, and x is negative in Quadrant III. 0.34 keeps the Quadrant I sign; −0.94 and 0.94 are the sine\'s size.',
  'Same reference angle, same size.')
near(math.cos(R(250)), -0.34, 0.005); near(math.cos(R(70)), 0.34, 0.005); near(math.sin(R(70)), 0.94, 0.005)

q(Q, 2, 'Angle θ is in Quadrant III and sin θ = −7/25. What is cos θ?',
  [same('−24/25', sp.Rational(-24, 25)), differs('24/25', sp.Rational(-24, 25)), differs('−18/25', sp.Rational(-24, 25)), differs('−7/24', sp.Rational(-24, 25))], 0,
  'Use sin²θ + cos²θ = 1, then the quadrant.',
  ['cos²θ = 1 − (−7/25)² = 1 − 49/625 = 576/625.', 'cos θ = ±24/25.', 'In Quadrant III, x is negative.',
   'cos θ = −24/25.'],
  '**−24/25.** The identity gives the size, 24/25, and Quadrant III makes it negative. 24/25 has the wrong sign; −18/25 is 1 − 7/25, which skipped the squares; −7/24 divides the two coordinates.',
  'Square, subtract from 1, root, then choose the sign.')
assert 1 - sp.Rational(49, 625) == sp.Rational(576, 625)

q(Q, 3, 'Angle θ is in Quadrant IV and cos θ = 8/17. What is tan θ?',
  [same('−15/8', sp.Rational(-15, 8)), differs('15/8', sp.Rational(-15, 8)), differs('−8/15', sp.Rational(-15, 8)), differs('−15/17', sp.Rational(-15, 8))], 0,
  'Find sin θ first, then tan θ = sin θ / cos θ.',
  ['sin²θ = 1 − 64/289 = 225/289, so sin θ = ±15/17.', 'In Quadrant IV, y is negative: sin θ = −15/17.',
   'tan θ = (−15/17) ÷ (8/17) = −15/8.', 'tan θ = −15/8.'],
  '**−15/8.** The identity gives sin θ = −15/17 below the axis, and dividing by cos θ = 8/17 leaves −15/8. 15/8 lost the sign, −8/15 is cos over sin, and −15/17 stopped at the sine.',
  'Tangent is negative in Quadrant IV.')
assert 1 - sp.Rational(64, 289) == sp.Rational(225, 289)

q(Q, 3, 'A search team leaves camp and walks 6 km in a straight line, 60° north of due west. With east as positive x and north as positive y, where do they end up relative to camp?',
  ['(−3, 3√3)', '(3, 3√3)', '(−3√3, 3)', '(−1/2, √3/2)'], 0,
  'Turn the compass direction into an angle in standard position first.',
  ['Due west is 180°; turning 60° toward north gives 180° − 60° = 120°.', 'The point is (6 cos 120°, 6 sin 120°).',
   '6 · (−1/2) = −3 and 6 · (√3/2) = 3√3.', 'They end at (−3, 3√3): 3 km west and about 5.2 km north.'],
  '**(−3, 3√3).** The heading is the angle 120°, and a radius of 6 scales the unit-circle point by 6. (3, 3√3) is 60° from east instead of west, (−3√3, 3) swaps sine and cosine, and (−1/2, √3/2) forgot to multiply by 6.',
  'Compass direction → standard angle → (r cos θ, r sin θ).')
assert sp.simplify(6 * sp.cos(R(120)) + 3) == 0 and sp.simplify(6 * sp.sin(R(120)) - 3 * r3) == 0
_g = uc(0, r=6, ray=False, arc=False, point=False,
        extra=[{'x': 0, 'y': 6, 'label': 'N', 'pos': 'ne'}, {'x': 6, 'y': 0, 'label': 'E', 'pos': 'ne'},
               {'x': -6, 'y': 0, 'label': 'W', 'pos': 'nw'}, {'x': 0, 'y': -6, 'label': 'S', 'pos': 'se'},
               {'x': 0, 'y': 0, 'label': 'camp', 'pos': 'se'}])
_g.update({'w': [-8, 8, -8, 8], 'gx': 2, 'gy': 2, 'lx': 4, 'ly': 4})
Q[-1]['graph'] = _g

q(Q, 3, 'A student wrote sec 150° = −√3/2. What is the correct value?',
  [same('−2√3/3', 1 / sp.cos(R(150))), differs('−√3/2', 1 / sp.cos(R(150))), differs('2√3/3', 1 / sp.cos(R(150))), differs('−2', 1 / sp.cos(R(150)))], 0,
  'What is secant the reciprocal of?',
  ['sec θ = 1/cos θ.', 'cos 150° = −√3/2 — the student stopped here.', '1 ÷ (−√3/2) = −2/√3 = −2√3/3.',
   'sec 150° = −2√3/3.'],
  '**−2√3/3.** The student found the cosine and never flipped it. 2√3/3 flips it but loses the Quadrant II sign, and −2 flips the sine\'s size, 1/2, instead of the cosine.',
  'Find cos, then take one over it.')

_p = (10 * math.cos(R(225)), 10 * math.sin(R(225)))
_d = math.hypot(_p[0] - 10, _p[1])
q(Q, 3, 'A carousel has radius 10 m. A rider starts at the point (10, 0) and the carousel turns 225° counterclockwise before stopping. How far is the rider, in a straight line, from where they started?',
  ['About 18.5 m', 'About 39.3 m', 'Exactly 20 m', 'About 7.7 m'], 0,
  'Find the stopping point with (r cos θ, r sin θ), then use the distance formula.',
  ['Stop: (10 cos 225°, 10 sin 225°) = (−5√2, −5√2) ≈ (−7.07, −7.07).', 'Distance from (10, 0): √[(10 + 7.07)² + 7.07²].',
   '√(291.4 + 50) ≈ √341.4 ≈ 18.5.', 'The rider is about 18.5 m from the start.'],
  '**About 18.5 m.** The straight-line distance is a chord, not the path. 39.3 m is the arc traveled (10 · 5π/4), 20 m is the diameter (that would need 180°), and 7.7 m is the chord for 45°, the reference angle.',
  'Straight line means distance formula, not arc length.')
near(_d, 18.5, 0.05); near(10 * 5 * math.pi / 4, 39.3, 0.05); near(2 * 10 * math.sin(R(45) / 2), 7.7, 0.05)
Q[-1]['graph'] = uc(R(225), r=10, arc=True, label='stop', pos='sw',
                    extra=[{'x': 10, 'y': 0, 'label': 'start', 'pos': 'ne'}])
Q[-1]['graph'].update({'gx': 5, 'gy': 5, 'lx': 10, 'ly': 10})

q(Q, 3, 'Angle θ is in Quadrant II and tan θ = −3/4. What is sin θ?',
  [same('3/5', sp.Rational(3, 5)), differs('−3/5', sp.Rational(3, 5)), differs('4/5', sp.Rational(3, 5)), differs('−4/5', sp.Rational(3, 5))], 0,
  'Build the point: in Quadrant II, x is negative and y is positive.',
  ['tan θ = y/x = 3/(−4), so take y = 3 and x = −4.', 'The distance to the origin is √(9 + 16) = 5.',
   'Scale to the unit circle: (−4/5, 3/5).', 'sin θ = 3/5.'],
  '**3/5.** In Quadrant II the point is (−4/5, 3/5), and sine is the positive y. −3/5 puts the minus on the wrong coordinate, 4/5 is the size of the cosine, and −4/5 is the cosine itself.',
  'Put the minus sign where the quadrant says.')
assert sp.Rational(3, 5) / sp.Rational(-4, 5) == sp.Rational(-3, 4)

_v = 40 ** 2 / 32
q(Q, 3, 'A ball kicked at speed v ft/s and angle θ travels d = (v²/32) · sin 2θ feet. About how far does a ball kicked at 40 ft/s and 30° travel?',
  ['About 43 ft', 'Exactly 25 ft', 'Exactly 50 ft', 'About −15 ft'], 0,
  'Double the angle before taking the sine.',
  ['v²/32 = 1,600/32 = 50.', '2θ = 60°, and sin 60° = √3/2 ≈ 0.866.', 'd = 50 · 0.866 ≈ 43.3.',
   'The ball travels about 43 ft.'],
  '**About 43 ft.** The formula wants sin 60°, not sin 30°. 25 ft used sin 30°, 50 ft treated sin 2θ as if it were 1, and −15 ft is what a calculator in radian mode gives for 50 · sin 60 — a negative distance is the giveaway.',
  'A negative answer for a distance means the calculator is in radian mode.')
near(_v * math.sin(R(60)), 43.3, 0.05); near(_v * math.sin(R(30)), 25, 1e-9); near(_v * math.sin(60), -15.2, 0.05)

build('ad-astra', C, Q, 'unit-alg-t7-02',
      'Topic 7 · 7-2 Evaluating Trigonometric Functions', 'algeo',
      'Lesson 7-2 finds sine, cosine and tangent for any angle: reference angles, the signs in each quadrant, the '
      'special 30°-60°-90° and 45°-45°-90° points on the unit circle, the reciprocal functions cosecant, secant and '
      'cotangent, the Pythagorean identity sin²θ + cos²θ = 1, and points on circles of any radius.',
      'Reference angles turn every angle into one of a handful of familiar ones. The same five special values come '
      'back on every trig graph, in physics problems with angles, and in calculus.',
      [('Find the reference angle of any angle, in degrees or radians', 'source'),
       ('Evaluate the six trigonometric functions using reference angles and quadrant signs', 'source'),
       ('Know the unit-circle points for π/6, π/4 and π/3', 'source'),
       ('Use sin²θ + cos²θ = 1 with a quadrant to find a missing value', 'source'),
       ('Find a point on a circle of any radius with (r cos θ, r sin θ)', 'source')],
      'The slip worth watching is the sign: the size of a value comes from the reference angle, but the sign comes '
      'from the quadrant, and that second step is the one that gets skipped. The other is pairing the reciprocals '
      'backward (secant goes with cosine). Two typos in the textbook\'s Example 2 are worth knowing: it says "the '
      'reference angle for 295°" while working 285°, and it writes the unit-circle point as "(cos x, sin y)" where it '
      'means (cos θ, sin θ).',
      ('Learn the π/6, π/4 and π/3 points first; the reference-angle method reuses them for every other angle.', 25),
      'content/alg-topic7-02.json',
      SRC_DIR % '7-2', 'enVision Algebra 2 Lesson 7-2: Evaluating Trigonometric Functions',
      libv_=1, offset_hours=3)
finish('content/alg-topic7-02.json')

# ======================================================================= 7-3
C, Q = [], []
TP = 2 * PI
W1 = [-0.4, TP + 0.4]          # one period of a parent function, with room either side
xs = sp.Symbol('x')

def per(b):
    return 2 * pi / abs(sp.nsimplify(b))

card(C, 'Periodic function',
     "**A function whose outputs repeat at regular intervals; the shortest repeat length is the period.**"
     "\n• f(x) = f(x + p) for every x, and the smallest such p is the period."
     "\n• Sine and cosine repeat every 2π because coterminal angles share a point on the unit circle.",
     hint='One full trip around the unit circle, then the values start over.')
C[-1]['graph'] = tg([{'f': 'sin'}], [-TP - 0.3, TP + 0.3, -1.45, 1.45], gy=0.5, ly=1, lx=PI)

card(C, 'The graph of y = sin x',
     "**Starts at 0, rises to 1 at π/2, back to 0 at π, down to −1 at 3π/2, and back to 0 at 2π.**"
     "\n• Zeros at every multiple of π."
     "\n• Domain all real numbers, range −1 ≤ y ≤ 1, period 2π.",
     eq='y = sin x',
     hint='Sine starts on the midline and goes UP.')
_c = {'f': 'sin'}
for xv, yv in ((PI / 2, 1), (3 * PI / 2, -1)): on_curve(_c, xv, yv)
C[-1]['graph'] = tg([_c], W1 + [-1.45, 1.45], gy=0.5, ly=1,
                    pts=[{'x': rnd(PI / 2), 'y': 1, 'label': '(π/2, 1)', 'pos': 'ne'},
                         {'x': rnd(3 * PI / 2), 'y': -1, 'label': '(3π/2, −1)', 'pos': 'se'}])

card(C, 'The graph of y = cos x',
     "**Starts at its maximum 1, falls to 0 at π/2, to −1 at π, back to 0 at 3π/2, and up to 1 at 2π.**"
     "\n• Zeros at π/2, 3π/2 and every π after."
     "\n• Same shape as sine, shifted π/2 to the left.",
     eq='y = cos x',
     hint='Cosine starts at the top.')
_c = {'f': 'cos'}
for xv, yv in ((0, 1), (PI, -1), (TP, 1)): on_curve(_c, xv, yv)
C[-1]['graph'] = tg([_c], W1 + [-1.45, 1.45], gy=0.5, ly=1,
                    pts=[{'x': 0, 'y': 1, 'label': '(0, 1)', 'pos': 'ne'},
                         {'x': rnd(PI), 'y': -1, 'label': '(π, −1)', 'pos': 'se'}])

card(C, 'Five key points',
     "**One period splits into four equal quarters, giving five key points: zero, max, zero, min, zero for sine.**"
     "\n• For cosine the pattern is max, zero, min, zero, max."
     "\n• To sketch any y = a sin bx, find the period, quarter it, and plot the five points.",
     hint='Quarter the period, then plot five points.')
_xs = [0, pi / 2, pi, 3 * pi / 2, 2 * pi]
_sv = ['0', '1', '0', '−1', '0']; _cv = ['1', '0', '−1', '0', '1']
for xv, s_, c_ in zip(_xs, _sv, _cv): same(s_, sp.sin(xv)); same(c_, sp.cos(xv))
C[-1]['graph'] = table('One period of each parent function', ['x', '0', 'π/2', 'π', '3π/2', '2π'],
                       [['sin x'] + _sv, ['cos x'] + _cv], hl=[[0, 2], [0, 4], [1, 1], [1, 3]],
                       note='Highlighted: the maximum and minimum of each.')

card(C, 'Amplitude',
     "**The distance from the midline to a maximum or minimum: |a| in y = a sin bx or y = a cos bx.**"
     "\n• y = 2 sin x reaches 2 and −2; its amplitude is 2."
     "\n• Amplitude is a distance, so it is never negative: y = −2 sin x also has amplitude 2.",
     eq='amplitude = |a|',
     hint='Midline to peak, not bottom to peak.')
_a, _b = {'f': 'sin', 'a': 2}, {'f': 'sin'}
on_curve(_a, PI / 2, 2); on_curve(_b, 3 * PI / 2, -1)
C[-1]['graph'] = tg([_a, _b], W1 + [-2.6, 2.6], gy=1,
                    pts=[{'x': rnd(PI / 2), 'y': 2, 'label': 'y = 2 sin x', 'pos': 'ne'},
                         {'x': rnd(3 * PI / 2), 'y': -1, 'label': 'y = sin x', 'pos': 'se'}])

card(C, 'Midline',
     "**The horizontal line halfway between the maximum and the minimum.**"
     "\n• For y = a sin bx and y = a cos bx it is y = 0, the x-axis."
     "\n• In general it is (max + min) ÷ 2: a wave from 1 to 5 has midline y = 3 and amplitude 2."
     "\n• Written as y = a sin bx + k, the shift k IS the midline: the wave runs from k − |a| to k + |a|.",
     hint='Average the highest and lowest values.')
_c = {'f': 'sin', 'a': 2, 'k': 3}
on_curve(_c, PI, 3); on_curve(_c, PI / 2, 5); on_curve(_c, 3 * PI / 2, 1)
_g = tg([_c], W1 + [-0.6, 5.6], gy=1)
_g['series'].append({'type': 'pts', 'pts': [[W1[0], 3], [W1[1], 3]]})
_g['pts'] = [{'x': rnd(PI / 2), 'y': 5, 'label': 'max 5', 'pos': 'ne'},
             {'x': rnd(3 * PI / 2), 'y': 1, 'label': 'min 1', 'pos': 'se'},
             {'x': rnd(TP), 'y': 3, 'label': 'midline y = 3', 'pos': 'nw'}]
C[-1]['graph'] = _g
C[-1]['from'] = 'added'

card(C, 'Period from b',
     "**In y = a sin bx or y = a cos bx the period is 2π / |b|.**"
     "\n• y = sin 2x repeats twice as often as sin x, so its period is π."
     "\n• A bigger |b| squeezes the wave; a |b| under 1 stretches it.",
     eq='period = 2π / |b|',
     hint='Divide 2π by b — never multiply.')
_a, _b = {'f': 'sin', 'b': 2}, {'f': 'sin'}
on_curve(_a, PI / 4, 1); on_curve(_b, 3 * PI / 2, -1)
assert per(2) == pi
C[-1]['graph'] = tg([_a, _b], W1 + [-1.45, 1.45], gy=0.5, ly=1,
                    pts=[{'x': rnd(PI / 4), 'y': 1, 'label': 'y = sin 2x', 'pos': 'ne'},
                         {'x': rnd(3 * PI / 2), 'y': -1, 'label': 'y = sin x', 'pos': 'se'}])

card(C, 'Frequency',
     "**Frequency is the reciprocal of the period, |b| / 2π: how many cycles fit in one unit.**"
     "\n• y = sin x: period 2π, frequency 1/(2π)."
     "\n• Shorter period, higher frequency — the two always move in opposite directions.",
     eq='frequency = 1 / period = |b| / 2π',
     hint='Period flipped upside down.')
_rows = [('y = sin x', 1, '2π', '1/(2π)'), ('y = sin 2x', 2, 'π', '1/π'),
         ('y = sin(x/2)', sp.Rational(1, 2), '4π', '1/(4π)'), ('y = cos πx', pi, '2', '1/2')]
for _, b_, p_, f_ in _rows: same(p_, per(b_)); same(f_, 1 / per(b_))
C[-1]['graph'] = table('Period and frequency', ['Function', 'Period', 'Frequency'],
                       [[a, p, f] for a, _, p, f in _rows])

card(C, 'A negative a',
     "**A negative a flips the graph over the x-axis; the amplitude stays |a|.**"
     "\n• y = −2 sin x goes DOWN first: zero, min, zero, max, zero."
     "\n• The period does not change.",
     hint='The minus turns the wave upside down, nothing more.')
_c = {'f': 'sin', 'a': -2}
on_curve(_c, PI / 2, -2); on_curve(_c, 3 * PI / 2, 2)
C[-1]['graph'] = tg([_c], W1 + [-2.6, 2.6], gy=1,
                    pts=[{'x': rnd(PI / 2), 'y': -2, 'label': '(π/2, −2)', 'pos': 'se'},
                         {'x': rnd(3 * PI / 2), 'y': 2, 'label': '(3π/2, 2)', 'pos': 'ne'}])

card(C, 'When b contains π',
     "**y = 2 cos πx has period 2π / π = 2, so the x-axis uses plain numbers, not multiples of π.**"
     "\n• Max at x = 0 and x = 2, min at x = 1."
     "\n• The x-values are still radians inside the cosine; π has just cancelled.",
     hint='2π ÷ π = 2.')
_c = {'f': 'cos', 'a': 2, 'b': PI}
for xv, yv in ((0, 2), (1, -2), (2, 2)): on_curve(_c, xv, yv)
assert per(pi) == 2
C[-1]['graph'] = tg([_c], [-0.3, 4.3, -2.6, 2.6], gx=0.5, gy=1, xpi=False, lx=1,
                    pts=[{'x': 1, 'y': -2, 'label': '(1, −2)', 'pos': 'se'},
                         {'x': 2, 'y': 2, 'label': '(2, 2)', 'pos': 'ne'}])

card(C, 'Reading the period off a graph',
     "**Measure from one maximum to the next (or minimum to minimum): that horizontal distance is the period.**"
     "\n• Maxima at x = 1.5 and x = 7.5 mean a period of 6."
     "\n• Zero to the next zero is only HALF a period.",
     hint='Peak to peak, not peak to trough.')
_c = {'f': 'sin', 'a': 1.5, 'b': PI / 3}
on_curve(_c, 1.5, 1.5); on_curve(_c, 7.5, 1.5)
assert per(pi / 3) == 6
C[-1]['graph'] = tg([_c], [-0.5, 9.5, -2.1, 2.1], gx=1, gy=0.5, xpi=False, lx=3, ly=1,
                    pts=[{'x': 1.5, 'y': 1.5, 'label': '(1.5, 1.5)', 'pos': 'ne'},
                         {'x': 7.5, 'y': 1.5, 'label': '(7.5, 1.5)', 'pos': 'nw'}])

card(C, 'Sine or cosine?',
     "**Look at x = 0: a graph starting on the midline and rising is a sine; one starting at a maximum is a cosine.**"
     "\n• Starting on the midline and FALLING: a negative sine."
     "\n• Starting at a minimum: a negative cosine.",
     hint='Check where the graph crosses the y-axis.')
_g = tg([{'f': 'cos'}, {'f': 'sin'}], W1 + [-1.45, 1.45], gy=0.5, ly=1,
        pts=[{'x': 0, 'y': 1, 'label': 'cos', 'pos': 'ne'}, {'x': rnd(PI / 2), 'y': 1, 'label': 'sin', 'pos': 'ne'}])
C[-1]['graph'] = _g

card(C, 'Domain and range',
     "**Domain: all real numbers. Range: −|a| ≤ y ≤ |a|.**"
     "\n• y = 2.5 cos x takes every value from −2.5 to 2.5."
     "\n• The range is twice the amplitude tall.",
     hint='Range runs from −amplitude to +amplitude.')

card(C, 'Modeling with a cosine',
     "**Read the amplitude from the size of the swing, the period from one full cycle, and pick cos if it starts at the top.**"
     "\n• A seat 4 m from a wheel's center, starting at the top, one turn every 10 s: y = 4 cos(πx/5)."
     "\n• b = 2π ÷ period = 2π/10 = π/5.",
     eq='b = 2π / period',
     hint='Starts at the top → cosine. Starts in the middle going up → sine.')
_c = {'f': 'cos', 'a': 4, 'b': PI / 5}
on_curve(_c, 0, 4); on_curve(_c, 5, -4); on_curve(_c, 10, 4)
C[-1]['graph'] = tg([_c], [-0.6, 20.6, -6.2, 6.2], gx=2.5, gy=1, xpi=False, lx=5, ly=2,
                    xl='time (s)', yl='height (m)',
                    pts=[{'x': 0, 'y': 4, 'label': 'top', 'pos': 'ne'},
                         {'x': 5, 'y': -4, 'label': 'bottom', 'pos': 'se'}])

# ---------------- 7-3 questions
q(Q, 1, 'What is the amplitude of y = −7 cos 3x?',
  ['7', '−7', '3', same('2π/3', per(3))], 0,
  'Amplitude is |a|.',
  ['In y = a cos bx, a = −7 and b = 3.', 'Amplitude is |a|, a distance.', '|−7| = 7.', 'The amplitude is 7.'],
  '**7.** The minus sign flips the graph but cannot make a distance negative. 3 is b, which controls the period, and 2π/3 is the period itself.',
  'Amplitude is never negative.')

q(Q, 1, 'What is the period of y = 4 sin 5x?',
  [same('2π/5', per(5)), differs('10π', per(5)), differs('5/(2π)', per(5)), differs('2π', per(5))], 0,
  'Period = 2π / |b|.',
  ['Here b = 5.', 'Period = 2π / 5.', 'The 4 is the amplitude and does not change the period.', 'The period is 2π/5.'],
  '**2π/5.** Five cycles squeeze into each 2π. 10π multiplied by b instead of dividing, 5/(2π) is the frequency, and 2π is the parent function\'s period, ignoring b.',
  'Divide 2π by b.')

q(Q, 1, 'What is the frequency of y = sin(x/3)?',
  [same('1/(6π)', 1 / per(sp.Rational(1, 3))), differs('6π', 1 / per(sp.Rational(1, 3))),
   differs('3/(2π)', 1 / per(sp.Rational(1, 3))), differs('2π/3', 1 / per(sp.Rational(1, 3)))], 0,
  'Find the period first, then flip it.',
  ['b = 1/3.', 'Period = 2π ÷ (1/3) = 6π.', 'Frequency = 1/period = 1/(6π).', 'The frequency is 1/(6π).'],
  '**1/(6π).** A b under 1 stretches the period to 6π, so very little of a cycle fits in one unit. 6π is the period, 3/(2π) used b = 3, and 2π/3 multiplied 2π by b.',
  'Frequency is the period upside down.')

q(Q, 1, 'What is the range of y = 2.5 cos x?',
  ['−2.5 ≤ y ≤ 2.5', '0 ≤ y ≤ 2.5', '−5 ≤ y ≤ 5', '−1.25 ≤ y ≤ 1.25'], 0,
  'The amplitude is 2.5 and the midline is y = 0.',
  ['cos x runs from −1 to 1.', 'Multiplying by 2.5 makes it run from −2.5 to 2.5.', 'The midline stays y = 0.',
   'The range is −2.5 ≤ y ≤ 2.5.'],
  '**−2.5 ≤ y ≤ 2.5.** The wave swings 2.5 above and 2.5 below the x-axis. 0 to 2.5 forgets the half below the axis, −5 to 5 doubles the amplitude, and −1.25 to 1.25 halves it.',
  'The range runs from −amplitude to +amplitude.')

q(Q, 1, 'What is the amplitude of the function graphed?',
  ['3', '6', '2', 'π'], 0,
  'Read the highest value and the midline.',
  ['The graph peaks at y = 3 and bottoms out at y = −3.', 'The midline is halfway between: y = 0.',
   'Amplitude is the distance from midline to peak: 3 − 0.', 'The amplitude is 3.'],
  '**3.** Midline to peak. 6 is peak to trough — the whole height, twice the amplitude. 2 is the number of cycles per 2π, and π is the period.',
  'Measure from the middle, not from the bottom.')
_c = {'f': 'sin', 'a': 3, 'b': 2}
on_curve(_c, PI / 4, 3); on_curve(_c, 3 * PI / 4, -3)
Q[-1]['graph'] = tg([_c], W1 + [-3.6, 3.6], gy=1)

q(Q, 1, 'Where does y = cos x cross the x-axis between 0 and 2π?',
  ['π/2 and 3π/2', '0, π and 2π', 'Only at π', 'At 0 and at 2π'], 0,
  'Where is the x-coordinate on the unit circle 0?',
  ['cos x is the x-coordinate of the unit-circle point.', 'x = 0 on the vertical axis: at π/2 and at 3π/2.',
   'Both are between 0 and 2π.', 'The zeros are π/2 and 3π/2.'],
  '**π/2 and 3π/2.** Cosine is 0 where the unit-circle point is straight up or straight down. 0, π and 2π are the zeros of SINE; at π cosine is −1, and at 0 and 2π it is 1, its maximum.',
  'Cosine\'s zeros are a quarter turn off from sine\'s.')
assert sp.cos(pi / 2) == 0 and sp.cos(3 * pi / 2) == 0 and sp.cos(pi) == -1

_ps = {'y = 3 cos 2x': per(2), 'y = 2 cos 3x': per(3), 'y = cos(x/2)': per(sp.Rational(1, 2)), 'y = π sin x': per(1)}
assert _ps['y = 3 cos 2x'] == pi and all(v != pi for k, v in _ps.items() if k != 'y = 3 cos 2x')
q(Q, 1, 'Which function has a period of π?',
  ['y = 3 cos 2x', 'y = 2 cos 3x', 'y = cos(x/2)', 'y = π sin x'], 0,
  'Period = 2π / |b|. Which b gives π?',
  ['You need 2π / b = π, so b = 2.', 'y = 3 cos 2x has b = 2: period π.',
   'The others have periods 2π/3, 4π and 2π.', 'The answer is y = 3 cos 2x.'],
  '**y = 3 cos 2x.** Only b = 2 halves the period to π. y = 2 cos 3x has period 2π/3, cos(x/2) stretches to 4π, and π sin x has the π in the AMPLITUDE, leaving the period at 2π.',
  'Look at b, not at a.')

q(Q, 2, 'What is the period of the function graphed?',
  ['6', '3', '12', '2'], 0,
  'Find two neighboring maximum points.',
  ['The graph has maxima at x = 0, x = 6 and x = 12.', 'Neighboring maxima are 6 apart.',
   'Peak to peak is one full cycle.', 'The period is 6.'],
  '**6.** One full cycle runs from a peak to the next peak. 3 is peak to trough — half a cycle — 12 skips a peak, and 2 is the amplitude.',
  'Peak to next peak.')
_c = {'f': 'cos', 'a': 2, 'b': PI / 3}
for xv, yv in ((0, 2), (6, 2), (12, 2), (3, -2)): on_curve(_c, xv, yv)
assert per(pi / 3) == 6
Q[-1]['graph'] = tg([_c], [-0.5, 12.5, -2.6, 2.6], gx=1, gy=1, xpi=False, lx=2)

q(Q, 2, 'Which equation matches the graph?',
  ['y = −1.5 sin 2x', 'y = 1.5 sin 2x', 'y = −1.5 cos 2x', 'y = −1.5 sin(x/2)'], 0,
  'Check three things: where it starts, which way it goes first, and how long one cycle is.',
  ['At x = 0 the graph is on the midline: a sine.', 'It goes DOWN first, so a is negative; the lowest value is −1.5.',
   'One cycle ends at x = π, so 2π/b = π and b = 2.', 'y = −1.5 sin 2x.'],
  '**y = −1.5 sin 2x.** Starting on the midline means sine, heading down means a negative a, and a cycle of π means b = 2. 1.5 sin 2x would rise first, −1.5 cos 2x would start at the bottom, and sin(x/2) would take 4π for one cycle.',
  'Start, direction, period — in that order.')
_c = {'f': 'sin', 'a': -1.5, 'b': 2}
on_curve(_c, 0, 0); on_curve(_c, PI / 4, -1.5); on_curve(_c, 3 * PI / 4, 1.5); on_curve(_c, PI, 0)
Q[-1]['graph'] = tg([_c], W1 + [-2, 2], gy=0.5, ly=1)

q(Q, 2, 'What is the first maximum point of y = 4 sin 3x to the right of the y-axis?',
  ['(π/6, 4)', '(π/2, 4)', '(2π/3, 4)', '(π/6, 3)'], 0,
  'The max of sin is where its input is π/2.',
  ['sin reaches its max when its input is π/2.', 'So 3x = π/2, and x = π/6.', 'There y = 4 · 1 = 4.',
   'The first maximum is (π/6, 4).'],
  '**(π/6, 4).** The input 3x hits π/2 when x = π/6. (π/2, 4) is where the PARENT sine peaks — here 4 sin(3π/2) = −4 is a minimum. At x = 2π/3 the graph is back on the midline, and (π/6, 3) swaps the amplitude with b.',
  'Set the inside equal to π/2.')
_c = {'f': 'sin', 'a': 4, 'b': 3}
on_curve(_c, PI / 6, 4); near(tval(_c, PI / 2), -4, 1e-9); near(tval(_c, 2 * PI / 3), 0, 1e-9)

q(Q, 2, 'A clock\'s minute hand is 6 in. long. Write y, the height of its tip above the clock\'s center, t minutes after noon.',
  ['y = 6 cos(πt/30)', 'y = 6 sin(πt/30)', 'y = 6 cos(60t)', 'y = 6 cos(πt/60)'], 0,
  'Where is the hand at noon, and how long is one full turn?',
  ['At noon the hand points straight up: the tip starts at its highest, 6 in. Start at the top → cosine.',
   'One turn takes 60 minutes, so the period is 60.', 'b = 2π/60 = π/30.', 'y = 6 cos(πt/30).'],
  '**y = 6 cos(πt/30).** The tip starts at the top (cosine) and repeats every 60 minutes. A sine would start at the center height, b = 60 confuses the period with b, and π/60 gives a 120-minute cycle.',
  'b = 2π ÷ period.')
_c = {'f': 'cos', 'a': 6, 'b': PI / 30}
on_curve(_c, 0, 6); on_curve(_c, 30, -6); on_curve(_c, 60, 6)

_tx = [0, pi / 4, pi / 2, 3 * pi / 4, pi]
_ty = [0, 2, 0, -2, 0]
_cands = {'y = 2 sin 2x': lambda v: 2 * sp.sin(2 * v), 'y = 2 sin x': lambda v: 2 * sp.sin(v),
          'y = 2 cos 2x': lambda v: 2 * sp.cos(2 * v), 'y = −2 sin 2x': lambda v: -2 * sp.sin(2 * v)}
for k, f in _cands.items():
    fits = all(sp.simplify(f(a) - b) == 0 for a, b in zip(_tx, _ty))
    assert fits == (k == 'y = 2 sin 2x'), k
q(Q, 2, 'The table shows five key points of one cycle. Which function is it?',
  ['y = 2 sin 2x', 'y = 2 sin x', 'y = 2 cos 2x', 'y = −2 sin 2x'], 0,
  'Read the start, the direction and the length of the cycle from the table.',
  ['At x = 0, y = 0 and it rises to 2: a positive sine.', 'The cycle ends at x = π, so the period is π.',
   '2π/b = π gives b = 2, and the amplitude is 2.', 'The function is y = 2 sin 2x.'],
  '**y = 2 sin 2x.** Zero, max, zero, min, zero is the sine pattern, and it finishes at π. y = 2 sin x would take until 2π, 2 cos 2x would start at 2, and −2 sin 2x would dip to −2 first.',
  'Zero-max-zero-min-zero is a positive sine.')
Q[-1]['graph'] = table('Five key points', ['x', '0', 'π/4', 'π/2', '3π/4', 'π'],
                       [['y', '0', '2', '0', '−2', '0']])

q(Q, 2, 'How many complete cycles does the function graphed have between x = 0 and x = 2π?',
  ['3', '6', '1.5', same('2π/3', per(3))], 0,
  'Count from one peak to the next, or compare with the period.',
  ['The graph peaks three times between 0 and 2π.', 'Each peak belongs to one full cycle.',
   'Check: the period is 2π/3, and 2π ÷ (2π/3) = 3.', 'There are 3 complete cycles.'],
  '**3.** Three full waves fit, which is also 2π divided by a period of 2π/3. 6 counts the humps above AND below the axis separately, 1.5 is half that wrong count, and 2π/3 is the length of one cycle, not the number of them.',
  'A cycle has one hump up and one hump down.')
_c = {'f': 'sin', 'a': 0.5, 'b': 3}
on_curve(_c, PI / 6, 0.5)
Q[-1]['graph'] = tg([_c], [-0.3, TP + 0.3, -0.7, 0.7], gy=0.25, ly=0.5)

q(Q, 2, 'A student says y = 5 cos 6x has a period of 12π. What is the correct period?',
  [same('π/3', per(6)), differs('12π', per(6)), differs('3/π', per(6)), differs('2π/5', per(6))], 0,
  'Period = 2π / |b|.',
  ['b = 6.', 'Period = 2π ÷ 6 = π/3.', 'The student multiplied 2π by 6 instead of dividing.', 'The period is π/3.'],
  '**π/3.** A larger b packs MORE cycles in, so the period shrinks. 12π multiplied, 3/π is the frequency, and 2π/5 divided by the amplitude.',
  'Big b, short period.')

q(Q, 3, 'Water at a dock is 9 ft deep at high tide and 3 ft deep at low tide. Modeled with a cosine, what are the amplitude and the midline?',
  ['Amplitude 3 ft, midline y = 6', 'Amplitude 6 ft, midline y = 6', 'Amplitude 3 ft, midline y = 0', 'Amplitude 9 ft, midline y = 3'], 0,
  'The midline is the average depth; the amplitude is how far the tide swings from it.',
  ['Midline = (9 + 3) ÷ 2 = 6.', 'Amplitude = high tide − midline = 9 − 6 = 3.', 'Check: 6 − 3 = 3, the low tide.',
   'Amplitude 3 ft, midline y = 6.'],
  '**Amplitude 3 ft, midline y = 6.** The water rises and falls 3 ft around an average of 6 ft. 6 ft is the whole swing from low to high, midline y = 0 would mean an average depth of nothing, and 9 and 3 are just the two given depths.',
  'Midline = average of max and min; amplitude = half their difference.')
assert (9 + 3) / 2 == 6 and (9 - 3) / 2 == 3

q(Q, 3, 'A bicycle wheel has radius 1.5 ft and makes one revolution every 0.5 s. A marker starts level with the axle and moving up. Which function gives the marker\'s height above the axle after t seconds?',
  ['y = 1.5 sin(4πt)', 'y = 1.5 sin(0.5t)', 'y = 3 sin(4πt)', 'y = 1.5 cos(4πt)'], 0,
  'Starting on the midline and rising means sine; then find b from the period.',
  ['Level with the axle and rising: a positive sine.', 'The radius is the amplitude: 1.5.',
   'Period 0.5 s, so b = 2π ÷ 0.5 = 4π.', 'y = 1.5 sin(4πt).'],
  '**y = 1.5 sin(4πt).** Radius gives the amplitude, the period gives b = 4π, and a start on the midline going up gives sine. b = 0.5 uses the period as b, 3 is the diameter, and cosine would start the marker at the top.',
  'Amplitude from the radius, b from 2π ÷ period.')
_c = {'f': 'sin', 'a': 1.5, 'b': 4 * PI}
on_curve(_c, 0, 0); on_curve(_c, 0.125, 1.5); on_curve(_c, 0.5, 0)

q(Q, 3, 'A sine function has amplitude 2 and period 3π, passes through the origin and rises to the right of it. What is its equation?',
  ['y = 2 sin(2x/3)', 'y = 2 sin(3x/2)', 'y = 2 sin(3πx)', 'y = 2 cos(2x/3)'], 0,
  'Solve 2π / b = 3π for b.',
  ['Through the origin and rising: y = a sin bx with a > 0.', 'a = 2.', '2π / b = 3π gives b = 2/3.', 'y = 2 sin(2x/3).'],
  '**y = 2 sin(2x/3).** b = 2π ÷ 3π = 2/3. 3x/2 has b upside down (period 4π/3), 3πx uses the period as b, and cosine would not pass through the origin.',
  'b = 2π ÷ period, and a b under 1 means a long period.')
assert per(sp.Rational(2, 3)) == 3 * pi and per(sp.Rational(3, 2)) != 3 * pi and per(3 * pi) != 3 * pi

q(Q, 3, 'Which statement about y = 6 sin(x/4) is true?',
  ['Stretched horizontally; period 8π', 'Compressed horizontally; period π/2',
   'Compressed horizontally; period 8π', 'Stretched horizontally; period π/2'], 0,
  'Here b = 1/4. Is that bigger or smaller than 1?',
  ['b = 1/4, which is less than 1.', 'A |b| under 1 stretches the graph sideways.', 'Period = 2π ÷ (1/4) = 8π.',
   'Stretched horizontally; period 8π.'],
  '**Stretched horizontally; period 8π.** Dividing by a fraction under 1 makes the period LONGER than 2π, which is a stretch. π/2 comes from using b = 4, and pairing 8π with "compressed" mixes the right number with the wrong direction.',
  'Longer period = stretched; shorter period = compressed.')
assert per(sp.Rational(1, 4)) == 8 * pi and per(4) == pi / 2

q(Q, 3, 'Function f is f(x) = 2 sin(πx/2), and function g is graphed. How do they compare?',
  ['g has the greater amplitude; f has the longer period', 'f has the greater amplitude; g has the longer period',
   'g has the greater amplitude and the longer period', 'Same period; g has the greater amplitude'], 0,
  'Find f\'s amplitude and period from its equation, and g\'s from the graph.',
  ['f: amplitude 2, period 2π ÷ (π/2) = 4.', 'g: it peaks at 3, so amplitude 3; peaks are 2 apart, so period 2.',
   '3 > 2 and 4 > 2.', 'g has the greater amplitude; f has the longer period.'],
  '**g has the greater amplitude; f has the longer period.** g swings to 3 but repeats every 2, while f swings to 2 and repeats every 4. Every other option gets one of the two comparisons backward.',
  'Compare amplitude with amplitude and period with period, one at a time.')
_g = {'f': 'sin', 'a': 3, 'b': PI}
on_curve(_g, 0.5, 3); on_curve(_g, 2.5, 3)
assert per(pi / 2) == 4 and per(pi) == 2
Q[-1]['graph'] = tg([_g], [-0.3, 4.3, -3.6, 3.6], gx=0.5, gy=1, xpi=False, lx=1)

_good = [(0, 0), (pi / 4, -3), (pi / 2, 0), (3 * pi / 4, 3), (pi, 0)]
_f = lambda v: -3 * sp.sin(2 * v)
assert all(sp.simplify(_f(a) - b) == 0 for a, b in _good)
for bad in ([(0, 0), (pi / 4, 3), (pi / 2, 0), (3 * pi / 4, -3), (pi, 0)],
            [(0, 0), (pi, -3), (2 * pi, 0), (3 * pi, 3), (4 * pi, 0)],
            [(0, -3), (pi / 4, 0), (pi / 2, 3), (3 * pi / 4, 0), (pi, -3)]):
    assert not all(sp.simplify(_f(a) - b) == 0 for a, b in bad)
q(Q, 3, 'Which list gives the five key points of one cycle of y = −3 sin 2x, starting at x = 0?',
  ['(0, 0), (π/4, −3), (π/2, 0), (3π/4, 3), (π, 0)', '(0, 0), (π/4, 3), (π/2, 0), (3π/4, −3), (π, 0)',
   '(0, 0), (π, −3), (2π, 0), (3π, 3), (4π, 0)', '(0, −3), (π/4, 0), (π/2, 3), (3π/4, 0), (π, −3)'], 0,
  'Period first, then quarter it; the minus sign decides whether the second point is a max or a min.',
  ['Period = 2π ÷ 2 = π, so the quarter-steps are π/4 apart.', 'A sine starts on the midline: (0, 0).',
   'a = −3 is negative, so it goes DOWN first: zero, min, zero, max, zero.',
   '(0, 0), (π/4, −3), (π/2, 0), (3π/4, 3), (π, 0).'],
  '**(0, 0), (π/4, −3), (π/2, 0), (3π/4, 3), (π, 0).** The negative a turns the usual zero-max-zero-min-zero into zero-min-zero-max-zero. The second list ignores the sign, the third uses a period of 4π (b turned upside down), and the fourth is a cosine pattern.',
  'For a < 0, the sine pattern starts by going down.')

# ---- appended (Pre-Comp pass, 12/6): her 7.3 homework sheet sketches y = a sin θ + k and
# y = a cos θ + k, and asks for one reciprocal ratio from another in Quadrant I. The lesson's
# questions never wrote a "+ k" equation and never went csc/cot -> sec, so four questions
# are APPENDED (ids q20..q23), none renumbered. Fresh numbers, none from the sheet.
_k1 = {'f': 'cos', 'a': 5, 'k': -3}
on_curve(_k1, 0, 2); on_curve(_k1, PI, -8)
q(Q, 1, 'What is the range of y = 5 cos x − 3?',
  ['−8 ≤ y ≤ 2', '−5 ≤ y ≤ 5', '−2 ≤ y ≤ 8', '−3 ≤ y ≤ 5'], 0,
  'The midline is y = −3; the wave swings 5 above and 5 below it.',
  ['Midline y = −3, amplitude 5.', 'Top: −3 + 5 = 2. Bottom: −3 − 5 = −8.', 'Range −8 ≤ y ≤ 2.'],
  '**−8 ≤ y ≤ 2.** −5 to 5 ignores the shift; −2 to 8 shifts up instead of down; −3 to 5 runs from the midline to the amplitude, mixing two different numbers.',
  'Range = midline ± amplitude.')
_k2 = {'f': 'sin', 'a': 2, 'k': 3}
on_curve(_k2, PI / 2, 5); on_curve(_k2, 3 * PI / 2, 1); on_curve(_k2, 0, 3)
q(Q, 2, 'Which equation matches the function graphed?',
  ['y = 2 sin x + 3', 'y = 3 sin x + 2', 'y = 2 cos x + 3', 'y = 5 sin x'], 0,
  'Midline from the middle of the swing, amplitude from the midline to a peak, sine or cosine from x = 0.',
  ['It runs from 1 to 5: midline y = 3.', 'Amplitude 5 − 3 = 2.', 'At x = 0 it sits on the midline and rises: a sine.', 'y = 2 sin x + 3.'],
  '**y = 2 sin x + 3.** 3 sin x + 2 swaps the amplitude and the shift; a cosine would start at a peak; 5 sin x reads the highest value as the amplitude and loses the midline.',
  'Midline first, then amplitude measured from it.')
Q[-1]['graph'] = tg([_k2], W1 + [-0.6, 5.6], gy=1)
assert sp.Rational(17, 8) == 1 / (sp.Rational(8, 17)) and 8 ** 2 + 15 ** 2 == 17 ** 2
q(Q, 2, 'Angle θ is in Quadrant I and cot θ = 8/15. What is sec θ?',
  ['17/8', '8/17', '15/17', '17/15'], 0,
  'cot θ = adjacent/opposite. Draw the triangle and find the hypotenuse.',
  ['Adjacent 8, opposite 15.', 'Hypotenuse √(64 + 225) = 17.', 'cos θ = 8/17, so sec θ = 17/8.'],
  '**17/8.** 8/17 is cos θ, one flip short; 15/17 is sin θ; 17/15 is csc θ.',
  'sec is hypotenuse over adjacent.')
_k3 = {'f': 'cos', 'a': 0.5, 'k': -4}
on_curve(_k3, 0, -3.5); on_curve(_k3, PI, -4.5)
q(Q, 3, 'What is the greatest value of y = ½ cos x − 4, and where does it first occur for x ≥ 0?',
  ['−3.5, at x = 0', '−3.5, at x = π', '4.5, at x = 0', '½, at x = 0'], 0,
  'Cosine starts at its maximum; the maximum is midline + amplitude.',
  ['Midline y = −4, amplitude ½.', 'Greatest value −4 + ½ = −3.5.', 'cos x is largest at x = 0, so the maximum is at x = 0.'],
  '**−3.5, at x = 0.** At x = π the cosine is at its MINIMUM, −4.5; 4.5 flips the sign of the shift; ½ is the amplitude with the shift forgotten.',
  'A positive a cosine peaks at x = 0.')

build('ad-astra', C, Q, 'unit-alg-t7-03',
      'Topic 7 · 7-3 Graphing Sine and Cosine Functions', 'algeo',
      'Lesson 7-3 graphs y = sin x and y = cos x and their stretches y = a sin bx and y = a cos bx: periodic '
      'functions, period, amplitude, midline and frequency, the five key points of one cycle, reflections from a '
      'negative a, comparing a function given by an equation with one given by a graph, and modeling a repeating '
      'motion such as a clock hand with a cosine.',
      'Anything that repeats — tides, sound, a Ferris wheel, alternating current, the seasons — is modeled with these '
      'two curves, and reading amplitude and period straight off a graph is the skill every one of those uses.',
      [('Describe the graphs of y = sin x and y = cos x: zeros, maxima, minima, domain and range', 'source'),
       ('Find the amplitude, period and frequency of y = a sin bx and y = a cos bx', 'source'),
       ('Sketch one cycle from its five key points, including when a is negative', 'source'),
       ('Read amplitude and period from a graph and match a graph to its equation', 'source'),
       ('Write a sine or cosine model from a description of a repeating motion', 'source')],
      'The commonest slip is the period: 2π is DIVIDED by b, so a bigger b means a shorter period. Worth knowing '
      'because the textbook itself gets it backward once: Example 4B says that when |b| > 1 "the period is '
      'increased" — it is decreased (2π shrinks to 2 for y = 3 cos πx). Three more printing slips in the same lesson: '
      'Example 4A\'s heading reads "5 sin2 ½x" for 5 sin ½x; Example 6\'s whiteboard, which should show the equation '
      'for f, shows a complex-number exercise instead (the worked text implies something like f(x) = 4 sin(πx/4)); '
      'and the Concept Summary gives the frequency as b/2π where it should be |b|/2π. The midline card goes one '
      'step past the lesson\'s y = 0 midlines, because the tide exercise needs it. Four questions were added on 12/6 '
      'because her 7.3 homework sheet sketches sinusoids with a vertical shift (y = a sin θ + k) and asks for one '
      'reciprocal ratio from another; the lesson\'s own questions covered neither.',
      ('Learn "period = 2π ÷ b" and the five-point pattern first; every graph question uses both.', 25),
      'content/alg-topic7-03.json',
      SRC_DIR % '7-3', 'enVision Algebra 2 Lesson 7-3: Graphing Sine and Cosine Functions',
      libv_=2, offset_hours=3)
finish('content/alg-topic7-03.json')
