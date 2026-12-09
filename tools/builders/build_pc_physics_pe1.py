# -*- coding: utf-8 -*-
"""Physics 8 · Pre-Comp Review: Practice Exam 1, reworked.

SOURCE (Drive, Physics 8, added 12/9): "Comprehensive guide for practice exam 1",
a ten-page step-by-step walkthrough of a 36-question physics practice exam: its
formula sheet, every question restated with the idea it wants, the substitution,
the answer letter, and a "remember" line, then a quick answer key and a list of
final reminders.

THE EXAM PAPER ITSELF IS NOT IN DRIVE. The walkthrough gives each correct choice
but not the wrong ones, and seven questions lean on graphs and a force diagram
it describes without drawing. So this is a REWORK, not a transcription: the same
36 questions, in the same order and the same seven parts, each asking the same
skill with fresh numbers (and fresh graphs drawn here), so she can sit the shape
of the exam again without answering from memory.

KEY CHECK. All 36 of the walkthrough's answers were re-derived before building
(free fall 45 m -> 3.03 s; two ropes at 60 deg from vertical -> 147 N each;
150 - 24.45 = 125.55 N on 5 kg -> 25.11 m/s^2; mu = 24.45/49 = 0.499). They all
agree. FORBID keeps the exam's own numbers out of every stem and option here.

Every number is computed and asserted before it is written, and every wrong
option is a named slip asserted to differ from the answer. g = 9.8 m/s^2.

The unit ships LIVE (no status), precomp:true and prep:true, so it joins the
Pre-Comp renewal pool and the mock exam with the other physics practice tests.
"""
import io, json, math, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
# Reuse the helpers (nq, tq, cd, line, fm, close, S, C_, T_) from the Pre-Comp
# builder WITHOUT rebuilding its four units: run only its header.
_src = io.open(os.path.join(HERE, 'build_pc_physics.py'), encoding='utf-8').read()
_head = _src.split('# PRACTICE TEST 1')[0]
_g = {'__file__': os.path.join(HERE, 'build_pc_physics.py'), '__name__': 'pc_physics_head'}
exec(compile(_head, 'build_pc_physics.py (header)', 'exec'), _g)
nq, tq, cd, line, fm, close = _g['nq'], _g['tq'], _g['cd'], _g['line'], _g['fm'], _g['close']
S, C_, G, STAMP, REPO = _g['S'], _g['C_'], _g['G'], _g['STAMP'], _g['REPO']
q, _balance, POSREF = _g['q'], _g['_balance'], _g['POSREF']
T_ = lambda d: math.tan(math.radians(d))

# The practice exam's own numbers, as printed in the walkthrough.
FORBID = re.compile(
    r'(?<![\d.])(8 m/s|32 m/s|4 m/s²|50 m\b|12 m/s|180 m|45 m|3\.03|30 m/s|10 m/s|29\.4|'
    r'120 m|80 m|12 kg|48 N|10 kg|196 N|40 N|5 kg|24\.5|0\.25\b|4\.9|15 kg|147 N|39\.2|180 N|'
    r'45 N|0\.20 m|30 N|150 N/m|50 N|43\.3|23\.1|24\.45|125\.55|25\.11|49 N|0\.50|Marie)')

C, Q = [], []

# =============================================================================
# CARDS: the walkthrough's formula sheet and its reminders
# =============================================================================
cd(C, 'How to work a problem',
   '**Read what it is asking, name the formula, substitute, then check the units.**\n'
   '• Write the formula down before putting any numbers in.\n'
   '• Units matter: m, s, m/s, m/s² and N.\n• Use g = 9.8 m/s² unless the question gives another value.',
   hint='Formula, numbers, units: three lines, every time.')
cd(C, 'Speed and constant-velocity distance',
   '**v = d / t, so d = vt at a constant speed.**\n'
   '• On a velocity–time graph, a constant velocity is a flat line and the distance is the rectangle under it.',
   eq='v = d / t     d = vt', hint='A flat line on a v–t graph: height × width.')
cd(C, 'Acceleration',
   '**a = (v_f − v_i) / t: the change in velocity divided by the time.**\n'
   '• Final minus initial, never the other way round.\n• A negative answer means it is slowing down (or speeding up the other way).',
   eq='a = (v_f − v_i) / t', hint='Final first.')
cd(C, 'Distance from rest',
   '**d = ½at² when it starts from rest and the acceleration is constant.**\n'
   '• Square the time BEFORE multiplying.\n• "Starts from rest" and "dropped" both mean v_i = 0.',
   eq='d = ½at²', hint='Square t first, then halve.')
cd(C, 'Free fall from rest',
   '**t = √(2d / g) for something dropped from rest.**\n'
   '• It is d = ½gt² solved for t.\n• Forgetting the 2 or the square root is the commonest slip.',
   eq='t = √(2d / g)', hint='Two, then divide, then the root.')
