"""Embroidery and lace. Read references/trimmings.md first: ornament is traced stroke by stroke, never generated from a wave.

  T = {'panel': '''
  694,1508,.5 696,1516,2.6 691,1531,2.2 682,1547,1.4      one stroke per line: x,y,width along the centre line
  o 780,1712,3.5,4.5                                      o = an oval: x,y,half width,half height
  '''}
  D = {k: parse(t) for k, t in T.items()}       or, after tools/snap_strokes.py:   from emb_snapped import D
  thread(*D['panel'])    metal thread on dark cloth          cord(*D['panel'])    raised cord on pale cloth
  lace(ink, 'hem', P, 24, 9)    small repeated lace edge along a curve

Embroidery pen, thread, cord and lace patterns: after the tools Mio (Claude in Claude Duet) wrote for her own figure."""
import math
import random

import numpy as np
from svgkit import _seg, f, fill, resample


def parse(t):
    """typed text -> (strokes, ovals); a stroke is (points, widths)"""
    S, O = [], []
    for ln in t.strip().splitlines():
        ln = ln.split('#')[0].strip()
        if not ln: continue
        if ln[0] == 'o': O.append(tuple(map(float, ln[1:].strip().split(',')))); continue
        q = [tuple(map(float, p.split(','))) for p in ln.split()]; S.append(([(a, b) for a, b, _ in q], [w for *_, w in q]))
    return S, O


# ---------------------------------------------------------------- the pen
def spline(P, W, step=1.):
    """centripetal Catmull-Rom through the typed points (no loops in tight curls), one point every `step` px.
    Returns points, unit normals, widths"""
    P = np.asarray(P, float); W = np.asarray(W, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    t = np.r_[0, np.cumsum(np.maximum(np.hypot(*np.diff(Q, axis=0).T), 1e-3) ** .5)]; X, V = [], []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; ta, tb, tc, td = t[i - 1:i + 3]; u = np.linspace(tb, tc, 14, endpoint=False)[:, None]
        A1 = (tb - u) / (tb - ta) * a + (u - ta) / (tb - ta) * b; A2 = (tc - u) / (tc - tb) * b + (u - tb) / (tc - tb) * c
        A3 = (td - u) / (td - tc) * c + (u - tc) / (td - tc) * d; B1 = (tc - u) / (tc - ta) * A1 + (u - ta) / (tc - ta) * A2
        B2 = (td - u) / (td - tb) * A2 + (u - tb) / (td - tb) * A3; X.append((tc - u) / (tc - tb) * B1 + (u - tb) / (tc - tb) * B2)
        k = np.linspace(0, 1, 14, endpoint=False); k = k * k * (3 - 2 * k) * .5 + k * .5; V.append(W[i - 1] + (W[i] - W[i - 1]) * k)
    X = np.vstack(X + [P[-1:]]); V = np.r_[np.concatenate(V), W[-1]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(X, axis=0).T))]
    g = np.linspace(0, s[-1], max(5, int(round(s[-1] / step))) + 1); A = np.c_[np.interp(g, s, X[:, 0]), np.interp(g, s, X[:, 1])]
    T = np.gradient(A, axis=0); T /= np.maximum(np.hypot(*T.T), 1e-6)[:, None]
    return A, np.c_[-T[:, 1], T[:, 0]], np.interp(g, s, V)


def poly(P, tol=.035):
    """closed outline as short relative steps, without the points that lie on a line between their neighbours"""
    P = np.asarray(P, float); m = len(P) // 2; keep = np.zeros(len(P), bool); keep[[0, m, -1]] = True; st = [(0, m), (m, len(P) - 1)]
    while st:
        i, j = st.pop()
        if j - i < 2: continue
        a, d = P[i], P[j] - P[i]; q = P[i + 1:j] - a; n = float(np.hypot(*d))
        e = np.hypot(*q.T) if n < 1e-6 else abs(d[0] * q[:, 1] - d[1] * q[:, 0]) / n; k = int(e.argmax())
        if e[k] > tol: k += i + 1; keep[k] = True; st += [(i, k), (k, j)]
    x, y = np.round(P[0], 1); o = f'M{x:g} {y:g}'
    for a, b in P[keep][1:]:
        dx, dy = round(a - x, 2), round(b - y, 2); x += dx; y += dy; o += f'l{dx:g} {dy:g}'
    return o + 'z'


