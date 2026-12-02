#!/usr/bin/env python3
"""Biology 8 · Unit 7: the Genetics Quiz Review (guide) and Unit 7-2: Punnett
Square Practice.

SOURCES (Biology Unit 7 folder, Drive):
  * "Genetics quiz answer key.pdf": the class's 15-item multiple-choice
    Genetics Quiz plus one extra-credit free response, with the key in bold.
    Rendered with pypdfium2 and read page by page. Every one of the 15 key
    letters was re-derived below by crossing the alleles, and all 15 agree:
    B B C B D A C C C B C D B C A. No key error.
  * The substitute-day plan (a .docx): a cover sheet for the substitute (not
    used, and nobody is named here) and the class's "Genetics practice"
    worksheet: one-gene squares with freckles, snapdragons and blood types,
    blood-donation true/false, the law of segregation, the exception to
    independent assortment, whether a genotype can always be read off the
    look, a dihybrid challenge, sex determination, and a colorblind carrier
    cross. Its picture of a worked dihybrid example (TTGG x ttgg) and the six
    one-gene practice squares were read from the .docx media.

UNIT 1 (unit-bio-u7-quiz) is a guide:true paper replica, built like
bio-quiz1-review.json: options in the paper's order, never balanced, the key
asserted letter for letter, and a hand-checked four-option variant on every
question for the rescue round. Each cross question carries a PARTIAL Punnett
square (the parents' alleles, every box a "?") like the blank squares printed
on the paper, never a filled one. The extra-credit item is a card.

UNIT 2 (unit-bio-u7b) covers what the practice sheet asks that Unit 7-1 does
not teach: dihybrid crosses, a parent whose genotype is uncertain, reading a
genotype from a look, blood donation, sex determination, linked genes, and a
carrier mother. Graded crosses are fresh: none of the sheet's freckles,
snapdragon, AB x O, BO x AO, O x B, TTGg x TtGg or colorblind crosses is in a
graded stem. Built through unit_common.build(), so answers are balanced.

Both units ship LIVE at Chris's instruction (12/2): no `status` field.
"""
import io, json, os, re, sys, time
from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from unit_common import card, q, build, REPO

STAMP = int(time.time() * 1000) - 3 * 3600 * 1000

# ===================================================================== crossing

def pair(a, b):
    """Two alleles of one gene, written dominant-first (Rr, not rR)."""
    return ''.join(sorted([a, b], key=lambda x: (x.islower(), x)))

def gametes(geno):
    """Every allele combination a parent can pass on, one allele per gene.
    'TtGg' -> TG, Tg, tG, tg (the FOIL order)."""
    genes = [geno[i:i + 2] for i in range(0, len(geno), 2)]
    return [''.join(c) for c in product(*genes)]

def combine(g1, g2):
    return ''.join(pair(a, b) for a, b in zip(g1, g2))

def square(p1, p2):
    """All boxes of a Punnett square: p1's gametes down the side, p2's across."""
    return [[combine(s, t) for t in gametes(p2)] for s in gametes(p1)]

def flat(sq): return [c for row in sq for c in row]

def look(geno):
    """Complete dominance per gene: 'D' if a capital is present, else 'r'."""
    return ''.join('D' if any(ch.isupper() for ch in geno[i:i + 2]) else 'r'
                   for i in range(0, len(geno), 2))

def pct(n, d):
    f = Fraction(n, d) * 100
    return int(f) if f.denominator == 1 else float(f)

def P(s): return ('%g' % s) + '%'

# Blood type, in the class's own notation (AO, BO, OO, AB...).
def btype(g):
    s = set(g)
    if s == {'A', 'B'}: return 'AB'
    if 'A' in s: return 'A'
    if 'B' in s: return 'B'
    return 'O'

def bcross(m, f):
    boxes = [a + b for a in m for b in f]
    c = Counter(btype(x) for x in boxes)
    return {t: pct(c[t], 4) for t in ('A', 'AB', 'B', 'O') if c[t]}, boxes

def bgeno(a, b):
    return ''.join(sorted([a, b], key=lambda x: 'ABO'.index(x)))

# X-linked: alleles written 'XN', 'Xn' (mother) and 'XN'/'Xn', 'Y' (father).
SUP = {'N': 'ᴺ', 'n': 'ⁿ', 'H': 'ᴴ', 'h': 'ʰ', 'D': 'ᴰ', 'd': 'ᵈ'}
def xs(a): return 'Y' if a == 'Y' else 'X' + SUP[a[1]]
def xbox(m, f):
    if f == 'Y': return xs(m) + 'Y'
    a, b = sorted([m, f], key=lambda x: (x[1].islower(), x))
    return xs(a) + xs(b)

def xcross(mom, dad):
    boxes = [(m, f) for m in mom for f in dad]
    sons = [b for b in boxes if b[1] == 'Y']
    daus = [b for b in boxes if b[1] != 'Y']
    aff = lambda b: all(a[1].islower() for a in b if a != 'Y')
    carrier = lambda b: (not aff(b)) and any(a[1].islower() for a in b if a != 'Y')
    return {'sons_aff': pct(sum(map(aff, sons)), len(sons)),
            'daus_aff': pct(sum(map(aff, daus)), len(daus)),
            'daus_car': pct(sum(map(carrier, daus)), len(daus)),
            'all_aff': pct(sum(map(aff, boxes)), 4),
            'boxes': boxes}

# Incomplete dominance / codominance: the heterozygote is its own look.
def het_pct(g1, g2, want):
    boxes = [pair(a, b) for a in g1 for b in g2]
    return pct(sum(1 for b in boxes if b == want), 4)

# ======================================================================= tables

def tsq(top, side, cells, title=None, hl=None, note=None):
    """A Punnett square as a table: `top` gametes across, `side` down."""
    t = {'head': [''] + list(top), 'rows': [[s] + list(r) for s, r in zip(side, cells)],
         'rowHead': True}
    if title: t['title'] = title
    if hl: t['hl'] = hl
    if note: t['note'] = note
    return {'table': t}

def blank(top, side, title=None, note=None):
    """The paper's blank square: parents' alleles shown, every box a '?'."""
    return tsq(top, side, [['?'] * len(top) for _ in side], title=title, note=note)

def hl_where(cells, pred):
    """Highlight coordinates in TABLE terms: data rows from 0, column 0 is the
    row header, so a square cell (r, c) is (r, c + 1)."""
    return [[r, c + 1] for r, row in enumerate(cells) for c, v in enumerate(row) if pred(v)]

def chart(title, head, rows, hl=None, note=None, rowHead=True):
    t = {'title': title, 'head': head, 'rows': rows, 'rowHead': rowHead}
    if hl: t['hl'] = hl
    if note: t['note'] = note
    return {'table': t}

def bars(xl, yl, items, ymax, gy):
    """A bar chart from outlined bars (pts series) with each bar labelled."""
    series, pts = [], []
    for i, (lab, h) in enumerate(items, start=1):
        series.append({'type': 'pts', 'pts': [[i - .32, 0], [i - .32, h], [i + .32, h], [i + .32, 0]]})
        pts.append({'x': i, 'y': h, 'label': lab, 'pos': 'ne' if i < len(items) else 'nw'})
    return {'w': [0, len(items) + 1, 0, ymax], 'gx': 1, 'gy': gy, 'xl': xl, 'yl': yl,
            'series': series, 'pts': pts}

# ============================================================ UNIT 1: the quiz

KEY = 'BBCBDACCCBCDBCA'

# -- every key letter, re-derived ----------------------------------------------
_q2 = square('Aa', 'Aa'); assert pct(sum(look(c) == 'r' for c in flat(_q2)), 4) == 25
_q4, _ = bcross('OO', 'AB'); assert set(_q4) == {'A', 'B'}             # O x AB -> A and B
_q7 = xcross(['Xn', 'Xn'], ['XN', 'Y'])
assert _q7['all_aff'] == 50 and _q7['sons_aff'] == 100 and _q7['daus_aff'] == 0
# Q8: the woman does not have hemophilia but her mother did, so her mother
# gave her Xh: she is XH Xh. With an unaffected father (XH Y):
_q8 = xcross(['XH', 'Xh'], ['XH', 'Y'])
assert _q8['daus_aff'] == 0 and _q8['sons_aff'] == 50    # daughters never; sons either way
assert het_pct('Rr', 'RR', 'Rr') == 50                     # Q9: pink x red -> 50% pink
_q12, _ = bcross('AO', 'BO'); assert _q12 == {'A': 25, 'AB': 25, 'B': 25, 'O': 25}
_q14 = square('ww', 'Ww'); assert pct(sum(look(c) == 'D' for c in flat(_q14)), 4) == 50
# Q11 codominant: two capitals, three genotypes, matching option c (FF, FP, PP).
assert sorted({''.join(sorted(a + b)) for a in 'FP' for b in 'FP'}) == ['FF', 'FP', 'PP']

GQ = []

# The paper's question number comes first in each call below; its level
# (1 recall / 2 apply / 3 analyze) is looked up here.
LV = {1: 1, 2: 2, 3: 2, 4: 2, 5: 1, 6: 1, 7: 3, 8: 3, 9: 2, 10: 1, 11: 2, 12: 2, 13: 1, 14: 2, 15: 1}