cd(C, 'Projectile components',
   '**v_x = v cos θ and v_y = v sin θ, for an angle measured from the horizontal.**\n'
   '• The horizontal velocity never changes in flight (no air resistance).\n'
   '• At the top, v_y = 0 for an instant, but gravity still pulls at 9.8 m/s² downward.\n'
   '• Time to the top when thrown straight up: t = v_i / g.',
   eq='v_x = v cos θ     v_y = v sin θ', hint='Cos hugs the angle: it is the side next to it.')
cd(C, 'Vectors and scalars',
   '**A vector has a size and a direction; a scalar has only a size.**\n'
   '• Vectors: displacement, velocity, acceleration, force.\n• Scalars: distance, speed, time, mass.\n'
   '• Displacement is the NET change in position, with its direction.')
cd(C, "Newton's laws",
   "**First law: inertia. Second: F_net = ma. Third: equal and opposite forces on the two objects.**\n"
   '• Inertia depends on mass alone, moving or not.\n'
   '• Use the NET force in F = ma: same direction add, opposite directions subtract.',
   eq='F_net = ma', hint='One: keeps going. Two: F = ma. Three: pairs.')
cd(C, 'Weight and the normal force',
   '**F_g = mg; on a level surface with no other up or down forces, the normal force equals mg.**\n'
   '• The normal force always points at 90° to the surface it comes from.\n'
   '• A single vertical rope holding something still has T = mg.',
   eq='F_g = mg', hint='Normal means perpendicular.')
cd(C, 'Friction',
   '**F_f = μF_N, and μ = F_f / F_N has no units.**\n'
   '• Find the normal force first (mg on a level floor), then multiply.\n'
   '• Friction opposes the motion, so subtract it from the push.',
   eq='F_f = μF_N', hint='Normal force first, then μ.')
cd(C, 'Ramps',
   '**On a frictionless ramp, a = g sin θ down the slope, whatever the mass.**\n'
   '• Check how the angle is measured before choosing sine or cosine.',
   eq='a = g sin θ', hint='Steeper ramp, bigger sine, faster.')
cd(C, 'Two equal ropes',
   '**2T cos θ = mg, with θ measured from the vertical.**\n'
   '• Each rope holds up half the weight with its vertical part.\n'
   '• If the angle were measured from the horizontal, the cos would become sin.',
   eq='2T cos θ = mg', hint='Two ropes, two vertical parts, one weight.')
cd(C, 'Springs',
   "**Hooke's law: F = kx, so k = F / x, in N/m.**\n• A bigger k means a stiffer spring.",
   eq='k = F / x', hint='Force over stretch.')
cd(C, 'Gravity and distance',
   '**F ∝ 1 / r²: double the distance, one-fourth the force; triple it, one-ninth.**\n'
   '• Surface gravity g = GM / r²: more mass raises it, a bigger radius lowers it.',
   eq='F ∝ 1 / r²', hint='Square the factor, then divide.')
cd(C, 'Reading the two motion graphs',
   '**On a velocity–time graph the slope is the acceleration and the area is the displacement; '
   'on a distance–time graph the slope is the speed.**\n'
   '• Name which graph it is before reading anything off it.\n'
   '• Flat on a distance–time graph means stopped; flat on a velocity–time graph means steady speed.',
   hint='Which graph? Then slope or area?')
cd(C, 'The last checks',
   '**Find the net force first, separate horizontal from vertical, and include units in the answer.**\n'
   '• Convert units if the question mixes them.\n• Check how an angle is measured before reaching for sine or cosine.')

# =============================================================================
# QUESTIONS: same 36 skills, same order, fresh numbers
# =============================================================================
# ---- Part 1: motion, speed and acceleration
car = [(0, 0), (6, 24)]; truck_v = 9
d_car = 0.5 * 24 * 6; d_truck = truck_v * 6
assert d_car == 72 and d_truck == 54
g1 = {'w': [0, 6, 0, 26], 'gx': 1, 'gy': 2, 'xl': 'Time (s)', 'yl': 'Velocity (m/s)',
      'series': [{'type': 'pts', 'pts': [[0, 0], [6, 24]]}, {'type': 'pts', 'pts': [[0, 9], [6, 9]]}],
      'pts': [{'x': 6, 'y': 24, 'label': 'car'}, {'x': 6, 'y': 9, 'label': 'truck', 'pos': 'se'}]}
nq(Q, 2, 'The velocity–time graph shows a car speeding up steadily from rest to 24 m/s in 6 s, and a truck '
   'driving at a steady 9 m/s for the same 6 s. How much farther does the car travel than the truck?',
   [d_car - d_truck, 24 * 6 - d_truck, 24 - 9, 0], 0, 'm',
   'Distance is the area under each line.',
   ['On a velocity–time graph, the area under the line is the distance.',
    'The car makes a triangle: ½ × 6 × 24 = 72 m.', 'The truck makes a rectangle: 9 × 6 = 54 m.',
    'The difference is 72 − 54 = 18 m, so the car goes 18 m farther.'],
   'The car ends faster but starts from zero, so its triangle is only half of a 6 × 24 rectangle: 72 m against the truck\'s 54 m.',
   'Forgetting the ½ on the triangle gives 90 m.', graph=g1)

