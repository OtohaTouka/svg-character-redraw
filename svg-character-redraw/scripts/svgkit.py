"""Drawing kit for reference-matched SVG figures.

Everything is built from a few marks:
  closed()/fill()  a colour mass WITHOUT an outline
  taper()          an open line whose width changes along its length (pressure of a pen)
  Ink.outline()    a silhouette with corners, drawn as one line
  soft()           a tone with soft sides and vanishing ends (shade and light on cloth and skin), no filters
  Ink.lock()       a hair lock / ribbon described by its two edges; its shading is derived from those edges
  Ink.bundle()     a loose, messy lock: one body plus thinner strands that part from it
  Ink.fold(), hatch()  cloth: a fold as valley + ridge, and the faint pencil grain of the weave
Embroidery and lace live in trimkit.py.

Points are plain (x, y) tuples in canvas pixels, usually typed straight from a ticked crop (tools/look.py --ticks).
Widths are in pixels for a head of about 210 px (skull top to chin); scale them with the head of your figure.
"""
import math
import random
import re
import zlib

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
def _taper(P, W, cap='round'):
    P, W = list(P), list(W); D = dense(P, 8); s = [0]
    for a, b in zip(D, D[1:]):
        s.append(s[-1] + math.dist(a, b))
    S = s[-1] or 1; N = max(6, min(26, int(S / 5)))
    idx = np.interp(np.linspace(0, S, N + 1), s, np.arange(len(D))); X, Y = [p[0] for p in D], [p[1] for p in D]
    Q = [(float(np.interp(i, range(len(D)), X)), float(np.interp(i, range(len(D)), Y))) for i in idx]; lf, rt, ends = [], [], {}
    for i, (x, y) in enumerate(Q):
        a, b = Q[max(i - 1, 0)], Q[min(i + 1, N)]; dx, dy = b[0] - a[0], b[1] - a[1]; h = math.hypot(dx, dy) or 1
        w = float(np.interp(i / N, np.linspace(0, 1, len(W)), W)) / 2; t = (dx / h, dy / h)
        lf.append((x - t[1] * w, y + t[0] * w)); rt.append((x + t[1] * w, y - t[0] * w))
        if i in (0, N): ends[i] = (x, y, t, w)

    def end(i, sign):
        """the points that close one end: a half circle, a short point, or nothing"""
        x, y, (tx, ty), w = ends[i]; name = 'start' if i == 0 else 'end'
        if w < .35 or cap in (False, 'flat'): return []
        if cap in (True, 'point', 'point-' + name):
            k = min(4.5, 1.2 + w * 3); return [(x + sign * tx * k, y + sign * ty * k)]
        return [(x + sign * w * (tx * math.sin(q) - ty * math.cos(q)), y + sign * w * (ty * math.sin(q) + tx * math.cos(q)))
                for q in (.55, 1.05, 1.57, 2.09, 2.59)]
    e1, e0 = end(N, 1), end(0, -1)          # every end is its own run, otherwise the curve swings past the corner
    r1 = [e1 + [rt[-1]]] if len(e1) > 1 else [e1, [rt[-1]]]; r0 = [e0 + [lf[0]]] if len(e0) > 1 else [e0, [lf[0]]]
    return closed(lf, *r1, rt[::-1], *r0)


def taper(P, W, col='#3a2018', op=None, cap='round'):
    """Open line through P with the width profile W (any number of values, spread evenly along the length).
    Start/end near 0.2-0.4 where the line should fade out, 1.5-2.5 where two masses separate.
    cap decides how a thick end (>= .7) looks: 'round' closes cleanly where lines meet; 'point' (or 'point-start',
    'point-end') adds a short pointed lead-in, for a line that grows out of another one; 'flat' for ends hidden by a clip."""
    return fill(_taper(P, W, cap), col, op)


def soft(P, W, col, op=.35, steps=4, fade=(1, 1)):
    """Tone with soft sides and vanishing ends: the same line stacked from wide and faint to narrow. W is the full width,
    op the strength in the core. Whatever W says, both ends run out to nothing; a flat end reads as a strip of tape.
    fade=(0, 1) keeps the start wide, only for an end that lies outside the clipped shape."""
    a = 1 - (1 - op) ** (1 / steps); t = np.linspace(0, 1, 13); w = np.interp(t, np.linspace(0, 1, len(W)), W)
    k = [min(1, (q / .3 if fade[0] else 1), ((1 - q) / .3 if fade[1] else 1)) ** .8 for q in t]
    w = [max(float(v) * q, .05) for v, q in zip(w, k)]
    out = ''.join(taper(P, [v * (1.15 - i / steps * .95) for v in w], col, round(a, 3), 'flat') for i in range(steps))
    return re.sub(r'\d+\.\d+(?=[ CZM"])', lambda m: f(round(float(m.group(0)), 1)), out)      # soft edges need no more than .1 px