def gq(num, text, opts, ans_letter, hint, steps, main, tip, variant, graph=None, frm='source'):
    n = len(GQ) + 1
    assert num == n, (num, n)
    lv = LV[n]
    ans = 'ABCD'.index(ans_letter)
    assert ans_letter == KEY[n - 1], (n, ans_letter, KEY[n - 1])
    assert len(opts) == 4 and len(set(opts)) == 4
    assert 3 <= len(steps) <= 6 and main.startswith('**')
    v = variant
    assert len(v['opts']) == 4 and len(set(v['opts'])) == 4 and 0 <= v['ans'] < 4
    assert 3 <= len(v['steps']) <= 6 and v['ex']['main'].startswith('**')
    x = {'id': 'q%d' % n, 'lv': lv, 'from': frm, 'kind': 'mc', 'q': 'Q%d — %s' % (n, text),
         'opts': opts, 'ans': ans, 'hint': hint, 'steps': steps,
         'ex': {'main': main, 'tip': tip}, 'variant': v}
    if graph: x['graph'] = graph
    GQ.append(x)

def var(text, opts, ans, hint, steps, main, graph=None):
    v = {'q': text, 'opts': opts, 'ans': ans, 'hint': hint, 'steps': steps, 'ex': {'main': main}}
    if graph: v['graph'] = graph
    return v

# ---- variants: fresh crosses, each computed --------------------------------
_v2 = square('Rr', 'Rr'); _v2dom = pct(sum(look(c) == 'D' for c in flat(_v2)), 4); assert _v2dom == 75
_v4, _ = bcross('AB', 'AB'); assert _v4 == {'A': 25, 'AB': 50, 'B': 25}
_v7 = xcross(['Xh', 'Xh'], ['XH', 'Y']); assert _v7['daus_car'] == 100 and _v7['sons_aff'] == 100
_v8 = xcross(['XN', 'XN'], ['Xn', 'Y']); assert _v8['sons_aff'] == 0 and _v8['daus_aff'] == 0 and _v8['daus_car'] == 100
_v9 = het_pct('Rr', 'Rr', 'rr'); assert _v9 == 25
_v12, _ = bcross('AO', 'OO'); assert _v12 == {'A': 50, 'O': 50}
_v14 = square('bb', 'BB'); assert pct(sum(look(c) == 'D' for c in flat(_v14)), 4) == 100

gq(1, 'Which of the following words best matches the definition: Observable traits?',
   ['Genotype', 'Phenotype', 'Allele', 'Gene'], 'B',
   'Which word is about what you can SEE, not the letters?',
   ['"Observable" means something you can see or measure about the organism.',
    'A genotype is the pair of allele letters, which you cannot see.',
    'An allele and a gene are pieces of DNA, also unseen.',
    'The observable trait is the phenotype.'],
   '**Phenotype.** It is the trait you can observe: brown hair, pink petals, type O blood. The genotype is the letters behind it.',
   'Pheno- sounds like "show": the phenotype is what shows.',
   var('Which word means the two alleles an organism carries for a gene, such as Tt?',
       ['Phenotype', 'Genotype', 'Karyotype', 'Trait'], 1,
       'The GENotype is the GENes.',
       ['The question is about the letters, not the look.',
        'A phenotype is the look, a karyotype is a picture of all the chromosomes, and a trait is one version of a characteristic.',
        'The pair of allele letters is the genotype.'],
       '**Genotype.** Tt is the code; the tall stem it gives is the phenotype.'))

gq(2, 'If two heterozygous organisms are crossed, what is the probability of the offspring having the recessive phenotype?',
   ['0%', '25%', '50%', '75%'], 'B',
   'Heterozygous means one of each letter, such as Aa. Fill in the four boxes.',
   ['Each parent is heterozygous, so each is Aa and can pass on A or a.',
    'The four boxes are AA, Aa, Aa and aa.',
    'Only aa has no capital letter, so only aa shows the recessive trait.',
    'One box of four is 25%.'],
   '**25%.** An Aa × Aa square gives AA, Aa, Aa, aa. Three boxes have a dominant allele to show; only aa shows the recessive trait.',
   '1 : 2 : 1 for the genotypes becomes 3 : 1 for the looks.',
   var('In tomatoes, red fruit (R) is dominant over yellow fruit (r). Two Rr plants are crossed. What percentage of the offspring are expected to have red fruit?',
       ['25%', '50%', '75%', '100%'], 2,
       'Count every box with at least one capital R.',
       ['Each parent is Rr, so each passes on R or r.',
        'The boxes are RR, Rr, Rr and rr.',
        'RR and both Rr boxes have an R, so they are red: 3 of 4.',
        'Three of four boxes is 75%.'],
       '**75%.** Three of the four boxes carry the dominant R; only rr is yellow.',
       graph=blank(['R', 'r'], ['R', 'r'], title='Rr × Rr: fill it in')),
   graph=blank(['A', 'a'], ['A', 'a'], title='Two heterozygous parents: fill it in'))

gq(3, 'Which of the following is true of a Dominant allele?',
   ['They are better to have than recessives.', 'They are more common than recessives.',
    'They can hide the trait of recessives.', 'All of the above are true.'], 'C',
   'Dominant describes what happens in a heterozygote, nothing more.',
   ['"Dominant" means one copy is enough for its trait to show.',
    'It says nothing about being good: some disease alleles are dominant.',
    'It says nothing about being common: extra fingers (polydactyly) is dominant and rare.',
    'So the two claims about better and more common fail, and "all of them" fails with them.',
    'The true one: a dominant allele can hide the recessive trait.'],
   '**They can hide the trait of recessives.** In Bb the B trait shows and the b trait is hidden. Dominant does not mean better or more common.',
   'Polydactyly is the counterexample worth remembering: dominant and rare.',
   var('Extra fingers or toes (polydactyly) are caused by a dominant allele, yet few people have them. What does this show about dominant alleles?',
       ['A dominant allele always spreads until most people have it',
        'A dominant allele can still be rare in a population',
        'A dominant allele only shows up in boys and men',
        'A dominant allele needs two copies before it shows'], 1,
       'Dominant is about one copy being enough, not about how many people have it.',
       ['Dominant means one copy is enough for the trait to show.',
        'How common an allele is depends on how many people carry it, a different question.',
        'Polydactyly is dominant and uncommon, so dominant does not mean common.'],
       '**A dominant allele can still be rare in a population.** Dominance is about Bb, not about how many people carry the allele.'))

gq(4, 'If a woman with type O blood has children with a man with type AB blood, what blood types are possible for their children?',
   ['Type AB', 'Types A and B', 'Types O and AB', 'Any type'], 'B',
   'Type O is OO. Type AB is AB. What can each pass on?',
   ['A type O mother must be OO, so she always passes on O.',
    'A type AB father passes on either A or B.',
    'The children are AO or BO.',
    'AO is type A and BO is type B, so the possible types are A and B.'],
   '**Types A and B.** OO × AB gives AO and BO only. No child can be O (no second O from the father) or AB (no second letter from the mother).',
   'Write each parent as two letters before you cross.',
   var('Two parents both have type AB blood. Which blood types are possible for their children?',
       ['Type AB only', 'Types A, AB and B', 'Types A and B only', 'Any type, including O'], 1,
       'Each parent can pass on A or B.',
       ['Each parent is AB, so each passes on A or B.',
        'The four boxes are AA, AB, AB and BB.',
        'AA is type A, AB is type AB, BB is type B; there is no O to pass on.',
        'So the children can be A, AB or B.'],
       '**Types A, AB and B.** In a 1 : 2 : 1 ratio; no child can be O, because neither parent carries O.',
       graph=blank(['A', 'B'], ['A', 'B'], title='AB × AB: fill it in')),
   graph=blank(['A', 'B'], ['O', 'O'], title='Type O mother × type AB father: fill it in'))

gq(5, 'A trait that is controlled by multiple different genes is said to be',
   ['Incompletely dominant', 'Codominant', 'Dominant', 'Polygenic'], 'D',
   'Poly- means many.',
   ['The trait depends on several genes, not one gene with two alleles.',
    'Incomplete dominance, codominance and dominance all describe two alleles of ONE gene.',
    'Many genes adding up is called polygenic.'],
   '**Polygenic.** Poly = many, genic = genes. Height and skin color are polygenic, which is why they come in a smooth range.',
   'One gene: dominant, codominant or incomplete. Many genes: polygenic.',
   var('Human eye color comes in many shades because several different genes each add to it. Which term describes a trait like this?',
       ['Codominant', 'Polygenic', 'Sex-linked', 'Recessive'], 1,
       'Count the genes involved.',
       ['The trait is shaped by several genes at once.',
        'Codominant and recessive describe the alleles of one gene; sex-linked means on the X or Y.',
        'A trait built from many genes is polygenic.'],
       '**Polygenic.** Many genes each nudge the trait, so it varies smoothly instead of falling into two or three neat groups.'))

gq(6, 'Chromosome number 9 is an example of a(n)',
   ['Autosome', 'Sex chromosome', 'Gene', 'Allele'], 'A',
   'Which chromosomes are numbered 1 to 22?',
   ['A human karyotype has 23 pairs of chromosomes.',
    'Pairs 1 to 22 are the same in males and females and are called autosomes.',
    'Pair 23 is the sex chromosomes, X and Y.',
    'Chromosome 9 is one of the numbered pairs, so it is an autosome.'],
   '**Autosome.** Chromosomes 1 to 22 are autosomes; only the X and Y are sex chromosomes. A gene and an allele are pieces of a chromosome, not whole ones.',
   'Numbered means autosome; lettered (X, Y) means sex chromosome.',
   var('A human karyotype shows 22 pairs that look the same in males and females, plus one pair that differs. What are the 22 matching pairs called?',
       ['Sex chromosomes', 'Autosomes', 'Alleles', 'Genes'], 1,
       'They are numbered 1 to 22.',
       ['The one pair that differs is the X and Y, the sex chromosomes.',
        'Alleles and genes are much smaller than whole chromosomes.',
        'The 22 numbered pairs are the autosomes.'],
       '**Autosomes.** Every chromosome that is not an X or a Y is an autosome.'))