def shape(P, W, grow=0, step=.8):
    """outline of one stroke. A full end (>= 1.8) is rounded, a thin one runs to a point"""
    A, N, V = spline(P, W, step); V = np.maximum(V + grow * 2, 0); L, R = A + N * V[:, None] / 2, A - N * V[:, None] / 2; T = np.c_[N[:, 1], -N[:, 0]]
    cap = lambda i, s: ([tuple(A[i] + T[i] * s * V[i] * .5 * math.cos(a) + N[i] * V[i] * .5 * math.sin(a)) for a in (1.25, .9, .5, .17, -.17, -.5, -.9, -1.25)]
                        if W[i] >= 1.8 else [tuple(A[i] + T[i] * s * V[i] * .9)])
    Q = [*map(tuple, L), *cap(-1, 1), *map(tuple, R[::-1]), *cap(0, -1)[::-1]]; return poly([*Q, Q[0]])


def oval(x, y, a, b):
    return f'M{f(x - a)} {f(y)}a{f(a)} {f(b)} 0 1 1 {f(2 * a)} 0a{f(a)} {f(b)} 0 1 1 {f(-2 * a)} 0z'


def sheen(P, W, k=.3, w=.3):
    """thin stroke along whichever side of the thread faces the light (up, slightly left); k < 0 = the shaded side"""
    A, N, V = spline(P, W, .8); s = N @ np.array([-.5, -.86]); s = np.convolve(np.pad(s, 6, 'edge'), np.ones(13) / 13, 'valid')
    C = A + N * (V * k * s)[:, None]; w = np.maximum(V * w * (.35 + .65 * np.abs(s)), .25); T = np.gradient(C, axis=0); T /= np.maximum(np.hypot(*T.T), 1e-6)[:, None]
    M = np.c_[-T[:, 1], T[:, 0]]; L, R = C + M * w[:, None] / 2, C - M * w[:, None] / 2; return poly([*map(tuple, L), *map(tuple, R[::-1]), tuple(L[0])], .06)


def stitches(S, seed, gap, spread=.37):
    """loose stitch flecks along the strokes, slightly different directions, never in rows (a regular dash looks like a zip)"""
    R = random.Random(seed); o = ''
    for p, w in S:
        A, N, V = spline(p, w, .5); i = R.random() * gap
        while i < len(A):
            j = int(i); v = V[j]
            if v > 1.5:
                x, y = A[j] + N[j] * v * R.uniform(-spread, spread); l = R.uniform(.4, 1.1); t = R.uniform(-.7, .7); dx, dy = N[j][1] * l, -N[j][0] * l
                o += f'M{x:.1f} {y:.1f}l{dx * math.cos(t) - dy * math.sin(t):.1f} {dx * math.sin(t) + dy * math.cos(t):.1f}'
            i += R.uniform(.5, 1.5) * gap / max(1, v / 3)
    return o


def thread(S, O=(), rim='#1b1e35', body='#b0b2bd', core='#7b7e8c', light='#f2f3f6', fleck='#5d6072', rim_op=.55, seed=1):
    """metal thread on dark cloth. All strokes form ONE path before the rim is drawn, so no outline shows where they cross.
    Gold: body '#c9a25e', core '#94703a', light '#fbeec3', fleck '#7a5a2c'"""
    ov = ''.join(oval(*o) for o in O); P = lambda d, c, q: f'<path d="{d}" fill="{c}" fill-opacity="{q}"/>' if d else ''; b = ''.join(shape(p, w) for p, w in S) + ov
    s = f'<path d="{b}" fill="{body}" stroke="{rim}" stroke-width="2.2" stroke-opacity="{rim_op}" stroke-linejoin="round"/>' + P(b, body, 1)
    s += P(''.join(shape(p, [max(v - 2.9, 0) * 1.05 for v in w]) for p, w in S if max(w) > 3.6), core, .6) + P(''.join(sheen(p, w, .32, .26) for p, w in S), light, .75)
    for k, (gap, c, sw, q) in enumerate(((7, fleck, .65, .45), (6, light, .7, .6))):
        s += f'<path d="{stitches(S, seed + k, gap)}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" stroke-opacity="{q}"/>'
    return s + P(''.join(oval(x - .3, y - .4, a * .6, c * .6) for x, y, a, c in O), light, .7)


