# Latin I · Roman Numerals and Latin I · The Roman Banquet (12/2).
#
# Sources: two class slide decks in her Latin I Drive folder,
# "Roman+Numerals.pptx" and "Roman+Banquet+(1).pptx". Both were read as text
# and unzipped; the numerals deck has no content images, and the banquet
# deck's pictures are photographs and illustrations of couches and a dinner
# scene (nothing in them that the text does not already say).
#
# Chris, 12/2: make the material as graphic as is appropriate, and ship these
# LIVE — so the finished files carry no `status` and quarter 2 (build() writes
# status:'draft' and quarter 1, and is patched after it runs).
#
# Every Roman-numeral conversion is computed here and asserted, and every
# wrong option on a conversion is produced by a named slip function and
# asserted to differ from the answer. Graded conversions use fresh numbers:
# `fresh()` refuses every number the deck itself prints.
#
# `sp` follows the pronunciation unit (CAPS stress, v = w, c always k, g hard,
# written "gh" before i/e, ae = "igh"), worked syllable by syllable from the
# vowel lengths: e.g. vigintI -> wee-GHIN-tee (long penult takes the stress),
# triclinium -> tree-KLEE-nee-oom (short penult, so the stress falls back).
import sys, os, json, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from unit_common import card, q, build, REPO