gq(7, 'Colorblindness is an X-linked recessive trait. What is the probability of a colorblind female and a normal-vision male having a colorblind child?',
   ['0%', '25%', '50%', '100%'], 'C',
   'A colorblind female must be XⁿXⁿ. Which children get her Xⁿ and nothing to hide it?',
   ['A colorblind female has two recessive X\'s: XⁿXⁿ.',
    'A normal-vision male is XᴺY.',
    'Every daughter gets Xⁿ from her mother and Xᴺ from her father: XᴺXⁿ, a carrier with normal vision.',
    'Every son gets Xⁿ from his mother and Y from his father: XⁿY, colorblind.',
    'Two of the four boxes (both sons) are colorblind: 50%.'],
   '**50%.** XⁿXⁿ × XᴺY gives XᴺXⁿ, XᴺXⁿ, XⁿY, XⁿY. Every son is colorblind and no daughter is, so half of the children are.',
   'In an X-linked cross, read the sons and daughters separately, then add them up.',
   var('Hemophilia is an X-linked recessive trait. A woman with hemophilia (XʰXʰ) and a man without it (XᴴY) have children. What percentage of their DAUGHTERS are expected to be carriers?',
       ['0%', '25%', '50%', '100%'], 3,
       'Every daughter gets one X from each parent.',
       ['Each daughter gets Xʰ from her mother, since that is all the mother has.',
        'Each daughter gets Xᴴ from her father.',
        'So every daughter is XᴴXʰ: no hemophilia, but a carrier.',
        'That is 100% of the daughters.'],
       '**100%.** Every daughter is XᴴXʰ, a carrier. (Every son is XʰY and has hemophilia.)',
       graph=blank(['Xᴴ', 'Y'], ['Xʰ', 'Xʰ'], title='XʰXʰ mother × XᴴY father: fill it in')),
   graph=blank(['Xᴺ', 'Y'], ['Xⁿ', 'Xⁿ'], title='Colorblind mother × normal father: fill it in',
               note='N = normal vision, n = colorblind'))

gq(8, 'Hemophilia is a recessive X-linked trait. Which phenotypes are possible for the children of a woman who doesn’t have hemophilia, but whose mother did, and a man without hemophilia?',
   ['Females with and without hemophilia, males with and without hemophilia',
    'Females with hemophilia, males without hemophilia',
    'Females without hemophilia, males with and without hemophilia',
    'Females without hemophilia, males with hemophilia'], 'C',
   'Her mother had hemophilia (XʰXʰ). Which X did she have to pass on?',
   ['A mother with hemophilia is XʰXʰ, so she gave her daughter an Xʰ.',
    'That daughter does not have hemophilia, so her other X is Xᴴ: she is XᴴXʰ, a carrier.',
    'The man without hemophilia is XᴴY, so every daughter gets his Xᴴ and none can have hemophilia.',
    'Sons get Y from him and either Xᴴ or Xʰ from her, so a son can go either way.',
    'Females without hemophilia, males with and without it.'],
   '**Females without hemophilia, males with and without hemophilia.** XᴴXʰ × XᴴY gives XᴴXᴴ, XᴴXʰ, XᴴY, XʰY. The father\'s Xᴴ protects every daughter.',
   'The grandmother tells you the mother\'s genotype; that is the whole trick.',
   var('Colorblindness is X-linked recessive. A colorblind man (XⁿY) and a woman with two normal-vision alleles (XᴺXᴺ) have children. Which phenotypes are possible?',
       ['Every child has normal vision',
        'Colorblind daughters and normal sons',
        'Normal daughters and colorblind sons',
        'Some colorblind children of each sex'], 0,
       'Every child gets an Xᴺ from the mother.',
       ['The mother can only pass on Xᴺ.',
        'Daughters are XᴺXⁿ: normal vision, carriers.',
        'Sons are XᴺY: normal vision, since their only X came from their mother.',
        'So every child has normal vision.'],
       '**Every child has normal vision.** The daughters carry the father\'s Xⁿ but have their mother\'s Xᴺ to hide it; the sons get no X from him at all.',
       graph=blank(['Xⁿ', 'Y'], ['Xᴺ', 'Xᴺ'], title='XᴺXᴺ mother × XⁿY father: fill it in')),
   graph=blank(['Xᴴ', 'Y'], ['?', '?'], title='Mother (work out her alleles) × XᴴY father',
               note='H = no hemophilia, h = hemophilia'))

gq(9, 'Snapdragons are a species of flower where petal color is an incomplete dominant trait controlled by a single gene. There is an allele for red pigment (R) and an allele for no pigment (r). What percentage of offspring are likely to have pink flowers from a parent with pink flowers and a parent with red flowers?',
   ['0%', '25%', '50%', '100%'], 'C',
   'In incomplete dominance, pink is the blend: Rr.',
   ['Red is RR, pink is the blend Rr, and white is rr.',
    'Pink × red is Rr × RR.',
    'The boxes are RR, RR, Rr, Rr.',
    'Two of four are Rr, pink: 50%.'],
   '**50%.** Rr × RR gives two RR (red) and two Rr (pink). With incomplete dominance the heterozygote is its own in-between look.',
   'Incomplete dominance: write the blend as the heterozygote, then count it like any other genotype.',
   var('In four-o\'clock flowers, red (R) and no-pigment (r) alleles show incomplete dominance, so Rr is pink. Two pink plants are crossed. What percentage of the offspring are expected to be white?',
       ['0%', '25%', '50%', '75%'], 1,
       'White has no red pigment allele at all.',
       ['Pink × pink is Rr × Rr.',
        'The boxes are RR (red), Rr, Rr (pink) and rr (white).',
        'One box of four is white: 25%.'],
       '**25%.** Pink × pink gives 1 red : 2 pink : 1 white, so a quarter are white.',
       graph=blank(['R', 'r'], ['R', 'r'], title='Pink × pink: fill it in')),
   graph=blank(['R', 'R'], ['R', 'r'], title='Red parent (across) × pink parent (down): fill it in'))

gq(10, 'Which of the following is a phenotype?',
   ['Rr', 'Brown hair', 'Homozygous dominant', 'R'], 'B',
   'Which option could you see by looking at someone?',
   ['Rr is a genotype, the pair of letters.',
    'Homozygous dominant describes a genotype (RR).',
    'R is one allele.',
    'Brown hair is something you can observe, so it is the phenotype.'],
   '**Brown hair.** It is the observable trait. The rest are ways of writing the genes behind it.',
   'Letters or "-zygous" words describe genotypes; a description of the look is a phenotype.',
   var('Which of these describes a phenotype rather than a genotype?',
       ['Tt', 'Heterozygous', 'Curly hair', 't'], 2,
       'Look for the option you could see.',
       ['Tt is a genotype and t is a single allele.',
        'Heterozygous describes a genotype, two different alleles.',
        'Curly hair is what you can observe, so it is the phenotype.'],
       '**Curly hair.** The only observable trait in the list.'))

gq(11, 'In dogs, ear floppiness has two co-dominant alleles. Which genotypes are possible?',
   ['ff, Ff, FF', 'fp, Fp, Pf, PF', 'FF, FP, PP', 'pp, Pp, PP'], 'C',
   'In codominance, neither allele is recessive, so neither gets a lowercase letter.',
   ['Codominant alleles both show in full, so both are written with capital letters.',
    'Call them F (floppy) and P (pointed).',
    'The possible pairs are FF, FP and PP; FP and PF are the same genotype.',
    'So the answer is FF, FP, PP.'],
   '**FF, FP, PP.** Two different capitals mark codominant alleles; a lowercase letter would claim one is recessive.',
   'Two different capital letters is the code for codominance.',
   var('In a flower, red (R) and white (W) alleles are codominant. Which list gives every possible genotype?',
       ['RR, Rr, rr', 'RR, RW, WW', 'rw, Rw, RW', 'RW only'], 1,
       'Codominant alleles both get capitals.',
       ['Both alleles show in full, so neither is written lowercase.',
        'The pairs are RR, RW and WW (WR is the same as RW).',
        'So every genotype is RR, RW or WW.'],
       '**RR, RW, WW.** Three genotypes, three looks: red, red-and-white, white.'))

gq(12, 'A type A parent has children with a type B parent. What blood types are possible in their children, and in what ratio if the parents are both assumed to be heterozygous?',
   ['25% type A, 50% type AB, 25% type B', '50% type A, 50% type B',
    '50% type AB, 50% type O', '25% of each type'], 'D',
   'Heterozygous type A is AO; heterozygous type B is BO.',
   ['A heterozygous type A parent is AO; a heterozygous type B parent is BO.',
    'Cross them: AB, AO, BO and OO.',
    'AB is type AB, AO is type A, BO is type B, OO is type O.',
    'Each type fills one box of four: 25% of each type.'],
   '**25% of each type.** AO × BO gives AB, AO, BO, OO, one of each blood type.',
   'Two heterozygous blood parents can have a child of any type.',
   var('A heterozygous type A parent (AO) has children with a type O parent (OO). Which blood types are possible, and in what ratio?',
       ['100% type A', '50% type A, 50% type O', '25% of each type', '75% type A, 25% type O'], 1,
       'The type O parent only passes on O.',
       ['The type A parent passes on A or O; the type O parent passes on O.',
        'The boxes are AO, AO, OO, OO.',
        'AO is type A and OO is type O, two boxes each.',
        '50% type A, 50% type O.'],
       '**50% type A, 50% type O.** Half the boxes are AO and half are OO.',
       graph=blank(['O', 'O'], ['A', 'O'], title='AO × OO: fill it in')),
   graph=blank(['A', 'O'], ['B', 'O'], title='Type A (AO) × type B (BO): fill it in'))