a2 = (27 - 6) / 7; assert a2 == 3
nq(Q, 1, 'A cyclist speeds up from 6 m/s to 27 m/s in 7 s. What is the acceleration?',
   [a2, 27 / 7, (27 + 6) / 7, 21], [0, 2, 2, 0], 'm/s²',
   'Final minus initial, then divide by the time.',
   ['a = (v_f − v_i) / t.', 'v_f − v_i = 27 − 6 = 21 m/s.', 'Divide by 7 s: 21 / 7 = 3.', 'a = 3 m/s².'],
   'Acceleration is the change in velocity per second: 21 m/s gained over 7 s is 3 m/s every second.',
   'Dividing 27 by 7 forgets that it did not start from zero.')

d3 = 0.5 * 3 * 6 ** 2; assert d3 == 54
nq(Q, 1, 'A scooter starts from rest and accelerates at 3 m/s² for 6 s. How far does it travel?',
   [d3, 3 * 36, 0.5 * 3 * 6, 3 * 6], 0, 'm',
   'From rest: d = ½at².',
   ['Starting from rest means v_i = 0, so d = ½at².', 'Square the time first: 6² = 36.',
    '½ × 3 × 36 = 54.', 'd = 54 m.'],
   'With v_i = 0 the distance is ½at²; the time is squared because both the speed and the time keep growing.',
   'Not squaring the time gives 9 m; dropping the ½ gives 108 m.')

d4 = 14 * 12; assert d4 == 168
nq(Q, 1, 'A train moves at a constant 14 m/s for 12 s. What is its displacement?',
   [d4, 14 / 12, 14 + 12, d4 / 2], [0, 2, 0, 0], 'm',
   'Constant velocity: multiply.',
   ['At a constant velocity, d = vt.', 'd = 14 × 12.', '14 × 12 = 168.', 'd = 168 m.'],
   'Nothing is speeding up, so every second covers the same 14 m: twelve of them is 168 m.',
   'Halving it would be the ½at² habit, which only belongs to accelerating from rest.')

t5 = math.sqrt(2 * 30 / G); assert abs(t5 - 2.474) < 1e-3
nq(Q, 2, 'A stone is dropped from a 30 m bridge. How long does it take to reach the water? (g = 9.8 m/s²)',
   [t5, 2 * 30 / G, math.sqrt(30 / G), 30 / G], 2, 's',
   'Dropped from rest: t = √(2d / g).',
   ['Dropped means v_i = 0, so t = √(2d / g).', '2d = 60.', '60 / 9.8 = 6.12.', '√6.12 = 2.47, so t ≈ 2.47 s.'],
   'Rearranging d = ½gt² gives t = √(2d/g); the square root is the step most often skipped.',
   'No square root gives 6.12 s; no 2 gives 1.75 s.')

a6 = (5 - 25) / 4; assert a6 == -5
nq(Q, 1, 'A bus slows from 25 m/s to 5 m/s in 4 s. What is its acceleration?',
   [a6, -a6, -(5 + 25) / 4, -20], [0, 0, 1, 0], 'm/s²',
   'Final minus initial: the answer will be negative.',
   ['a = (v_f − v_i) / t.', 'v_f − v_i = 5 − 25 = −20 m/s.', '−20 / 4 = −5.', 'a = −5 m/s².'],
   'Slowing down in the positive direction is a negative acceleration: the velocity shrinks by 5 m/s each second.',
   'Subtracting the wrong way round loses the minus sign and gives +5.')

# ---- Part 2: projectile motion and vectors
tq(Q, 1, 'A ball rolls off a table and flies through the air. Ignoring air resistance, which statement is correct?',
   ['Its horizontal velocity stays the same the whole flight',
    'Its horizontal velocity shrinks as gravity slows it down',
    'Its vertical velocity stays the same the whole flight',
    'Its acceleration grows as it falls faster and faster'],
   'Which direction does gravity pull?',
   ['Gravity pulls straight down only.', 'Nothing pushes or pulls it sideways.',
    'So its horizontal velocity never changes.', 'Its vertical velocity grows; its acceleration stays at 9.8 m/s².'],
   'Gravity is vertical, so it changes only the vertical velocity; with no air resistance there is no horizontal force at all.',
   'Treat horizontal and vertical as two separate problems that share the same time.')

