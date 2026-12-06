#!/usr/bin/env python3
"""Biology 8 · Pre-Comp Review: four fresh practice tests with recap cards.

SOURCE (Bio Pre-Comp Review folder, Drive):
  * "G8_PreComp_Study_Guide_2026-27_VA.pdf": the teacher's 28-page Pre-Comp
    review packet for Units 1-7. It has a clean text layer; the four pages
    carrying pictures (the cytokinesis labelling diagram, the blank Punnett
    squares and the sex-linked square) were rendered and read as images. It
    is entirely FREE RESPONSE and comes with no key ("we will go over the
    answers in class during review week"), so no paper-entry guide unit is
    built. Its prompts become recap cards; the practice tests are new.

The guide's page count per unit sets the proportions: Unit 1 about 8%,
Unit 2 16%, Unit 3 16%, Units 4-5 23%, Unit 6 14%, Unit 7 21%.

  Test 1 · Units 1-2   22 questions
  Test 2 · Units 3-5   24 questions
  Test 3 · Units 6-7   22 questions
  Test 4 · all seven, mixed, plus the items the earlier units never taught

Every question is a FRESH scenario. None of the guide's own examples
(GGACTAAT, Tt x tt, BW x WW, the muscular dystrophy cross, 46 -> sperm) is in
a graded stem; they appear on cards as worked examples only. Every number is
computed below and asserted, and every wrong numeric option is a named slip
asserted not to equal the answer. No question's picture shows its answer:
every question Punnett square carries "?" in every box.

All four ship LIVE (no `status`), prep + precomp, quarter 2, libv 1,
round = question count.
"""
import io, json, math, os, re, sys, time
from fractions import Fraction
from itertools import product
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from unit_common import card, q, build, REPO

STAMP = int(time.time() * 1000) - 3 * 3600 * 1000
SRC_NAME = 'G8_PreComp_Study_Guide_2026-27_VA.pdf (Biology Pre-Comp Review, Drive)'

# ===================================================================== helpers

def chart(title, head, rows, hl=None, note=None, rowHead=True):
    t = {'title': title, 'head': head, 'rows': rows, 'rowHead': rowHead}
    if hl: t['hl'] = hl
    if note: t['note'] = note
    return {'table': t}

def tsq(top, side, cells, title=None, note=None):
    t = {'head': [''] + list(top), 'rows': [[s] + list(r) for s, r in zip(side, cells)], 'rowHead': True}
    if title: t['title'] = title
    if note: t['note'] = note
    return {'table': t}

def blank(top, side, title=None, note=None):
    return tsq(top, side, [['?'] * len(top) for _ in side], title=title, note=note)

def pair(a, b):
    return ''.join(sorted([a, b], key=lambda x: (x.islower(), x)))

def square(p1, p2):
    return [[pair(s, t) for t in p2] for s in p1]

def flat(sq): return [c for r in sq for c in r]

def pct(n, d):
    f = Fraction(n, d) * 100
    return int(f) if f.denominator == 1 else float(f)

def P(v): return ('%g' % v) + '%'

def curve(f, lo, hi, n=80):
    return [[round(lo + (hi - lo) * i / n, 3), round(f(lo + (hi - lo) * i / n), 3)] for i in range(n + 1)]

def bars(xl, yl, items, ymax, gy):
    series, pts = [], []
    for i, (lab, h) in enumerate(items, start=1):
        series.append({'type': 'pts', 'pts': [[i - .32, 0], [i - .32, h], [i + .32, h], [i + .32, 0]]})
        pts.append({'x': i, 'y': h, 'label': lab, 'pos': 'ne' if i < len(items) else 'nw'})
    return {'w': [0, len(items) + 1, 0, ymax], 'gx': 1, 'gy': gy, 'xl': xl, 'yl': yl,
            'series': series, 'pts': pts}

def distinct(ans, *slips):
    """The right answer and each named slip are all different values."""
    vals = [ans] + list(slips)
    assert len(set(vals)) == len(vals), vals
    return vals

# Builders for one unit's cards and questions.
class Unit:
    def __init__(self):
        self.C, self.Q = [], []
    def card(self, term, d, hint, graph=None, frm='source'):
        card(self.C, term, d, hint=hint, frm=frm)
        if graph: self.C[-1]['graph'] = graph
    def q(self, lv, text, opts, right, hint, steps, main, tip, graph=None, frm='source', kind='mc'):
        opts = [str(o) for o in opts]
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        if kind == 'order':
            ans = 0
        else:
            assert str(right) in opts, (right, opts)
            ans = opts.index(str(right))
        q(self.Q, lv, text, opts, ans, hint, steps, main, tip, frm=frm, kind=kind)
        if graph: self.Q[-1]['graph'] = graph

def ship(U, uid, title, path, summary, why, objectives, note, nextup):
    build('ad-astra', U.C, U.Q, uid, title, 'bio', summary, why, objectives, note, nextup,
          path, SRC_NAME, 'Biology Pre-Comp study guide, Units 1-7', offset_hours=3,
          round_=len(U.Q), prep_=True, libv_=1)
    full = os.path.join(REPO, path)
    d = json.load(io.open(full, encoding='utf-8'))
    u = d['records'][uid]
    u.pop('status', None)          # ships live: the parent's standing instruction
    u['quarter'] = 2
    u['precomp'] = True
    u['updatedAt'] = STAMP
    # No question's picture may show its own answer: Punnett squares are blank.
    for x in u['questions']:
        t = (x.get('graph') or {}).get('table')
        if t and re.search(r'Punnett|square', t.get('title', ''), re.I):
            assert all(c == '?' for r in t['rows'] for c in r[1:]), x['id']
    io.open(full, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))

# ============================================================ shared graphs

def gauss(mu, s, top=100):
    return lambda x: top * math.exp(-((x - mu) / s) ** 2 / 2)

def temp_act(t):
    s = 13.0 if t <= 37 else 5.0
    return 100 * math.exp(-((t - 37) / s) ** 2 / 2)

def subst(s): return 100 * s / (s + 1.2)

# pH curve for a fresh enzyme with its optimum at pH 3
PH_OPT = 3
_ph = curve(gauss(PH_OPT, 1.1), 0, 8, 80)
assert max(_ph, key=lambda p: p[1])[0] == PH_OPT
assert _ph[-1][1] < 1                       # essentially no activity at pH 8
G_PH = {'w': [0, 10, 0, 110], 'gx': 1, 'gy': 20, 'ly': 100, 'xl': 'pH', 'yl': 'Activity (%)',
        'series': [{'type': 'pts', 'pts': _ph}]}

_tc = curve(temp_act, 0, 60, 120)
assert max(_tc, key=lambda p: p[1])[0] == 37
assert all(y < 1 for x, y in _tc if x >= 55)     # dead above about 55 °C
G_TEMP = {'w': [0, 60, 0, 110], 'gx': 10, 'gy': 20, 'ly': 100, 'xl': 'Temperature (°C)', 'yl': 'Activity (%)',
          'series': [{'type': 'pts', 'pts': _tc}]}

_sc = curve(subst, 0, 20, 80)
slope0 = (_sc[1][1] - _sc[0][1]) / (_sc[1][0] - _sc[0][0])
slopeE = (_sc[-1][1] - _sc[-2][1]) / (_sc[-1][0] - _sc[-2][0])
assert slopeE < 0.01 * slope0 and all(_sc[i][1] < _sc[i + 1][1] for i in range(80))  # rises, then flattens
G_SUB = {'w': [0, 20, 0, 110], 'gx': 4, 'gy': 20, 'xl': 'Substrate concentration', 'yl': 'Reaction rate (%)',
         'series': [{'type': 'pts', 'pts': _sc}],
         'pts': [{'x': 16, 'y': round(subst(16), 1), 'label': 'P', 'pos': 'se'}]}

# ================================================================== TEST 1
T1 = Unit()

# ---- recap cards: Units 1 and 2 --------------------------------------------
T1.card('Qualitative vs quantitative data',
        "**Qualitative data describes with words; quantitative data is counted or measured with numbers.**\n"
        "• Qualitative: leaf color, smell, texture, behavior\n• Quantitative: height in cm, number of seeds, time in seconds",
        'QUANTitative = QUANTity, a number.')
T1.card('Hypothesis',
        "**A testable prediction that links what you change to the result you expect.**\n"
        "• Usually written If (I change this), then (this will happen)\n• It must be something an experiment can support or reject",
        'If ... then ...')
T1.card('Independent and dependent variables',
        "**The independent variable is what you change on purpose; the dependent variable is what you measure.**\n"
        "• Independent goes on the x-axis, dependent on the y-axis\n• The dependent variable DEPENDS on the independent one",
        'DRY MIX: Dependent, Responding, Y-axis; Manipulated, Independent, X-axis.')
T1.card('Controlled variables',
        "**Everything else kept the same in every group, so only the independent variable changes.**\n"
        "• Why they matter: if two things change at once, you cannot tell which one caused the result\n"
        "• Examples: same soil, same light, same amount of water",
        'One change at a time, or the test proves nothing.')
T1.card('Control group',
        "**The group that does not get the treatment, used as the baseline for comparison.**\n"
        "• Purpose: it shows what happens WITHOUT the change, so you can see the change's effect\n"
        "• The control group is not the same thing as the controlled variables",
        'Control group = the comparison; controlled variables = the things kept equal.')
T1.card('Levels of the independent variable',
        "**Each different amount or kind of the independent variable you test is one level.**\n"
        "• Testing 0, 10, 20 and 30 mL of fertilizer is four levels\n"
        "• The control group (0 mL here) counts as one of the levels",
        'Count every setting, including zero.',
        chart('Fertilizer test', ['Group', 'Fertilizer'],
              [['Control', '0 mL'], ['Level 2', '10 mL'], ['Level 3', '20 mL'], ['Level 4', '30 mL']],
              note='Four levels, and the control is one of them'))
T1.card('Line graph or bar graph',
        "**Use a line graph for continuous data and a bar graph for discrete categories.**\n"
        "• Continuous: time, temperature, amount (any value in between makes sense)\n"
        "• Discrete: brands, species, eye colors (separate groups)\n"
        "• Either way, the independent variable goes on the x-axis",
        'Line for a trend that flows; bar for groups that stand apart.')
T1.card('Mean, median and mode',
        "**Mean: add the values and divide by how many. Median: the middle value once sorted. Mode: the most common value.**\n"
        "• For an even count, the median is the average of the two middle values\n"
        "• A data set can have no mode, or more than one",
        'MEDian sits in the MIDdle, like the median of a road.')
T1.card('Outliers',
        "**An outlier pulls the mean toward itself but barely moves the median, so the median is better when there are outliers.**\n"
        "• One huge value drags the mean up; one tiny value drags it down\n"
        "• The median only cares about the middle position",
        'Means are easily moved; medians stay in the middle.')
T1.card("Water's polarity",
        "**Water is polar because oxygen pulls the shared electrons closer, so oxygen is partly negative and each hydrogen partly positive.**\n"
        "• The molecule is bent, so the charges sit on opposite sides\n"
        "• Polarity lets water stick to itself (cohesion) and to other things (adhesion) and dissolve many substances",
        'Oxygen hogs the electrons.')
T1.card('Hydrophilic and hydrophobic',
        "**Hydrophilic (water-loving) molecules are polar or charged and dissolve in water; hydrophobic (water-fearing) molecules are nonpolar and do not.**\n"
        "• Hydrophilic: salt, sugar\n• Hydrophobic: fats, oils, waxes",
        'Like dissolves like.')
T1.card('The four macromolecules',
        "**Carbohydrates, lipids, proteins and nucleic acids, each with its own building block and job.**",
        'Carbs, lipids, proteins, nucleic acids: CLPN.',
        chart('Monomers, polymers and jobs', ['Class', 'Monomer', 'Polymer', 'Main job', 'Key feature'],
              [['Carbohydrate', 'Monosaccharide', 'Polysaccharide', 'Quick energy, structure', 'C:H:O = 1:2:1'],
               ['Lipid', 'Glycerol + fatty acids', '(not a true polymer)', 'Stored energy, membranes', 'Nonpolar'],
               ['Protein', 'Amino acid', 'Polypeptide', 'Enzymes, structure, transport', 'Amino group, R group'],
               ['Nucleic acid', 'Nucleotide', 'DNA, RNA', 'Store genetic information', 'Phosphate group']]))
T1.card('Amino acid structure',
        "**A central carbon bonded to an amino group, a carboxyl group, a hydrogen and an R group.**\n"
        "• The R group (side chain) is what makes each of the 20 amino acids different\n"
        "• Peptide bonds join amino acids into a polypeptide chain, built at the ribosome",
        'R for Really different: the R group gives each one its character.')
T1.card('Enzymes',
        "**Enzymes are proteins that act as biological catalysts: they speed up reactions by lowering the activation energy.**\n"
        "• Enzyme monomer: amino acid. Enzyme polymer: polypeptide (protein)\n"
        "• They are not used up, so one enzyme can be used again and again",
        'A catalyst helps the reaction and walks away unchanged.')
T1.card('Activation energy',
        "**The energy needed to get a reaction started.**\n"
        "• Enzymes lower it, so the reaction happens faster at body temperature\n"
        "• The enzyme does not add energy; it makes the hill smaller",
        'A lower hill is quicker to climb.')
T1.card('Substrate and active site',
        "**The substrate is the molecule an enzyme acts on; it binds at the enzyme's active site.**\n"
        "• The active site and the substrate have complementary shapes, so each enzyme fits only certain substrates\n"
        "• After the reaction, the products leave and the enzyme is ready again",
        'Lock and key: the substrate is the key.')
T1.card('Dehydration synthesis and hydrolysis',
        "**Dehydration synthesis joins monomers by removing water; hydrolysis splits polymers by adding water.**\n"
        "• Polymers are built by dehydration reactions and broken down by hydrolysis reactions\n"
        "• Joining n monomers in a chain releases n - 1 water molecules",
        'Hydro-lysis: water splits it.')