gq(13, 'Which of the following is a dominant allele?',
   ['r', 'R', 'Blue eyes', 'Rr'], 'B',
   'One letter is one allele; the capital is dominant.',
   ['An allele is written as a single letter.',
    'Rr is two letters, a genotype; blue eyes is a phenotype.',
    'Of r and R, the capital R is dominant.'],
   '**R.** A single capital letter is a dominant allele; the lowercase r is recessive.',
   'One letter = allele; two letters = genotype.',
   var('Which of the following is a recessive allele?',
       ['t', 'T', 'Tt', 'Tall stems'], 0,
       'One lowercase letter.',
       ['A single letter is one allele.',
        'Tt is a genotype and "tall stems" is a phenotype.',
        'The lowercase t is the recessive allele.'],
       '**t.** Lowercase marks the recessive allele; T is dominant.'))

gq(14, 'Having a widow’s peak is a dominant trait. What is the probability that someone with a flat hair line and someone who is a carrier have a child with a widow’s peak?',
   ['0%', '25%', '50%', '100%'], 'C',
   'Flat hairline is recessive, so ww. A "carrier" here means heterozygous: Ww.',
   ['A flat hairline is the recessive trait, so that parent is ww.',
    'The carrier is heterozygous, Ww (and has a widow\'s peak, since W is dominant).',
    'The boxes are Ww, Ww, ww, ww.',
    'The two Ww boxes have a widow\'s peak: 50%.'],
   '**50%.** ww × Ww gives two Ww (widow\'s peak) and two ww (flat). Half the children are expected to have a widow\'s peak.',
   'For a dominant trait, a "carrier" is a heterozygote, and it shows the trait.',
   var('In mice, black fur (B) is dominant over white fur (b). A white mouse is crossed with a homozygous black mouse. What percentage of the offspring are expected to be black?',
       ['0%', '25%', '50%', '100%'], 3,
       'Homozygous black is BB, so every baby gets a B.',
       ['White is recessive, so the white mouse is bb.',
        'Homozygous black is BB.',
        'Every box is Bb, which has a B and so is black.',
        'Four of four boxes: 100%.'],
       '**100%.** bb × BB gives Bb in every box, and every Bb mouse is black.',
       graph=blank(['B', 'B'], ['b', 'b'], title='bb × BB: fill it in')),
   graph=blank(['W', 'w'], ['w', 'w'], title='Carrier (across) × flat hairline (down): fill it in'))

gq(15, 'Which word describes a version of a gene?',
   ['Allele', 'Trait', 'Karyotype', 'Phenotype'], 'A',
   'You carry two of these for every gene.',
   ['A gene is a stretch of DNA for one characteristic.',
    'Different versions of that gene are its alleles.',
    'A trait and a phenotype are the look; a karyotype is a picture of all the chromosomes.',
    'So a version of a gene is an allele.'],
   '**Allele.** B and b are two alleles of the same fur-color gene.',
   'Alleles are alternatives.',
   var('In a genotype such as Bb, what is each letter called?',
       ['A phenotype', 'An allele', 'A karyotype', 'A chromosome'], 1,
       'Each letter is one version of the gene.',
       ['Bb is the genotype: two letters.',
        'Each letter is one version of the gene, inherited from one parent.',
        'One version of a gene is an allele.'],
       '**An allele.** Bb is two alleles; together they make the genotype.'))

assert ''.join('ABCD'[x['ans']] for x in GQ) == KEY
# No question on the quiz attaches a FILLED square: every box is '?'.
for x in GQ:
    for g in (x.get('graph'), x['variant'].get('graph')):
        if g: assert all(c == '?' for r in g['table']['rows'] for c in r[1:]), x['id']

# ---- cards: every cross type, as a square, with FRESH examples -------------
GC = []
def gcard(term, d, hint, graph=None, frm='added'):
    card(GC, term, d, hint=hint, frm=frm)
    if graph: GC[-1]['graph'] = graph

_tt = square('Tt', 'Tt')
gcard('Genotype or phenotype?',
      "**The genotype is the letters; the phenotype is what you can observe.**\n"
      "• Two genotypes can share one phenotype: TT and Tt are both tall\n"
      "• Words like heterozygous and homozygous describe genotypes",
      'Pheno- sounds like "show".',
      chart('Pea stem height (T = tall)', ['Genotype', 'Phenotype'],
            [['TT', 'Tall'], ['Tt', 'Tall'], ['tt', 'Short']], hl=[[1, 1]],
            note='TT and Tt: two genotypes, one look'), frm='source')

gcard('Allele, gene, chromosome',
      "**An allele is one version of a gene; a gene sits on a chromosome.**\n"
      "• One letter (T) is an allele; two letters (Tt) are a genotype\n"
      "• A capital letter is dominant, lowercase is recessive",
      'Count the letters: one is an allele, two is a genotype.',
      chart('What each symbol means', ['Written', 'It is'],
            [['T', 'A dominant allele'], ['t', 'A recessive allele'],
             ['Tt', 'A genotype'], ['Tall stem', 'A phenotype']]), frm='source')

gcard('Two heterozygous parents',
      "**Tt × Tt gives 1 TT : 2 Tt : 1 tt, so 3 show the dominant trait and 1 in 4 (25%) shows the recessive one.**\n"
      "• Only the box with no capital letter shows the recessive trait",
      'Hetero × hetero: 3 : 1.',
      tsq(['T', 't'], ['T', 't'], _tt, title='Tt × Tt (T = tall, t = short)',
          hl=hl_where(_tt, lambda c: look(c) == 'r'), note='3 tall : 1 short (the pink box)'),
      frm='source')
assert pct(sum(look(c) == 'r' for c in flat(_tt)), 4) == 25

gcard('What a dominant allele can do',
      "**A dominant allele can hide the recessive trait in a heterozygote, and that is all \"dominant\" means.**\n"
      "• Not better to have: some disease alleles are dominant\n"
      "• Not more common: polydactyly (extra fingers) is dominant and rare",
      'Dominant describes Bb, not who wins in nature.',
      chart('Is it true of every dominant allele?', ['Claim', 'True?'],
            [['It can hide the recessive trait', 'Yes'], ['It is better to have', 'No'],
             ['It is more common', 'No']], hl=[[0, 1]]), frm='source')

_bc = [[bgeno(s, t) for t in 'AB'] for s in 'AA']
gcard('A blood cross with a type AB parent',
      "**An AB parent passes on A or B; a homozygous partner passes the same letter every time.**\n"
      "• AA × AB gives AA (type A) and AB (type AB), half each\n"
      "• Write each parent's two letters first, then cross",
      'AB always splits: A to one child, B to another.',
      tsq(['A', 'B'], ['A', 'A'], _bc, title='Type A (AA) × type AB',
          note='2 type A : 2 type AB'), frm='source')
_bcv, _ = bcross('AA', 'AB'); assert _bcv == {'A': 50, 'AB': 50}

gcard('Blood genotypes and types',
      "**A and B are codominant and O is recessive, so six genotypes make four blood types.**\n"
      "• Type O must be OO; type AB must be AB\n"
      "• Type A can be AA or AO, and type B can be BB or BO",
      'O only shows when it is alone: OO.',
      chart('Genotype → blood type', ['Genotype', 'Blood type'],
            [['AA', 'A'], ['AO', 'A'], ['BB', 'B'], ['BO', 'B'], ['AB', 'AB'], ['OO', 'O']]),
      frm='source')
assert all(btype(g) == t for g, t in [('AA', 'A'), ('AO', 'A'), ('BB', 'B'), ('BO', 'B'), ('AB', 'AB'), ('OO', 'O')])

# A polygenic bar chart: 3 genes, 2 alleles each -> 6 "tall" alleles, 64 combos.
_poly = [comb(6, k) for k in range(7)]
assert _poly == [1, 6, 15, 20, 15, 6, 1] and sum(_poly) == 64
_pg = bars('Number of "tall" alleles (of 6)', 'Children out of 64',
           [('', h) for h in _poly], 22, 5)
_pg['pts'] = [{'x': 4, 'y': 20, 'label': 'most in the middle'}]
_pg['w'] = [0, 8, 0, 22]
gcard('Polygenic trait',
      "**A trait controlled by many genes, each adding a little, such as height or skin color.**\n"
      "• It comes in a smooth range, with most people near the middle\n"
      "• One gene with two alleles gives two or three groups; many genes give a curve",
      'Poly = many.',
      _pg, frm='source')

gcard('Autosomes and sex chromosomes',
      "**Chromosomes 1 to 22 are autosomes; pair 23, the X and Y, are the sex chromosomes.**\n"
      "• Autosomes look the same in males and females\n"
      "• Females are XX and males are XY",
      'Numbered = autosome; lettered = sex chromosome.',
      chart('The 23 pairs', ['Pairs', 'Name'],
            [['1 to 22', 'Autosomes'], ['23', 'Sex: XX or XY']],
            note='Autosomes match in males and females'),
      frm='source')

_xd = xcross(['XD', 'Xd'], ['XD', 'Y'])
_xdc = [[xbox(m, f) for f in ['XD', 'Y']] for m in ['XD', 'Xd']]
gcard('X-linked recessive crosses',
      "**Put the father's X and Y across and the mother's two X's down, then read sons and daughters separately.**\n"
      "• A son's only X comes from his mother, so nothing can hide a recessive allele\n"
      "• A daughter with one recessive X is a carrier",
      'Sons: mother\'s X decides it. Daughters: both X\'s count.',
      tsq(['Xᴰ', 'Y'], ['Xᴰ', 'Xᵈ'], _xdc, title='Carrier mother × unaffected father',
          hl=hl_where(_xdc, lambda c: c == 'XᵈY'), note='d = a recessive X-linked allele: half the sons affected, no daughters'),
      frm='source')