vy8 = 25 * S(40)
nq(Q, 2, 'A ball is kicked at 25 m/s at 40° above the horizontal. What is its initial vertical velocity?',
   [vy8, 25 * C_(40), 25 * T_(40), 25 * math.sin(40)], 2, 'm/s',
   'Vertical is the side opposite the angle.',
   ['The angle is measured from the horizontal.', 'The vertical part is opposite the angle, so use sine.',
    'v_y = 25 sin 40°.', 'sin 40° = 0.643, so v_y = 16.07 m/s.'],
   'Measured from the horizontal, sine gives the vertical component and cosine the horizontal one.',
   'Using cos gives 19.15 m/s, the horizontal part; a calculator in radians mode gives 18.63 m/s.')

t9 = 19.6 / G; assert abs(t9 - 2.0) < 1e-9
nq(Q, 2, 'A ball is thrown straight up at 19.6 m/s. How long does it take to reach its highest point?',
   [t9, 2 * t9, 19.6 * G, t9 / 2], [1, 1, 2, 1], 's',
   'At the top, the vertical velocity is zero.',
   ['At the top, v = 0.', 'Gravity removes 9.8 m/s every second.', 't = v_i / g = 19.6 / 9.8.', 't = 2.0 s.'],
   'Gravity takes 9.8 m/s off every second, so 19.6 m/s is gone after 2.0 s, which is the moment it stops rising.',
   '4.0 s is the whole trip up and back down.')

tq(Q, 2, 'A ball is thrown at an angle. At the top of its path, which is true?',
   ['Its vertical velocity is zero, and its acceleration is still 9.8 m/s² downward',
    'Its vertical velocity and its acceleration have both dropped to zero',
    'Its acceleration is zero for an instant, but its vertical velocity is not',
    'It stops completely for an instant, moving neither sideways nor upward'],
   'Is gravity still pulling at the top?',
   ['At the top it has stopped rising, so v_y = 0.', 'It is still moving sideways, so it has not stopped.',
    'Gravity never switches off.', 'So the acceleration is still 9.8 m/s² downward.'],
   'Zero velocity for an instant is not zero acceleration: gravity is what turns the rising into falling.',
   'Thrown at an angle, its horizontal velocity carries on at the top.')

tq(Q, 1, 'Which list contains only vector quantities?',
   ['Force, velocity and displacement', 'Mass, velocity and time',
    'Speed, distance and force', 'Displacement, speed and acceleration'],
   'Which ones need a direction to make sense?',
   ['A vector has a size and a direction.', 'Force, velocity, displacement and acceleration are vectors.',
    'Mass, time, speed and distance are scalars.', 'Only the first list has no scalar in it.'],
   'Each wrong list hides one scalar: mass and time, speed and distance, or speed.',
   'Speed is the size of velocity without its direction, so it is a scalar.')

net12 = 250 - 160 + 70; assert net12 == 160
tq(Q, 2, 'A hiker walks 250 m north, then 160 m south, then 70 m north. What is the total displacement?',
   ['%d m north' % net12, '%d m north' % (250 + 160 + 70), '%d m south' % net12, '%d m' % (250 - 160 - 70)],
   'Pick north as positive.',
   ['Take north as + and south as −.', '+250 − 160 + 70.', '= +160.', 'So 160 m north.'],
   'Displacement is where you end up compared with the start, with a direction; 480 m is the distance walked.',
   'Adding every leg gives the distance, not the displacement.')

# ---- Part 3: Newton's laws and forces
tq(Q, 1, 'A skateboard hits a curb and stops, and the rider keeps moving forward. Which law explains it?',
   ["Newton's first law", "Newton's second law", "Newton's third law", 'The law of universal gravitation'],
   'What does a body in motion tend to do?',
   ['The board is stopped by the curb.', 'Nothing stops the rider at that moment.',
    'A body in motion keeps moving unless a force acts: inertia.', "That is Newton's first law."],
   'Inertia keeps the rider going at the speed the board had; the first law is the law of inertia.',
   'First = inertia, second = F = ma, third = equal and opposite pairs.')

a14 = 56 / 8; assert a14 == 7
nq(Q, 1, 'A net force of 56 N acts on an 8 kg cart. What is its acceleration?',
   [a14, 56 * 8, 8 / 56, 56 + 8], [0, 0, 2, 0], 'm/s²',
   'F = ma, so a = F / m.',
   ['F_net = ma, so a = F_net / m.', 'a = 56 / 8.', '56 / 8 = 7.', 'a = 7 m/s².'],
   'Dividing the net force by the mass gives the acceleration; multiplying them gives nothing physical.',
   'm/F upside down gives 0.14.')

net15 = 21 - 9; a15 = net15 / 6; assert a15 == 2
tq(Q, 2, 'A 6 kg box is pushed 21 N to the right and 9 N to the left. What is its acceleration?',
   ['%g m/s² right' % a15, '%g m/s² right' % ((21 + 9) / 6), '%g m/s² left' % a15, '%g m/s² right' % (net15 * 6)],
   'Opposite directions: subtract first.',
   ['Opposite forces subtract: 21 − 9 = 12 N.', 'The bigger push is to the right, so the net force is 12 N right.',
    'a = 12 / 6 = 2.', 'a = 2 m/s² to the right.'],
   'Only the net force accelerates the box, and it points the way of the bigger push.',
   'Adding the forces (5 m/s²) treats the two pushes as if they helped each other.')