def wide(C, W, n=14):
    """the two edges of a lock from its centre line and a width profile (both edges end in the same tip)"""
    D = resample(C, n); t = np.gradient(D, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]; m = np.c_[-t[:, 1], t[:, 0]]
    w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(W)), W)[:, None] / 2; w[-1] = 0
    return [tuple(p) for p in D + m * w], [tuple(p) for p in D - m * w]


def flow(E0, E1, u, t0=0, t1=1, n=7):
    """A line INSIDE a lock: fraction u of the way from edge E0 to edge E1, from t0 to t1 of the length.
    Both edges run root -> tip. u = (u0, u1) drifts across the lock. Shade, light and strands drawn on flow lines
    follow every bend of the lock by construction."""
    a, b = resample(E0), resample(E1); k = np.linspace(t0, t1, n) * (len(a) - 1); i = np.arange(len(a))
    uu = np.linspace(*(u if isinstance(u, tuple) else (u, u)), n)[:, None]
    g = lambda m: np.c_[np.interp(k, i, m[:, 0]), np.interp(k, i, m[:, 1])]
    return [tuple(p) for p in g(a) * (1 - uu) + g(b) * uu]


def hatch(E0, E1, n, col, op=.25, w=.8, seed=0):
    """pencil grain: n faint broken lines that run with the cloth, between two edges typed top -> bottom.
    One darker and one lighter pass (about half as many) give cloth its surface; more than that turns into fur."""
    r = random.Random(seed); s = []
    for i in range(n):
        u = (i + r.random()) / n; t = r.uniform(0, .5); l = r.uniform(.12, .4)
        s.append(taper(flow(E0, E1, (u, u + r.uniform(-.03, .03)), t, min(1, t + l), 6), [.2, w, w * .8, .2], col, round(op * r.uniform(.6, 1.3), 2)))
    return ''.join(s)