assert _xd['sons_aff'] == 50 and _xd['daus_aff'] == 0 and _xd['daus_car'] == 50

gcard('A grandmother gives the clue',
      "**If a woman's mother had an X-linked recessive trait, the woman got one recessive X from her.**\n"
      "• If she does not show the trait herself, she must be a carrier\n"
      "• Her sons then have a 50% chance of the trait",
      'An affected mother has only recessive X\'s to give.',
      chart('Three generations', ['Who', 'Genotype'],
            [['Grandma, affected', 'XʰXʰ'], ['Mom, unaffected', 'XᴴXʰ'], ['Her sons', 'XᴴY or XʰY']],
            hl=[[1, 1]], note='Mom got an Xʰ from Grandma, so she is a carrier'), frm='source')

_id = [[pair(s, t) for t in 'Rr'] for s in 'Rr']
gcard('Incomplete dominance',
      "**The heterozygote is a blend of the two, such as pink from red and white.**\n"
      "• Rr is its own in-between look, so count it as its own group\n"
      "• Rr × Rr gives 1 red : 2 pink : 1 white",
      'In-between = incomplete.',
      tsq(['R', 'r'], ['R', 'r'], _id, title='Pink × pink four-o\'clocks',
          hl=hl_where(_id, lambda c: c == 'Rr'), note='1 red : 2 pink (pink boxes) : 1 white'), frm='source')
assert het_pct('Rr', 'Rr', 'Rr') == 50

gcard('Codominance and how it is written',
      "**Both alleles show in full, so both are written as capital letters, such as R and W.**\n"
      "• RR, RW and WW are the three genotypes, each with its own look\n"
      "• A lowercase letter would wrongly claim one allele is recessive",
      'Two different capitals = codominant.',
      chart('Codominant flower color', ['Genotype', 'Look'],
            [['RR', 'Red'], ['RW', 'Red and white patches'], ['WW', 'White']], hl=[[1, 1]]),
      frm='source')

_ao = [[bgeno(s, t) for t in 'AO'] for s in 'AO']
gcard('Two heterozygous type A parents',
      "**AO × AO gives 3 type A : 1 type O, so two type A parents can have a type O child.**\n"
      "• O is recessive, so it hides behind A until a child gets two O's",
      'O can skip a generation.',
      tsq(['A', 'O'], ['A', 'O'], _ao, title='AO × AO',
          hl=hl_where(_ao, lambda c: c == 'OO'), note='3 type A : 1 type O (pink box)'), frm='source')
_aov, _ = bcross('AO', 'AO'); assert _aov == {'A': 75, 'O': 25}

gcard('A "carrier" of a dominant trait',
      "**For a dominant trait, a carrier is a heterozygote, and it shows the trait.**\n"
      "• \"Carrier\" usually means hiding a recessive allele; with a dominant trait, the heterozygote is not hiding anything\n"
      "• Heterozygous × homozygous recessive gives 50% with the trait",
      'Hetero × recessive: half and half.',
      tsq(['D', 'd'], ['d', 'd'], [[pair('d', 'D'), 'dd'], [pair('d', 'D'), 'dd']],
          title='Dimples: Dd × dd', note='2 with dimples : 2 without'), frm='source')
assert pct(sum(look(c) == 'D' for c in flat(square('dd', 'Dd'))), 4) == 50

gcard('Extra credit: sex-chromosome conditions',
      "**Nondisjunction in meiosis can leave an egg or sperm with an extra or missing sex chromosome.**\n"
      "• Trisomy X (XXX), XYY syndrome (XYY), Klinefelter syndrome (XXY), Turner syndrome (one X)\n"
      "• Down syndrome is three copies of chromosome 21, an autosome, so it is not one of these",
      'Count the X\'s and Y\'s.',
      chart('Sex chromosomes in each condition', ['Condition', 'Sex chromosomes'],
            [['Trisomy X', 'XXX'], ['XYY syndrome', 'XYY'], ['Klinefelter syndrome', 'XXY'],
             ['Turner syndrome', 'X'], ['Down syndrome', 'XX or XY (extra chromosome 21)']],
            hl=[[4, 0]]), frm='source')

for c in GC:
    assert c['def'].startswith('**')
    g = c.get('graph')
    if g and 'table' in g:
        for r in g['table']['rows']:
            assert len(r) == len(g['table']['head']), (c['term'], r)

QUIZ_NOTE = (
    "Built from her Biology Unit 7 folder: the class's 15-question Genetics Quiz and its key. Like the Unit 1 "
    "Quiz Review, this is the paper as issued: the questions and options are in the paper's order, so she can "
    "enter the letters she circled on the grid and the app grades them instantly, walks her through any misses, "
    "and offers a fresh rescue question for each. The paper's own question 10 is printed '10. 4) Which...'; the "
    "stray '4)' is left out. The extra-credit question (a sex-chromosome condition from nondisjunction) is not "
    "multiple choice, so it is a card instead.\n\n"
    "Every answer in the key was worked out again by crossing the alleles, and all 15 agree with it. Two small "
    "things are worth a word. Question 3's key is 'they can hide the trait of recessives', not 'all of the above', "
    "which matches what Unit 7-1 already teaches. Question 14 calls a heterozygote for widow's peak a 'carrier': "
    "for a dominant trait that person SHOWS the trait, which is different from how 'carrier' is usually used, so a "
    "card spells it out. Question 11 treats dog ear floppiness as codominant, which Unit 7-1's note had queried "
    "from the lecture slides; the quiz confirms the class's label, and the question only asks how codominant "
    "genotypes are written.\n\n"
    "Each cross question carries a blank Punnett square with the parents' letters, like the empty squares on "
    "the paper; the boxes are left as '?' so the picture never gives the answer away. The cards teach each cross "
    "type with a filled square, using different examples from the quiz's own. This was read for its questions "
    "only; nothing here records how anyone did on it.")

quiz = {
    'id': 'unit-bio-u7-quiz', 'type': 'unit', 'updatedAt': STAMP, 'libv': 1,
    'classId': 'bio', 'quarter': 2, 'book': True, 'order': 1, 'guide': True,
    'title': 'Biology 8 · Unit 7 Genetics Quiz Review',
    'srcName': 'Genetics Quiz answer key (Biology 8 · Unit 7, Drive)',
    'source': 'Biology 8, the Unit 7 Genetics Quiz, imported as issued',
    'summary': {'text': 'The class\'s Genetics Quiz, question for question: vocabulary (phenotype, allele, autosome, '
                'polygenic), one-gene crosses, blood types, incomplete dominance and codominance, and X-linked '
                'crosses for colorblindness and hemophilia.', 'from': 'source'},
    'why': {'text': 'Every cross on this quiz is the same move: write each parent\'s two letters, fill the four '
            'boxes, and count. Working the paper\'s own questions again, then a fresh version of each one you '
            'missed, makes that move automatic.', 'from': 'added'},
    'objectives': [
        {'text': 'Tell a genotype from a phenotype, and an allele from a gene.', 'from': 'source'},
        {'text': 'Use a Punnett square to find a percentage for a one-gene cross, including blood types.', 'from': 'source'},
        {'text': 'Work out X-linked crosses for sons and daughters separately.', 'from': 'source'},
        {'text': 'Name the pattern: dominant, incomplete, codominant or polygenic.', 'from': 'source'}],
    'parentNote': {'text': QUIZ_NOTE, 'from': 'added'},
    'nextUp': {'text': 'If you have the paper, enter what you circled; otherwise work it here. Sketch the square '
               'for every cross question before you choose.', 'minutes': 20, 'from': 'added'},
    'cards': GC, 'questions': GQ,
}
io.open(os.path.join(REPO, 'content/bio-unit-7-quiz.json'), 'w', encoding='utf-8').write(
    json.dumps({'v': 4, 'records': {quiz['id']: quiz}}, ensure_ascii=False, indent=1))
print('bio-unit-7-quiz.json           %2d cards · %2d questions (guide, key %s)' % (len(GC), len(GQ), KEY))

# ===================================================== UNIT 2: Punnett practice

C, Q = [], []
def pcard(term, d, hint, graph=None, frm='source'):
    card(C, term, d, hint=hint, frm=frm)
    if graph: C[-1]['graph'] = graph

def pq(lv, text, opts, ans, hint, steps, main, tip, graph=None, frm='source'):
    q(Q, lv, text, opts, ans, hint, steps, main, tip, frm=frm)
    if graph: Q[-1]['graph'] = graph

# The six one-gene crosses on the practice sheet, counted.
SIX = [('AA', 'AA'), ('AA', 'Aa'), ('AA', 'aa'), ('Aa', 'AA'), ('Aa', 'Aa'), ('Aa', 'aa')]
_six_rows = []
for a, b in SIX:
    c = Counter(flat(square(a, b)))
    dom = pct(sum(look(x) == 'D' for x in flat(square(a, b))), 4)
    _six_rows.append(['%s × %s' % (a, b), '%d : %d : %d' % (c['AA'], c['Aa'], c['aa']), P(dom)])
assert [r[2] for r in _six_rows] == ['100%', '100%', '100%', '100%', '75%', '50%']
pcard('The six one-gene crosses',
      "**Every one-gene cross with complete dominance is one of six, and only Aa × Aa and Aa × aa can give the recessive look.**\n"
      "• A cross with an AA parent always gives 100% dominant\n"
      "• Count boxes for genotypes, then group them for looks",
      'An AA parent hides everything.',
      chart('Boxes out of 4', ['Cross', 'AA : Aa : aa', 'Dominant'], _six_rows,
            hl=[[4, 2], [5, 2]]))