# ------------------------------------------------------------ roman numerals
VALS = [(1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'), (100, 'C'), (90, 'XC'),
        (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')]
SYM = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
PLACES = [('I', 'V', 'X'), ('X', 'L', 'C'), ('C', 'D', 'M'), ('M', '', '')]

def to_roman(n):
    assert 0 < n < 4000
    s = ''
    for v, r in VALS:
        while n >= v: s += r; n -= v
    return s

def from_roman(s):
    t = 0
    for i, ch in enumerate(s):
        v = SYM[ch]
        if i + 1 < len(s) and SYM[s[i + 1]] > v: t -= v
        else: t += v
    return t

def valid(s):
    return all(ch in SYM for ch in s) and 0 < from_roman(s) < 4000 and to_roman(from_roman(s)) == s

def digits(n):  # ones, tens, hundreds, thousands
    return [n // 10 ** k % 10 for k in range(4)]

def _place(d, one, five, ten, mode):
    if mode == 'nosub':           # never subtract: 4 -> IIII, 9 -> VIIII
        return (five if d >= 5 else '') + one * (d % 5 if d != 4 and d != 9 else (4))
    if mode == 'flip' and d in (4, 9):   # the pair written bigger-first: IV -> VI
        return (five if d == 4 else ten) + one
    if mode == 'oversub' and d == 8:     # 8 -> IIX: two smaller before bigger
        return one * 2 + ten
    if d == 9: return one + ten
    if d == 4: return one + five
    return (five if d >= 5 else '') + one * (d % 5)

def slip(n, mode):
    ds = digits(n); s = ''
    for k in (3, 2, 1, 0):
        one, five, ten = PLACES[k]
        s += _place(ds[k], one, five, ten, mode) if k < 3 else 'M' * ds[3]
    return s

# sanity: the standard path through _place is to_roman
for n in range(1, 4000): assert slip(n, 'std') == to_roman(n), n

def no_subtract(n): return slip(n, 'nosub')
def flipped(n): return slip(n, 'flip')
def over_sub(n): return slip(n, 'oversub')

def add_all(s):
    """Reading left to right and adding every symbol, never subtracting."""
    return sum(SYM[c] for c in s)

def pair_added(s, which):
    """Reading one subtractive pair (by its letters) as if it added."""
    i = s.index(which)
    return from_roman(s[:i]) + SYM[which[0]] + SYM[which[1]] + from_roman(s[i + 2:])

# Numbers the deck itself prints, refused in graded conversions.
DECK = set(range(1, 21)) | {30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400, 500, 600,
       700, 800, 1000, 22, 35, 101, 93, 45, 44, 99, 21, 37, 52, 43, 89, 98}
USED = []
def fresh(n):
    assert n not in DECK, 'deck number reused: %d' % n
    USED.append(n); return n

def T(title, head, rows, rowHead=True, hl=None, note=None):
    t = {'title': title, 'rows': rows, 'rowHead': rowHead}
    if any(head): t['head'] = head   # an all-blank header row renders as an empty grey bar
    if hl: t['hl'] = hl
    if note: t['note'] = note
    return {'table': t}

def write(path, mutate):
    p = os.path.join(REPO, path)
    d = json.load(io.open(p, encoding='utf-8'))
    for u in d['records'].values():
        u.pop('status', None)        # ships live (Chris, 12/2)
        u['quarter'] = 2
        mutate(u)
    io.open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))

def stepsfor(n):
    out = []
    for k, name in ((3, 'thousands'), (2, 'hundreds'), (1, 'tens'), (0, 'ones')):
        d = digits(n)[k]
        if d: out.append('%s: %s = %s' % (name, '{:,}'.format(d * 10 ** k), slip(d * 10 ** k, 'std')))
        elif n >= 10 ** k: out.append('%s: 0, so write nothing for this place' % name)
    return out

# ============================================================ NUMERALS
C, Q = [], []
def N(term, d, hint, frm='source', graph=None, sp=None):
    card(C, term, d, hint, frm=frm)
    if sp: C[-1]['sp'] = sp
    if graph: C[-1]['graph'] = graph

SYMBOL_CHART = T('The seven Roman numerals', ['Numeral', 'Value'],
                 [[r, '{:,}'.format(v)] for r, v in sorted(SYM.items(), key=lambda kv: kv[1])])
N('The seven Roman numerals',
  '**I = 1, V = 5, X = 10, L = 50, C = 100, D = 500, M = 1,000.**\n• Every Roman numeral is built from these seven letters.\n• Our everyday digits are the Arabic numeral system; the Romans used these instead.',
  'Each step goes ×5, then ×2: 1, 5, 10, 50, 100, 500, 1,000.', graph=SYMBOL_CHART)
N('Rule 1: no more than three in a row',
  '**The same numeral may appear at most three times in a row.**\n• III is 3, but 4 is not IIII.\n• XXX is 30, but 40 is not XXXX.',
  'Three is the limit; a fourth means it is time to subtract.')
N('Rule 2: smaller before bigger, subtract',
  '**When a smaller numeral comes before a bigger one, subtract it.**\n• IV = 5 − 1 = 4.\n• XC = 100 − 10 = 90.',
  'SuBtract when the Smaller comes Before.')
N('Rule 3: bigger before smaller, add',
  '**When a bigger numeral comes before a smaller one, add.**\n• VI = 5 + 1 = 6.\n• LX = 50 + 10 = 60.',
  'Same two letters, opposite order: XL is 40, LX is 60.')
N('The six subtracting pairs',
  '**Only six pairs subtract: IV 4, IX 9, XL 40, XC 90, CD 400, CM 900.**\n• I goes only before V and X; X only before L and C; C only before D and M.\n• So 49 is XLIX, never IL, and 99 is XCIX, never IC.',
  'Each pair uses a one (I, X, C) before the next five or ten up.', frm='added',
  graph=T('Subtracting pairs', ['Pair', 'Means', 'Value'],
          [['IV', '5 − 1', '4'], ['IX', '10 − 1', '9'], ['XL', '50 − 10', '40'],
           ['XC', '100 − 10', '90'], ['CD', '500 − 100', '400'], ['CM', '1,000 − 100', '900']],
          note='No other smaller-before-bigger pair is allowed.'))
N('Counting from I to X',
  '**I, II, III, IV, V, VI, VII, VIII, IX, X.**\n• 4 and 9 are the two that subtract.\n• Every other one adds up from I and V.',
  'IV and IX are the only ones with I in front.',
  graph=T('One to ten', ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10'],
          [[to_roman(n) for n in range(1, 11)]], rowHead=False, hl=[[0, 3], [0, 8]]))
N('Tens and hundreds',
  '**The tens and hundreds follow the same pattern as the ones.**\n• X XX XXX XL L LX LXX LXXX XC for 10 to 90.\n• C CC CCC CD D DC DCC DCCC CM for 100 to 900.',
  'Swap the letters up a step: I V X becomes X L C, then C D M.',
  graph=T('The same pattern at every place', ['Digit', 'Ones', 'Tens', 'Hundreds'],
          [[str(d), to_roman(d), to_roman(10 * d), to_roman(100 * d)] for d in range(1, 10)],
          hl=[[3, 1], [3, 2], [3, 3], [8, 1], [8, 2], [8, 3]],
          note='Highlighted: the 4s and 9s, the only places that subtract.'))
EX_W = 3847
assert to_roman(EX_W) == 'MMMDCCCXLVII'
N('Writing a number: one place at a time',
  '**Split the number into thousands, hundreds, tens and ones, and write each place on its own.**\n• 3,847 = 3,000 + 800 + 40 + 7 = MMM + DCCC + XL + VII.\n• A place holding 0 gets nothing: there is no Roman zero.',
  'Never subtract across places: 49 is 40 + 9, so XL + IX.', frm='added',
  graph=T('3,847, place by place', ['Thousands', 'Hundreds', 'Tens', 'Ones'],
          [['3,000', '800', '40', '7'], ['MMM', 'DCCC', 'XL', 'VII']], rowHead=False,
          note='Together: MMMDCCCXLVII'))
EX_R = 'MCDXCIX'; assert from_roman(EX_R) == 1499
N('Reading a numeral: find the pairs first',
  '**Circle each subtracting pair, then add up the pieces from left to right.**\n• MCDXCIX = M + CD + XC + IX = 1,000 + 400 + 90 + 9 = 1,499.\n• Adding every letter instead gives 1,721, which is wrong.',
  'Look for a smaller letter sitting just before a bigger one.', frm='added',
  graph=T('MCDXCIX, in pieces', ['M', 'CD', 'XC', 'IX'],
          [['1,000', '400', '90', '9']], rowHead=False, note='Total: 1,499'))
assert add_all(EX_R) == 1721

N('ūnus to decem: 1 to 10',
  '**ūnus 1, duo 2, trēs 3, quattuor 4, quīnque 5, sex 6, septem 7, octō 8, novem 9, decem 10.**\n• Many English words borrow them.',
  'September, October, November and December were once months 7, 8, 9 and 10.',
  sp='OO-noos. DOO-oh. trays. KWAHT-too-or. KWEEN-kweh. seks. SEP-tem. OHK-toh. NOH-wem. DEH-kem.',
  graph=T('Latin numbers 1 to 10', ['Number', 'Latin'],
          [['1', 'ūnus'], ['2', 'duo'], ['3', 'trēs'], ['4', 'quattuor'], ['5', 'quīnque'],
           ['6', 'sex'], ['7', 'septem'], ['8', 'octō'], ['9', 'novem'], ['10', 'decem']]))
N('undecim to vīgintī: 11 to 20',
  '**undecim 11, duodecim 12, tredecim 13, quattuordecim 14, quīndecim 15, sēdecim 16, septendecim 17, duodēvīgintī 18, ūndēvīgintī 19, vīgintī 20.**\n• 11 to 17 are a ones word joined to -decim, ten.\n• 18 and 19 count down from twenty.',
  '-decim at the end means "and ten".',
  sp='OON-deh-kim. doo-OH-deh-kim. TREH-deh-kim. kwaht-too-OR-deh-kim. KWEEN-deh-kim. SAY-deh-kim. sep-TEN-deh-kim. doo-oh-day-wee-GHIN-tee. oon-day-wee-GHIN-tee. wee-GHIN-tee.',
  graph=T('Latin numbers 11 to 20', ['Number', 'Latin'],
          [['11', 'undecim'], ['12', 'duodecim'], ['13', 'tredecim'], ['14', 'quattuordecim'],
           ['15', 'quīndecim'], ['16', 'sēdecim'], ['17', 'septendecim'], ['18', 'duodēvīgintī'],
           ['19', 'ūndēvīgintī'], ['20', 'vīgintī']]))
N('duodēvīgintī and ūndēvīgintī',
  '**18 is "two from twenty" and 19 is "one from twenty".**\n• duo (two) + dē (from) + vīgintī (twenty).\n• The words count back from twenty, but in numerals 18 is simply XVIII.',
  'Like IX, the word for 19 counts back from the next ten.', frm='added',
  sp='doo-oh-day-wee-GHIN-tee. oon-day-wee-GHIN-tee.')
N('-gintā: the tens',
  '**vīgintī 20, trīgintā 30, quadrāgintā 40, quīnquāgintā 50, sexāgintā 60, septuāgintā 70, octōgintā 80, nōnāgintā 90.**\n• -gintā works like the English -ty in thirty, forty, fifty.',
  'Hear the ones word inside each: QUADRAgintā holds quattuor, SEXāgintā holds sex.',
  sp='wee-GHIN-tee. tree-GHIN-tah. kwah-drah-GHIN-tah. kween-kwah-GHIN-tah. sek-sah-GHIN-tah. sep-too-ah-GHIN-tah. ohk-toh-GHIN-tah. noh-nah-GHIN-tah.',
  graph=T('The tens', ['Number', 'Latin'],
          [['20', 'vīgintī'], ['30', 'trīgintā'], ['40', 'quadrāgintā'], ['50', 'quīnquāgintā'],
           ['60', 'sexāgintā'], ['70', 'septuāgintā'], ['80', 'octōgintā'], ['90', 'nōnāgintā']],
          note='Your slide spells 80 octaginta; most dictionaries print octōgintā.'))
N('centum, ducentī, quīngentī, mīlle',
  '**centum 100, ducentī 200, quīngentī 500, mīlle 1,000.**\n• ducentī changes its ending like an adjective (ducentī, ducentae, ducenta).\n• Romans rarely needed numbers this big, so there were several ways of counting up.',
  'A CENTury is 100 years; a MILLennium is 1,000.',
  sp='KEN-toom. doo-KEN-tee. kween-GHEN-tee. MEEL-leh.')
N('Building a number like 21 or 37',
  '**Say the ten, then the one: vīgintī ūnus is 21, trīgintā septem is 37.**\n• quīnquāgintā duo is 52; nōnāgintā octō is 98.',
  'Tens first, then ones, just like twenty-one in English.',
  sp='wee-GHIN-tee OO-noos. tree-GHIN-tah SEP-tem.',
  graph=T('Tens then ones', ['Number', 'Tens', 'Ones'],
          [['21', 'vīgintī', 'ūnus'], ['37', 'trīgintā', 'septem'], ['43', 'quadrāgintā', 'trēs'],
           ['52', 'quīnquāgintā', 'duo'], ['89', 'octōgintā', 'novem'], ['98', 'nōnāgintā', 'octō']]))
N('Only ūnus, duo and trēs decline',
  '**Only 1, 2 and 3 change their endings to match a noun; 4 and up never change.**\n• trēs is masculine and feminine; tria is neuter.\n• duo has its own set of endings, below.',
  'quattuor puerī, quattuor puellae: four never changes.')
N('duo, duae, duo: two',
  '**duo changes its ending for gender and case, like an adjective.**\n• duo, duōrum, duōbus, duōs (masculine) · duae, duārum, duābus, duās (feminine).\n• Your slide prints the feminine first form as dua; most grammars give duae.',
  'Feminine forms keep an a: duārum, duābus, duās.', frm='source', sp='DOO-oh. DOO-igh. DOO-oh.',
  graph=T('duo, two', ['Case', 'Masculine', 'Feminine', 'Neuter'],
          [['Nominative', 'duo', 'duae', 'duo'], ['Genitive', 'duōrum', 'duārum', 'duōrum'],
           ['Dative', 'duōbus', 'duābus', 'duōbus'], ['Accusative', 'duōs', 'duās', 'duo'],
           ['Ablative', 'duōbus', 'duābus', 'duōbus']]))
N('Number words in English',
  '**Many English words carry a Latin number inside.**\n• ūnus: unit, unique · duo: duet, dual · trēs: trio.\n• quattuor: quartet · decem: decimal · centum: century · mīlle: millennium.',
  'If a word hides a count, check it against your number list.', frm='added')

# ---------- questions
def conv_write(lv, n, slips, hint, tip, graph=None, frm='source'):
    n = fresh(n); ans = to_roman(n)
    opts = [ans] + [s for _, s in slips]
    for name, s in slips:
        assert s != ans, (n, name)
    assert len(set(opts)) == 4, opts
    nm = {name: s for name, s in slips}
    q(Q, lv, 'Which Roman numeral is %s?' % '{:,}'.format(n), opts, 0, hint,
      stepsfor(n) + ['Together: %s.' % ans],
      '**%s.** %s' % (ans, ' '.join('%s is %s.' % (s, why) for s, why in [(s, SLIPWHY[name](s)) for name, s in slips])),
      tip, frm=frm)
    if graph: Q[-1]['graph'] = graph

SLIPWHY = {
    'nosub': lambda s: 'built without subtracting, so one numeral repeats four times',
    'flip': lambda s: 'a subtracting pair written the wrong way round, which adds instead and makes %s' % '{:,}'.format(from_roman(s)),
    'oversub': lambda s: 'two smaller numerals put before a bigger one, which is never allowed',
    'shortcut': lambda s: 'a shortcut pair that skips a place; I may only come before V and X, X only before L and C',
}

def conv_read(lv, s, wrongs, hint, tip, graph=None):
    n = fresh(from_roman(s)); assert valid(s)
    opts = ['{:,}'.format(n)] + ['{:,}'.format(v) for _, v in wrongs]
    for name, v in wrongs: assert v != n, (s, name)
    assert len(set(opts)) == 4, opts
    pieces = []; i = 0
    while i < len(s):
        if i + 1 < len(s) and SYM[s[i + 1]] > SYM[s[i]]: pieces.append(s[i:i + 2]); i += 2
        else:
            j = i
            while j < len(s) and s[j] == s[i] and not (j + 1 < len(s) and SYM[s[j + 1]] > SYM[s[j]]): j += 1
            if j == i: j = i + 1
            pieces.append(s[i:j]); i = j
    steps = ['Find the subtracting pairs: %s.' % ', '.join(p for p in pieces if len(p) == 2 and SYM[p[1]] > SYM[p[0]]),
             'Split it into pieces: %s.' % ' + '.join(pieces),
             'Value each piece: %s.' % ' + '.join('{:,}'.format(from_roman(p)) for p in pieces),
             'Add them: %s.' % '{:,}'.format(n)]
    q(Q, lv, 'What number is %s?' % s, opts, 0, hint, steps,
      '**%s.** %s' % ('{:,}'.format(n), ' '.join(WHYREAD[name] % '{:,}'.format(v) for name, v in wrongs)),
      tip)
    if graph: Q[-1]['graph'] = graph

WHYREAD = {'addall': '%s comes from adding every letter and never subtracting.',
           'pairCD': '%s reads CD as 600 instead of 400.',
           'pairXC': '%s reads XC as 110 instead of 90.',
           'pairXL': '%s reads XL as 60 instead of 40.',
           'pairIX': '%s reads IX as 11 instead of 9.'}

# L1
q(Q, 1, 'Which value does the numeral D stand for?', ['500', '50', '100', '1,000'], 0,
  'It sits between C and M on the chart.',
  ['The chart runs I 1, V 5, X 10, L 50, C 100, D 500, M 1,000.', 'D comes right after C (100).', 'So D is 500.'],
  '**500.** L is 50, C is 100 and M is 1,000; D is the one between C and M.',
  'The "five" letters are V, L and D: 5, 50, 500.')
n = fresh(46); assert to_roman(n) == 'XLVI'
q(Q, 1, 'Which numeral is the correct way to write 46?',
  ['XLVI', no_subtract(n), flipped(n), 'XXLVI'], 0,
  'Write 40 and 6 separately, then join them.',
  ['46 = 40 + 6.', '40 needs the subtracting pair XL.', '6 is VI.', 'Together: XLVI.'],
  '**XLVI.** %s repeats X four times, %s puts L first and so means %d, and XXLVI subtracts two Xs at once, which is never allowed.' % (no_subtract(n), flipped(n), from_roman(flipped(n))),
  'Four in a row is always a sign to use a subtracting pair.')
assert not valid(no_subtract(n)) and not valid('XXLVI') and from_roman(flipped(n)) == 66
q(Q, 1, 'At most how many times may the same numeral appear in a row?', ['Three', 'Two', 'Four', 'Five'], 0,
  'Think of how 3 and 4 are written.',
  ['3 is III: three Is in a row.', '4 is not IIII; it is IV.', 'So three in a row is the limit.'],
  '**Three.** III is allowed, but a fourth I means switching to a subtracting pair: IV.',
  'Rule 1 on your slides.')
n = fresh(24)
q(Q, 1, 'Type the Roman numeral for 24.', [to_roman(n)], 0,
  'Two tens, then four.',
  ['24 = 20 + 4.', '20 is XX.', '4 is IV.', 'Together: %s.' % to_roman(n)],
  '**%s.** XX for twenty, IV for four.' % to_roman(n), 'Capital or lower case both count.', kind='spell')
q(Q, 1, 'Which Latin number word means 7?', ['septem', 'sex', 'octō', 'novem'], 0,
  'Which month was once the seventh?',
  ['sex is 6, octō is 8 and novem is 9.', 'SEPTember was the Roman seventh month.', 'So 7 is septem.'],
  '**septem.** sex, octō and novem are its neighbors: 6, 8 and 9.', 'Do not confuse sex (6) with septem (7).')
q(Q, 1, 'What number is *quīndecim*?', ['15', '5', '50', '500'], 0,
  'Split it: quīn- and -decim.',
  ['quīn- comes from quīnque, five.', '-decim means ten.', 'Five and ten is 15.'],
  '**15.** quīnque is 5, quīnquāgintā is 50 and quīngentī is 500; only -decim makes the teens.',
  '-decim: teens. -gintā: tens. -gentī: hundreds.')
q(Q, 1, 'Which Latin number words change their endings to match a noun?',
  ['Only 1, 2 and 3', 'Every number from 1 to 10', 'Only the tens, like trīgintā', 'None of them ever change'], 0,
  'Think of trēs and tria.',
  ['trēs is masculine or feminine; tria is neuter.', 'duo has a whole set of case endings.', 'quattuor and every number after it never change.', 'So only 1, 2 and 3 decline.'],
  '**Only 1, 2 and 3.** quattuor puerī and quattuor puellae use the same word; the tens never change either.',
  'A fixed word is easier: learn the endings for only three numbers.')

# L2
conv_read(2, 'CDXCIV', [('addall', add_all('CDXCIV')), ('pairCD', pair_added('CDXCIV', 'CD')), ('pairXC', pair_added('CDXCIV', 'XC'))],
          'Find the pairs where a smaller letter comes first.', 'Pairs first, then add.', graph=SYMBOL_CHART)
conv_write(2, 2968, [('nosub', no_subtract(2968)), ('flip', flipped(2968)), ('oversub', over_sub(2968))],
           'Work one place at a time.', 'Each place is written on its own, left to right.',
           graph=T('2,968, place by place', ['Thousands', 'Hundreds', 'Tens', 'Ones'],
                   [['2,000', '900', '60', '8'], ['?', '?', '?', '?']], rowHead=False))
conv_write(2, 48, [('oversub', over_sub(48)), ('nosub', no_subtract(48)), ('flip', flipped(48))],
           'Write 40, then 8.', 'Never subtract across places.')
assert not valid(over_sub(48)) and from_roman(flipped(48)) == 68
conv_read(2, 'MDCCXLIX', [('addall', add_all('MDCCXLIX')), ('pairXL', pair_added('MDCCXLIX', 'XL')), ('pairIX', pair_added('MDCCXLIX', 'IX'))],
          'Split it into M, D, CC, XL and IX.', 'A letter after a bigger one adds; before it, subtracts.')
q(Q, 2, 'Which numeral breaks the rules?', ['VL', 'LV', 'XCV', 'CDL'], 0,
  'Check every smaller-before-bigger pair against the six allowed ones.',
  ['LV is 55: bigger first, so add.', 'XCV is 95: XC is allowed.', 'CDL is 450: CD is allowed.', 'VL puts V before L, and V never subtracts. It breaks the rules.'],
  '**VL.** Only I, X and C may be subtracted. 45 is XLV.', 'V, L and D never go in front of a bigger numeral.', frm='added')
assert not valid('VL') and all(valid(s) for s in ('LV', 'XCV', 'CDL'))
n = fresh(1476)
q(Q, 2, 'Type the Roman numeral for 1,476.', [to_roman(n)], 0,
  'Thousands, hundreds, tens, ones.', stepsfor(n) + ['Together: %s.' % to_roman(n)],
  '**%s.** M + CD + LXX + VI.' % to_roman(n), 'Capital or lower case both count.', kind='spell')
q(Q, 2, 'How do you say 64 in Latin?',
  ['sexāgintā quattuor', 'quadrāgintā sex', 'sexāgintā trēs', 'septuāgintā quattuor'], 0,
  'Tens word first, then the ones word.',
  ['60 is sexāgintā.', '4 is quattuor.', 'Tens then ones: sexāgintā quattuor.'],
  '**sexāgintā quattuor.** quadrāgintā sex swaps the digits (46), sexāgintā trēs is 63, and septuāgintā quattuor is 74.',
  'sex- (6) and sept- (7) start alike; read the whole word.')
q(Q, 2, 'What number is *ūndēvīgintī*?', ['19', '21', '11', '9'], 0,
  'Break it into ūn-, dē and vīgintī.',
  ['ūn- is one.', 'dē means from.', 'vīgintī is twenty.', 'One from twenty is 19.'],
  '**19.** It counts back from twenty. 21 adds instead (vīgintī ūnus), 11 is undecim and 9 is novem.',
  'Like IX, the word for 19 looks ahead to the next ten.')
q(Q, 2, 'Which English word comes from *centum*?', ['century', 'decade', 'quartet', 'sextet'], 0,
  'Which word holds a hundred of something?',
  ['decade holds decem, 10.', 'quartet holds quattuor, 4, and sextet holds sex, 6.', 'A century is 100 years, from centum.'],
  '**century.** 100 years, from centum. The others hide decem, quattuor and sex.',
  'cent- shows up in cent and percent too.', frm='added')

# L3
ORD = ['CXL', 'CCCXC', 'CDXL', 'DCX']
vals = [fresh(from_roman(s)) for s in ORD]; assert vals == sorted(vals) and all(valid(s) for s in ORD)
q(Q, 3, 'Put these numerals in order from smallest to largest.', ORD, 0,
  'Turn each into a number first.',
  ['CXL = 100 + 40 = %d.' % vals[0], 'CCCXC = 300 + 90 = %d.' % vals[1], 'CDXL = 400 + 40 = %d.' % vals[2], 'DCX = 500 + 100 + 10 = %d.' % vals[3]],
  '**CXL, CCCXC, CDXL, DCX.** A longer numeral is not always bigger: CCCXC is five letters but less than CDXL.',
  'Never judge a numeral by its length.', kind='order')
q(Q, 3, 'Someone writes 49 as IL. What went wrong?',
  ['I may come only before V and X, so 49 is XL + IX', 'A numeral may not appear more than three times in a row',
   'A smaller numeral may never come before a bigger one', 'L must always be the first numeral in a number'], 0,
  'Which subtracting pairs are allowed?',
  ['49 = 40 + 9.', '40 is XL and 9 is IX.', 'IL tries to subtract 1 straight from 50, skipping the tens.', 'I is only ever subtracted from V or X. So 49 is XLIX.'],
  '**I may come only before V and X, so 49 is XL + IX = XLIX.** Smaller-before-bigger is allowed (IV, XC), but only in the six pairs.',
  'Write each place on its own and the shortcut cannot happen.', frm='added')
assert to_roman(fresh(49)) == 'XLIX' and not valid('IL')
q(Q, 3, 'Why does XL mean 40, while LX means 60?',
  ['A smaller numeral before a bigger one subtracts; after it, adds', 'L is worth 40 when it comes second in a number',
   'Roman numerals are always read from right to left', 'The first numeral in a pair is always doubled'], 0,
  'Compare which letter comes first.',
  ['In XL the smaller X comes first: 50 − 10 = 40.', 'In LX the bigger L comes first: 50 + 10 = 60.', 'Order decides whether to subtract or add.'],
  '**A smaller numeral before a bigger one subtracts; after it, adds.** L is always 50; only the order changes.',
  'Rules 2 and 3: SuBtract when Smaller is Before.')
n = fresh(2005)
q(Q, 3, 'There is no Roman numeral for zero. Which numeral is 2,005?',
  [to_roman(n), to_roman(2055), to_roman(2015), to_roman(2505)], 0,
  'Which places are empty?',
  ['2,005 = 2,000 + 0 hundreds + 0 tens + 5.', '2,000 is MM.', 'The hundreds and tens are 0, so write nothing for them.', '5 is V. Together: MMV.'],
  '**MMV.** MMLV, MMXV and MMDV each fill an empty place with something: 2,055, 2,015 and 2,505.',
  'An empty place is simply skipped.', frm='added')
assert to_roman(n) == 'MMV'
q(Q, 3, 'Read *duodēvīgintī* piece by piece. What does it literally say?',
  ['Two from twenty', 'Two and twenty', 'Twelve and six', 'Twenty times two'], 0,
  'duo, dē, vīgintī.',
  ['duo is two.', 'dē means from or down from.', 'vīgintī is twenty.', 'So: two from twenty, which is 18.'],
  '**Two from twenty.** Two and twenty would be 22, and twenty times two would be 40.',
  'Latin words subtract for 18 and 19; Roman numerals write 18 as XVIII.', frm='added')
assert to_roman(18) == 'XVIII'

build('ad-astra', C, Q, 'unit-latin-numerals', 'Latin I · Roman Numerals', 'latin',
  'The class slides on Roman numerals: the seven symbols, the three rules (no more than three in a row, smaller before bigger subtracts, bigger before smaller adds), counting in numerals to the hundreds, and the Latin number words from ūnus to mīlle, including how 1, 2 and 3 decline.',
  'Roman numerals are still on clock faces, in book chapters and at the end of film credits. Reading them is the three rules applied in order, and the Latin number words sit inside dozens of English words.',
  [('Give the value of each of the seven Roman numerals', 'source'),
   ('Apply the three rules to read and write numerals', 'source'),
   ('Say the Latin number words from 1 to 20, the tens, and 100 to 1,000', 'source'),
   ('Use only the six allowed subtracting pairs', 'added')],
  'Built from the class slide deck "Roman Numerals" in the Latin I folder. Two things on the slides differ from most dictionaries, and the cards say so gently rather than overriding the class: 80 is printed octaginta (usually octōgintā), and the feminine of two is printed dua (usually duae); no graded question depends on either. The deck shows the subtracting pairs only up to CD, so CM (900), the list of the six allowed pairs, the place-by-place method and "no Roman zero" were added and are marked as study suggestions. Every graded conversion uses fresh numbers, never the deck\'s own examples. The deck\'s opening grammar warm-up was not built into this unit.',
  ('Say each rule out loud, then try a round.', 12),
  'content/latin-numerals.json', 'Roman Numerals (Latin I class slides, Drive)', 'Roman Numerals class slides (Latin I folder, Drive)',
  offset_hours=3, round_=10, libv_=1)
write('content/latin-numerals.json', lambda u: None)

# ============================================================ BANQUET
C, Q = [], []
def B(term, d, hint, frm='source', graph=None, sp=None):
    card(C, term, d, hint, frm=frm)
    if sp: C[-1]['sp'] = sp
    if graph: C[-1]['graph'] = graph

SEATS = [['lectus summus', 'the regular guests'], ['lectus medius', 'the guests of honor'],
         ['lectus imus', 'the host and the host\'s family']]
B('triclinium',
  '**the Roman dining room.**\n• Its name means "three couches".\n• Romans ate lying on those couches, not sitting at chairs.',
  'TRI- is three, as in tricycle.', sp='tree-KLEE-nee-oom')
B('lectus',
  '**a Roman dining couch.**\n• There were three in a triclinium.\n• Up to three people lay on each one; more guests meant sharing.',
  'Three couches, three people each.', sp='LEK-toos')
B('mensa',
  '**table.**\n• The table sat in the middle, with the three couches around it.',
  'The couches face the mensa.', sp='MEN-sah')
B('Who lies on which couch',
  '**lectus imus: the host and family · lectus medius: the guests of honor · lectus summus: the regular guests.**\n• Where you lay said how important you were.',
  'medius, middle: the guest of honor gets the middle couch.',
  graph=T('The three couches', ['Couch', 'Who reclines there'], SEATS))
B('lectus imus, medius, summus',
  '**the three couches: lowest, middle and highest.**\n• imus means lowest, medius middle, summus highest.\n• Their guests: host and family, guests of honor, regular guests.',
  'imus and summus are the two ends; medius is in between.',
  sp='LEK-toos EE-moos. MEH-dee-oos. SOOM-moos.')
B('The triclinium from above',
  '**Three couches form a U around the table; the fourth side stays open.**\n• Slaves served the food from the open side.\n• This is the usual layout historians describe.',
  'A U-shape: one couch across the back, one down each side.', frm='added',
  graph=T('Seen from above', ['', '', ''],
          [['', 'lectus medius', ''], ['lectus summus', 'MENSA', 'lectus imus'], ['', 'open side (served from here)', '']],
          rowHead=False, hl=[[1, 1]], note='Up to three diners on each couch, nine in all.'))
B('ientāculum',
  '**breakfast.**\n• A light meal: sometimes just bread and salt.\n• Sometimes fruit and cheese as well.',
  'The lightest meal comes first.', sp='yen-TAH-koo-loom')
B('prandium',
  '**lunch.**\n• Usually light: fish or eggs with vegetables.',
  'PRANDium at midday.', sp='PRAHN-dee-oom')
B('cēna',
  '**dinner, the main meal of the day.**\n• For most poor Romans it was a porridge called puls.\n• For the wealthy it was an event, often with three courses.',
  'The cena is the banquet meal.', sp='KAY-nah')
B('The three meals of the day',
  '**ientāculum (breakfast), prandium (lunch), cēna (dinner).**\n• The first two were light; the cēna was the real meal.',
  'Morning, midday, evening.',
  graph=T('Roman meals', ['Meal', 'Latin', 'What it was'],
          [['Breakfast', 'ientāculum', 'bread and salt, sometimes fruit and cheese'],
           ['Lunch', 'prandium', 'fish or eggs with vegetables'],
           ['Dinner', 'cēna', 'puls for the poor; courses for the rich']]))
B('puls',
  '**a porridge of ground wheat and water.**\n• Dinner for most poor Romans.\n• Vegetables or meat went in when there were any.',
  'Plain porridge, not a feast.', sp='pools')
B('The courses of the cēna',
  '**gustātiō (appetizers), then the fercula (main courses), then mensae secundae (dessert).**\n• The fercula held the star dish, the caput cēnae.',
  'Start small, build to the star dish, finish sweet.',
  graph=T('A wealthy cēna', ['Course', 'Latin', 'On the table'],
          [['Appetizers', 'gustātiō', 'eggs, shellfish, dormice, olives, mulsum'],
           ['Main courses', 'fercula (mensae prīmae)', 'up to seven; fish, birds, pork'],
           ['Dessert', 'mensae secundae', 'fruit, flavored ice, sweet cakes, honeyed dates']]))
B('gustātiō',
  '**the appetizers, the first course.**\n• Egg dishes, shellfish, dormice and olives.\n• Washed down with mulsum.',
  'GUSTatory means to do with taste: a first taste.', sp='goos-TAH-tee-oh')
B('fercula',
  '**the series of main dinner courses, also called mensae prīmae.**\n• Sometimes up to seven of them.\n• Usually one food type each: seafood in one, birds in another, pork in a third.',
  'mensae prīmae: the "first tables", before dessert.', sp='FER-koo-lah. MEN-sigh PREE-migh.')
B('caput cēnae',
  '**the star dish, the main course of the dinner.**\n• Meat or fish; sometimes a whole roast pig.\n• Rich hosts tried to impress with ostriches and peacocks.',
  'caput is head: the head of the dinner.', sp='KAH-poot KAY-nigh',
  graph=T('What might be the star dish', ['Common', 'Less common', 'Showing off'],
          [['pork', 'chicken', 'peacock'], ['fish', 'snails, lobster', 'ostrich'], ['', 'duck, geese, pigeons', '']],
          rowHead=False))
B('mensae secundae',
  '**dessert, the last stage of the cēna.**\n• Fruit, flavored ice, sweet cakes, honeyed dates.\n• And more wine.',
  'secundae, second: the second tables.', sp='MEN-sigh seh-KOON-digh')
B('mulsum',
  '**wine sweetened with honey.**\n• Diluted with water, as Roman wine usually was.\n• Served with the gustātiō.',
  'mulsum is sweetened with mel, the Latin for honey.', sp='MOOL-soom')
B('garum',
  '**a sauce made from fish.**\n• It tasted like modern soy sauce or fish sauce.\n• It was as popular then as ketchup is today.',
  'Rome\'s ketchup, but fishy.', sp='GAH-room')
B('Apicius',
  '**the Roman name attached to a real collection of recipes.**\n• Stuffed dormice: minced pork and dormouse meat, pepper, pine nuts, garlic and garum, sewn up and baked.\n• "Salt fish without fish": cooked liver ground with pepper, garum and oil, then shaped like a fish.',
  'A cookbook, not a cook you would meet at dinner.', sp='ah-PEE-kee-oos')
B('Roman sweets',
  '**Stuffed dates fried in honey, or bread soaked in milk, fried and covered in honey.**\n• Dates were stoned and filled with nuts, pine nuts or ground pepper.\n• Both recipes are from the Apicius collection.',
  'Honey was the Roman sugar.')

# ---- questions
q(Q, 1, 'In a Roman house, what was the triclinium?', ['The dining room', 'The kitchen', 'The bedroom', 'The entrance hall'], 0,
  'Its name counts the couches in it.',
  ['tri- means three.', 'The room is named for three couches.', 'Romans ate lying on couches, so it is the dining room.'],
  '**The dining room.** Its name means "three couches", the couches Romans ate on.', 'triclinium: three couches.')
q(Q, 1, 'How many couches stood in a triclinium?', ['Three', 'Two', 'Four', 'Seven'], 0,
  'Count the "tri".',
  ['triclinium is "three couches".', 'One couch on each of three sides of the table.', 'So there were three.'],
  '**Three.** Seven is the number of courses a grand dinner could reach, not couches.', 'Three couches, three people each.')
q(Q, 1, 'A host and his family are dining. Which couch is theirs?',
  ['lectus imus', 'lectus medius', 'lectus summus', 'the mensa'], 0,
  'Check the seating chart for the host\'s row.',
  ['lectus medius is for the guests of honor.', 'lectus summus is for the regular guests.', 'lectus imus is for the host and family.'],
  '**lectus imus.** The middle couch goes to the guests of honor and the highest to the regular guests; the mensa is the table, not a couch.',
  'The host gives the best place, the middle, away.')
Q[-1]['graph'] = T('The three couches', ['Couch', 'Who reclines there'],
                   [['lectus summus', 'the regular guests'], ['lectus medius', 'the guests of honor'], ['?', 'the host and the host\'s family']])
q(Q, 1, 'Which meal was the *ientāculum*?', ['Breakfast', 'Lunch', 'Dinner', 'Dessert'], 0,
  'It was the lightest, sometimes only bread and salt.',
  ['prandium was lunch.', 'cēna was dinner, and mensae secundae dessert.', 'The bread-and-salt meal is breakfast.'],
  '**Breakfast.** prandium is lunch, cēna dinner, mensae secundae dessert.', 'Three meals: ientāculum, prandium, cēna.')
q(Q, 1, 'What was *mulsum*?', ['Wine sweetened with honey', 'A sauce made from fish', 'A porridge of wheat and water', 'Dates fried in honey'], 0,
  'It was served with the appetizers.',
  ['garum was the fish sauce.', 'puls was the porridge.', 'mulsum was the drink: wine with honey.'],
  '**Wine sweetened with honey.** Fish sauce is garum, the porridge is puls, and honeyed dates were dessert.', 'mulsum: the sweet drink with the gustātiō.')
q(Q, 1, 'Which modern sauces did *garum* taste like?', ['Soy sauce or fish sauce', 'Ketchup or mustard', 'Honey or maple syrup', 'Olive oil or vinegar'], 0,
  'Think about what it was made from.',
  ['garum was made from fish.', 'Your slides compare its taste to soy sauce or fish sauce.', 'Ketchup is how popular it was, not how it tasted.'],
  '**Soy sauce or fish sauce.** It was as POPULAR as ketchup, but it tasted salty and fishy.', 'Popular like ketchup; tasted like fish sauce.')
q(Q, 1, 'Type the Latin word for dinner.', ['cena'], 0, 'Four letters, the main meal.',
  ['Breakfast is ientāculum, lunch prandium.', 'Dinner is the third meal.', 'It is cena.'],
  '**cena.** The main meal of the day.', 'Type it without the long mark.', kind='spell')
q(Q, 1, 'Type the Latin word for table.', ['mensa'], 0, 'The couches are set around it.',
  ['The couches are lecti.', 'The table in the middle has its own word.', 'It is mensa.'],
  '**mensa.** It also names the courses: mensae secundae, the dessert tables.', 'Same word as in mensae secundae.', kind='spell')

q(Q, 2, 'A wealthy host starts the dinner with eggs, olives and shellfish. Which course is this?',
  ['gustātiō', 'fercula', 'caput cēnae', 'mensae secundae'], 0,
  'Which course comes first?',
  ['Eggs, olives and shellfish are starters.', 'The first course of the cēna is the appetizers.', 'That course is the gustātiō.'],
  '**gustātiō.** The fercula and caput cēnae are the main courses; mensae secundae is dessert.', 'gustātiō: the first taste.')
Q[-1]['graph'] = T('A wealthy cēna', ['Course', 'Latin'],
                   [['Appetizers', '?'], ['Main courses', 'fercula'], ['Dessert', 'mensae secundae']])
q(Q, 2, 'Put the day\'s meals in order, from morning to evening.', ['ientāculum', 'prandium', 'cēna', 'mensae secundae'], 0,
  'Breakfast, lunch, dinner, and the end of dinner.',
  ['ientāculum is breakfast.', 'prandium is lunch.', 'cēna is dinner.', 'mensae secundae is dessert, the end of the cēna.'],
  '**ientāculum, prandium, cēna, mensae secundae.** Dessert closes the dinner.', 'Light, light, then the main event.', kind='order')
q(Q, 2, 'Which dish belongs to the *mensae secundae*?', ['Honeyed dates', 'Olives', 'Roast pork', 'Shellfish'], 0,
  'mensae secundae is the last stage.',
  ['Olives and shellfish are appetizers.', 'Roast pork is a main course.', 'The sweet one is dessert: honeyed dates.'],
  '**Honeyed dates.** Olives and shellfish open the meal; roast pork is a main course.', 'Dessert was sweet: fruit, cakes, honeyed dates.')
q(Q, 2, 'At most, how many people could recline in a triclinium without bringing in more couches?', ['9', '3', '6', '12'], 0,
  'Couches × people per couch.',
  ['There were 3 couches.', 'Up to 3 people could lie on each.', '3 × 3 = 9.'],
  '**9.** Three couches with up to three diners each.', 'Three couches, three people each.')
assert 3 * 3 == 9
q(Q, 2, 'What did most poor Romans eat for dinner?', ['puls, a wheat porridge', 'a whole roast pig', 'stuffed dormice', 'peacock'], 0,
  'The courses were for the wealthy.',
  ['A roast pig, dormice and peacock were banquet food.', 'Most Romans could not afford courses.', 'Their dinner was puls, porridge of ground wheat and water.'],
  '**puls, a wheat porridge.** Vegetables or meat went in when there were any.', 'cēna meant porridge for most people.')
q(Q, 2, 'Which meat was very common at a Roman dinner?', ['Pork', 'Chicken', 'Ostrich', 'Peacock'], 0,
  'One was "kind of rare", and two were for showing off.',
  ['Chicken was fairly rare.', 'Ostrich and peacock were exotic dishes to impress guests.', 'Pork was very common.'],
  '**Pork.** Sometimes a whole roast pig was the star dish.', 'Common: pork. Rare: chicken. Showing off: ostrich, peacock.')
q(Q, 2, 'What was a typical Roman *prandium*?', ['Fish or eggs with vegetables', 'Bread and salt', 'Several courses ending in dessert', 'Honeyed dates and fruit'], 0,
  'prandium was the midday meal.',
  ['Bread and salt was breakfast.', 'Courses and dessert were a rich cēna.', 'Lunch was light: fish or eggs with vegetables.'],
  '**Fish or eggs with vegetables.** Light, like breakfast, but more than bread.', 'prandium: midday.')

q(Q, 3, 'A host invites a senator he wants to honor and two neighbors. Where should the senator recline?',
  ['lectus medius', 'lectus imus', 'lectus summus', 'beside the open side, near the slaves'], 0,
  'The guest of honor has a couch of their own.',
  ['lectus imus is for the host and family.', 'lectus summus is for the regular guests, like the neighbors.', 'The guest of honor goes on lectus medius.'],
  '**lectus medius.** The neighbors are regular guests on lectus summus, and the host keeps lectus imus.', 'Where you lay showed how important you were.')
q(Q, 3, 'A host plans the fercula with seafood, birds and pork. How would they usually be arranged?',
  ['One course for each food type', 'Everything served together at once', 'All of it during the gustātiō', 'Only at the mensae secundae'], 0,
  'The fercula were a series.',
  ['The fercula were several courses, up to seven.', 'They were usually separated by food type.', 'So seafood, birds and pork each get their own course.'],
  '**One course for each food type.** The gustātiō is appetizers and mensae secundae dessert.', 'A series of courses, each its own kind.')
q(Q, 3, 'In the Apicius recipe "salt fish without fish", what is shaped like a fish?',
  ['Ground cooked liver', 'Minced dormouse meat', 'Bread soaked in milk', 'Stoned dates'], 0,
  'The recipe uses rabbit, goat, lamb or chicken.',
  ['The recipe cooks liver.', 'The liver is ground with pepper, garum and oil.', 'Then it is shaped into a fish.'],
  '**Ground cooked liver.** Dormouse meat went into stuffed dormice, and bread and dates into the sweets.', 'A dish pretending to be another dish: a dinner-party trick.')
q(Q, 3, 'Why did a rich host serve ostriches or peacocks?',
  ['To impress the guests', 'Because they were the cheapest meats', 'Because pork was not allowed', 'Because guests of honor ate only birds'], 0,
  'Exotic means unusual and hard to get.',
  ['Pork was very common, so it was allowed.', 'Exotic birds were hard to get, so not cheap.', 'Serving them showed off the host\'s wealth.'],
  '**To impress the guests.** A rare dish showed how rich the host was.', 'A banquet was a show as well as a meal.')

build('ad-astra', C, Q, 'unit-latin-banquet', 'Latin I · The Roman Banquet', 'latin',
  'The class slides on Roman banquets: the triclinium and its three couches, who reclined where, the three meals of the day, the courses of a wealthy cēna and what was served in each, mulsum and garum, and recipes from the Apicius collection.',
  'A Roman dinner shows a whole society at once: where you lay said who you were, and what was served said how rich the host was. The Latin words here (mensa, cēna, lectus) come back in readings about daily life.',
  [('Describe the triclinium, the lectus and who reclined on each couch', 'source'),
   ('Name the three meals of the day and what each one was', 'source'),
   ('Put the courses of a cēna in order and place foods in the right course', 'source'),
   ('Explain what mulsum and garum were', 'source')],
  'Built from the class slide deck "Roman Banquets" in the Latin I folder; its two video links were not watched, so nothing here comes from them, and its pictures are photographs and paintings that add nothing beyond the text. Two things were added and are marked as study suggestions: the U-shaped layout of the couches with the open side where slaves served (the deck draws the couches but does not say which side is open), and the derivative hooks. The slides\' spellings (caput canae, fecula, appitizers) were normalized to caput cēnae, fercula and appetizers. The deck dates Apicius\'s recipes to "~4 C.E."; the collection is usually dated to around the late fourth century C.E., so no question asks for the date.',
  ('Say each Latin word out loud, then try a round.', 12),
  'content/latin-banquet.json', 'Roman Banquets (Latin I class slides, Drive)', 'Roman Banquets class slides (Latin I folder, Drive)',
  offset_hours=3, round_=10, libv_=1)
write('content/latin-banquet.json', lambda u: None)
print('fresh conversions:', sorted(set(USED)))