def group(name, svg, hidden=False):
    """a named group for a piece that may move or be swapped later (closed eyelid, open mouth, one lock)"""
    return f'<g id="{name}"' + (' display="none"' if hidden else '') + f'>{svg}</g>'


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
        self.p, self.out, self.line, self.shade, self.light, self.d, self.used = prefix, out, line, shade, light, [], set()

    def svg_defs(self):
        return ''.join(self.d)

    def _id(self, name):
        """the same name twice gets a new id: duplicate ids make browsers use the first definition for both"""
        i = f'{self.p}-{name}'; k = 2
        while i in self.used:
            i = f'{self.p}-{name}_{k}'; k += 1
        self.used.add(i); return i

    def grad(self, name, x1, y1, x2, y2, *stops):
        """linear gradient in canvas coordinates; stops are (offset, colour[, opacity]). Returns the fill value."""
        s = ''.join(f'<stop offset="{q[0]}" stop-color="{q[1]}"' + (f' stop-opacity="{q[2]}"' if len(q) > 2 else '') + '/>'
                    for q in stops)
        i = self._id(name); self.d.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" '
                      f'y2="{y2}">{s}</linearGradient>')
        return f'url(#{i})'

    def clip(self, name, d, inner, evenodd=False):
        """inner drawn only inside the shape d"""
        r = ' clip-rule="evenodd"' if evenodd else ''
        i = self._id('c' + name); self.d.append(f'<clipPath id="{i}"><path d="{d}"{r}/></clipPath>')
        return f'<g clip-path="url(#{i})">{inner}</g>'

    def lock(self, name, d, col, E0, E1, shade=(), light=(), lines=(), extra='', holes=(), blur=False):
        """A mass d filled with col, with tone and strands clipped inside it and placed on flow(E0, E1).
        shade, light: (u, t0, t1, width[, opacity[, colour]])   lines: (u, t0, t1, width[, opacity])
        holes: closed() paths that stay see-through (gaps between strands). Never paint a gap in the page colour.
        blur=True: soft() tones instead of crisp cel shapes, for painterly references"""
        g = []
        for S, c0, o0 in ((shade, self.shade, .42), (light, self.light, .75)):
            for s in S:
                u, t0, t1, w = s[:4]; o = s[4] if len(s) > 4 else o0; c = s[5] if len(s) > 5 else c0
                g.append(soft(flow(E0, E1, u, t0, t1), [w], c, o) if blur else taper(flow(E0, E1, u, t0, t1), [.3, w * .8, w, w * .8, .3], c, o))
        for s in lines:
            u, t0, t1, w = s[:4]
            g.append(taper(flow(E0, E1, u, t0, t1), [.2, w, w * .9, .2], self.line, s[4] if len(s) > 4 else .8))
        d = d + ''.join(holes)
        return (fill(d, col, None, ' fill-rule="evenodd"' if holes else '')
                + self.clip(name, d, ''.join(g) + extra, bool(holes)))

    def ribbon(self, name, E0, E1, col, **k):
        """lock() for the simple case: the shape is exactly its two edges"""
        return self.lock(name, closed(E0, rv(E1)), col, E0, E1, **k)

    def edge(self, P, W=(1.6, 2.2, 2.3, 2.2, 1.8), cap='round'):
        """silhouette line in the outline colour"""
        return taper(P, W, self.out, None, cap)

    def outline(self, *runs, W=(2,), cap='round'):
        """Silhouette with corners in one go. Each run is one smooth curve, the joints between runs are corners, exactly
        like closed(). W is spread over the whole length, so both sides of a corner have the same width and nothing sticks
        out. Repeat the first point at the end for a closed outline."""
        R = []
        for r in runs:
            R.append(list(r) if not R or r[0] == R[-1][-1] else [R[-1][-1]] + list(r))
        L = [sum(math.dist(a, b) for a, b in zip(D, D[1:])) for D in (dense(r, 6) for r in R)]; T = sum(L) or 1; a = 0; d = ''
        for r, l in zip(R, L):
            n = max(3, min(9, int(l / 12))); d += _taper(r, np.interp(np.linspace(a, a + l, n) / T, np.linspace(0, 1, len(W)), W), cap); a += l
        return fill(d, self.out)

    def strand(self, P, W, op=None, cap='round'):
        """inner line in the softer line colour"""
        return taper(P, W, self.line, op, cap)

    def bundle(self, name, C, W, col, n=2, spread=5, w=.95, dark=None, light=None, seed=0):
        """A loose lock of messy hair. C centre line root -> tip, W width profile. The body fades in at the root, so it grows
        out of whatever lies behind it; n thinner strands leave it on either side and part further toward the tip.
        Pass the ink colours that fit the hair: Ink(line=...) for the contour, dark / light for the tones."""
        r = random.Random(zlib.crc32(name.encode()) + seed); D = resample(C, 24); q = D[6]; dark, light = dark or self.shade, light or self.light
        t = np.gradient(D, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]; m = np.c_[-t[:, 1], t[:, 0]]; u = np.linspace(0, 1, 24)[:, None]
        z = [f(float(v)) for v in (*D[0], *q)]; paint = lambda k, c: self.grad(name + k, *z, (0, c, 0), (1, c, 1)); s = ''
        for k in range(n):
            side = 1 if k % 2 == 0 else -1; off = side * r.uniform(.5, 1) * spread; e = r.randint(18, 24); v = max(1.4, max(W) * r.uniform(.22, .38))
            E = wide([tuple(p) for p in (D + m * (side * max(W) * .28 + off * u ** 1.8))[:e]], (.6, v, v, v * .8, v * .45, .2))
            s += fill(closed(E[0], rv(E[1])), paint(f's{k}', dark if k % 2 else col))
            s += ''.join(self.strand(p, (.1, .15, .5 * w, .6 * w, .45 * w, .15)) for p in E)
        E = wide(C, W)
        s += self.ribbon(name, *E, paint('', col), shade=((.8, .2, .92, max(W) * .32, .5, dark),), light=((.32, .24, .56, max(W) * .2, .45, light),), lines=((.55, .25, .85, .6, .6),))
        return s + ''.join(taper(p, (.1, .25, .9 * w, w, w, .7 * w, .15), self.line) for p in E)

    def fold(self, P, w, line=1.5, side=None, op=.7, shade=None, light=None):
        """One cloth fold along P, typed from where the cloth is held or pressed (deep) to where it runs out: a soft valley
        below the line and a soft ridge above it (light from above; side=1 / -1 forces a side). Goes inside ink.clip()."""
        A = resample(P, 9); t = np.gradient(A, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]; m = np.c_[-t[:, 1], t[:, 0]]
        m = m * (side or (1 if (m @ np.array([.25, 1])).sum() >= 0 else -1)); at = lambda k: [tuple(p) for p in A + m * w * k]
        return (soft(at(.5), [w, w, w * .55, .5], shade or self.shade, op, fade=(0, 1)) + soft(at(-.55), [w * .5, w * .5, w * .35, .3], light or self.light, op * .55)
                + (taper(P, (.9 * line, line, .7 * line, .2), self.line, .95) if line else ''))

    def tip(self, P, W=(1.6, 2.2, 2.3, 2.2, 1.6)):
        """silhouette line that ends in a curl tip: full width to the end, closed round"""
        return taper(P, list(W)[:-1] + [2.1], self.out)