pcard('You cannot always read a genotype from a look',
      "**A dominant look can come from two genotypes (BB or Bb), so the look alone does not tell you which.**\n"
      "• A recessive look always tells you: it must be bb\n"
      "• A test cross with a bb partner can tell them apart",
      'Recessive look = certain; dominant look = BB or Bb.',
      chart('Black fur (B) is dominant', ['Look', 'Possible genotypes'],
            [['Black', 'BB or Bb'], ['White', 'bb only']], hl=[[0, 1]]))

_tc_bb = square('BB', 'bb'); _tc_Bb = square('Bb', 'bb')
assert all(look(c) == 'D' for c in flat(_tc_bb)) and pct(sum(look(c) == 'r' for c in flat(_tc_Bb)), 4) == 50
pcard('The test cross',
      "**Cross the unknown dominant-looking parent with a homozygous recessive one: any recessive offspring proves it is heterozygous.**\n"
      "• BB × bb: every baby shows the dominant trait\n"
      "• Bb × bb: about half show the recessive trait",
      'One recessive baby settles it.',
      tsq(['b', 'b'], ['B', 'b'], _tc_Bb, title='If the black parent is Bb (× bb)',
          hl=hl_where(_tc_Bb, lambda c: c == 'bb'), note='2 black : 2 white; a BB parent would give 4 black'))

# Uncertain parent: equally likely homozygous or heterozygous. Fresh version
# on the card: a tall pea plant (TT or Tt) crossed with a SHORT one.
_u1 = pct(sum(look(c) == 'D' for c in flat(square('TT', 'tt'))), 4)
_u2 = pct(sum(look(c) == 'D' for c in flat(square('Tt', 'tt'))), 4)
_uavg = (_u1 + _u2) / 2
assert (_u1, _u2, _uavg) == (100, 50, 75)
pcard('When a parent could be either genotype',
      "**Work a square for each possible genotype, then average the answers when both are equally likely.**\n"
      "• Tall (TT or Tt) × short (tt): 100% tall if TT, 50% if Tt\n"
      "• Equally likely, so the overall chance is (100% + 50%) ÷ 2 = 75%",
      'Two squares, then the average.',
      chart('Tall parent × short parent', ['If the tall parent is', 'Chance of a tall child'],
            [['TT', P(_u1)], ['Tt', P(_u2)], ['Equally likely: average', P(_uavg)]], hl=[[2, 1]]))

pcard('Dihybrid cross',
      "**A cross that follows two genes at once, so each parent's gametes carry one allele of EACH gene.**\n"
      "• A parent who is heterozygous for both genes makes four kinds of gamete\n"
      "• Four gametes across × four down = a 16-box square",
      'Di = two genes.')

_g = gametes('PpCc'); assert _g == ['PC', 'Pc', 'pC', 'pc']
pcard('Making gametes for two genes',
      "**Take one letter from each gene, in every combination: PpCc makes PC, Pc, pC and pc.**\n"
      "• Like FOIL: first, outer, inner, last\n"
      "• A gamete never carries both letters of one gene",
      'One P-letter and one C-letter per gamete.',
      chart('Gametes from PpCc', ['P allele', 'C allele', 'Gamete'],
            [['P', 'C', 'PC'], ['P', 'c', 'Pc'], ['p', 'C', 'pC'], ['p', 'c', 'pc']]))

DI = square('PpCc', 'PpCc')
_di = Counter(look(c) for c in flat(DI))
assert (_di['DD'], _di['Dr'], _di['rD'], _di['rr']) == (9, 3, 3, 1)
_fr = lambda n: '%d/16' % n
_mt = [[_fr(_di['DD']), _fr(_di['Dr'])], [_fr(_di['rD']), _fr(_di['rr'])]]
assert _mt == [['9/16', '3/16'], ['3/16', '1/16']]
pcard('The 9 : 3 : 3 : 1 ratio',
      "**Two parents heterozygous for both genes give 9 with both dominant traits, 3 and 3 with one of each, and 1 with both recessive.**\n"
      "• In tomatoes, purple stem (P) and cut leaves (C) are dominant\n"
      "• Each gene alone is 3 : 1, so multiply: ¾ × ¾ = 9/16, down to ¼ × ¼ = 1/16 for ppcc",
      '9 + 3 + 3 + 1 = 16 boxes.',
      chart('PpCc × PpCc tomatoes, gene by gene', ['', 'Cut (¾)', 'Potato (¼)'],
            [['Purple (¾)'] + _mt[0], ['Green (¼)'] + _mt[1]], hl=[[1, 2]],
            note='Each cell is a share of the 16-box square: 9 : 3 : 3 : 1'))