T1.card('Denaturation',
        "**Denaturation is an enzyme losing its shape, caused by heat or a pH outside its range, so its activity drops.**\n"
        "• The active site no longer fits the substrate\n• Heat denaturation is permanent: cooling it down does not fix it",
        'Cooked egg white does not uncook.')
T1.card('Enzyme activity and pH',
        "**Each enzyme works fastest at its own optimal pH; outside its range, activity falls as it denatures.**\n"
        "• The graph is a hill with its peak at the optimum\n• Stomach enzymes peak near pH 2; most others near pH 7 to 8",
        'Every enzyme has its own hill.',
        {'w': [0, 14, 0, 110], 'gx': 2, 'gy': 20, 'ly': 100, 'xl': 'pH', 'yl': 'Activity (%)',
         'series': [{'type': 'pts', 'pts': curve(gauss(8, 1.3), 2, 14, 96)}],
         'pts': [{'x': 8, 'y': 100, 'label': 'optimum'}]})
T1.card('Enzyme activity and temperature',
        "**Activity rises as it warms toward the optimum (about 37 °C for human enzymes), then falls sharply as the enzyme denatures.**\n"
        "• Below the optimum: slow, but not damaged\n• Well above it: denatured for good",
        'Gentle climb up, cliff down.',
        dict(G_TEMP, pts=[{'x': 37, 'y': 100, 'label': '37 °C'}]))
T1.card('Enzyme activity and substrate concentration',
        "**More substrate speeds the reaction until every active site is busy; then the rate levels off.**\n"
        "• Adding substrate does NOT change the enzyme's shape\n• The flat part means the enzymes are working at their top speed",
        'Rises, then plateaus.', G_SUB)
T1.card('Carbohydrate jobs',
        "**Glucose is fuel; starch and glycogen store it; cellulose and chitin build structures.**",
        'Plants store starch; animals store glycogen.',
        chart('Five carbohydrates', ['Carbohydrate', 'Job'],
              [['Glucose', 'Main fuel for cellular respiration'],
               ['Starch', 'Energy storage in plants'],
               ['Glycogen', 'Energy storage in animals (liver, muscle)'],
               ['Cellulose', 'Builds plant cell walls'],
               ['Chitin', 'Insect and crab exoskeletons, fungal cell walls']]))
T1.card('Lipid classes',
        "**Fats store energy, phospholipids build cell membranes, and steroids act as hormones and cholesterol.**",
        'Fat stores, phospholipid walls in, steroid signals.',
        chart('Three lipids', ['Lipid', 'Structure', 'Job'],
              [['Fat', 'Glycerol + 3 fatty acids', 'Long-term energy, insulation'],
               ['Phospholipid', 'Phosphate head + 2 fatty acid tails', 'Cell membranes (bilayer)'],
               ['Steroid', 'Four fused carbon rings', 'Hormones, cholesterol']]))
T1.card('Cellular respiration fuel',
        "**Cells break down carbohydrates, mainly glucose, in cellular respiration to release energy.**\n"
        "• The energy is stored in ATP\n• This happens in the mitochondria",
        'Glucose in, energy out.')

# ---- questions -------------------------------------------------------------
T1.q(1, 'A student records five observations of a houseplant. Which one is quantitative data?',
     ['The leaves are a pale green', 'The plant has 14 leaves', 'The stem feels fuzzy', 'The flowers smell sweet'],
     'The plant has 14 leaves',
     'Which observation is a number you counted or measured?',
     ['Quantitative data is a number from counting or measuring.',
      'Color, texture and smell are described with words, so they are qualitative.',
      'Counting 14 leaves gives a number.',
      'So the leaf count is quantitative.'],
     '**The plant has 14 leaves.** It is a count. The other three describe qualities with words.',
     'Ask: is there a number in it?')

T1.q(2, 'A student tests whether caffeine changes the heart rate of water fleas. Four dishes get 0, 1, 2 or 3 drops of caffeine solution, and the student records how fast each flea\'s heart beats. What is the dependent variable?',
     ['Heartbeats per minute', 'Drops of caffeine solution', 'The temperature of the water', 'The number of water fleas in each dish'],
     'Heartbeats per minute',
     'Which one is MEASURED as the result?',
     ['The independent variable is what the student changes: the drops of caffeine.',
      'The dependent variable is what is measured to see the effect.',
      'The student measures heartbeats per minute.',
      'Water temperature and the number of fleas should be kept the same, so they are controlled variables.'],
     '**Heartbeats per minute.** It is the result being measured, and it depends on how much caffeine each dish got.',
     'Dependent = the data you write down.')

T1.q(2, 'A student tests whether caffeine changes the heart rate of water fleas, using dishes with 0, 1, 2 and 3 drops of caffeine solution. Which dish is the control group?',
     ['The dish with 0 drops', 'The dish with 3 drops', 'All four dishes kept at the same temperature', 'The dish with the most water fleas'],
     'The dish with 0 drops',
     'Which dish shows what happens WITHOUT the caffeine?',
     ['A control group does not get the treatment.',
      'The treatment here is caffeine.',
      'The 0-drop dish gets no caffeine, so it is the baseline.',
      'Keeping every dish at one temperature is a controlled variable, not a control group.'],
     '**The dish with 0 drops.** It is the baseline: any change in the other dishes can be compared with it.',
     'Control group = no treatment. Controlled variable = kept the same.')

T1.q(3, 'A student tests 0, 5, 10 and 15 grams of plant food on bean plants, with the 0-gram group as the control. How many levels of the independent variable does the experiment have?',
     ['Four, counting the 0-gram control group', 'Three, because the control is not a level', 'One, because only plant food is changed', 'Fifteen, one for each gram'],
     'Four, counting the 0-gram control group',
     'List every setting of the independent variable.',
     ['The independent variable is the amount of plant food.',
      'The student tests four amounts: 0, 5, 10 and 15 grams.',
      'Each amount is one level, and the control (0 grams) is one of those amounts.',
      'So there are four levels.'],
     '**Four, counting the 0-gram control group.** Every setting tested is a level, and 0 grams is a setting.',
     'One variable can have many levels.')

T1.q(2, 'A student measures the height of a sunflower every day for 20 days. Which graph best shows the data?',
     ['A line graph with days on the x-axis', 'A bar graph with days on the x-axis', 'A line graph with height on the x-axis', 'A bar graph with height on the x-axis'],
     'A line graph with days on the x-axis',
     'Is time continuous or a set of separate groups? And which variable is independent?',
     ['Days are the independent variable: the student picks when to measure.',
      'The independent variable goes on the x-axis.',
      'Time is continuous, so a line graph shows the growth trend.',
      'So: a line graph with days on the x-axis.'],
     '**A line graph with days on the x-axis.** Time is continuous and independent, so it runs along the bottom of a line graph.',
     'Time almost always goes on the x-axis.')