def cord(S, O=(), line='#857b75', body='#d3ccc6', shade='#aaa19c', light='#f5f1eb', lw=1.5):
    """raised cord on pale cloth: one pen line around the whole scroll, pale inside, shaded on the side away from the light"""
    b = ''.join(shape(p, w) for p, w in S) + ''.join(oval(*o) for o in O); thin = [(p, [max(v - lw, 0) for v in w]) for p, w in S]
    return (f'<path d="{b}" fill="{line}" stroke="{line}" stroke-width="{lw}" stroke-linejoin="round"/>'
            + f'<path d="{"".join(shape(p, w, -lw / 2) for p, w in S) + "".join(oval(x, y, max(a - lw / 2, .1), max(c - lw / 2, .1)) for x, y, a, c in O)}" fill="{body}"/>'
            + f'<path d="{"".join(sheen(p, w, -.28, .42) for p, w in thin)}" fill="{shade}" fill-opacity=".8"/><path d="{"".join(sheen(p, w, .24, .3) for p, w in thin)}" fill="{light}" fill-opacity=".6"/>')


# ---------------------------------------------------------------- lace
def scallops(P, depth, n, bumps=5, base=.7, bump=.05):
    """wavy lower edge along P (typed left to right): n arches, each with small bumps. Returns the list of smooth runs and
    place(u, v): u 0..1 along the edge, v 0..1 from the seam to the tip of the arches"""
    A = resample(P, 240); T = np.gradient(A, axis=0); T /= np.maximum(np.hypot(*T.T), 1e-6)[:, None]; N = np.c_[-T[:, 1], T[:, 0]]

    def place(u, v):
        k = min(max(u, 0), 1) * 239; i = min(int(k), 238); q = k - i
        return tuple(A[i] * (1 - q) + A[i + 1] * q + (N[i] * (1 - q) + N[i + 1] * q) * v * depth)
    arch = lambda t: base + (1 - base) * max(0, math.sin(math.pi * t)) ** .5
    return [[place((i + (j + k / 4) / bumps) / n, arch((j + k / 4) / bumps) + bump * math.sin(math.pi * k / 4)) for k in range(5)] for i in range(n) for j in range(bumps)], place, arch


def lace(ink, name, P, depth, n, holes='petal', col='#f4f0ec', line='#7c7276', hole='#d3cacb', shade='#c4bac2', bumps=5, w=1.2):
    """Small repeated lace edge (cuffs, hems seen from some distance). holes: 'petal' (cotton lace) or 'round' (crochet).
    Lace the viewer can inspect is traced arch by arch instead."""
    E, at, arch = scallops(P, depth, n, bumps, *((.72, .045) if holes == 'petal' else (.45, .06))); top = [at(i / 20, -.06) for i in range(21)]
    d = f'M{f(top[0][0])} {f(top[0][1])}' + _seg(top) + f'L{f(at(1, arch(0))[0])} {f(at(1, arch(0))[1])}' + ''.join(_seg(r[::-1]) for r in E[::-1]) + 'Z'
    W = math.dist(at(0, .5), at(1 / n, .5)); H = ''; r = min(depth * .1, W / bumps * .33)
    circ = lambda p, a, b, g: f'M{f(p[0] - a * math.cos(g))} {f(p[1] - a * math.sin(g))}A{f(a)} {f(b)} {f(math.degrees(g))} 1 0 {f(p[0] + a * math.cos(g))} {f(p[1] + a * math.sin(g))}A{f(a)} {f(b)} {f(math.degrees(g))} 1 0 {f(p[0] - a * math.cos(g))} {f(p[1] - a * math.sin(g))}Z'
    for i in range(n):
        c = at((i + .5) / n, .1)
        if holes == 'petal':
            for j in range(5):
                t = (j - 2) / 2 * .5; q = at((i + .5 + t * .55) / n, .12 + .5 * math.cos(t * 1.9)); H += circ(q, min(depth * .17, W * .15), min(depth * .065, W * .05), math.atan2(q[1] - c[1], q[0] - c[0]))
        else:
            for j in range(bumps): t = (j + .5) / bumps; H += circ(at((i + t) / n, arch(t) * .84), *(r * (.75 if j in (0, bumps - 1) else 1),) * 2, 0)
            for j in range(bumps - 1): t = (j + 1) / bumps; H += circ(at((i + .5 + (t - .5) * .75) / n, arch(t) * .52), *(r * .6,) * 2, 0)
    g = ink.grad(name + 'g', *map(f, at(.5, 0)), *map(f, at(.5, .6)), (0, shade, .8), (1, shade, 0))
    edge = f'M{f(E[0][0][0])} {f(E[0][0][1])}' + ''.join(_seg(q) for q in E)
    return (fill(d, col) + fill(d, g) + f'<path d="{H}" fill="{hole}" stroke="{line}" stroke-width="{f(w * .5)}" stroke-opacity=".7"/>'
            + f'<path d="{edge}" fill="none" stroke="{line}" stroke-width="{f(w)}" stroke-linejoin="round" stroke-linecap="round"/>')