_bar = [('purple, cut', 90), ('purple, potato', 30), ('green, cut', 30), ('green, potato', 10)]
assert [n for _, n in _bar] == [160 * k // 16 for k in (9, 3, 3, 1)]
_dbar = bars('Expected seedlings out of 160', 'Seedlings', [(l + ' ' + str(n), n) for l, n in _bar], 110, 20)
_dbar['w'] = [0, 5, 0, 110]
pcard('A dihybrid ratio as real numbers',
      "**Multiply each part of 9 : 3 : 3 : 1 by the total ÷ 16 to predict real counts.**\n"
      "• Out of 160 seedlings: 90, 30, 30 and 10\n"
      "• Real counts wobble around the prediction; bigger samples land closer",
      '160 ÷ 16 = 10 per box.',
      _dbar, frm='added')

EX = square('TTGG', 'ttgg')
assert set(flat(EX)) == {'TtGg'}
pcard('A dihybrid example: TTGG × ttgg',
      "**When each parent is homozygous for both genes, every box is the same: all TtGg.**\n"
      "• TTGG can only make TG gametes; ttgg can only make tg\n"
      "• So all 16 offspring are tall and green",
      'Homozygous parents make one kind of gamete.',
      tsq(['TG'], ['tg'], [[EX[0][0]]], title='TTGG × ttgg peas (one kind of gamete each)',
          note='All 16 boxes of the full square read TtGg: 16 tall/green'))

pcard('Independent assortment, and its exception',
      "**Genes on different chromosomes are inherited independently; genes very close together on the same chromosome are linked and tend to be inherited together.**\n"
      "• Independent assortment is why a dihybrid cross gives 9 : 3 : 3 : 1\n"
      "• Linked genes break that ratio: the parents' combinations show up more often",
      'Neighbors on one chromosome travel together.', frm='added')

pcard('Law of segregation',
      "**Each parent passes on one copy of each chromosome, so a child has two copies of each in its body (somatic) cells.**\n"
      "• The two alleles of a gene separate when gametes form in meiosis",
      'One from Mom, one from Dad, two in every body cell.')

_sx = [['XX', 'XY'], ['XX', 'XY']]
assert sum(c == 'XX' for c in flat(_sx)) == 2
pcard('Who decides a baby\'s sex',
      "**The mother always passes on an X; the father passes on an X or a Y, so the father's sperm decides the sex.**\n"
      "• XX × XY gives 2 XX : 2 XY, so every child has a 50% chance of each",
      'Only the father has a Y to give.',
      tsq(['X', 'Y'], ['X', 'X'], _sx, title='Mother (XX) × father (XY)',
          hl=hl_where(_sx, lambda c: c == 'XY'), note='2 girls (XX) : 2 boys (XY, pink)'))

BLOOD_GIVE = {'O': ['O'], 'A': ['A', 'O'], 'B': ['B', 'O'], 'AB': ['A', 'B', 'AB', 'O']}
def can_receive(recipient, donor): return donor in BLOOD_GIVE[recipient]
assert can_receive('A', 'O') and not can_receive('B', 'A') and all(can_receive('AB', d) for d in 'A B AB O'.split())
pcard('Who can give blood to whom',
      "**A person can receive blood that carries no A or B marker their own blood lacks.**\n"
      "• Type O has no markers, so it can go to anyone (the universal donor)\n"
      "• Type AB has both, so it can receive from anyone (the universal recipient)",
      'O gives to all; AB takes from all.',
      chart('Safe donors for each recipient', ['Recipient', 'Can receive from'],
            [[r, ', '.join(BLOOD_GIVE[r])] for r in ('A', 'B', 'AB', 'O')], hl=[[3, 1]]), frm='added')

pcard('Blood notation two ways',
      "**AO means the same as Iᴬi: one A allele and one O allele, which is type A.**\n"
      "• The practice sheet writes AO and BO; the lecture deck writes Iᴬi and Iᴮi\n"
      "• Both say which two alleles a person carries",
      'O is the same allele as i.',
      chart('The same genotypes, two ways', ['Sheet', 'Deck', 'Type'],
            [['AA', 'IᴬIᴬ', 'A'], ['AO', 'Iᴬi', 'A'], ['BO', 'Iᴮi', 'B'], ['AB', 'IᴬIᴮ', 'AB'], ['OO', 'ii', 'O']]))

# ---- questions (fresh crosses only) -----------------------------------------
_rg = gametes('RrYy'); assert _rg == ['RY', 'Ry', 'rY', 'ry']
pq(1, 'In pea plants, round seeds (R) and yellow seeds (Y) are dominant. Which four gametes can a plant with the genotype RrYy make?',
   ['RY, Ry, rY, ry', 'Rr, Yy, RY, ry', 'RR, rr, YY, yy', 'RY and ry only'], 0,
   'Each gamete gets ONE letter for seed shape and ONE for color.',
   ['A gamete carries one allele of each gene.',
    'For shape it gets R or r; for color it gets Y or y.',
    'Every combination: RY, Ry, rY, ry.',
    'Rr or YY would be two letters of one gene, which a gamete never has.'],
   '**RY, Ry, rY, ry.** One allele of each gene, in all four combinations.',
   'FOIL the two genes.')

pq(1, 'A guinea pig has black fur, and black (B) is dominant over white (b). What can you say about its genotype from its look alone?',
   ['It must be BB, as it looks black', 'It could be BB or Bb', 'It must be Bb, the commoner one', 'It must be bb, the hidden one'], 1,
   'Which genotypes give black fur?',
   ['Black is dominant, so any genotype with a B is black.',
    'BB and Bb both have a B.',
    'So the look cannot tell them apart: it could be BB or Bb.'],
   '**It could be BB or Bb.** A dominant look hides whether a recessive allele is underneath.',
   'Only a recessive look tells you the genotype for certain.')

pq(1, 'Which statement describes linked genes?',
   ['Genes on different chromosomes that sort independently',
    'Genes close together on one chromosome, often inherited together',
    'Two alleles of one gene that blend to make an in-between look',
    'Genes found only on the Y chromosome, passed father to son'], 1,
   'Linked = travel together.',
   ['Independent assortment works because genes on different chromosomes sort separately.',
    'Genes close together on the same chromosome usually end up in the same gamete.',
    'They are inherited together, so they are called linked.',
    'That makes linked genes the exception to independent assortment.'],
   '**Genes close together on one chromosome, often inherited together.** Because they sit side by side, they rarely get separated in meiosis.',
   'Linked genes are the exception to independent assortment.', frm='added')

pq(1, 'Which blood type can be given to a patient of ANY blood type?',
   ['Type A', 'Type B', 'Type AB', 'Type O'], 3,
   'Which type carries no A or B marker?',
   ['Blood is safe if it carries no marker the patient\'s own blood lacks.',
    'Type O carries neither the A nor the B marker.',
    'So type O can go to any patient: it is the universal donor.'],
   '**Type O.** With no A or B marker, it gives a patient\'s body nothing to attack.',
   'O gives to all; AB receives from all.', frm='added')

pq(1, 'In humans, which parent\'s gamete decides whether a baby is a boy or a girl?',
   ['The father\'s, since sperm carry an X or a Y', 'The mother\'s, since eggs carry an X or a Y',
    'Both parents\' equally, one sex chromosome each', 'Neither: it depends on the autosomes'], 0,
   'Who has a Y to give?',
   ['The mother is XX, so every egg carries an X.',
    'The father is XY, so half his sperm carry an X and half a Y.',
    'An X sperm makes a girl (XX) and a Y sperm makes a boy (XY).',
    'So the father\'s sperm decides.'],
   '**The father\'s, since sperm carry an X or a Y.** Every egg carries an X, so the sperm makes the difference.',
   'Draw XX × XY: the Y comes from one side only.',
   graph=blank(['X', 'Y'], ['X', 'X'], title='Mother (XX) × father (XY): fill it in'))

pq(2, 'In tomatoes, purple stem (P) is dominant over green (p), and cut leaves (C) are dominant over potato leaves (c). Two PpCc plants are crossed. What phenotype ratio is expected?',
   ['9 : 3 : 3 : 1', '3 : 1', '1 : 1 : 1 : 1', '1 : 2 : 1'], 0,
   'Each parent makes four gametes: a 16-box square.',
   ['Each PpCc parent makes PC, Pc, pC and pc.',
    'Fill the 16 boxes and group them by look.',
    '9 purple/cut, 3 purple/potato, 3 green/cut, 1 green/potato.',
    'The ratio is 9 : 3 : 3 : 1.'],
   '**9 : 3 : 3 : 1.** Two heterozygous-for-both parents always give this ratio when the genes assort independently.',
   '3 : 1 for each gene, multiplied: (3 : 1) × (3 : 1).',
   graph=blank(_g, _g, title='PpCc × PpCc: fill it in'))

_q_rr = Fraction(sum(look(c) == 'rr' for c in flat(DI)), 16); assert _q_rr == Fraction(1, 16)
pq(2, 'In tomatoes, purple stem (P) is dominant over green (p), and cut leaves (C) are dominant over potato leaves (c). Two PpCc plants are crossed. What fraction of the offspring are expected to have a green stem AND potato leaves?',
   ['1/16', '3/16', '9/16', '1/4'], 0,
   'Green and potato are both recessive. Which genotype has no capital at all?',
   ['A green stem needs pp and potato leaves need cc.',
    'Only ppcc has both, and it needs a pc gamete from each parent.',
    'That is one box of the 16.',
    'So the fraction is 1/16.'],
   '**1/16.** Only ppcc shows both recessive traits: 1/4 chance of pp × 1/4 chance of cc = 1/16.',
   'Both recessive: multiply the two 1/4 chances.',
   graph=blank(_g, _g, title='PpCc × PpCc: fill it in'))

_tcross = Counter(look(c) for c in flat(square('PpCc', 'ppcc')))
assert _tcross == Counter({'DD': 4, 'Dr': 4, 'rD': 4, 'rr': 4})
_pc_g = gametes('ppcc'); assert set(_pc_g) == {'pc'}
pq(2, 'In tomatoes, purple stem (P) and cut leaves (C) are dominant over green stem (p) and potato leaves (c). A PpCc plant is crossed with a ppcc plant. What phenotype ratio is expected?',
   ['9 : 3 : 3 : 1', '1 : 1 : 1 : 1', '3 : 1', '1 : 2 : 1'], 1,
   'The ppcc parent can only make pc gametes.',
   ['PpCc makes PC, Pc, pC and pc; ppcc makes only pc.',
    'Each box is one of PpCc, Ppcc, ppCc, ppcc.',
    'Those are four different looks, one each.',
    'The ratio is 1 : 1 : 1 : 1.'],
   '**1 : 1 : 1 : 1.** The recessive parent adds nothing to hide, so each of the heterozygote\'s four gametes shows as its own look.',
   'A dihybrid test cross gives four equal groups.',
   graph=tsq(gametes('PpCc'), ['pc'], [['?'] * 4], title='PpCc × ppcc (one row, since ppcc makes only pc)'))

_ppcc = square('PPCc', 'ppCc')
_ppcc_pct = pct(sum(look(c) == 'Dr' for c in flat(_ppcc)), len(flat(_ppcc)))
assert _ppcc_pct == 25
pq(2, 'In tomatoes, purple stem (P) and cut leaves (C) are dominant over green stem (p) and potato leaves (c). A PPCc plant is crossed with a ppCc plant. What percentage of the offspring are expected to have a purple stem and potato leaves?',
   ['0%', '25%', '50%', '75%'], 1,
   'Handle each gene on its own, then multiply.',
   ['Stem: PP × pp gives Pp every time, so 100% purple.',
    'Leaves: Cc × Cc gives 1 CC : 2 Cc : 1 cc, so 25% potato.',
    'Purple AND potato: 100% × 25%.',
    'That is 25%.'],
   '**25%.** Every offspring is purple (Pp), and a quarter of them are cc with potato leaves.',
   'One gene at a time, then multiply the chances.')

_sq3 = square('Bb', 'bb')
pq(2, 'Black fur (B) is dominant over white (b). To find a black guinea pig\'s genotype, it is crossed with a white guinea pig, and one of the babies is white. What was the black parent\'s genotype?',
   ['BB', 'Bb', 'bb', 'It cannot be told'], 1,
   'A white baby is bb. Where did each b come from?',
   ['A white baby must be bb, one b from each parent.',
    'The white parent (bb) gave one b.',
    'So the black parent also had a b to give: it is Bb.',
    'A BB parent could never have a white baby.'],
   '**Bb.** One white baby proves the black parent carried a hidden b. That is the point of a test cross.',
   'One recessive offspring settles a test cross.',
   graph=blank(['b', 'b'], ['B', '?'], title='Black parent (down) × white parent (across)'))

_u1b = pct(sum(look(c) == 'D' for c in flat(square('TT', 'Tt'))), 4)
_u2b = pct(sum(look(c) == 'D' for c in flat(square('Tt', 'Tt'))), 4)
_uavg_b = (_u1b + _u2b) / 2
assert (_u1b, _u2b, _uavg_b) == (100, 75, 87.5)
pq(3, 'In pea plants, tall (T) is dominant over short (t). A tall plant is equally likely to be TT or Tt, and it is crossed with a Tt plant. What is the overall chance that an offspring is tall?',
   ['75%', '87.5%', '100%', '62.5%'], 1,
   'Make one square for TT × Tt and one for Tt × Tt, then average.',
   ['If the tall plant is TT: TT × Tt gives 100% tall.',
    'If it is Tt: Tt × Tt gives 75% tall.',
    'Both are equally likely, so average: (100% + 75%) ÷ 2.',
    'The overall chance is 87.5%.'],
   '**87.5%.** Averaging the two equally likely squares, 100% and 75%, gives 87.5%.',
   'Uncertain parent: one square per possibility, then average.')

_x1 = xcross(['XD', 'Xd'], ['XD', 'Y'])
assert _x1['daus_car'] == 50
pq(2, 'A rare form of night blindness is caused by a recessive allele on the X chromosome (Xᵈ). A carrier mother (XᴰXᵈ) and an unaffected father (XᴰY) have children. What percentage of their DAUGHTERS are expected to be carriers?',
   ['0%', '25%', '50%', '100%'], 2,
   'Every daughter gets Xᴰ from her father. What does she get from her mother?',
   ['Each daughter gets her father\'s Xᴰ.',
    'From her mother she gets Xᴰ or Xᵈ, equally likely.',
    'Daughters are XᴰXᴰ or XᴰXᵈ: half are carriers.',
    'So 50% of the daughters are carriers.'],
   '**50%.** Half the daughters get their mother\'s Xᵈ and become carriers; none shows the trait, because the father\'s Xᴰ hides it.',
   'In X-linked crosses, count among daughters only when the question says daughters.',
   graph=blank(['Xᴰ', 'Y'], ['Xᴰ', 'Xᵈ'], title='XᴰXᵈ × XᴰY: fill it in'))

_x2 = xcross(['XD', 'XD'], ['Xd', 'Y'])
assert _x2['sons_aff'] == 0
pq(3, 'A recessive allele on the X chromosome (Xᵈ) causes a rare form of night blindness. An affected father (XᵈY) and a mother with two normal alleles (XᴰXᴰ) have a son. What is the chance the son is affected?',
   ['0%', '25%', '50%', '100%'], 0,
   'Which parent gives a son his X?',
   ['A son gets his Y from his father, not his X.',
    'His X comes from his mother, who only has Xᴰ.',
    'So every son is XᴰY and unaffected.',
    'The chance is 0%.'],
   '**0%.** A father never passes his X to a son, so the father\'s Xᵈ goes only to daughters.',
   'Fathers pass X-linked alleles to daughters, never to sons.')

_bab, _ = bcross('AB', 'BO')
assert _bab == {'A': 25, 'AB': 25, 'B': 50}
pq(2, 'A parent with type AB blood has children with a parent whose genotype is BO. What blood types are possible, and in what ratio?',
   ['25% type A, 25% type AB, 50% type B', '50% type AB, 25% type B, 25% type O',
    '25% each of types A, AB, B and O', '50% type A, 25% type AB, 25% type B'], 0,
   'AB passes on A or B; BO passes on B or O.',
   ['The four boxes are AB, AO, BB and BO.',
    'AB is type AB, AO is type A, and BB and BO are both type B.',
    'So one box A, one box AB, two boxes B.',
    '25% type A, 25% type AB, 50% type B.'],
   '**25% type A, 25% type AB, 50% type B.** No O child is possible, because the AB parent has no O to give.',
   'Write each box\'s genotype, then translate it to a type.',
   graph=blank(['B', 'O'], ['A', 'B'], title='AB (down) × BO (across): fill it in'))

pq(2, 'A patient with type B blood needs a transfusion. Which donor blood types are safe?',
   ['Type B or type O', 'Type B only', 'Type AB or type B', 'Any type'], 0,
   'Which donors carry no A marker?',
   ['Type B blood has the B marker but not the A marker.',
    'Donor blood must not carry a marker the patient lacks, so no A marker.',
    'Type B (B marker only) and type O (no marker) are safe.',
    'So type B or type O.'],
   '**Type B or type O.** Type A and type AB blood carry the A marker, which a type B body would attack.',
   'A recipient can take its own type, plus O.', frm='added')

pq(3, 'A patient with type A blood is given type B blood by mistake. Why is this dangerous?',
   ['Type B blood carries the B marker, which a type A body attacks',
    'Type B blood has fewer red blood cells than type A blood',
    'Type B blood is recessive, so it cannot carry oxygen',
    'Any two different blood types always attack each other'], 0,
   'What does type B blood carry that type A blood does not?',
   ['Type A blood has the A marker; type B blood has the B marker.',
    'A body attacks a marker it does not have itself.',
    'The type A patient lacks the B marker, so the donated cells are attacked.',
    'That is why type B is unsafe for a type A patient.'],
   '**Type B blood carries the B marker, which a type A body attacks.** Not every mismatch is dangerous: type O can go to a type A patient because it carries no marker at all.',
   'The danger is a marker the patient lacks.', frm='added')

pq(2, 'Two parents both have type A blood, and their child has type O. What are the parents\' genotypes?',
   ['Both AA', 'Both AO', 'One AA and one AO', 'Both OO'], 1,
   'A type O child is OO. Where did each O come from?',
   ['A type O child must be OO, one O from each parent.',
    'So each type A parent carried an O: each is AO.',
    'AA could not give an O, and OO would make the parent type O.',
    'Both parents are AO.'],
   '**Both AO.** Two type A parents can have a type O child only if both carry a hidden O; AO × AO gives a 1 in 4 chance.',
   'A recessive child reveals that both parents carry the recessive allele.')
_bo, _ = bcross('AO', 'AO'); assert _bo['O'] == 25

# A bar chart of OBSERVED counts: which cross produced it? (fresh numbers)
_obs = [('purple 152', 152), ('green 48', 48)]
assert round(152 / 48) == 3      # close to 3 : 1 -> Pp x Pp
_ob = bars('Seedlings, by stem color', 'Number of seedlings', _obs, 180, 30)
_ob['w'] = [0, 3, 0, 180]
pq(3, 'In tomatoes, purple stem (P) is dominant over green (p). A cross gave 152 purple-stemmed and 48 green-stemmed seedlings, as the chart shows. Which cross most likely produced them?',
   ['PP × pp', 'Pp × pp', 'Pp × Pp', 'PP × Pp'], 2,
   'Divide: about how many purple for each green?',
   ['152 ÷ 48 is about 3, so the ratio is about 3 purple : 1 green.',
    'A 3 : 1 ratio comes from two heterozygous parents.',
    'Pp × pp would give 1 : 1, and PP × anything would give no green at all.',
    'So the cross was most likely Pp × Pp.'],
   '**Pp × Pp.** 152 : 48 is close to 3 : 1, the ratio two heterozygous parents give. Real counts are never exactly 150 : 50.',
   'Turn the counts into a ratio first, then match it to a cross.',
   graph=_ob)

pq(1, 'Under the law of segregation, how many copies of each chromosome does a child get from each parent?',
   ['One from each parent', 'Two from each parent', 'Both from the mother', 'Both from the father'], 0,
   'Body cells have two copies in total.',
   ['Each gamete carries one copy of each chromosome.',
    'An egg and a sperm join to make the first cell.',
    'So the child gets one copy from each parent, two in all.'],
   '**One from each parent.** That is why body (somatic) cells carry two copies of each chromosome.',
   'One plus one makes the pair.')

# no graded question attaches a filled square
for x in Q:
    g = x.get('graph')
    if g and 'table' in g:
        assert all(c == '?' for r in g['table']['rows'] for c in r[1:]), x['id']

NOTE2 = (
    "Built from her Biology Unit 7 folder: the class's genetics practice worksheet, which came in the substitute "
    "plan for the 11/6 class (the cover sheet for the substitute was not used). The worksheet practises Punnett "
    "squares Unit 7-1 does not cover: a parent whose genotype is uncertain, dihybrid crosses (two genes at once, "
    "a 16-box square), who decides a baby's sex, blood donation, the law of segregation, and the exception to "
    "independent assortment. This unit teaches those.\n\n"
    "The cards use squares and charts throughout; quiz questions use fresh crosses (tomatoes, guinea pigs, mice, "
    "a rare X-linked night blindness), and none of the worksheet's own crosses is graded. Every percentage and "
    "ratio was worked out by crossing the alleles in the builder. Questions show blank squares only, never the "
    "answer.\n\n"
    "Three things the worksheet asks but does not answer are tagged as study suggestions: who can give blood to "
    "whom, why a mismatched transfusion is dangerous, and linked genes as the exception to independent "
    "assortment. One worksheet line reads 'A person with AB blood type can donate blood from someone with B "
    "blood type', which mixes donate and receive, so it is not graded; the card on donors covers both "
    "directions. The worksheet writes blood genotypes as AO and BO while the lecture deck writes Iᴬi and Iᴮi; a "
    "card shows they are the same. This was read for its questions only.")

build('ad-astra', C, Q, 'unit-bio-u7b', 'Biology 8 · Unit 7-2: Punnett Square Practice', 'bio',
      "Punnett squares beyond one gene: averaging when a parent's genotype is uncertain, the test cross, "
      "dihybrid crosses and the 9 : 3 : 3 : 1 ratio, the sex-determination square, X-linked carriers, "
      "blood-type crosses and blood donation, and the law of segregation.",
      "Once you can fill a four-box square, a 16-box one is the same move done twice. These are the crosses "
      "the practice worksheet asks about, worked with fresh examples so the square becomes automatic.",
      [("Work a dihybrid cross and find the 9 : 3 : 3 : 1 ratio.", 'source'),
       ("Average two squares when a parent's genotype is uncertain.", 'source'),
       ("Use a test cross to tell BB from Bb.", 'added'),
       ("Show that the father's gamete decides a baby's sex.", 'source'),
       ("Say which blood types can safely be given to which.", 'added')],
      NOTE2,
      ("Look at each card's square and say the ratio out loud before you flip. Then sketch every square on "
       "paper before you answer.", 25),
      'content/bio-unit-7b-punnett.json',
      'Genetics practice worksheet (Biology 8 · Unit 7, Drive)', 'source', offset_hours=3, libv_=1)

path = os.path.join(REPO, 'content/bio-unit-7b-punnett.json')
d = json.load(io.open(path, encoding='utf-8'))
u = d['records']['unit-bio-u7b']
u['quarter'] = 2
u.pop('status', None)              # ships live, at Chris's instruction (12/2)
u['updatedAt'] = STAMP
io.open(path, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
ntab = sum(1 for x in C + Q if x.get('graph', {}).get('table')) + sum(1 for x in GC + GQ if x.get('graph', {}).get('table')) \
     + sum(1 for x in GQ if x['variant'].get('graph'))
nbar = sum(1 for x in C + Q + GC + GQ if x.get('graph') and 'table' not in x['graph'])
print('tables: %d · bar charts: %d' % (ntab, nbar))
