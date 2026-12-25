"""Slide hand-typed embroidery strokes the last pixel onto the reference.

  python3 tools/snap_strokes.py emb_traced.py [--dark panel_edge,cape] [--reach 1.5] [--out emb_snapped.py]

emb_traced.py holds  T = {name: typed text}  (format: trimkit.py). At every point the stroke may move along its normal by at most
--reach px and get a little wider or thinner; the best fit is smoothed along the stroke. It corrects reading errors, it does
not find strokes: overlay the typed version first and fix anything that is further off by hand.
Default: threads lighter than the cloth. --dark: names whose strokes are light but framed by dark pen lines (cord on pale cloth).
After: Mio (Claude in Claude Duet)."""
import argparse
import importlib.util
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [ROOT, os.path.join(ROOT, 'tools')]
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from trimkit import parse, spline  # noqa: E402


def sampler(G):
    def at(P):
        x, y = np.clip(P[..., 0] - .5, 0, G.shape[1] - 2), np.clip(P[..., 1] - .5, 0, G.shape[0] - 2); i, j = x.astype(int), y.astype(int); u, v = x - i, y - j
        return (G[j, i] * (1 - u) + G[j, i + 1] * u) * (1 - v) + (G[j + 1, i] * (1 - u) + G[j + 1, i + 1] * u) * v
    return at


def snap(at, P, W, framed, reach):
    A, N, V = spline(P, W, 1.); n = len(A); S = np.arange(-reach, reach + .01, .25); K = np.arange(-.8, .81, .2); C = np.zeros((n, len(S), len(K)))
    for b, k in enumerate(K):
        w = np.maximum(V + k, .8)[:, None]
        for a, s in enumerate(S):
            g = lambda o: at(A[:, None] + N[:, None] * (s + o)[..., None])
            if framed: C[:, a, b] = -(g(w / 2) + g(-w / 2)).mean(1) / 2 + g(np.zeros_like(w)).mean(1) * .3 - .8 * k * k
            else: C[:, a, b] = g(w * np.linspace(-.42, .42, 5)).mean(1) - .5 * np.minimum(g(w / 2 + 1.1), 170).mean(1) - .5 * np.minimum(g(-w / 2 - 1.1), 170).mean(1) + 4 * w[:, 0] ** .5 - 3 * k * k
        C[:, :, b] -= .9 * S ** 2
    k = np.hanning(11)[1:-1]; k /= k.sum(); C = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 4, 'edge'), k, 'valid'), 0, C); b = C.reshape(n, -1).argmax(1)
    sm = lambda q: np.convolve(np.pad(q, 6, 'edge'), np.ones(13) / 13, 'valid'); s, w = sm(S[b // len(K)]), sm(K[b % len(K)]); Q, X = [], []
    for i, p in enumerate(P):
        j = 0 if i == 0 else n - 1 if i == len(P) - 1 else int(np.hypot(*(A - p).T).argmin()); e = .5 if i in (0, len(P) - 1) else 1
        Q.append(tuple(np.round(np.asarray(p, float) + N[j] * s[j] * e, 2))); X.append(round(float(max(.4, W[i] + (w[j] if W[i] > 1.8 else 0))), 2))
    return Q, X, np.abs(s).mean()


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('typed'); ap.add_argument('--ref', default=os.path.join(ROOT, 'ref', 'front.png')); ap.add_argument('--dark', default=''); ap.add_argument('--reach', type=float, default=1.5); ap.add_argument('--out', default=os.path.join(ROOT, 'emb_snapped.py')); a = ap.parse_args()
    sp = importlib.util.spec_from_file_location('typed_strokes', a.typed); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    at = sampler(np.asarray(Image.open(a.ref).convert('L')).astype(float)); F = lambda q: '(' + ', '.join(f'{v:g}' for v in q) + ')'; o = f'"""made by tools/snap_strokes.py from {os.path.basename(a.typed)}"""\nD = {{\n'
    wrong = [k for k in a.dark.split(',') if k and k not in m.T]
    if wrong: sys.exit(f'--dark: no motif {wrong}. There is: ' + ', '.join(m.T))
    for key, t in m.T.items():
        S, O = parse(t); r = [snap(at, P, W, key in a.dark.split(','), a.reach) for P, W in S]; print(key, len(S), 'strokes, mean shift %.2f px, most %.2f' % (np.mean([q[2] for q in r]), max(q[2] for q in r)))
        o += f' {key!r}: ([\n' + ''.join('  ([' + ', '.join(F(p) for p in q) + '], [' + ', '.join(f'{v:g}' for v in x) + ']),\n' for q, x, _ in r) + ' ], [' + ', '.join(F(q) for q in O) + ']),\n'
    open(a.out, 'w', encoding='utf-8').write(o + '}\n'); print(a.out)
