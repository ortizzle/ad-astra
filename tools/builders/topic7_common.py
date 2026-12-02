# Shared helpers for the Algebra & Geometry II Topic 7 builders (Trigonometric Functions).
#
# Three jobs, all about keeping the file honest and the pictures true:
#   E(s) / same() / differs()   parse the DISPLAY string a question shows ("−√3/2",
#                               "5π/12") into sympy and assert it against the computed
#                               value — or assert a distractor is NOT equal to it.
#   uc()                        a unit-circle picture: the circle, the terminal side, an
#                               angle mark (a spiral for more than one turn), and an
#                               optional reference-angle drop to the x-axis.
#   tg()                        a sine/cosine graph built from `trig` series, with the
#                               features the text claims checked numerically here.
import io, json, math, os, re
import sympy as sp
from sympy.parsing.sympy_parser import (parse_expr, standard_transformations,
                                        implicit_multiplication_application, convert_xor)

pi = sp.pi
_T = standard_transformations + (implicit_multiplication_application, convert_xor)


def E(s):
    """Display string -> sympy expression. Understands −, √N, π, ° and ²."""
    t = str(s).replace('−', '-').replace('·', '*').replace('°', '').replace('²', '**2')
    t = re.sub(r'√\(([^)]*)\)', r'sqrt(\1)', t)
    t = re.sub(r'√(\d+)', r'sqrt(\1)', t)
    t = t.replace('π', ' pi ')
    return parse_expr(t, local_dict={'pi': sp.pi, 'sqrt': sp.sqrt}, transformations=_T)


def same(s, expr):
    d = sp.simplify(E(s) - sp.sympify(expr))
    assert d == 0, 'MISMATCH: %r != %s' % (s, expr)
    return s


def differs(s, expr):
    d = sp.simplify(E(s) - sp.sympify(expr))
    assert d != 0, 'DISTRACTOR ALSO CORRECT: %r == %s' % (s, expr)
    return s


def near(v, want, tol=0.05):
    assert abs(float(v) - float(want)) <= tol, 'NOT NEAR: %s vs %s' % (v, want)


def far(v, want, tol=0.05):
    assert abs(float(v) - float(want)) > tol, 'DISTRACTOR TOO CLOSE: %s vs %s' % (v, want)


def R(d):
    """Degrees -> exact radians."""
    return sp.Rational(d, 180) * sp.pi


def rnd(v, n=4):
    return round(float(v), n)


# ------------------------------------------------------------------ pictures
def uc(theta, label=None, pos='ne', ref=False, r=1, extra=(), arc=True, ray=True,
       lim=None, point=True):
    """Unit circle (or radius-r circle) with the terminal side of `theta` (radians,
    any real) drawn from the origin. The angle mark is a small arc from the positive
    x-axis; past one full turn it becomes a spiral so the extra turns show."""
    th = float(theta)
    cx, cy = r * math.cos(th), r * math.sin(th)
    series = []
    if ray:
        series.append({'type': 'pts', 'pts': [[0, 0], [rnd(cx), rnd(cy)]]})
    series.append({'type': 'circle', 'r': r})
    if arc and abs(th) > 1e-9:
        n = max(16, int(abs(th) / (2 * math.pi) * 60) + 16)
        r0 = 0.22 * r
        pts = []
        for i in range(n + 1):
            t = th * i / n
            rr = r0 + 0.06 * r * abs(t) / (2 * math.pi)
            pts.append([rnd(rr * math.cos(t)), rnd(rr * math.sin(t))])
        series.append({'type': 'pts', 'pts': pts})
    if ref:
        series.append({'type': 'pts', 'pts': [[rnd(cx), rnd(cy)], [rnd(cx), 0]]})
    L = lim or 1.3 * r
    g = {'w': [-L, L, -L, L], 'square': True, 'gx': 0.5 * r, 'gy': 0.5 * r,
         'lx': r, 'ly': r, 'series': series, 'xl': 'x', 'yl': 'y'}
    P = []
    if point:
        P.append({'x': rnd(cx), 'y': rnd(cy), **({'label': label} if label else {}), 'pos': pos})
    P += list(extra)
    if P:
        g['pts'] = P
    return g


def tg(curves, w, gx=math.pi / 2, gy=1, xpi=True, pts=None, lx=None, ly=None,
       xl='x', yl='y'):
    """Sine/cosine graph. curves: dicts {f, a, b} (h = k = 0 in this lesson)."""
    series = []
    for c in curves:
        s = {'type': 'trig', 'f': c['f'], 'a': c.get('a', 1), 'b': c.get('b', 1)}
        if c.get('k'): s['k'] = c['k']
        series.append(s)
    g = {'w': list(w), 'gx': gx, 'gy': gy, 'series': series, 'xl': xl, 'yl': yl}
    if xpi: g['xpi'] = True
    if pts: g['pts'] = pts
    if lx: g['lx'] = lx
    if ly: g['ly'] = ly
    return g


def tval(c, xv):
    fn = math.cos if c['f'] == 'cos' else math.sin
    return c.get('a', 1) * fn(c.get('b', 1) * xv) + c.get('k', 0)


def on_curve(c, xv, yv, tol=1e-6):
    """Assert a labelled point really sits on the plotted curve."""
    assert abs(tval(c, xv) - yv) < tol, 'POINT OFF CURVE: (%s, %s) on %s' % (xv, yv, c)


def table(title, head, rows, rowHead=True, hl=None, note=None):
    t = {'title': title, 'head': head, 'rows': rows, 'rowHead': rowHead}
    if hl: t['hl'] = hl
    if note: t['note'] = note
    return {'table': t}


def finish(path, quarter=2):
    """build() stamps quarter 1 and status 'draft'. Topic 7 is taught in the second
    quarter, and this batch ships LIVE (Chris, 12/2): status is removed entirely,
    which the app reads as approved."""
    from unit_common import REPO
    fp = os.path.join(REPO, path)
    d = json.load(io.open(fp, encoding='utf-8'))
    for u in d['records'].values():
        u['quarter'] = quarter
        u.pop('status', None)
    io.open(fp, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