_h = [12, 15, 11, 14, 48]
_mean = Fraction(sum(_h), len(_h)); assert _mean == 20
_srt = sorted(_h); _median = _srt[len(_srt) // 2]; assert _median == 14
_no_out = Fraction(sum(_h) - 48, 4); assert _no_out == 13          # slip: dropped the outlier
_by4 = Fraction(sum(_h), 4); assert _by4 == 25                     # slip: divided by 4
_mid_unsorted = _h[len(_h) // 2]                                   # 11, not used
distinct(_mean, _median, _no_out, _by4)
G_HT = chart('Bean plant height after 3 weeks', ['Plant', 'Height (cm)'],
             [[str(i + 1), str(v)] for i, v in enumerate(_h)])
T1.q(2, 'Five bean plants were measured after three weeks: 12, 15, 11, 14 and 48 cm, as in the table. What is the mean height?',
     ['%d cm' % _mean, '%d cm' % _median, '%d cm' % _no_out, '%d cm' % _by4], '%d cm' % _mean,
     'Add all five, then divide by how many there are.',
     ['Add the heights: 12 + 15 + 11 + 14 + 48 = %d.' % sum(_h),
      'There are 5 plants, so divide by 5.',
      '%d ÷ 5 = %d.' % (sum(_h), _mean),
      'The mean is %d cm.' % _mean],
     '**%d cm.** The sum is %d and there are 5 values. %d cm is the median, %d cm leaves out the 48, and %d cm divides by 4 instead of 5.' % (_mean, sum(_h), _median, _no_out, _by4),
     'Divide by the number of values, every time.', graph=G_HT)

T1.q(3, 'Five bean plants measured 12, 15, 11, 14 and 48 cm after three weeks, as in the table. Which number best describes a typical plant, and why?',
     ['The median, 14 cm, because the 48 cm outlier pulls the mean up',
      'The mean, 20 cm, because it uses every value',
      'The mean, 20 cm, because an outlier cannot change it',
      'The median, 14 cm, because the median is always the largest value'],
     'The median, 14 cm, because the 48 cm outlier pulls the mean up',
     'Four of the plants are close together. Which value is the odd one out?',
     ['Four plants are between 11 and 15 cm; 48 cm is an outlier.',
      'The mean is 20 cm, which is taller than four of the five plants.',
      'Sorted, the values are 11, 12, 14, 15, 48, so the median is 14 cm.',
      'The median stays with the typical plants, so it describes them better.'],
     '**The median, 14 cm, because the 48 cm outlier pulls the mean up.** A mean of 20 cm is taller than almost every plant; the median sits among them.',
     'With an outlier, trust the median.', graph=G_HT)

T1.q(1, 'In a water molecule, which atom carries a partial negative charge, and why?',
     ['Oxygen, because it pulls the shared electrons closer to itself',
      'Hydrogen, because it has only one electron',
      'Oxygen, because it gives its electrons away to hydrogen',
      'Neither atom, because the electrons are shared equally'],
     'Oxygen, because it pulls the shared electrons closer to itself',
     'Where do the shared electrons spend more of their time?',
     ['Oxygen and hydrogen share electrons in covalent bonds.',
      'Oxygen pulls those electrons more strongly than hydrogen does.',
      'The electrons spend more time near oxygen, so oxygen is partly negative.',
      'The hydrogens are left partly positive, which makes water polar.'],
     '**Oxygen, because it pulls the shared electrons closer to itself.** The sharing is unequal, not absent, and that unequal sharing is what makes water polar.',
     'Unequal sharing = polar.')

T1.q(1, 'Which of these substances is hydrophobic?',
     ['Olive oil', 'Table salt', 'Glucose', 'Vinegar'], 'Olive oil',
     'Which one is nonpolar and will not mix into water?',
     ['Hydrophobic means it does not mix with water.',
      'Salt, glucose and vinegar are polar or charged, so they dissolve.',
      'Oil is a nonpolar lipid, so it separates and floats.',
      'So olive oil is hydrophobic.'],
     '**Olive oil.** It is a nonpolar lipid, so water molecules pull on each other instead of on it.',
     'Lipids are the hydrophobic macromolecule.')

T1.q(1, 'Which pair correctly matches a macromolecule with its monomer?',
     ['Protein and amino acid', 'Carbohydrate and nucleotide', 'Nucleic acid and monosaccharide', 'Lipid and amino acid'],
     'Protein and amino acid',
     'Which building block has an amino group and an R group?',
     ['Carbohydrates are built from monosaccharides.',
      'Nucleic acids are built from nucleotides.',
      'Proteins are built from amino acids.',
      'So protein and amino acid is the correct pair.'],
     '**Protein and amino acid.** The other pairs swap monomers between classes.',
     'Amino acids make proteins; nucleotides make nucleic acids.')

_f = {'C': 6, 'H': 12, 'O': 6}
assert _f['H'] == 2 * _f['C'] and _f['O'] == _f['C']           # the 1:2:1 ratio
T1.q(2, 'A sugar found in fruit has the formula C₆H₁₂O₆. Which feature shows it is a carbohydrate?',
     ['Its C : H : O ratio is 1 : 2 : 1',
      'It contains nitrogen in an amino group on each carbon',
      'It contains a phosphate group bonded to its sugar ring',
      'It has three fatty acid tails joined to a glycerol'],
     'Its C : H : O ratio is 1 : 2 : 1',
     'Divide each number in the formula by 6.',
     ['The formula has 6 C, 12 H and 6 O.',
      'Divide by 6: 1 C, 2 H, 1 O.',
      'A 1 : 2 : 1 ratio of C : H : O is the mark of a carbohydrate.',
      'There is no nitrogen or phosphorus, so it is not a protein or nucleic acid.'],
     '**Its C : H : O ratio is 1 : 2 : 1.** 6 : 12 : 6 simplifies to 1 : 2 : 1, the carbohydrate signature.',
     'No N, no P: think carbohydrate or lipid.')

T1.q(1, 'Which carbohydrate do animals use to store energy in the liver and muscles?',
     ['Glycogen', 'Starch', 'Cellulose', 'Chitin'], 'Glycogen',
     'Plants store one carbohydrate; animals store another.',
     ['Starch is the storage carbohydrate of plants.',
      'Cellulose and chitin are structural, not storage.',
      'Animals store glucose as glycogen in the liver and muscles.'],
     '**Glycogen.** Starch is the plant version; cellulose and chitin build walls and shells.',
     'Glycogen = Glucose Gone to storage.')

T1.q(2, "A lobster's shell and a mushroom's cell walls are both strengthened by the same carbohydrate. Which one?",
     ['Chitin', 'Cellulose', 'Glycogen', 'Glucose'], 'Chitin',
     'Plants use one tough carbohydrate for walls; arthropods and fungi use another.',
     ['Glycogen and glucose are about energy, not structure.',
      'Cellulose builds PLANT cell walls.',
      'Chitin builds exoskeletons of arthropods like lobsters, and fungal cell walls.'],
     '**Chitin.** It is the structural carbohydrate of arthropod exoskeletons and fungal cell walls.',
     'Cellulose for plants, chitin for shells and fungi.')

T1.q(3, 'Why do phospholipids arrange themselves into a double layer in water?',
     ['Their heads are hydrophilic and face the water, while their tails are hydrophobic and hide inside',
      'Their heads are hydrophobic and hide inside, while their tails are hydrophilic and face the water',
      'Both their heads and their tails are hydrophilic, so they spread out in the water',
      'Both their heads and their tails are hydrophobic, so they clump into a solid ball'],
     'Their heads are hydrophilic and face the water, while their tails are hydrophobic and hide inside',
     'The phosphate head is charged; the fatty acid tails are nonpolar.',
     ['The phosphate head is polar, so it is attracted to water.',
      'The two fatty acid tails are nonpolar, so they avoid water.',
      'Two layers form with the heads facing out and the tails tucked inside.',
      'This bilayer is the cell membrane.'],
     '**Their heads are hydrophilic and face the water, while their tails are hydrophobic and hide inside.** That arrangement is the membrane bilayer.',
     'Heads love water; tails hide from it.')

T1.q(1, 'When two glucose molecules join to make one larger sugar, what happens to water, and what is the reaction called?',
     ['A water molecule is released, in dehydration synthesis', 'A water molecule is used up, in hydrolysis',
      'A water molecule is released, in hydrolysis', 'A water molecule is used up, in dehydration synthesis'],
     'A water molecule is released, in dehydration synthesis',
     'Building up removes water; breaking down adds it.',
     ['Joining two monomers is building a bigger molecule.',
      'Building happens by dehydration synthesis.',
      'Dehydration means water is removed, so one water molecule is released.'],
     '**A water molecule is released, in dehydration synthesis.** Hydrolysis is the reverse: it uses water to split molecules.',
     'De-hydrate = lose water.')

_aa = 150
_w = _aa - 1; _slip1 = _aa; _slip2 = 2 * (_aa - 1); _slip3 = _aa + 1
distinct(_w, _slip1, _slip2, _slip3)
T1.q(3, 'A polypeptide chain is built from %d amino acids joined in a single chain by dehydration synthesis. How many water molecules are released?' % _aa,
     [str(_w), str(_slip1), str(_slip2), str(_slip3)], str(_w),
     'One water leaves for each BOND, not for each amino acid.',
     ['Each peptide bond between two amino acids releases one water molecule.',
      'A chain of n links has n - 1 bonds between them.',
      '%d amino acids make %d bonds.' % (_aa, _w),
      'So %d water molecules are released.' % _w],
     '**%d.** A chain of %d amino acids has %d bonds, and each bond releases one water. %d counts amino acids instead of bonds.' % (_w, _aa, _w, _slip1),
     'Count the gaps between beads, not the beads.')

T1.q(2, 'How does an enzyme speed up a reaction in a cell?',
     ['It lowers the activation energy needed to start the reaction', 'It raises the temperature of the whole cell to speed things up',
      'It adds extra energy of its own to the reactant molecules', 'It joins the reaction as a reactant and is used up'],
     'It lowers the activation energy needed to start the reaction',
     'Think of activation energy as a hill the reaction must get over.',
     ['A reaction needs some energy to get started, the activation energy.',
      'An enzyme gives the reaction an easier path, so less energy is needed.',
      'It does not heat the cell or add energy, and it is not used up.'],
     '**It lowers the activation energy needed to start the reaction.** The hill gets smaller, so the reaction goes faster.',
     'Catalysts lower the hill; they do not push harder.')

T1.q(2, 'The graph shows the activity of an enzyme from a fish stomach at different pH values. At what pH does this enzyme work best?',
     ['About pH %d' % PH_OPT, 'About pH 7', 'About pH 1', 'About pH 6'], 'About pH %d' % PH_OPT,
     'Find the top of the hill, then read straight down.',
     ['The best activity is the highest point of the curve.',
      'The peak sits above pH %d on the x-axis.' % PH_OPT,
      'Activity falls on both sides of it.',
      'So the optimal pH is about %d.' % PH_OPT],
     '**About pH %d.** That is the peak. Not every enzyme works best at neutral pH 7: a stomach enzyme is built for acid.' % PH_OPT,
     'Read the peak, not the middle of the axis.', graph=G_PH)

T1.q(3, 'The graph shows a human enzyme\'s activity at different temperatures. If the enzyme is heated to 60 °C and then cooled back to 37 °C, what happens to its activity?',
     ['It stays near zero, because the heat denatured the enzyme for good',
      'It returns to its peak, because 37 °C is the optimum',
      'It becomes higher than before, because the enzyme was warmed up',
      'It stays near zero, because the substrate was used up by the heat'],
     'It stays near zero, because the heat denatured the enzyme for good',
     'What happened to the enzyme\'s shape at 60 °C?',
     ['On the graph, activity is zero above about 55 °C.',
      'That drop happens because the enzyme denatures: its active site changes shape.',
      'Heat denaturation is permanent.',
      'Cooling it to 37 °C does not refold it, so activity stays near zero.'],
     '**It stays near zero, because the heat denatured the enzyme for good.** Being slow when cold is reversible; being cooked is not.',
     'Too cold = slow. Too hot = broken.', graph=G_TEMP)

T1.q(3, 'The graph shows reaction rate as more substrate is added to a fixed amount of enzyme. Past point P, adding more substrate barely changes the rate. Why?',
     ['Every active site is already busy, so the enzymes are at top speed',
      'The extra substrate has denatured the enzymes',
      'The enzymes were used up in the earlier reactions',
      'The extra substrate changed the shape of the active sites'],
     'Every active site is already busy, so the enzymes are at top speed',
     'There is a fixed number of enzymes. What happens when they are all working?',
     ['At first, more substrate means more enzyme-substrate meetings, so the rate climbs.',
      'Eventually every active site is occupied all the time.',
      'Extra substrate then has to wait its turn, so the rate levels off.',
      'Substrate does not change the enzyme\'s shape, and enzymes are not used up.'],
     '**Every active site is already busy, so the enzymes are at top speed.** Only more ENZYME would raise the rate further.',
     'A plateau means the workers are all busy.', graph=G_SUB)

T1.q(2, 'Put the events of one enzyme reaction in order, from first to last.',
     ['The substrate moves toward the enzyme', 'The substrate binds in the active site',
      'Bonds in the substrate are broken or formed', 'The products leave and the enzyme is free to work again'],
     None,
     'The enzyme must still be unchanged at the end.',
     ['First the substrate has to reach the enzyme.',
      'It fits into the active site, which has a complementary shape.',
      'While bound, the reaction happens.',
      'The products are released and the unchanged enzyme can bind another substrate.'],
     '**Approach, bind, react, release.** The enzyme ends exactly as it started, which is why one enzyme can be used again and again.',
     'Enzymes are reused, not used up.', kind='order')

# ================================================================== TEST 2
T2 = Unit()

T2.card('Characteristics of living things',
        "**Living things grow and develop, are made of cells, reproduce, use energy, have DNA, and sense and respond to their environment.**\n"
        "• Something has to show all six to count as alive",
        'Six checks, all required.')
T2.card('The cell theory',
        "**All living things are made of one or more cells; the cell is the basic unit of life; all cells come from existing cells.**",
        'Made of cells, unit of life, from cells.')
T2.card('Organelles, part 1',
        "**The control and power organelles: membrane, nucleus, nucleolus, mitochondria, lysosome, centrosome.**",
        'Mitochondria power; lysosomes clean.',
        chart('Organelle jobs', ['Organelle', 'Job'],
              [['Cell membrane', 'Controls what enters and leaves'],
               ['Nucleus', 'Holds the DNA; controls the cell'],
               ['Nucleolus', 'Makes ribosomes, inside the nucleus'],
               ['Mitochondria', 'Release energy from food (respiration)'],
               ['Lysosome', 'Digests waste and worn-out parts'],
               ['Centrosome', 'Organizes spindle fibers for division']]))
T2.card('Organelles, part 2',
        "**The building, shipping and support organelles.**",
        'Rough ER has ribosomes; smooth ER makes lipids.',
        chart('More organelle jobs', ['Organelle', 'Job'],
              [['Cytoplasm', 'Jelly-like fluid holding the organelles'],
               ['Cytoskeleton', 'Protein fibers for shape and movement'],
               ['Rough ER', 'Folds and moves proteins (ribosomes attached)'],
               ['Smooth ER', 'Makes lipids; breaks down toxins'],
               ['Golgi apparatus', 'Modifies, sorts and packages proteins'],
               ['Vesicle', 'Small sac that carries materials'],
               ['Vacuole', 'Stores water, food and waste']]))
T2.card('Free and bound ribosomes',
        "**Free ribosomes float in the cytoplasm and make proteins used inside the cell; bound ribosomes sit on rough ER and make proteins to be shipped out or put in membranes.**\n"
        "• Same ribosome, different job site",
        'Free = stays home. Bound = gets shipped.', frm='source')
T2.card('Contractile vacuole',
        "**A vacuole in single-celled freshwater organisms that pumps out extra water so the cell does not burst.**",
        'It contracts to squirt water out.')
T2.card('Vesicle, vacuole, lysosome',
        "**A vesicle carries; a vacuole stores; a lysosome digests.**\n"
        "• All three are membrane sacs\n• A plant cell has one large central vacuole",
        'Carry, store, digest.')
T2.card('Making a secreted protein',
        "**Ribosome on rough ER → rough ER → vesicle → Golgi apparatus → vesicle → cell membrane.**\n"
        "• The nucleus supplies the instructions; mitochondria supply the energy",
        'Build, fold, ship, package, ship, release.')
T2.card('Prokaryotic and eukaryotic cells',
        "**Prokaryotes have no nucleus and no membrane-bound organelles; eukaryotes have both.**",
        'Pro = no (nucleus); Eu = do.',
        chart('Compare the two', ['Feature', 'Prokaryote', 'Eukaryote'],
              [['Nucleus', 'No (nucleoid region)', 'Yes'],
               ['Membrane-bound organelles', 'No', 'Yes'],
               ['Size', 'Small', 'Larger'],
               ['Cell membrane', 'Yes', 'Yes'],
               ['Ribosomes', 'Yes', 'Yes'],
               ['DNA', 'Yes', 'Yes'],
               ['Cytoplasm', 'Yes', 'Yes']], note='Bottom four rows: the similarities'))
T2.card('Only in plant cells',
        "**Chloroplasts, which capture light energy in photosynthesis, and a cell wall, which supports and protects the cell.**\n"
        "• Plant cells also have one large central vacuole",
        'Green and boxy.')
T2.card('Prokaryote structures',
        "**A bacterium's parts, from the outside in.**",
        'Plasmids are bonus DNA rings.',
        chart('Parts of a prokaryote', ['Structure', 'Job'],
              [['Capsule', 'Sticky outer layer; protection'],
               ['Cell wall', 'Gives shape and support'],
               ['Cell membrane', 'Controls what enters and leaves'],
               ['Flagellum', 'Tail that moves the cell'],
               ['Ribosomes', 'Make proteins'],
               ['Nucleoid region', 'Where the main DNA loop sits'],
               ['Plasmid', 'Small extra ring of DNA']]))
T2.card('Endosymbiont theory',
        "**Mitochondria and chloroplasts were once free-living prokaryotes that were engulfed by a larger cell and lived on inside it.**\n"
        "• Evidence 1: they have their own circular DNA\n• Evidence 2: they have their own bacteria-like ribosomes\n"
        "• Evidence 3: they have a double membrane and divide on their own",
        'A cell inside a cell.')
T2.card('Three kinds of microscope',
        "**A compound light microscope shows living cells; a scanning electron microscope shows 3-D surfaces; a transmission electron microscope shows the inside of thin slices.**\n"
        "• Electron microscopes magnify far more, but the specimen must be dead\n"
        "• Check your notes: your class may have named a different third type",
        'Light = alive; scanning = surface; transmission = through a slice.', frm='added')
T2.card('Parts of a virus',
        "**Genetic material (DNA or RNA) inside a protein coat called a capsid.**\n"
        "• Some have an outer envelope; some have tail fibers to attach to a cell",
        'A message in a box.')
T2.card('Are viruses alive?',
        "**Viruses are considered non-living: they have no cells and cannot reproduce or use energy without a host cell.**",
        'No cell, no life of its own.')
T2.card('Lytic and lysogenic cycles',
        "**Lytic: the virus makes copies right away and bursts the host. Lysogenic: the viral DNA hides in the host's DNA and is copied along with it until it switches to lytic.**",
        'Lytic = lyse (burst) now. Lysogenic = lie low.')
T2.card('Why cells divide',
        "**Multicellular organisms divide cells to grow and to repair and replace tissue; unicellular organisms divide to reproduce.**",
        'Many cells: grow and fix. One cell: make more of itself.')
T2.card('The cell cycle',
        "**G1 (grow) → S (copy DNA) → G2 (prepare) → M (mitosis and cytokinesis).**\n"
        "• Interphase = G1, S and G2\n• Mitosis = PMAT: prophase, metaphase, anaphase, telophase",
        'Grow, Synthesize, Get ready, Mitosis.')
T2.card('G0',
        "**A resting state in which a cell stops dividing; it is NOT part of the cell cycle.**\n"
        "• Mature nerve and muscle cells stay in G0 for good\n• Liver cells can leave G0 and divide again when needed",
        'G-zero = zero dividing.')
T2.card('The phases of mitosis',
        "**Prophase: chromosomes condense, spindle forms. Metaphase: chromosomes line up in the middle. Anaphase: sister chromatids pull apart. Telophase: two new nuclei form.**",
        'PMAT: Prepare, Middle, Apart, Two.')
T2.card('Cytokinesis',
        "**Cytokinesis splits the cytoplasm at the end of telophase: animal cells pinch in at a cleavage furrow; plant cells build a cell plate that becomes a new cell wall.**\n"
        "• In plants, vesicles line up in the middle and fuse into the cell plate",
        'Animals pinch; plants build a wall.')
T2.card('Human chromosome numbers',
        "**Somatic cell: 46. Gamete: 23. Autosomes in a diploid cell: 44.**",
        '46 = 44 autosomes + 2 sex chromosomes.',
        chart('Human chromosome counts', ['Cell', 'Chromosomes'],
              [['Somatic (body) cell, diploid', '46'], ['Gamete (sperm or egg), haploid', '23'],
               ['Autosomes in a body cell', '44 (22 pairs)'], ['Sex chromosomes in a body cell', '2']]))
T2.card('Mitosis vs meiosis',
        "**Mitosis makes two identical diploid body cells; meiosis makes four unique haploid gametes.**",
        'Mi-TWO-sis; meiosis makes four.',
        chart('Five differences', ['', 'Mitosis', 'Meiosis'],
              [['Divisions', 'One', 'Two'], ['Cells made', 'Two', 'Four'],
               ['Chromosome number', 'Stays diploid', 'Halved to haploid'],
               ['Genetically', 'Identical', 'Unique'], ['Crossing over', 'No', 'Yes, in prophase I']]))
T2.card('Asexual and sexual reproduction',
        "**Asexual: one parent, identical offspring, fast, no partner needed, but no variety. Sexual: two parents, varied offspring that adapt better, but slower and needs a mate.**",
        'Clones are quick; variety is safer.')
T2.card('Meiosis I and meiosis II',
        "**Meiosis I separates homologous pairs (the cell becomes haploid); meiosis II separates sister chromatids, like mitosis.**\n"
        "• Prophase I: tetrads form and cross over\n• Metaphase I: pairs line up; independent assortment\n• Anaphase I: pairs separate\n• Anaphase II: chromatids separate",
        'I splits the pairs; II splits the copies.')
T2.card('When things separate',
        "**Sister chromatids separate in anaphase of mitosis and in anaphase II; homologous pairs separate in anaphase I.**",
        'Two chances for chromatids, one for pairs.')
T2.card('Why meiosis matters',
        "**Meiosis makes sperm and eggs with half the chromosomes, and it creates genetic variation through crossing over and independent assortment.**\n"
        "• A human sperm has 23 chromosomes",
        'Half the number, all new combinations.')
T2.card('Key terms',
        "**The vocabulary of chromosomes and reproduction.**",
        'Di = two sets; hap = half.',
        chart('Terms', ['Term', 'Meaning'],
              [['Autosome', 'Chromosome that does not decide sex'],
               ['Sex chromosome', 'X or Y; decides sex'],
               ['Somatic cell', 'Any body cell'],
               ['Gamete', 'Sperm or egg'],
               ['Diploid (2N)', 'Two sets of chromosomes'],
               ['Haploid (N)', 'One set of chromosomes'],
               ['Karyotype', 'Picture of all the chromosomes in pairs'],
               ['Fertilization', 'Sperm and egg join'],
               ['Zygote', 'The fertilized egg, diploid'],
               ['Crossing over', 'Homologs swap pieces in prophase I'],
               ['Independent assortment', 'Pairs line up randomly in metaphase I']]))

T2.q(1, 'Which of these is NOT a characteristic shared by all living things?',
     ['Moving from place to place', 'Using energy', 'Responding to their environment', 'Containing DNA'],
     'Moving from place to place',
     'Think of a tree.',
     ['All living things use energy, respond to their environment and contain DNA.',
      'A tree is alive but does not move from place to place.',
      'So moving around is not required for life.'],
     '**Moving from place to place.** Plants and many fungi are alive and stay put.',
     'Test each choice against an oak tree.')

T2.q(2, 'A scientist claims that cells appeared on their own in a sealed jar of sterile broth that never held any cells. Which part of the cell theory does this claim contradict?',
     ['All cells come from existing cells', 'All living things are made of one or more cells',
      'The cell is the basic unit of life', 'Cells contain DNA'],
     'All cells come from existing cells',
     'The claim is about where the cells came FROM.',
     ['The jar started with no cells at all.',
      'The claim says new cells formed from non-living broth.',
      'The cell theory says every cell comes from an existing cell.',
      'So the claim contradicts that part.'],
     '**All cells come from existing cells.** Cells never form from non-living material.',
     'The third statement is about origins.')

T2.q(3, 'Cells in the pancreas make large amounts of a digestive protein and ship it out of the cell. Which organelles would these cells have plenty of?',
     ['Rough ER and Golgi apparatus', 'Lysosomes and centrosomes', 'Smooth ER and contractile vacuoles', 'Cell walls and chloroplasts'],
     'Rough ER and Golgi apparatus',
     'Which organelles make, fold and package proteins for export?',
     ['Proteins for export are made by ribosomes on rough ER.',
      'The Golgi apparatus packages them into vesicles to leave the cell.',
      'A cell that exports a lot of protein needs lots of both.'],
     '**Rough ER and Golgi apparatus.** They are the factory and the shipping department for secreted proteins.',
     'Form fits function: count the factories.')

T2.q(2, 'A protein will stay in the cytoplasm and help break down glucose there. Where is it most likely made?',
     ['On a free ribosome in the cytoplasm', 'On a ribosome bound to rough ER', 'In the Golgi apparatus', 'In the nucleolus'],
     'On a free ribosome in the cytoplasm',
     'Is this protein staying in the cell or being shipped out?',
     ['Bound ribosomes on rough ER make proteins to be shipped out or placed in membranes.',
      'Free ribosomes make proteins that stay in the cytoplasm.',
      'This protein works in the cytoplasm.',
      'So a free ribosome makes it.'],
     '**On a free ribosome in the cytoplasm.** Free ribosomes make proteins for use inside the cell.',
     'Free stays; bound ships.')

T2.q(2, 'A single-celled organism lives in fresh pond water, which keeps flowing into it. Which structure keeps it from bursting?',
     ['A contractile vacuole', 'A lysosome', 'A protective capsule', 'A large central vacuole'], 'A contractile vacuole',
     'Which structure pumps water OUT?',
     ['Water keeps moving into the cell from the pond.',
      'If it is not removed, the cell swells and bursts.',
      'A contractile vacuole collects the extra water and squeezes it out.'],
     '**A contractile vacuole.** It works like a bilge pump for freshwater single-celled organisms.',
     'Contractile = contracts to pump.')

T2.q(2, 'A cell has a cell wall, ribosomes, a plasmid and a nucleoid region, but no nucleus. What kind of cell is it?',
     ['A prokaryote', 'A plant cell', 'An animal cell', 'A virus'],
     'A prokaryote',
     'Which cells have no nucleus?',
     ['Plant and animal cells are eukaryotes, so they have a nucleus.',
      'A virus is not a cell and has no ribosomes.',
      'A nucleoid region and plasmids are prokaryote features.'],
     '**A prokaryote.** A bacterium, for example: no nucleus, but a nucleoid region and plasmids.',
     'Nucleoid = "like a nucleus", but not one.')

T2.q(3, 'Which observation best supports the idea that mitochondria were once free-living bacteria?',
     ['Mitochondria have their own circular DNA and bacteria-like ribosomes',
      'Mitochondria are found in both plant and animal cells',
      'Mitochondria release energy from glucose',
      'Mitochondria are surrounded by the cytoplasm'],
     'Mitochondria have their own circular DNA and bacteria-like ribosomes',
     'Which choice makes mitochondria look like a separate organism?',
     ['The theory says mitochondria were once independent prokaryotes.',
      'Bacteria have circular DNA and their own small ribosomes.',
      'Mitochondria have both, which is hard to explain unless they were once bacteria.',
      'The other choices are true but say nothing about their origin.'],
     '**Mitochondria have their own circular DNA and bacteria-like ribosomes.** That is the evidence of a former independent life.',
     'Look for evidence of origin, not just function.')

T2.q(1, 'Which pair of structures is found in plant cells but not in animal cells?',
     ['Chloroplasts and a cell wall', 'Mitochondria and ribosomes', 'A nucleus and a Golgi apparatus', 'A cell membrane and cytoplasm'],
     'Chloroplasts and a cell wall',
     'Which parts let a plant make food and stand up?',
     ['Both kinds of cell have mitochondria, ribosomes, a nucleus, a Golgi apparatus, a membrane and cytoplasm.',
      'Plants alone capture sunlight with chloroplasts.',
      'Plants alone have a rigid cell wall.'],
     '**Chloroplasts and a cell wall.** Plants also have a large central vacuole.',
     'Plants have mitochondria too.')

T2.q(2, 'Why are viruses usually classified as non-living?',
     ['They cannot reproduce or use energy without a host cell', 'They are too small to see with a light microscope',
      'They contain no genetic material', 'They are surrounded by a cell wall'],
     'They cannot reproduce or use energy without a host cell',
     'Check the characteristics of life.',
     ['Living things are made of cells and reproduce and use energy on their own.',
      'A virus is not a cell and has no way to make energy.',
      'It can only copy itself inside a host cell.'],
     '**They cannot reproduce or use energy without a host cell.** They do carry DNA or RNA, and size has nothing to do with being alive.',
     'No host, no copies.')

T2.q(2, 'A virus inserts its DNA into a host cell\'s chromosome. Each time the host cell divides, the viral DNA is copied too, for months, with no sign of illness. Which cycle is this?',
     ['The lysogenic cycle', 'The lytic cycle', 'The cell cycle', 'Cellular respiration'], 'The lysogenic cycle',
     'Is the virus bursting the cell now, or lying low?',
     ['In the lytic cycle the virus makes copies right away and bursts the cell.',
      'Here the viral DNA hides inside the host DNA and is copied along with it.',
      'That hidden, waiting phase is the lysogenic cycle.'],
     '**The lysogenic cycle.** The viral DNA lies low; later it can switch to the lytic cycle.',
     'Lysogenic = lie low.')

T2.q(3, 'Put the steps of a virus\'s lytic cycle in order, from first to last.',
     ['The virus attaches to the host cell', 'The virus injects its genetic material',
      'The host cell builds new virus parts', 'The cell bursts and releases new viruses'],
     None,
     'The cell has to make copies before it can burst with them.',
     ['First the virus must attach to the right kind of cell.',
      'Then it injects its DNA or RNA.',
      'The host follows the viral instructions and builds new viruses.',
      'Finally the cell bursts, releasing them.'],
     '**Attach, inject, build, burst.** Lytic means the host cell lyses, or bursts, at the end.',
     'A.I.B.B.', kind='order')

T2.q(1, 'During which phase of the cell cycle is the DNA copied?',
     ['S phase', 'G1 phase', 'G2 phase', 'Prophase'], 'S phase',
     'S stands for synthesis.',
     ['G1 is growth; G2 is preparing for division.',
      'In S phase the cell synthesizes a full copy of its DNA.',
      'Prophase is part of mitosis, after the copying is done.'],
     '**S phase.** Synthesis = building a second copy of every chromosome.',
     'Grow, Synthesize, Get ready.')

T2.q(2, 'A mature nerve cell will not divide again for the rest of a person\'s life. Where is it in relation to the cell cycle?',
     ['In G0, outside the cycle', 'In G1, about to copy its DNA', 'In S phase', 'In telophase'],
     'In G0, outside the cycle',
     'Which state is NOT part of the cell cycle?',
     ['A cell that stops dividing leaves the cycle.',
      'That resting state is called G0.',
      'Mature nerve and muscle cells stay in G0 permanently.'],
     '**In G0, outside the cycle.** G0 is a resting state, not a phase of the cycle.',
     'G-zero = zero dividing.')

T2.q(1, 'Under a microscope, a cell\'s chromosomes are lined up single file across the middle, with spindle fibers attached at their centromeres. Which phase of mitosis is this?',
     ['Metaphase', 'Prophase', 'Anaphase', 'Telophase'], 'Metaphase',
     'M is for middle.',
     ['In prophase the chromosomes are still condensing.',
      'In metaphase they line up across the middle.',
      'In anaphase they are already pulling apart.',
      'In telophase two new nuclei form.'],
     '**Metaphase.** Lined up in the middle means metaphase.',
     'Metaphase = middle.')

T2.q(3, 'Why can a plant cell not divide its cytoplasm by pinching in two, the way an animal cell does?',
     ['Its rigid cell wall cannot pinch, so vesicles build a cell plate down the middle instead',
      'It has no centrosomes, so no spindle can pull a cleavage furrow inward',
      'Its chloroplasts crowd the middle of the cell, leaving no room to pinch',
      'It skips cytokinesis and keeps both new nuclei inside one large cell'],
     'Its rigid cell wall cannot pinch, so vesicles build a cell plate down the middle instead',
     'What surrounds a plant cell that an animal cell lacks?',
     ['An animal cell pinches in at a cleavage furrow.',
      'A plant cell is boxed in by a rigid cell wall, which cannot pinch.',
      'Instead, vesicles line up in the middle and fuse into a cell plate.',
      'The cell plate becomes a new cell wall between the two cells.'],
     '**Its rigid cell wall cannot pinch, so vesicles build a cell plate down the middle instead.** Animals pinch; plants build.',
     'Cleavage furrow vs cell plate.')

# chromosome and chromatid counts
def mitosis_counts(n2):
    return {'G1': (n2, n2), 'metaphase': (n2, 2 * n2), 'daughter': (n2, n2)}

def meiosis_counts(n2):
    return {'after I': (n2 // 2, n2), 'after II': (n2 // 2, n2 // 2)}

_2n = 24
_mc = mitosis_counts(_2n)
_ans = _mc['metaphase'][1]; assert _ans == 48
distinct(_ans, _2n, _2n // 2, 4 * _2n)
T2.q(2, 'A tomato body cell has %d chromosomes. How many chromatids are in the cell at metaphase of mitosis?' % _2n,
     [str(_ans), str(_2n), str(_2n // 2), str(4 * _2n)], str(_ans),
     'Every chromosome was copied in S phase. How many chromatids does a copied chromosome have?',
     ['The DNA was copied in S phase, before mitosis began.',
      'Each of the %d chromosomes now has two sister chromatids.' % _2n,
      '%d × 2 = %d chromatids.' % (_2n, _ans),
      'The chromosome count is still %d; only the chromatids doubled.' % _2n],
     '**%d.** %d chromosomes, each made of two sister chromatids. %d forgets the copying; %d halves it as if this were meiosis.' % (_ans, _2n, _2n, _2n // 2),
     'Chromatids double in S; chromosomes double only when chromatids split.',
     graph=chart('Tomato, 2N = %d' % _2n, ['Stage', 'Chromosomes', 'Chromatids'],
                 [['G1', str(_2n), str(_2n)], ['Metaphase', str(_2n), '?']]))

_2n = 78
_mm = meiosis_counts(_2n)
assert _mm['after I'][0] == 39 and _mm['after II'][0] == 39
T2.q(3, 'A dog\'s body cells have %d chromosomes. How many chromosomes are in each cell after meiosis I, and after meiosis II?' % _2n,
     ['39 after meiosis I, 39 after meiosis II', '78 after meiosis I, 39 after meiosis II',
      '39 after meiosis I, 19 after meiosis II', '78 after meiosis I, 78 after meiosis II'],
     '39 after meiosis I, 39 after meiosis II',
     'Meiosis I splits the homologous pairs. Meiosis II splits the sister chromatids.',
     ['Meiosis I separates the 39 homologous pairs, so each cell gets 39 chromosomes; it is now haploid.',
      'Each of those chromosomes still has two chromatids.',
      'Meiosis II separates the chromatids, so each cell still has 39 chromosomes, now single.',
      'So the count is 39 after both divisions.'],
     '**39 after meiosis I, 39 after meiosis II.** The halving happens in meiosis I. Meiosis II halves the CHROMATIDS, not the chromosome count.',
     'Halve once, in meiosis I.',
     graph=chart('Dog, 2N = %d' % _2n, ['Stage', 'Chromosomes'],
                 [['Body cell', str(_2n)], ['After meiosis I', '?'], ['After meiosis II', '?']]))

_auto = 46 - 2
distinct(_auto, 46, 22, 23)
T2.q(1, 'How many autosomes are in a human diploid body cell?',
     [str(_auto), '46', '22', '23'], str(_auto),
     'Take away the sex chromosomes.',
     ['A human body cell has 46 chromosomes.',
      'Two of them are sex chromosomes, XX or XY.',
      '46 - 2 = %d autosomes, in 22 pairs.' % _auto],
     '**%d.** 46 minus the 2 sex chromosomes. 22 is the number of PAIRS.' % _auto,
     '22 pairs of autosomes + 1 pair of sex chromosomes.')

T2.q(2, 'When does crossing over happen, and what does it do?',
     ['In prophase I, homologous chromosomes swap pieces, making new combinations of alleles',
      'In metaphase I, homologous pairs line up across the middle in a random order',
      'In anaphase II, sister chromatids swap pieces just before they separate',
      'In prophase of mitosis, chromosomes swap pieces to repair any damage'],
     'In prophase I, homologous chromosomes swap pieces, making new combinations of alleles',
     'It happens while the homologs are paired up as tetrads.',
     ['Homologous chromosomes pair up into tetrads in prophase I.',
      'Touching chromatids exchange matching segments.',
      'Each chromosome ends up with a new mix of alleles.',
      'Random lining up in metaphase I is independent assortment, a different process.'],
     '**In prophase I, homologous chromosomes swap pieces, making new combinations of alleles.** It is one of the two sources of variation in meiosis.',
     'Crossing over: prophase I. Independent assortment: metaphase I.')

T2.q(1, 'In which two stages do sister chromatids separate?',
     ['Anaphase of mitosis and anaphase II', 'Anaphase I and anaphase II', 'Anaphase I only', 'Metaphase I and metaphase II'],
     'Anaphase of mitosis and anaphase II',
     'Anaphase I separates something else.',
     ['Sister chromatids are the two copies of one chromosome.',
      'In mitosis they split in anaphase.',
      'In meiosis they stay together in anaphase I, when the homologous pairs split.',
      'They finally split in anaphase II.'],
     '**Anaphase of mitosis and anaphase II.** Anaphase I separates homologous pairs instead.',
     'Meiosis II works like mitosis.')

_pairs = 3
_comb = 2 ** _pairs
distinct(_comb, 2 * _pairs, _pairs, _pairs ** 2)
T2.q(3, 'A cell has 3 pairs of homologous chromosomes (2N = 6). Counting independent assortment alone, how many different chromosome combinations can its gametes have?',
     [str(_comb), str(2 * _pairs), str(_pairs), str(_pairs ** 2)], str(_comb),
     'Each pair can line up two ways. Multiply for every pair.',
     ['In metaphase I each homologous pair lines up independently.',
      'Each pair gives two choices for which chromosome goes to a given side.',
      'With 3 pairs: 2 × 2 × 2.',
      'That is %d combinations.' % _comb],
     '**%d.** 2 choices per pair, for 3 pairs: 2³ = %d. 6 is 2N, and 9 is 3², the wrong way round.' % (_comb, _comb),
     'Combinations = 2 to the number of pairs.')

T2.q(3, 'A strawberry plant sends out runners that grow into new plants identical to the parent. What is one advantage and one disadvantage of this asexual reproduction?',
     ['Fast with no partner needed, but every plant shares the same disease weaknesses',
      'It creates genetic variety, but it always needs two parents to begin',
      'It produces haploid offspring that adapt well, but it is slow to happen',
      'It creates new allele combinations, but it takes many years'],
     'Fast with no partner needed, but every plant shares the same disease weaknesses',
     'Identical offspring: good for speed, bad for variety.',
     ['Asexual reproduction needs only one parent, so it is quick.',
      'The offspring are clones of the parent.',
      'With no variety, a disease that harms one plant can harm them all.'],
     '**Fast with no partner needed, but every plant shares the same disease weaknesses.** Variety and two parents belong to sexual reproduction.',
     'Clones are quick but vulnerable.')

T2.q(1, 'Which process produces four genetically unique cells, each with half the parent cell\'s chromosomes?',
     ['Meiosis', 'Mitosis', 'Fertilization', 'Cytokinesis alone'], 'Meiosis',
     'Four cells, half the number.',
     ['Mitosis makes two identical cells with the full number.',
      'Fertilization joins two cells into one.',
      'Meiosis divides twice, making four haploid, unique cells.'],
     '**Meiosis.** It makes gametes: four cells, half the chromosomes, each one different.',
     'Meiosis makes four.')

T2.q(2, 'A sperm cell with 23 chromosomes fuses with an egg cell with 23 chromosomes. What is the new cell called, and how many chromosomes does it have?',
     ['A zygote, with 46 chromosomes', 'A gamete, with 46 chromosomes', 'A zygote, with 23 chromosomes', 'A somatic cell, with 92 chromosomes'],
     'A zygote, with 46 chromosomes',
     'Fertilization adds the two haploid sets together.',
     ['Sperm and egg are haploid gametes.',
      'Fertilization joins them: 23 + 23 = 46.',
      'The fertilized cell is called a zygote, and it is diploid.'],
     '**A zygote, with 46 chromosomes.** Two haploid gametes make one diploid zygote.',
     'N + N = 2N.')

# ================================================================== TEST 3
T3 = Unit()
COMP = {'A': 'T', 'T': 'A', 'C': 'G', 'G': 'C'}
RNA = {'A': 'U', 'T': 'A', 'C': 'G', 'G': 'C'}
def comp(s): return ''.join(COMP[b] for b in s)
def rna_of(s): return ''.join(RNA[b] for b in s)
assert comp('GGACTAAT') == 'CCTGATTA'          # the guide's own item, worked on a card only

T3.card('Nucleotide',
        "**A phosphate group, a five-carbon sugar and a nitrogenous base.**\n"
        "• In DNA the sugar is deoxyribose; in RNA it is ribose\n• Nucleotides are the monomers of nucleic acids",
        'Phosphate, sugar, base: PSB.')
T3.card('DNA vs RNA',
        "**DNA is double-stranded with deoxyribose and thymine; RNA is single-stranded with ribose and uracil.**",
        'RNA: Ribose, Uracil, single.',
        chart('Four differences', ['', 'DNA', 'RNA'],
              [['Strands', 'Two (double helix)', 'One'], ['Sugar', 'Deoxyribose', 'Ribose'],
               ['Bases', 'Adenine, thymine, cytosine, guanine', 'Adenine, uracil, cytosine, guanine'],
               ['Job', 'Stores the genetic code', 'Carries the code to make proteins']]))
T3.card('Base-pairing rules',
        "**In DNA, adenine pairs with thymine and cytosine with guanine. When RNA pairs with DNA, adenine pairs with uracil.**\n"
        "• Worked example: DNA strand GGACTAAT pairs with CCTGATTA",
        'Apples in Trees, Cars in Garages.')
T3.card("Chargaff's rule",
        "**In double-stranded DNA, %A = %T and %C = %G.**\n"
        "• So if a sample is 30% A, it is 30% T, and the other 40% splits into 20% C and 20% G",
        'Partners come in equal amounts.')
T3.card('The DNA polymer',
        "**Two sugar-phosphate backbones on the outside, with paired bases as the rungs inside, twisted into a double helix.**\n"
        "• The two strands run in opposite directions (antiparallel)",
        'A twisted ladder: rails of sugar and phosphate, rungs of bases.')
T3.card('Covalent and hydrogen bonds',
        "**Strong covalent bonds hold each backbone together; weak hydrogen bonds hold the base pairs together across the middle.**\n"
        "• The weak middle is why the strands can unzip for replication",
        'Strong rails, weak rungs.')
T3.card('Chromatin, chromosome, chromatid',
        "**Chromatin is loose DNA wrapped on proteins; a chromosome is chromatin coiled tightly; a chromatid is one of the two copies of a duplicated chromosome.**",
        'Spaghetti, then a coiled rope, then one of two twin ropes.')
T3.card('Nucleosome, gene, chromosome',
        "**A nucleosome is DNA wound around histone proteins; a gene is a section of DNA that codes for a protein; a chromosome is one long DNA molecule holding many genes.**",
        'Bead, sentence, book.')
T3.card('Why and where replication happens',
        "**DNA is copied so each new cell gets a full set; in eukaryotes it happens in the nucleus during S phase, while the DNA is loose chromatin.**",
        'Copy before you divide.')
T3.card('Replication enzymes',
        "**Helicase unzips the strands; DNA polymerase adds matching nucleotides and proofreads; ligase joins the pieces into one strand.**\n"
        "• DNA polymerase is the enzyme that adds free nucleotides",
        'Unzip, build, glue.')
T3.card('The replication process',
        "**Each old strand is the template; copying starts at many origins of replication and ends when the copying forks meet.**\n"
        "• The final product is two identical DNA molecules\n• Each has one old strand and one new strand: semi-conservative replication",
        'Half old, half new.')
T3.card('Repairing mistakes',
        "**DNA polymerase proofreads as it builds; a mistake it misses can be cut out by a repair enzyme, filled back in by DNA polymerase and sealed by ligase.**\n"
        "• Check with your notes which three enzymes your class named",
        'Cut, refill, seal.', frm='added')
T3.card('mRNA and genes',
        "**Genes are segments of DNA that direct making proteins; messenger RNA (mRNA) is the single-stranded copy that carries a gene's code to the ribosome.**",
        'mRNA = the messenger.', frm='added')
T3.card('Gregor Mendel',
        "**A 19th-century monk who bred pea plants and discovered the basic laws of heredity; he is called the father of genetics.**",
        'Peas, patterns, laws.', frm='added')
T3.card("Mendel's three laws",
        "**Dominance: one allele can hide another. Segregation: each parent passes on only one allele per gene. Independent assortment: genes for different traits are inherited separately.**",
        'Hide, split, shuffle.')
T3.card('P, F1 and F2 generations',
        "**P is the parent generation; F1 is their offspring; F2 comes from crossing two F1s.**\n"
        "• True-breeding TT × tt gives an F1 that is all Tt (tall)\n• F1 × F1 gives an F2 that is 3 tall : 1 short",
        'P, then first and second filial (offspring) generations.', frm='added',
        graph=chart('A classic cross', ['Generation', 'Genotypes', 'Looks'],
                    [['P', 'TT × tt', 'Tall × short'], ['F1', 'All Tt', 'All tall'], ['F2', '1 TT : 2 Tt : 1 tt', '3 tall : 1 short']]))
T3.card('Monohybrid example: Tt × tt',
        "**Half Tt and half tt: 50% tall and 50% short.**",
        'A heterozygote crossed with a recessive always gives 1 : 1.',
        tsq(['t', 't'], ['T', 't'], square('Tt', 'tt'), title='Tt × tt'))
assert sorted(flat(square('Tt', 'tt'))) == ['Tt', 'Tt', 'tt', 'tt']
T3.card('Incomplete dominance and codominance',
        "**Incomplete dominance: the heterozygote is a blend (BW is gray). Codominance: both traits show fully (BW has black and white patches).**\n"
        "• BW × WW gives 50% BW and 50% WW either way; only the look of BW differs",
        'Blend vs both.',
        chart('BW × WW', ['Genotype', 'Incomplete dominance', 'Codominance'],
              [['BW (50%)', 'Gray', 'Black and white patches'], ['WW (50%)', 'White', 'White']]))
T3.card('Sex-linked traits',
        "**Traits carried on the X chromosome; a recessive one shows far more often in males, who have only one X.**\n"
        "• Examples: color blindness, hemophilia, muscular dystrophy\n"
        "• Worked example: a carrier woman (XᴰXᵈ) × an affected man (XᵈY) gives 50% of daughters affected and 50% carriers, and 50% of sons affected",
        'One X, no backup.')
T3.card("Four exceptions to Mendel's principles",
        "**Phenotype can be affected by the environment; not all genes show a dominant-recessive pattern; some genes have multiple alleles; many traits are controlled by many genes (polygenic).**",
        'Environment, blending, many alleles, many genes.')
T3.card('Hybrid and true-breeding',
        "**A hybrid has two different alleles (heterozygous); a true-breeding organism has two identical alleles and always passes on the same trait.**",
        'Hybrid = mixed. True-breeding = pure.')
T3.card('Genetics vocabulary',
        "**The words for genes and how they show.**",
        'Geno = genes; pheno = shows.',
        chart('Terms', ['Term', 'Meaning'],
              [['Gene', 'Section of DNA for one trait'], ['Allele', 'One version of a gene'],
               ['Trait', 'A feature, such as seed color'], ['Genotype', 'The allele pair, such as Rr'],
               ['Phenotype', 'The look, such as round seeds'], ['Homozygous', 'Two identical alleles (RR, rr)'],
               ['Heterozygous', 'Two different alleles (Rr)'], ['Dominant', 'Shows with one copy'],
               ['Recessive', 'Shows only with two copies']]))
T3.card('Probability in crosses',
        "**Each box of a 4-box Punnett square is a 25% chance for each offspring; for separate events, multiply the chances.**\n"
        "• Two Tt parents: each child has a 1/4 chance of tt, whatever their siblings got",
        'And = multiply.')
T3.card('Two tall parents, one short child',
        "**Both parents must be heterozygous (Tt), each passing on a hidden recessive t.**\n"
        "• TT and Tt look the same: same phenotype, different genotype",
        'The short allele was hiding.')

# ---- questions
T3.q(1, 'Which three parts make up one DNA nucleotide?',
     ['A phosphate group, deoxyribose sugar and a nitrogenous base', 'A phosphate group, a ribose sugar and the base uracil',
      'An amino group, a carboxyl group and an R group', 'Glycerol and three fatty acids'],
     'A phosphate group, deoxyribose sugar and a nitrogenous base',
     'D in DNA stands for the sugar.',
     ['A nucleotide has a phosphate, a sugar and a base.',
      'DNA\'s sugar is deoxyribose; ribose and uracil belong to RNA.',
      'The amino-acid and fat parts belong to other macromolecules.'],
     '**A phosphate group, deoxyribose sugar and a nitrogenous base.** Ribose and uracil would make an RNA nucleotide.',
     'Phosphate, sugar, base.')

_s = 'GACTTCAG'
_c = comp(_s); assert _c == 'CTGAAGTC'
_rnaslip = _c.replace('T', 'U')
_wrongpair = ''.join({'A': 'G', 'G': 'A', 'C': 'T', 'T': 'C'}[b] for b in _s)
distinct(_c, _rnaslip, _s, _wrongpair)
T3.q(2, 'One strand of DNA reads %s. Which sequence is its complementary DNA strand, base for base?' % _s,
     [_c, _rnaslip, _s, _wrongpair], _c,
     'A pairs with T, and C pairs with G.',
     ['Pair each base in turn: G with C, A with T, C with G, T with A.',
      'Going along %s gives %s.' % (_s, _c),
      'DNA uses T, never U, so the partner strand has T.'],
     '**%s.** %s uses RNA\'s uracil, and %s pairs A with G, which DNA never does.' % (_c, _rnaslip, _wrongpair),
     'A–T, C–G, every time.')

_C = 31
_G = _C; _A = (100 - _C - _G) // 2
assert _A + _A + _C + _G == 100 and _A == 19
distinct(_A, _C, 100 - _C, 100 - _C - _G)
T3.q(2, 'A sample of double-stranded DNA is %d%% cytosine. What percent is adenine?' % _C,
     [P(_A), P(_C), P(100 - _C), P(100 - _C - _G)], P(_A),
     'C matches G. A and T share what is left.',
     ['By Chargaff\'s rule, G = C = %d%%.' % _C,
      'C and G together are %d%%.' % (_C + _G),
      'That leaves %d%% for A and T.' % (100 - _C - _G),
      'A and T are equal, so A = %d%%.' % _A],
     '**%s.** C + G = %d%%, leaving %d%% to split equally between A and T. %d%% forgets to split it.' % (P(_A), _C + _G, 100 - _C - _G, 100 - _C - _G),
     'Pair, subtract, halve.')

_t = 'CATTAGC'
_r = rna_of(_t); assert _r == 'GUAAUCG'
_tslip = comp(_t)
_copy = _t.replace('T', 'U')
_rev = _r[::-1]
distinct(_r, _tslip, _copy, _rev)
T3.q(2, 'An RNA strand is built to pair with the DNA strand %s. What is its sequence?' % _t,
     [_r, _tslip, _copy, _rev], _r,
     'Pair as usual, but RNA has no thymine.',
     ['Pair each DNA base: C with G, A with U, T with A, G with C.',
      'In RNA, uracil takes thymine\'s place, so A pairs with U.',
      'Going along %s gives %s.' % (_t, _r)],
     '**%s.** %s is the DNA partner with T, %s copies the strand instead of pairing it, and %s is written backward.' % (_r, _tslip, _copy, _rev),
     'RNA swaps T for U.')

T3.q(1, 'Where are the hydrogen bonds in a DNA double helix?',
     ['Between the paired bases across the two strands', 'Between sugars and phosphates along each backbone',
      'Between each sugar and its own base', 'Between phosphate groups on opposite strands'],
     'Between the paired bases across the two strands',
     'Which bonds have to be weak enough to unzip?',
     ['The backbones are held together by strong covalent bonds.',
      'The two strands are held together by base pairs in the middle.',
      'Those base-pair bonds are weak hydrogen bonds, so the strands can separate.'],
     '**Between the paired bases across the two strands.** Weak rungs, strong rails.',
     'Hydrogen bonds = the rungs.')

T3.q(3, 'A drug stops helicase from working. Which step of DNA replication fails first?',
     ['The strands cannot unzip, so no template is exposed', 'New nucleotides cannot be added to the growing strand',
      'The short pieces cannot be joined together', 'The finished molecules cannot leave the nucleus'],
     'The strands cannot unzip, so no template is exposed',
     'What is helicase\'s job, and when does it happen?',
     ['Helicase breaks the hydrogen bonds to unzip the double helix.',
      'That is the very first step of replication.',
      'Without it, the bases stay paired and DNA polymerase has no template to read.'],
     '**The strands cannot unzip, so no template is exposed.** Adding nucleotides is DNA polymerase\'s job; joining pieces is ligase\'s.',
     'Helicase unzips; polymerase builds; ligase glues.')

T3.q(2, 'After one round of DNA replication, which describes each of the two new DNA molecules?',
     ['One original strand paired with one new strand', 'Two original strands, with the new strands in a separate molecule',
      'Two new strands, with the original molecule unchanged', 'Pieces of old and new DNA mixed along each strand'],
     'One original strand paired with one new strand',
     'Each old strand serves as a template.',
     ['The double helix unzips into two strands.',
      'Each old strand gets a new partner built on it.',
      'So each new molecule keeps one old strand: this is semi-conservative replication.'],
     '**One original strand paired with one new strand.** Semi-conservative means half is conserved.',
     'Half old, half new.')

T3.q(3, 'During replication, a wrong base is added and slips past proofreading. Which sequence of events can repair it?',
     ['A repair enzyme cuts out the wrong section, DNA polymerase fills the gap, and ligase seals it',
      'Helicase unzips that section again, and the wrong base simply falls off by itself',
      'Ligase removes the wrong base, then helicase adds the correct base in its place',
      'The cell copies the mistake into RNA, which replaces the DNA'],
     'A repair enzyme cuts out the wrong section, DNA polymerase fills the gap, and ligase seals it',
     'Cut, refill, seal. Which enzyme can add nucleotides?',
     ['First the damaged section has to be removed.',
      'Only DNA polymerase can add the correct nucleotides back.',
      'Ligase then seals the new piece into the backbone.'],
     '**A repair enzyme cuts out the wrong section, DNA polymerase fills the gap, and ligase seals it.** Mistakes do not fall off by themselves.',
     'Cut, refill, seal.', frm='added')

T3.q(1, 'Which describes a chromatid?',
     ['One of the two identical copies of a duplicated chromosome, joined at the centromere',
      'Loose DNA wrapped around proteins that fills the nucleus between divisions',
      'A section of DNA that codes for one protein',
      'A pair of matching chromosomes, one from each parent'],
     'One of the two identical copies of a duplicated chromosome, joined at the centromere',
     'Think of the X shape of a copied chromosome.',
     ['Loose DNA is chromatin; a section that codes for a protein is a gene.',
      'A matching pair from each parent is a homologous pair.',
      'After S phase each chromosome is two identical chromatids joined at the centromere.'],
     '**One of the two identical copies of a duplicated chromosome, joined at the centromere.** Each arm of the X is a sister chromatid.',
     'Two chromatids make one copied chromosome.')

T3.q(1, "Which of Mendel's laws says that each parent passes on only one of its two alleles for a gene?",
     ['The law of segregation', 'The law of dominance', 'The law of independent assortment', 'The cell theory'],
     'The law of segregation',
     'The two alleles separate, or segregate.',
     ['Dominance is about one allele hiding another.',
      'Independent assortment is about different genes being inherited separately.',
      'Segregation is about the two alleles of ONE gene separating into different gametes.'],
     '**The law of segregation.** Each gamete gets one allele of each gene.',
     'Segregate = separate.')

_hs = square('Bb', 'bb')
_white = pct(sum(1 for c in flat(_hs) if c == 'bb'), 4); assert _white == 50
distinct(_white, 25, 75, 0)
T3.q(2, 'In hamsters, black fur (B) is dominant over white fur (b). A Bb hamster is crossed with a bb hamster. What percentage of the offspring are expected to have white fur?',
     [P(_white), '25%', '75%', '0%'], P(_white),
     'Fill in the square, then count the bb boxes.',
     ['The Bb parent passes on B or b; the bb parent passes on b only.',
      'The four boxes are Bb, Bb, bb, bb.',
      'Only bb is white: 2 of 4 boxes.',
      '2 of 4 is 50%.'],
     '**%s.** Bb × bb gives 2 Bb (black) and 2 bb (white). 25%% is what Bb × Bb would give.' % P(_white),
     'Heterozygous × recessive gives 1 : 1.',
     graph=blank(['b', 'b'], ['B', 'b'], title='Punnett square: Bb × bb'))

_f2 = square('Pp', 'Pp')
_pur = sum(1 for c in flat(_f2) if 'P' in c); assert (_pur, 4 - _pur) == (3, 1)
T3.q(2, 'A true-breeding purple-flowered pea plant (PP) is crossed with a true-breeding white one (pp), and all the F1 plants are purple. If two F1 plants are crossed, what ratio of flower colors is expected in the F2?',
     ['3 purple : 1 white', 'All purple', '1 purple : 1 white', '1 purple : 2 light purple : 1 white'],
     '3 purple : 1 white',
     'What genotype are the F1 plants?',
     ['PP × pp gives an F1 that is all Pp.',
      'Crossing two F1s is Pp × Pp: PP, Pp, Pp, pp.',
      'Every box with a P is purple: 3 of 4.',
      'So the F2 is 3 purple : 1 white.'],
     '**3 purple : 1 white.** The white allele hid in the F1 and reappears in a quarter of the F2. "Light purple" would need incomplete dominance.',
     'P → F1 all dominant → F2 3 : 1.',
     graph=blank(['P', 'p'], ['P', 'p'], title='Punnett square: F1 × F1 (Pp × Pp)'))

T3.q(3, 'Two tall pea plants are crossed, and one of their offspring is short. Tall (T) is dominant. What must be true of the parents?',
     ['Both are Tt, and each passed on a t', 'Both are TT, and the short plant is a mutation',
      'One is TT and one is tt', 'At least one parent must actually be short'],
     'Both are Tt, and each passed on a t',
     'A short plant must be tt. Where did each t come from?',
     ['Short is recessive, so the short offspring is tt.',
      'It got one t from each parent.',
      'The parents are tall, so each also has a T.',
      'So both parents are Tt.'],
     '**Both are Tt, and each passed on a t.** TT parents could never pass on a t, and a tt parent would be short.',
     'A recessive child means both parents carry it.')

_fish = [pair(a, b) for a in 'RY' for b in 'YY']
_or = pct(sum(1 for g in _fish if g == 'RY'), 4); assert _or == 50
distinct(_or, 25, 100, 0)
T3.q(2, 'In a kind of aquarium fish, color shows incomplete dominance: RR fish are red, YY fish are yellow, and RY fish are orange. An orange fish is crossed with a yellow fish. What percentage of the offspring are expected to be orange?',
     [P(_or), '25%', '100%', '0%'], P(_or),
     'Orange is RY. Fill in RY × YY.',
     ['The orange parent is RY; the yellow parent is YY.',
      'The four boxes are RY, RY, YY, YY.',
      'RY is orange: 2 of 4 boxes, which is 50%.'],
     '**%s.** RY × YY gives half RY (orange) and half YY (yellow).' % P(_or),
     'In incomplete dominance, every genotype has its own look.',
     graph=blank(['Y', 'Y'], ['R', 'Y'], title='Punnett square: RY × YY'))

T3.q(2, 'A black rooster and a white hen have chicks whose feathers are speckled with separate black and white feathers. What pattern of inheritance is this?',
     ['Codominance', 'Incomplete dominance', 'Complete dominance', 'Polygenic inheritance'], 'Codominance',
     'Is it a blend, or do both colors show?',
     ['A blend, such as gray, would be incomplete dominance.',
      'Here both black and white show, each in its own feathers.',
      'Both alleles fully expressed is codominance.'],
     '**Codominance.** Both traits show side by side. Gray chicks would have meant incomplete dominance.',
     'Blend = incomplete. Both = codominant.')

SUP = {'D': 'ᴰ', 'd': 'ᵈ'}
def xg(a): return 'Y' if a == 'Y' else 'X' + SUP[a]
_mom, _dad = ['D', 'd'], ['D', 'Y']
_boxes = [(m, f) for m in _mom for f in _dad]
_sons = [b for b in _boxes if b[1] == 'Y']
_sons_aff = pct(sum(1 for m, f in _sons if m == 'd'), len(_sons)); assert _sons_aff == 50
_daus = [b for b in _boxes if b[1] != 'Y']
assert all(any(x == 'D' for x in b) for b in _daus)      # no affected daughters
distinct(_sons_aff, 25, 100, 0)
T3.q(3, 'Muscular dystrophy is caused by a recessive allele (d) on the X chromosome. A woman who is a carrier (XᴰXᵈ) and a man without the disease (XᴰY) have a son. What is the chance that he has muscular dystrophy?',
     [P(_sons_aff), '25%', '100%', '0%'], P(_sons_aff),
     'A son gets his only X from his mother.',
     ['The father gives every son his Y, not his X.',
      'So a son\'s X comes from his mother: Xᴰ or Xᵈ, half the time each.',
      'A son with Xᵈ has the disease, because he has no second X to hide it.',
      'So the chance is 50%.'],
     '**%s.** Of the two son boxes, XᴰY and XᵈY, one is affected. 25%% is the chance for ANY child; no daughter here is affected.' % P(_sons_aff),
     'Sons: ask only what Mom can give.',
     graph=blank([xg('D'), 'Y'], [xg('D'), xg('d')], title='Punnett square: XᴰXᵈ × XᴰY'))

T3.q(2, 'Why do recessive X-linked traits show up more often in males than in females?',
     ['A male has only one X, so a single recessive allele shows', 'The Y chromosome carries the dominant allele',
      'Females have no X-linked genes', 'Males receive two X chromosomes from their mother'],
     'A male has only one X, so a single recessive allele shows',
     'Count the X chromosomes in XY.',
     ['A female (XX) needs the recessive allele on both X chromosomes.',
      'A male (XY) has only one X and no matching allele on the Y.',
      'So one recessive allele is enough for him to show the trait.'],
     '**A male has only one X, so a single recessive allele shows.** There is no second X to hide it.',
     'One X, no backup.')

T3.q(1, 'Human ABO blood type is controlled by three alleles: Iᴬ, Iᴮ and i. Which exception to Mendel\'s simple pattern does this show?',
     ['Multiple alleles', 'Polygenic inheritance', 'Sex-linked inheritance', 'Environmental effects'], 'Multiple alleles',
     'Count the versions of the gene.',
     ['Mendel\'s peas had two alleles per gene.',
      'The blood-type gene has three alleles, though each person carries only two.',
      'More than two alleles for one gene is called multiple alleles.'],
     '**Multiple alleles.** One gene, three versions. Polygenic means many GENES, not many alleles.',
     'Many alleles ≠ many genes.')

T3.q(3, 'Himalayan rabbits have the same fur-color genes all over, but their ears, nose and paws grow dark fur because those parts are colder. Which exception to Mendel\'s principles does this show?',
     ['The environment can affect the phenotype', 'Some genes have multiple alleles',
      'Many traits are controlled by several genes', 'The heterozygote shows a blend'],
     'The environment can affect the phenotype',
     'The genes are the same everywhere. What differs?',
     ['Every part of the rabbit has the same genotype.',
      'Only the temperature differs between the body and the ears.',
      'So the environment changes how the genes show.'],
     '**The environment can affect the phenotype.** Same genotype, different look, because of temperature.',
     'Genes load the dice; the environment can roll them.')

T3.q(1, 'Which of these describes a phenotype?',
     ['Round seeds', 'Two R alleles', 'One R and one r allele', 'Two r alleles'], 'Round seeds',
     'Phenotype is what you can see.',
     ['Two R alleles, one of each, or two r alleles are allele pairs: genotypes.',
      'Round seeds is how the plant looks.',
      'So round seeds is the phenotype.'],
     '**Round seeds.** Allele pairs (RR, Rr, rr) are genotypes; the look is the phenotype.',
     'Pheno- sounds like "show".')

_one = Fraction(1, 4); _both = _one * _one; assert _both == Fraction(1, 16)
_pb = float(_both * 100); assert _pb == 6.25
distinct(_pb, 25, 50, 12.5)
T3.q(3, 'Free earlobes (E) are dominant over attached earlobes (e). Two Ee parents have two children. What is the probability that BOTH children have attached earlobes?',
     [P(_pb), '25%', '50%', '12.5%'], P(_pb),
     'Find the chance for one child, then multiply for two.',
     ['Ee × Ee gives ee in 1 of 4 boxes, a 1/4 chance for each child.',
      'Each child is a separate event.',
      'For both: 1/4 × 1/4 = 1/16.',
      '1/16 = 6.25%.'],
     '**%s.** Multiply separate chances: 1/4 × 1/4 = 1/16. 25%% is one child; 50%% adds the chances; 12.5%% doubles one-sixteenth.' % P(_pb),
     'Both = multiply.')

# ================================================================== TEST 4
T4 = Unit()
T4.card('How this test works',
        "**Twenty questions from all seven units, mixed, the way the real Pre-Comp will be.**\n"
        "• Before you answer, name the unit the question comes from\n• Then name the idea it is testing",
        'Name it, then solve it.', frm='added')
T4.card('Cross-unit link: gene to enzyme',
        "**A gene in DNA holds the amino-acid order; mRNA carries it to a ribosome; the chain folds into an enzyme whose shape fits its substrate.**\n"
        "• Units 2 and 6 meet here",
        'DNA → mRNA → protein → shape → job.', frm='added')
T4.card('Cross-unit link: replication and division',
        "**DNA is copied in S phase so that mitosis can hand each daughter cell a complete set.**\n• Units 4 and 6 meet here",
        'Copy, then split.', frm='added')
T4.card("Cross-unit link: meiosis explains Mendel",
        "**Homologous pairs separating in anaphase I is the law of segregation; pairs lining up randomly in metaphase I is independent assortment.**\n"
        "• Units 5 and 7 meet here",
        "Mendel saw the results; meiosis is the cause.", frm='added')
T4.card('Cross-unit link: organelles at work',
        "**Mitochondria break down glucose for energy; ribosomes build enzymes; lysosomes use enzymes to digest.**\n• Units 2 and 3 meet here",
        'Fuel, factories, recycling.', frm='added')
T4.card('Three kinds of microscope',
        "**Compound light: living cells. Scanning electron: 3-D surfaces. Transmission electron: inside of thin slices.**\n"
        "• Earlier units only compared light and electron microscopes; check your notes for the three your class named",
        'Alive, surface, slice.', frm='added')
T4.card('Free and bound ribosomes',
        "**Free ribosomes make proteins used in the cytoplasm; bound ribosomes on rough ER make proteins to ship out.**",
        'Free stays; bound ships.')
T4.card('P, F1, F2 in numbers',
        "**An F1 × F1 cross gives a 3 : 1 look ratio, so 3/4 of the F2 show the dominant trait and 1/4 the recessive.**\n"
        "• Of 400 F2 plants, expect about 300 dominant and 100 recessive",
        'Quarter recessive.', frm='added')
T4.card('Statistics check',
        "**Sort the data first, then find the middle for the median; count repeats for the mode.**",
        'Sort before you find the middle.')
T4.card('Pre-Comp tips',
        "**Read every option before choosing, sketch a Punnett square on scrap paper, and check counts against 2N and N.**",
        'Sketch, count, check.', frm='added')

_d = [9, 12, 9, 15, 11, 9, 13]
_sd = sorted(_d); _med = _sd[len(_d) // 2]; assert _med == 11
_mode = max(set(_d), key=_d.count); assert _mode == 9
_unsorted_mid = _d[len(_d) // 2]; assert _unsorted_mid == 15
_mn = round(sum(_d) / len(_d), 1); assert _mn == 11.1
distinct(_med, _mode, _unsorted_mid, _mn)
T4.q(2, 'Seven trays of radish seeds sprouted 9, 12, 9, 15, 11, 9 and 13 seeds, as in the table. What is the median?',
     [str(_med), str(_mode), str(_unsorted_mid), str(_mn)], str(_med),
     'Put the numbers in order first.',
     ['Sort the counts: %s.' % ', '.join(map(str, _sd)),
      'There are 7 values, so the middle one is the 4th.',
      'The 4th value is %d.' % _med],
     '**%d.** Sorted, the middle value is %d. %d is the mode, %d is the middle of the UNSORTED list, and %s is the mean.' % (_med, _med, _mode, _unsorted_mid, _mn),
     'Sort, then find the middle.',
     graph=chart('Seeds sprouted per tray', ['Tray'] + [str(i + 1) for i in range(7)], [['Seeds'] + list(map(str, _d))]))

_bars = [('A', 18), ('B', 26), ('C', 21), ('None', 12)]
assert max(_bars, key=lambda b: b[1])[0] == 'B' and min(_bars, key=lambda b: b[1])[0] == 'None'
T4.q(2, 'The bar graph shows the mean height of pepper plants given plant food A, B, C or none. Which conclusion does it support?',
     ['Plants given food B grew tallest on average', 'Plants given no food grew tallest on average',
      'Food A and food C gave the same mean height', 'Every plant given food B was taller than every plant given food A'],
     'Plants given food B grew tallest on average',
     'Compare the bar heights, and remember they are averages.',
     ['The tallest bar is B, at about 26 cm.',
      'The no-food bar is the shortest.',
      'A and C differ, at about 18 and 21 cm.',
      'A mean says nothing about every single plant.'],
     '**Plants given food B grew tallest on average.** Bars of means compare groups, not individual plants.',
     'A bar graph of means compares averages.',
     graph=bars('Plant food', 'Mean height (cm)', _bars, 30, 5))

T4.q(3, 'Students test whether salt slows seed sprouting. They put the salty dishes on a warm windowsill and the plain-water dishes in a cool closet. Why can they not trust their result?',
     ['Temperature changed along with salt, so a difference cannot be pinned on salt',
      'They had no control group, because every dish was given salt',
      'Counting sprouted seeds gives only qualitative data',
      'Salt cannot affect seeds at all, so there was nothing to measure'],
     'Temperature changed along with salt, so a difference cannot be pinned on salt',
     'How many things differ between the two sets of dishes?',
     ['The independent variable is salt.',
      'But the dishes also differ in temperature.',
      'Temperature should have been a controlled variable.',
      'With two changes at once, any difference could come from either.'],
     '**Temperature changed along with salt, so a difference cannot be pinned on salt.** The plain-water dishes are a control group; the problem is an uncontrolled variable.',
     'Change one thing at a time.')

T4.q(2, 'Which class of macromolecule do cells break down in cellular respiration to release energy?',
     ['Carbohydrates', 'Nucleic acids', 'Phospholipids', 'Steroids'], 'Carbohydrates',
     'Think of glucose.',
     ['Cellular respiration releases energy in the mitochondria.',
      'Its main fuel is glucose.',
      'Glucose is a carbohydrate.'],
     '**Carbohydrates.** Glucose is the fuel; nucleic acids store information and phospholipids build membranes.',
     'Glucose in, energy out.')

T4.q(3, "An enzyme's shape, and so its job, depends on its exact order of amino acids. Where is that order stored?",
     ['In a gene in the cell\'s DNA', 'In the enzyme\'s substrate', 'In the cell membrane', 'In the enzyme\'s active site'],
     'In a gene in the cell\'s DNA',
     'Which molecule holds the instructions for proteins?',
     ['An enzyme is a protein made of amino acids.',
      'The order of amino acids is coded in a gene.',
      'mRNA carries the gene\'s code to a ribosome, which builds the chain.'],
     '**In a gene in the cell\'s DNA.** The active site is the RESULT of that order, not where it is stored.',
     'DNA → mRNA → protein.')

T4.q(2, 'An enzyme from the small intestine works best at pH 8. It is placed in a solution at pH 2. What happens?',
     ['It denatures, its active site changes shape, and its activity drops', 'It works faster, because acid speeds up reactions',
      'It is unaffected, because pH only affects stomach enzymes', 'It turns into a different enzyme that works at pH 2'],
     'It denatures, its active site changes shape, and its activity drops',
     'pH 2 is far outside this enzyme\'s range.',
     ['Each enzyme has its own optimal pH, here about 8.',
      'pH 2 is far more acidic than its range.',
      'The enzyme denatures: its shape changes, so the substrate no longer fits.'],
     '**It denatures, its active site changes shape, and its activity drops.** Acid helps stomach enzymes only because they are built for it.',
     'Out of range = out of shape.')

T4.q(2, 'To see the folded inner membrane inside a mitochondrion in a very thin slice of tissue, which microscope should you use?',
     ['A transmission electron microscope', 'A scanning electron microscope', 'A compound light microscope', 'A hand lens'],
     'A transmission electron microscope',
     'You need to see INSIDE something tiny, through a slice.',
     ['A light microscope cannot magnify enough to show membranes inside a mitochondrion.',
      'A scanning electron microscope shows only surfaces.',
      'A transmission electron microscope sends electrons through a thin slice, showing the inside.'],
     '**A transmission electron microscope.** Through a slice, at very high magnification.',
     'Transmission = through.', frm='added')

T4.q(2, 'Which microscope would you use to watch a living amoeba change shape as it moves?',
     ['A compound light microscope', 'A transmission electron microscope', 'A scanning electron microscope', 'An electron microscope of any kind'],
     'A compound light microscope',
     'Which microscope works on living things?',
     ['Electron microscopes need specimens that are dead and specially prepared.',
      'An amoeba is large enough to see with light.',
      'Only a light microscope lets you watch it alive.'],
     '**A compound light microscope.** It is the only one of these that shows living cells moving.',
     'Alive = light.', frm='added')

T4.q(1, 'Which organelle holds digestive enzymes that break down worn-out cell parts?',
     ['Lysosome', 'Vacuole', 'Vesicle', 'Golgi apparatus'], 'Lysosome',
     'Lysis means breaking down.',
     ['A vesicle carries; a vacuole stores.',
      'The Golgi packages proteins.',
      'A lysosome is a sac of digestive enzymes.'],
     '**Lysosome.** It is the cell\'s recycling center.',
     'Carry, store, digest.')

T4.q(1, 'In an animal cell, which structure organizes the spindle fibers that pull chromosomes apart?',
     ['The centrosome', 'The nucleolus', 'The smooth ER', 'The cell membrane'], 'The centrosome',
     'Look for the structure at each pole during mitosis.',
     ['Spindle fibers grow out from each end of the cell.',
      'In animal cells they are organized by centrosomes, which hold centrioles.',
      'The nucleolus makes ribosomes; the smooth ER makes lipids.'],
     '**The centrosome.** It anchors the spindle at each pole.',
     'Centrosomes at the poles.')

T4.q(2, 'Why must DNA replication be finished in S phase before mitosis begins?',
     ['So each daughter cell receives a complete copy of every chromosome', 'So the cell can stop dividing for good and enter G0',
      'So each daughter cell receives only half of the chromosomes', 'So crossing over can happen in prophase'],
     'So each daughter cell receives a complete copy of every chromosome',
     'What does mitosis hand to each new cell?',
     ['Mitosis makes two cells identical to the parent.',
      'Each needs a full set of chromosomes.',
      'So every chromosome must be copied first, in S phase.'],
     '**So each daughter cell receives a complete copy of every chromosome.** Halving is meiosis; crossing over is meiosis too.',
     'Copy, then split.')

_2n = 20
_tet = _2n // 2
distinct(_tet, _2n, 2 * _2n, 4)
T4.q(3, 'A corn cell has 2N = %d chromosomes. How many tetrads form in prophase I of meiosis?' % _2n,
     [str(_tet), str(_2n), str(2 * _2n), '4'], str(_tet),
     'A tetrad is one homologous PAIR.',
     ['A tetrad is a homologous pair lined up together: 4 chromatids.',
      '%d chromosomes make %d homologous pairs.' % (_2n, _tet),
      'So there are %d tetrads.' % _tet],
     '**%d.** One tetrad per homologous pair. %d counts chromosomes, %d counts chromatids, and 4 is the chromatids in ONE tetrad.' % (_tet, _2n, 2 * _2n),
     'Tetrads = pairs = 2N ÷ 2.',
     graph=chart('Corn, 2N = %d' % _2n, ['Count', 'Number'],
                 [['Chromosomes', str(_2n)], ['Homologous pairs', '?'], ['Tetrads in prophase I', '?']]))

T4.q(2, "Mendel's law of segregation is explained by what happens in which stage of meiosis?",
     ['Anaphase I, when homologous chromosomes separate', 'Anaphase II, when sister chromatids separate',
      'Prophase I, when crossing over happens', 'Metaphase II, when chromosomes line up single file'],
     'Anaphase I, when homologous chromosomes separate',
     'The two alleles of a gene sit on two homologous chromosomes.',
     ['A gene\'s two alleles are on the two chromosomes of a homologous pair.',
      'Segregation means those two alleles end up in different gametes.',
      'That happens when the homologous pair is pulled apart, in anaphase I.'],
     '**Anaphase I, when homologous chromosomes separate.** Sister chromatids carry the SAME allele, so anaphase II does not separate alleles.',
     'Meiosis is the cause; Mendel saw the effect.')

_n = 480
_short = Fraction(1, 4) * _n; assert _short == 120
distinct(int(_short), 360, 240, 0)
T4.q(3, 'Two F1 pea plants, both Tt (tall is dominant), are crossed, and %d F2 seeds are grown. About how many short plants are expected?' % _n,
     ['%d' % _short, '360', '240', '0'], '%d' % _short,
     'What fraction of a Tt × Tt square is tt?',
     ['Tt × Tt gives TT, Tt, Tt and tt.',
      'Only tt is short: 1/4.',
      '1/4 of %d is %d.' % (_n, _short)],
     '**%d.** A quarter of the F2 is tt. 360 is the TALL count, and 240 would be a 1 : 1 cross.' % _short,
     'F2: 3/4 dominant, 1/4 recessive.')

T4.q(1, 'A plant always produces offspring with its own trait when it pollinates itself, generation after generation. What is it called?',
     ['True-breeding', 'A hybrid', 'Heterozygous', 'Codominant'], 'True-breeding',
     'Which plant has no hidden allele to pass on?',
     ['A hybrid or heterozygous plant has two different alleles, so its offspring can vary.',
      'A plant with two identical alleles can pass on only that allele.',
      'So it always breeds true.'],
     '**True-breeding.** It is homozygous, so every offspring gets the same allele.',
     'True-breeding = homozygous.')

T4.q(1, 'What serves as the template when DNA is replicated?',
     ['Each of the two original DNA strands', 'An mRNA copy of the gene', 'A strand made by the nucleolus', 'The proteins wrapped around the DNA'],
     'Each of the two original DNA strands',
     'The new strands are built to pair with something.',
     ['Helicase unzips the double helix.',
      'Each old strand is now exposed.',
      'DNA polymerase builds a new strand to pair with each old one.'],
     '**Each of the two original DNA strands.** That is why each new molecule is half old and half new.',
     'Old strands are the templates.')

T4.q(1, 'Which single-stranded molecule carries a gene\'s code from the nucleus to a ribosome, and contains uracil?',
     ['Messenger RNA (mRNA)', 'DNA', 'A histone protein', 'A nucleosome'], 'Messenger RNA (mRNA)',
     'Single-stranded and uracil point to one kind of nucleic acid.',
     ['DNA is double-stranded and has thymine.',
      'Histones and nucleosomes package DNA.',
      'mRNA is a single-stranded copy of a gene, with uracil, carried to the ribosome.'],
     '**Messenger RNA (mRNA).** It is the messenger between the gene and the ribosome.',
     'mRNA = the messenger.', frm='added')

T4.q(1, 'Which describes incomplete dominance?',
     ['The heterozygote shows a blend, such as pink from red and white', 'The heterozygote shows both traits side by side in patches',
      'The dominant allele fully hides the recessive one in a hybrid', 'Many separate genes add together to make the one trait'],
     'The heterozygote shows a blend, such as pink from red and white',
     'Blend or both?',
     ['Both traits side by side is codominance.',
      'Hiding is complete dominance; many genes is polygenic.',
      'A blend in the heterozygote is incomplete dominance.'],
     '**The heterozygote shows a blend, such as pink from red and white.** Neither allele fully wins.',
     'Blend = incomplete; both = codominant.')

T4.q(2, 'Put the stages of a body cell\'s life in order, from first to last.',
     ['G1: the cell grows', 'S: the cell copies its DNA', 'G2: the cell prepares to divide', 'M: mitosis and cytokinesis'],
     None,
     'Grow, synthesize, get ready, divide.',
     ['A new cell first grows in G1.',
      'It copies its DNA in S phase.',
      'It makes final preparations in G2.',
      'Then it divides in M phase.'],
     '**G1, S, G2, M.** The first three are interphase.',
     'Grow, Synthesize, Get ready, Mitosis.', kind='order')

T4.q(3, 'Which statement about mitosis and meiosis is true?',
     ['Mitosis makes two identical diploid cells; meiosis makes four unique haploid cells',
      'Mitosis makes four unique haploid cells; meiosis makes two identical diploid cells',
      'Both make four cells, but only meiosis halves the chromosome number',
      'Both make identical cells, but only mitosis includes crossing over'],
     'Mitosis makes two identical diploid cells; meiosis makes four unique haploid cells',
     'Which one makes gametes?',
     ['Mitosis divides once and copies the cell exactly.',
      'Meiosis divides twice and halves the chromosome number.',
      'Crossing over and independent assortment make meiosis cells unique.'],
     '**Mitosis makes two identical diploid cells; meiosis makes four unique haploid cells.** Crossing over happens in meiosis, never in mitosis.',
     'Mi-TWO-sis.')

# ================================================================== ship

NOTE_HEAD = ("Built from the teacher's Pre-Comp study guide for Units 1-7 "
             "(G8_PreComp_Study_Guide_2026-27_VA.pdf, Bio Pre-Comp Review folder). The guide is free response "
             "with no answer key (the class goes over it in review week), so there is no paper-entry version; "
             "it was read for what it asks, and the guide in Drive is blank. Every question here is new, with "
             "fresh organisms and numbers; none of the guide's own examples (the GGACTAAT strand, Tt × tt, "
             "BW × WW, the muscular dystrophy cross) is graded, though some appear on cards as worked examples. "
             "Every number was computed in the builder, and every Punnett square on a question shows only '?'. ")

ship(T1, 'unit-bio-pc1', 'Pre-Comp Review · Practice Test 1: Experiments, Biomolecules and Enzymes',
     'content/bio-precomp-1.json',
     "A fresh practice test on Units 1 and 2: experimental design, graphing and statistics, water, the four "
     "macromolecules, and how enzymes work, with pH, temperature and substrate graphs.",
     "The Pre-Comp covers everything since August. This test checks the first two units with new examples, so "
     "you are practicing the ideas, not remembering old answers.",
     [("Identify variables, control groups and levels in a new experiment.", 'source'),
      ("Calculate mean, median and mode, and say what an outlier does to each.", 'source'),
      ("Match each macromolecule to its monomer and job.", 'source'),
      ("Read enzyme activity graphs for pH, temperature and substrate concentration.", 'source')],
     NOTE_HEAD + "Judgment calls: the guide asks 'what structure combines amino acids to make a polypeptide "
     "chain?', which could mean the peptide bond or the ribosome; the card names both. The substrate-concentration "
     "graph (rise, then level off) was only a side note in Unit 2-2 and is taught properly here.",
     ("Flip through the cards first and say each answer out loud. Then take the test in one sitting.", 30))

ship(T2, 'unit-bio-pc2', 'Pre-Comp Review · Practice Test 2: Cells, the Cell Cycle and Meiosis',
     'content/bio-precomp-2.json',
     "A fresh practice test on Units 3 to 5: living things and the cell theory, organelles, prokaryotes, the "
     "endosymbiont theory, viruses, the cell cycle, mitosis, cytokinesis, meiosis and chromosome counts.",
     "Units 3 to 5 make up the biggest share of the Pre-Comp study guide. These questions use new organisms "
     "and numbers so every count has to be worked out.",
     [("Match organelles to their jobs, including free and bound ribosomes.", 'source'),
      ("Compare prokaryotic and eukaryotic cells, and give evidence for the endosymbiont theory.", 'source'),
      ("Put the cell cycle, mitosis and the lytic cycle in order.", 'source'),
      ("Count chromosomes and chromatids through mitosis and meiosis.", 'source')],
     NOTE_HEAD + "Flags: the guide asks for 'the three types of microscopes we discussed in class', but earlier "
     "units only compared light and electron microscopes, so a card teaches compound light, scanning electron and "
     "transmission electron as the usual three and asks her to check her notes. Free ribosomes and the "
     "contractile vacuole's job were never taught as their own items before. The guide's G0 blanks read like "
     "'nerve and muscle cells stay in G0, liver cells can return', which this card teaches; Test 2's earlier "
     "study guide named red blood cells, neurons and outer skin cells, which does not conflict.",
     ("Read the organelle tables on the cards before you start. Then take the test in one sitting.", 35))

ship(T3, 'unit-bio-pc3', 'Pre-Comp Review · Practice Test 3: DNA and Genetics',
     'content/bio-precomp-3.json',
     "A fresh practice test on Units 6 and 7: nucleotides, DNA and RNA, base pairing, Chargaff's rule, "
     "replication and repair, Mendel's laws, P, F1 and F2, Punnett squares, incomplete dominance and "
     "codominance, sex-linked traits, and the exceptions to Mendel.",
     "Genetics questions on the Pre-Comp come with Punnett squares. Each one here gives you a blank square to "
     "fill in yourself, with new crosses.",
     [("Write a complementary DNA or RNA strand and solve a Chargaff problem.", 'source'),
      ("Name the three replication enzymes and how a mistake is repaired.", 'source'),
      ("Fill in Punnett squares for complete, incomplete and codominant crosses and X-linked traits.", 'source'),
      ("Name the four exceptions to Mendel's principles.", 'source')],
     NOTE_HEAD + "Items the earlier units never taught, now covered and tagged as study suggestions: DNA repair "
     "beyond proofreading (the guide asks for three enzymes; the card uses a repair enzyme, DNA polymerase and "
     "ligase, and asks her to check her notes), mRNA by name, who Gregor Mendel was, P / F1 / F2 generations, "
     "and the four exceptions to Mendel (multiple alleles and environmental effects had not been named before). "
     "The guide writes 'Dominate' and 'complimentary'; the cards use 'dominant' and 'complementary'.",
     ("Sketch every Punnett square on paper before you answer. Take the test in one sitting.", 30))

ship(T4, 'unit-bio-pc4', 'Pre-Comp Review · Practice Test 4: All Units, Mixed',
     'content/bio-precomp-4.json',
     "Twenty mixed questions from all seven units in Pre-Comp proportions, plus cards linking the units "
     "together and the items earlier units never taught.",
     "The real Pre-Comp mixes every unit. Deciding which unit a question comes from is part of the skill, so "
     "this test shuffles them on purpose.",
     [("Answer questions from all seven units in a mixed order.", 'added'),
      ("Link ideas across units: genes to enzymes, replication to division, meiosis to Mendel.", 'added'),
      ("Choose the right microscope for a task.", 'source')],
     NOTE_HEAD + "This test mixes all seven units and leans on the gaps: microscope types, mRNA, F2 counts. "
     "Best taken last, after Tests 1 to 3.",
     ("Take this one last, after Tests 1 to 3, in one sitting.", 25))

for U in (T1, T2, T3, T4):
    n = sum(1 for x in U.C + U.Q if x.get('graph'))
    print('  pictures: %d' % n)