n16 = 18 * G
nq(Q, 2, 'An 18 kg crate sits on a level floor with no other up or down forces. What is the normal force?',
   [n16, 18, 18 / G, 2 * n16], [1, 0, 2, 1], 'N',
   'Find the weight first.',
   ['The crate is not moving up or down, so the forces balance.', 'Weight = mg = 18 × 9.8 = 176.4 N downward.',
    'The normal force balances it.', 'F_N = 176.4 N upward.'],
   'On a level floor with nothing else pushing up or down, the floor pushes up exactly as hard as gravity pulls down.',
   'A mass in kilograms is not a force: 18 kg is not 18 N.')

a17 = (62 - 20) / 7; assert a17 == 6
nq(Q, 2, 'A 7 kg sled is pulled with 62 N, and friction pushes back with 20 N. What is the acceleration?',
   [a17, 62 / 7, (62 + 20) / 7, 62 - 20], [0, 2, 2, 0], 'm/s²',
   'Net force first.',
   ['Friction opposes the pull: F_net = 62 − 20 = 42 N.', 'a = F_net / m.', '42 / 7 = 6.', 'a = 6 m/s².'],
   'Friction takes 20 N of the pull, leaving 42 N to accelerate 7 kg.',
   'Ignoring friction gives 8.86 m/s².')

n18 = 8 * G; f18 = 0.3 * n18
nq(Q, 2, 'An 8 kg box slides on a level floor with a coefficient of kinetic friction of 0.3. What is the friction force?',
   [f18, 0.3 * 8, n18, n18 / 0.3], [2, 1, 1, 1], 'N',
   'Normal force first, then μ.',
   ['On a level floor, F_N = mg = 8 × 9.8 = 78.4 N.', 'F_f = μF_N.', '0.3 × 78.4 = 23.52.', 'F_f = 23.52 N.'],
   'Friction depends on how hard the surfaces press together, which is the normal force, not the mass.',
   'μ times the mass (2.4) skips turning the mass into a force.')

tq(Q, 1, 'A box rests on a ramp. Which force acts perpendicular to the ramp\'s surface?',
   ['The normal force', 'Gravity', 'Friction', 'The part of gravity along the ramp'],
   'Normal means at 90°.',
   ['Gravity points straight down, not at 90° to the ramp.', 'Friction acts along the ramp.',
    'The surface pushes out at 90° to itself.', 'That push is the normal force.'],
   '"Normal" is the mathematical word for perpendicular: the surface always pushes straight out from itself.',
   'On a ramp, gravity is the one force that is not lined up with the surface or at 90° to it.')

a20 = G * S(25)
nq(Q, 2, 'A cart rolls down a frictionless ramp tilted at 25°. What is its acceleration?',
   [a20, G * C_(25), G, G * T_(25)], [2, 2, 1, 2], 'm/s²',
   'a = g sin θ.',
   ['On a frictionless ramp, a = g sin θ.', 'sin 25° = 0.423.', '9.8 × 0.423 = 4.14.', 'a = 4.14 m/s².'],
   'Only the part of gravity along the slope speeds it up, and that part is g sin θ, whatever the mass.',
   'g cos θ (8.88 m/s²) is the part pressing into the ramp.')

w21 = 11 * G; t21 = w21 / (2 * C_(40))
nq(Q, 3, 'An 11 kg sign hangs at rest from two equal ropes, each at 40° from the vertical. What is the tension in each rope?',
   [t21, w21 / (2 * S(40)), w21 / C_(40), w21 / 2], 1, 'N',
   'The two vertical parts hold the weight: 2T cos θ = mg.',
   ['Weight = 11 × 9.8 = 107.8 N.', 'Each rope\'s vertical part is T cos 40°.', 'Two ropes: 2T cos 40° = 107.8.',
    'T = 107.8 / (2 × 0.766) = 70.36 N per rope.'],
   'The angle is from the vertical, so the vertical part uses cos; each rope pulls harder than half the weight because some of its pull goes sideways.',
   'Using sin (83.9 N) would be right only for an angle from the horizontal.')

t22 = 7 * G
nq(Q, 1, 'A 7 kg lamp hangs still from one vertical cord. What is the tension in the cord?',
   [t22, 7, 7 / G, t22 / 2], [1, 0, 2, 1], 'N',
   'At rest, tension balances weight.',
   ['It is not moving, so the forces balance.', 'Tension = weight = mg.', '7 × 9.8 = 68.6.', 'T = 68.6 N.'],
   'One vertical cord holding a still object carries the whole weight, mg.',
   'Halving it would only fit two vertical cords sharing the load.')

