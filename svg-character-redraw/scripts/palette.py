"""Colours of the reference.
  python3 tools/palette.py ref/front.png --points root=168,585 mid=158,640 tip=165,690     median colour at named spots
  python3 tools/palette.py ref/front.png --box 340,20,600,200 -k 6                          main colours of an area"""
import argparse

import numpy as np
from PIL import Image

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('image'); ap.add_argument('--points', nargs='*'); ap.add_argument('--box'); ap.add_argument('-k', type=int, default=6); a = ap.parse_args()
im = Image.open(a.image).convert('RGB'); hexa = lambda c: '#%02x%02x%02x' % tuple(int(round(v)) for v in c)
for p in a.points or []:
    n, xy = p.split('='); x, y = (int(float(v)) for v in xy.split(','))
    print(f'{n:12s}', hexa(np.median(np.asarray(im)[max(0, y - 1):y + 2, max(0, x - 1):x + 2].reshape(-1, 3), 0)))
if a.box:
    v = np.asarray(im.crop(tuple(int(float(t)) for t in a.box.split(',')))).reshape(-1, 3).astype(float); v = v[v.min(1) < 245]
    rng = np.random.default_rng(0); v = v[rng.choice(len(v), min(len(v), 20000), replace=False)]; c = v[rng.choice(len(v), a.k, replace=False)]
    for _ in range(15):
        l = ((v[:, None] - c[None]) ** 2).sum(2).argmin(1); c = np.array([v[l == i].mean(0) if (l == i).any() else c[i] for i in range(a.k)])
    for i in np.argsort(-np.bincount(l, minlength=a.k)): print(hexa(c[i]), f'{(l == i).mean():.0%}')
