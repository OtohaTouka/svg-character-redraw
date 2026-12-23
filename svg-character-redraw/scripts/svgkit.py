"""Drawing kit for reference-matched SVG figures.

Everything is built from three marks:
  closed()/fill()  a colour mass WITHOUT an outline
  taper()          an open line whose width changes along its length (pressure of a pen)
  Ink.lock()       a hair lock / ribbon / fold described by its two edges; its shading is derived from those edges

Points are plain (x, y) tuples in canvas pixels, usually typed straight from a ticked crop (tools/look.py --ticks).
Widths are in pixels for a head of about 210 px (skull top to chin); scale them with the head of your figure.
"""
import math
import numpy as np


# ---------------------------------------------------------------- basics
def f(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.')


def rv(P):
    """the same points, other direction"""
    return list(P)[::-1]


def at(ox, oy, k):
    """reader for a crop without canvas ticks: origin (ox, oy), scale k -> A(px, py) in canvas pixels"""
    return lambda x, y: (ox + x / k, oy + y / k)


def _seg(P):
    n = len(P); d = ''
    for i in range(n - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f'C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(p2[0])} {f(p2[1])}'
    return d


def smooth(P):
    """path data of one open smooth curve through P"""
    return f'M{f(P[0][0])} {f(P[0][1])}' + _seg(P)


def closed(*runs):
    """path data of a closed shape. Each run is one smooth curve; the joints BETWEEN runs are sharp corners.
    Put a run boundary at every hair tip, fork, gap apex and garment corner, nowhere else."""
    runs = [r for r in runs if r]
    d = f'M{f(runs[0][0][0])} {f(runs[0][0][1])}'; last = runs[0][0]
    for r in runs:
        P = r if r[0] == last else [last] + list(r); d += _seg(P); last = P[-1]
    return d + 'Z'


def dense(P, n=10):
    """many points along the smooth curve through P"""
    o = []; m = len(P)
    for i in range(m - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, m - 1)]
        for k in range(n):
            t = k / n
            o.append(tuple(.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                 + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    return o + [P[-1]]


def resample(P, n=24):
    """n points evenly spread along the curve (numpy n x 2)"""
    D = dense(P, 8); s = [0]
    for a, b in zip(D, D[1:]):
        s.append(s[-1] + math.dist(a, b))
    q = np.linspace(0, s[-1], n)
    return np.c_[np.interp(q, s, [p[0] for p in D]), np.interp(q, s, [p[1] for p in D])]


def fill(d, c, op=None, ex=''):
    o = f' opacity="{op}"' if op else ''
    return f'<path d="{d}" fill="{c}"{o}{ex}/>'


def mirror(svg, cx):
    return f'<g transform="translate({f(2 * cx)} 0) scale(-1 1)">{svg}</g>'


def frame(a, b):
    """limb frame: F(u, v) = u px along the bone a -> b, v px across it (sleeves, cuffs, hands)"""
    h = math.dist(a, b) or 1; ux, uy = (b[0] - a[0]) / h, (b[1] - a[1]) / h
    return lambda u, v: (a[0] + u * ux - v * uy, a[1] + u * uy + v * ux)


# ---------------------------------------------------------------- lines
def taper(P, W, col='#3a2018', op=None, cap=True):
    """Open line through P with the width profile W (any number of values, spread evenly along the length).
    Start/end near 0.2-0.4 where the line should fade out, 1.5-2.5 where two masses separate.
    A thick end (>= .7) gets a short pointed lead-in, so it never stops blunt: right where a line grows out of another
    line, wrong at a curl tip or where two lines meet head on. cap: True both ends, 'start', 'end', or False."""
    P, W = list(P), list(W)

    def lead(a, b, w):
        h = math.dist(a, b) or 1; k = min(4.5, 1.2 + w * 1.5)
        return (a[0] + (a[0] - b[0]) / h * k, a[1] + (a[1] - b[1]) / h * k)
    D = dense(P, 8); s = [0]
    for a, b in zip(D, D[1:]):
        s.append(s[-1] + math.dist(a, b))
    S = s[-1] or 1; N = max(6, min(26, int(S / 5)))
    idx = np.interp(np.linspace(0, S, N + 1), s, np.arange(len(D)))
    Q = [(float(np.interp(i, range(len(D)), [p[0] for p in D])), float(np.interp(i, range(len(D)), [p[1] for p in D])))
         for i in idx]
    e0 = lead(Q[0], Q[1], W[0]) if cap in (True, 'start') and W[0] >= .7 else None
    e1 = lead(Q[-1], Q[-2], W[-1]) if cap in (True, 'end') and W[-1] >= .7 else None
    lf, rt = [], []
    for i, (x, y) in enumerate(Q):
        a, b = Q[max(i - 1, 0)], Q[min(i + 1, N)]; dx, dy = b[0] - a[0], b[1] - a[1]; h = math.hypot(dx, dy) or 1
        w = float(np.interp(i / N, np.linspace(0, 1, len(W)), W)) / 2
        lf.append((x - dy / h * w, y + dx / h * w)); rt.append((x + dy / h * w, y - dx / h * w))
    d = closed(lf, [e1] if e1 else [], rt[::-1], [e0, lf[0]] if e0 else [])
    return fill(d, col, op)


def flow(E0, E1, u, t0=0, t1=1, n=7):
    """A line INSIDE a lock: fraction u of the way from edge E0 to edge E1, from t0 to t1 of the length.
    Both edges run root -> tip. u = (u0, u1) drifts across the lock. Shade, light and strands drawn on flow lines
    follow every bend of the lock by construction."""
    a, b = resample(E0), resample(E1); k = np.linspace(t0, t1, n) * (len(a) - 1); i = np.arange(len(a))
    uu = np.linspace(*(u if isinstance(u, tuple) else (u, u)), n)[:, None]
    g = lambda m: np.c_[np.interp(k, i, m[:, 0]), np.interp(k, i, m[:, 1])]
    return [tuple(p) for p in g(a) * (1 - uu) + g(b) * uu]


# ---------------------------------------------------------------- highlight band
def edge_x(P):
    """x of a roughly vertical curve as a function of y"""
    D = sorted(dense(P, 12), key=lambda p: p[1]); ys = [p[1] for p in D]; xs = [p[0] for p in D]
    return lambda y: float(np.interp(y, ys, xs))


def band(E0, E1, top, bot, col, op=None):
    """Torn highlight across one clump, in strand coordinates: u runs from edge E0 to edge E1 (functions from edge_x),
    y is canvas y. top and bot are (u, y) lists from left to right with the same first and last point; alternate
    shallow and deep points. Every tooth narrows into a point that runs along the strand."""
    def run(P, down):
        o = []
        for (u0, y0), (u1, y1) in zip(P, P[1:]):
            deep = (y1 > y0) == down
            for k in range(7):
                t = k / 7; e = (1 - (1 - t) ** 2.2) if deep else t ** 2.2; o.append((u0 + (u1 - u0) * e, y0 + (y1 - y0) * t))
        return o + [P[-1]]
    pts = run(top, False) + run(bot, True)[::-1]
    return fill('M' + 'L'.join(f'{f(E0(y) + (E1(y) - E0(y)) * u)} {f(y)}' for u, y in pts) + 'Z', col, op)


# ---------------------------------------------------------------- one part's ink
class Ink:
    """Colours of one part plus the gradients and clip paths it needs. Ids are prefixed, so parts never collide.
    In a part module: create it at the top of layers(), return ink.svg_defs() from defs()."""

    def __init__(self, prefix, out='#1d0b08', line='#5a2a1c', shade='#8c3a24', light='#fbbd8f'):
        self.p, self.out, self.line, self.shade, self.light, self.d = prefix, out, line, shade, light, []

    def svg_defs(self):
        return ''.join(self.d)

    def grad(self, name, x1, y1, x2, y2, *stops):
        """linear gradient in canvas coordinates; stops are (offset, colour[, opacity]). Returns the fill value."""
        s = ''.join(f'<stop offset="{q[0]}" stop-color="{q[1]}"' + (f' stop-opacity="{q[2]}"' if len(q) > 2 else '') + '/>'
                    for q in stops)
        self.d.append(f'<linearGradient id="{self.p}-{name}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" '
                      f'y2="{y2}">{s}</linearGradient>')
        return f'url(#{self.p}-{name})'

    def clip(self, name, d, inner, evenodd=False):
        """inner drawn only inside the shape d"""
        r = ' clip-rule="evenodd"' if evenodd else ''
        self.d.append(f'<clipPath id="{self.p}-c{name}"><path d="{d}"{r}/></clipPath>')
        return f'<g clip-path="url(#{self.p}-c{name})">{inner}</g>'

    def lock(self, name, d, col, E0, E1, shade=(), light=(), lines=(), extra='', holes=()):
        """A mass d filled with col, with tone and strands clipped inside it and placed on flow(E0, E1).
        shade, light: (u, t0, t1, width[, opacity[, colour]])   lines: (u, t0, t1, width[, opacity])
        holes: closed() paths that stay see-through (gaps between strands). Never paint a gap in the page colour."""
        g = []
        for S, c0, o0 in ((shade, self.shade, .42), (light, self.light, .75)):
            for s in S:
                u, t0, t1, w = s[:4]; o = s[4] if len(s) > 4 else o0; c = s[5] if len(s) > 5 else c0
                g.append(taper(flow(E0, E1, u, t0, t1), [.3, w * .8, w, w * .8, .3], c, o))
        for s in lines:
            u, t0, t1, w = s[:4]
            g.append(taper(flow(E0, E1, u, t0, t1), [.2, w, w * .9, .2], self.line, s[4] if len(s) > 4 else .8))
        d = d + ''.join(holes)
        return (fill(d, col, None, ' fill-rule="evenodd"' if holes else '')
                + self.clip(name, d, ''.join(g) + extra, bool(holes)))

    def ribbon(self, name, E0, E1, col, **k):
        """lock() for the simple case: the shape is exactly its two edges"""
        return self.lock(name, closed(E0, rv(E1)), col, E0, E1, **k)

    def edge(self, P, W=(1.6, 2.2, 2.3, 2.2, 1.8), cap=True):
        """silhouette line in the outline colour"""
        return taper(P, W, self.out, None, cap)

    def tip(self, P, W=(1.6, 2.2, 2.3, 2.2, 1.6), r=1.2):
        """silhouette line that ends in a curl tip: full width to the end, closed by a small round dot"""
        return (taper(P, list(W)[:-1] + [2.1], self.out, None, 'start')
                + f'<circle cx="{P[-1][0]:.1f}" cy="{P[-1][1]:.1f}" r="{r}" fill="{self.out}"/>')

    def strand(self, P, W, op=None):
        """inner line in the softer line colour"""
        return taper(P, W, self.line, op)