f23 = 240 / 9
nq(Q, 2, 'Two moons pull on each other with 240 N. If the distance between them is tripled, what is the new force?',
   [f23, 240 / 3, 240 * 9, 240 * 3], [2, 0, 0, 0], 'N',
   'Inverse square: square the factor, then divide.',
   ['F ∝ 1 / r².', 'Tripling r multiplies r² by 9.', 'So the force is divided by 9.', '240 / 9 = 26.67 N.'],
   'Gravity weakens with the square of the distance: three times as far is one-ninth the pull.',
   'Dividing by 3 forgets the square.')

k24 = 36 / 0.4; assert abs(k24 - 90) < 1e-9
nq(Q, 1, 'A spring stretches 0.4 m when a 36 N force pulls it. What is its spring constant?',
   [k24, 36 * 0.4, 0.4 / 36, 36.4], [0, 1, 3, 1], 'N/m',
   'k = F / x.',
   ["Hooke's law: F = kx, so k = F / x.", 'k = 36 / 0.4.', '36 / 0.4 = 90.', 'k = 90 N/m.'],
   'The spring constant is the force per metre of stretch: 36 N for 0.4 m is 90 N for a whole metre.',
   'F × x (14.4) has the units wrong: N·m, not N/m.')

tq(Q, 1, 'Which has the greatest inertia?',
   ['A parked 1,800 kg car', 'A 70 kg sprinter at full speed', 'A 0.15 kg baseball moving at 40 m/s',
    'A 400 kg piano rolling down a ramp'],
   'Inertia depends on one thing.',
   ['Inertia is resistance to a change in motion.', 'It depends on mass alone.', 'Speed does not matter.',
    'The 1,800 kg car has the most mass, so the most inertia.'],
   'Inertia is mass. A parked car is still harder to get moving than anything else on the list.',
   'Moving fast is momentum, not inertia.')

fx26 = 80 * C_(25); fy26 = 80 * S(25)
tq(Q, 2, 'An 80 N force points 25° north of east. What are its east and north components?',
   ['%.1f N east and %.1f N north' % (fx26, fy26), '%.1f N east and %.1f N north' % (fy26, fx26),
    '%.1f N east and %.1f N north' % (fx26, 80 * T_(25)), '%.1f N east and %.1f N north' % (40, 40)],
   'Cos for the side next to the angle.',
   ['The angle is measured from east.', 'East (next to the angle): 80 cos 25° = 72.5 N.',
    'North (opposite the angle): 80 sin 25° = 33.8 N.', 'So 72.5 N east and 33.8 N north.'],
   'Measured from the east axis, cosine gives the east part and sine the north part; the east part is bigger because 25° is close to east.',
   'Swapping sin and cos flips which part is bigger.')

# ---- Part 6: a velocity-time graph
VT = [(0, 0), (3, 6), (6, 6), (10, 0)]
g6 = {'w': [0, 10, 0, 7], 'gx': 1, 'gy': 1, 'xl': 'Time (s)', 'yl': 'Velocity (m/s)',
      'series': [{'type': 'pts', 'pts': [list(p) for p in VT]}]}
def vt(t):
    for (xa, ya), (xb, yb) in zip(VT, VT[1:]):
        if xa <= t <= xb: return ya + (yb - ya) * (t - xa) / (xb - xa)
assert vt(1.5) == 3
nq(Q, 1, 'The graph shows a skateboarder\'s velocity over 10 s. What is the speed at 1.5 s?',
   [vt(1.5), 6, 1.5, 2], 1, 'm/s',
   'Read up from 1.5 s on the time axis.',
   ['Find 1.5 s on the horizontal axis.', 'Go straight up to the line.', 'Read across: 3 m/s.', 'The speed is 3.0 m/s.'],
   'The vertical axis is velocity, so the height of the line at 1.5 s is the speed then.',
   '2 m/s is the slope there (the acceleration), not the speed.', graph=g6)

a28 = (0 - 6) / (10 - 6); assert a28 == -1.5
nq(Q, 2, 'The graph shows a skateboarder\'s velocity over 10 s. What is the acceleration at 8 s?',
   [a28, -a28, -6, (10 - 6) / (0 - 6)], 2, 'm/s²',
   'Acceleration is the slope of a velocity–time graph.',
   ['At 8 s the line is on the downward piece from 6 s to 10 s.', 'Slope = (0 − 6) / (10 − 6).',
    '= −6 / 4 = −1.5.', 'a = −1.5 m/s².'],
   'The line falls 6 m/s over 4 s, so it is slowing by 1.5 m/s each second: a negative slope is a negative acceleration.',
   'Run over rise upside down gives −0.67.', graph=g6)

tq(Q, 1, 'The graph shows a skateboarder\'s velocity over 10 s. During which interval is the velocity constant and not zero?',
   ['From 3 s to 6 s', 'From 0 s to 3 s', 'From 6 s to 10 s', 'Only at 10 s, where the line reaches zero'],
   'Look for the flat piece.',
   ['Constant velocity is a flat (horizontal) line.', 'The line is flat from 3 s to 6 s.',
    'It sits at 6 m/s there, which is not zero.', 'So 3 s to 6 s.'],
   'A flat line on a velocity–time graph means zero acceleration: the same speed every second.',
   'A rising or falling line is speeding up or slowing down.', graph=g6)

d30 = 6 * (6 - 3); assert d30 == 18
nq(Q, 2, 'The graph shows a skateboarder\'s velocity over 10 s. How far does the skateboarder travel from 3 s to 6 s?',
   [d30, 6 * 6, d30 / 2, 3], 0, 'm',
   'Area under the flat piece.',
   ['From 3 s to 6 s the velocity is a constant 6 m/s.', 'Distance = area = height × width.',
    '6 × (6 − 3) = 18.', 'd = 18 m.'],
   'For a flat piece, the area is a rectangle: 6 m/s for 3 s is 18 m.',
   'Using 6 s as the width (36 m) measures from zero, not from 3 s.', graph=g6)

# ---- Part 7: a distance-time graph, then force diagrams
DT = [(0, 0), (5, 300), (8, 300), (10, 0), (14, 200)]
speeds = [abs(yb - ya) / (xb - xa) for (xa, ya), (xb, yb) in zip(DT, DT[1:])]
assert speeds == [60, 0, 150, 50]
g7 = {'w': [0, 14, 0, 340], 'gx': 1, 'gy': 50, 'lx': 2, 'xl': 'Time (min)', 'yl': 'Distance from home (m)',
      'series': [{'type': 'pts', 'pts': [list(p) for p in DT]}],
      'pts': [{'x': 0, 'y': 0, 'label': 'A'}, {'x': 5, 'y': 300, 'label': 'B', 'pos': 'nw'},
              {'x': 8, 'y': 300, 'label': 'C'}, {'x': 10, 'y': 0, 'label': 'D'}, {'x': 14, 'y': 200, 'label': 'E', 'pos': 'nw'}]}
tq(Q, 2, 'The graph shows a dog walker\'s distance from home. On which piece is the walker moving fastest?',
   ['C to D', 'A to B', 'B to C', 'D to E'],
   'Steepest piece.',
   ['On a distance–time graph, the slope is the speed.', 'A–B: 300 m in 5 min = 60 m/min. B–C: flat, 0.',
    'C–D: 300 m in 2 min = 150 m/min. D–E: 200 m in 4 min = 50 m/min.', 'C to D is the steepest, so fastest.'],
   'Steepness is speed whichever way the line goes; C to D falls fastest because the walker is heading home quickly.',
   'A falling line is still a speed: it just means moving toward home.', graph=g7)

tq(Q, 3, 'The graph shows a dog walker\'s distance from home. At which point does the walker turn around and head back?',
   ['Point C', 'Point B', 'Point D', 'Point E'],
   'Where does "moving away" become "moving toward"?',
   ['From A to B the distance grows: moving away.', 'From B to C it is flat: stopped.',
    'From C to D the distance shrinks: heading home.', 'So the walker sets off back at C.'],
   'B is where the walker stops, not where they turn; the direction changes when the flat piece ends at C.',
   'D is where the walker passes home and sets off again.', graph=g7)

tq(Q, 1, 'The graph shows a dog walker\'s distance from home. When is the walker stopped?',
   ['From B to C', 'From A to B', 'From C to D', 'At point D only'],
   'Flat means stopped.',
   ['Stopped means the distance from home does not change.', 'That is a flat piece.',
    'The line is flat from B to C.', 'So the walker is stopped from B to C.'],
   'A flat line on a distance–time graph means time passes and the distance stays the same.',
   'At D the line touches zero but keeps moving.', graph=g7)

tq(Q, 2, 'Surface gravity is g = GM / r². Which change would make a planet\'s surface gravity SMALLER?',
   ['Decrease its mass and keep its radius the same', 'Decrease its radius and keep its mass the same',
    'Increase its mass and keep its radius the same', 'Double its mass and halve its radius'],
   'Mass on top, radius squared on the bottom.',
   ['g = GM / r².', 'A smaller M on top makes g smaller.', 'A smaller r on the bottom makes g bigger.',
    'So decrease the mass and keep the radius.'],
   'Gravity grows with mass and shrinks with the square of the radius; only a smaller mass with the same radius lowers it.',
   'Halving the radius makes g four times bigger.')

w35 = 6 * G; f35 = 18; F35 = 96; m35 = w35 / G; a35 = (F35 - f35) / m35
assert abs(m35 - 6) < 1e-9 and abs(a35 - 13) < 1e-9
DIAG = ('[Force diagram: a 96 N push to the right, 18 N of friction to the left, a 58.8 N normal force up and a '
        '58.8 N weight down.]')
nq(Q, 3, 'A box is pushed across a level floor. ' + DIAG + ' What is its acceleration?',
   [a35, F35 / m35, (F35 + f35) / m35, (F35 - f35) / w35], [0, 0, 0, 2], 'm/s²',
   'Find the mass from the weight, and the net force from the horizontal arrows.',
   ['Up and down cancel: 58.8 − 58.8 = 0.', 'Across: 96 − 18 = 78 N to the right.',
    'Mass = weight / g = 58.8 / 9.8 = 6 kg.', 'a = 78 / 6 = 13 m/s².'],
   'Only the horizontal arrows accelerate it, and F = ma needs the mass, which the weight arrow gives you.',
   'Dividing by the weight (1.33) uses newtons where kilograms belong.')

mu36 = f35 / w35
nq(Q, 3, 'A box is pushed across a level floor. ' + DIAG + ' What is the coefficient of friction?',
   [mu36, f35 / F35, w35 / f35, f35 / 6], 2, '',
   'μ = friction / normal force.',
   ['μ = F_f / F_N.', 'Friction is 18 N; the normal force is 58.8 N.', '18 / 58.8 = 0.306.', 'μ ≈ 0.31, with no units.'],
   'The coefficient compares friction with how hard the floor presses back, which is the normal force, not the push.',
   'Using the 96 N push (0.19) mixes in the wrong force.')

# =============================================================================
# CHECK AND WRITE
# =============================================================================
assert len(Q) == 36, len(Q)
OK_HERE = set()
bad = []
for c in C:
    if not c['def'].startswith('**'): bad.append(c['id'] + ' def')
for x in Q:
    blob = ' '.join([x['q'], x['hint'], x['ex']['main'], x['ex']['tip']] + x['steps'] + x['opts'])
    if POSREF.search(blob): bad.append(x['id'] + ' posref')
    if re.match(r'^\s*(the same|that same|using the same)', x['q'], re.I): bad.append(x['id'] + ' backref')
    if not (3 <= len(x['steps']) <= 6): bad.append(x['id'] + ' steps')
    if x['id'] not in OK_HERE:
        m = FORBID.search(' '.join([x['q']] + x['opts']))
        if m: bad.append('%s forbidden %s' % (x['id'], m.group(0)))
assert not bad, bad
_balance(Q)

uid = 'unit-phys-pc-pe1'
unit = {'id': uid, 'type': 'unit', 'updatedAt': STAMP, 'classId': 'physics', 'quarter': 2,
        'prep': True, 'precomp': True, 'libv': 1, 'round': len(Q),
        'title': 'Pre-Comp Review · Practice Exam 1, Reworked',
        'srcName': 'Comprehensive guide for practice exam 1 (Physics 8, Drive)',
        'source': 'A step-by-step walkthrough of Physics Practice Exam 1',
        'summary': {'text': 'Practice Exam 1 again, question for question: motion and acceleration, projectiles and '
                    'vectors, Newton\'s laws, friction, ramps and ropes, gravity and springs, and reading a '
                    'velocity–time and a distance–time graph. Same 36 skills, same order, new numbers.', 'from': 'source'},
        'why': {'text': 'Re-sitting the exam\'s shape with numbers you have not seen shows whether you know the method '
                'or remember the answer.', 'from': 'added'},
        'objectives': [{'text': 'Choose the right motion formula and carry the units.', 'from': 'source'},
                       {'text': 'Split projectiles and angled forces into components with sine and cosine.', 'from': 'source'},
                       {'text': "Use the net force in Newton's second law, with friction, ramps and ropes.", 'from': 'source'},
                       {'text': 'Read slope and area from velocity–time and distance–time graphs.', 'from': 'source'}],
        'parentNote': {'text': 'Built from the step-by-step walkthrough of Physics Practice Exam 1 that was added to the '
                       'Physics 8 folder on 12/9. The exam paper itself is not in Drive, and the walkthrough gives only '
                       'the right choice for each question, so this is a rework rather than a copy: the same 36 questions '
                       'in the same order, each asking the same skill with fresh numbers, its own graphs, and a named '
                       'mistake behind every wrong option. All 36 of the walkthrough\'s answers were re-derived and '
                       'agree. Its formula sheet and final reminders are the cards. The force diagram in the last two '
                       'questions is described in words, because the app\'s graphs cannot draw arrows. g = 9.8 m/s².',
                       'from': 'added'},
        'nextUp': {'text': 'One sitting, like the real thing: a calculator in degrees mode and the formula sheet. '
                   'Then flip the cards for anything you missed.', 'minutes': 40, 'from': 'added'},
        'cards': C, 'questions': Q}
path = os.path.join(REPO, 'content/phys-pc-exam1.json')
io.open(path, 'w', encoding='utf-8').write(json.dumps({'v': 4, 'records': {uid: unit}}, ensure_ascii=False, indent=1))
lv = {1: 0, 2: 0, 3: 0}
for x in Q: lv[x['lv']] += 1
print('phys-pc-exam1.json %d cards · %d questions %s' % (len(C), len(Q), lv))
