"""Lay another sheet onto this project's canvas (outfit / hair transfer).

  close-up (head, bust), two landmarks only - rotation + uniform scale, never a stretch:
    python3 tools/align_ref.py ref_coat/sheet.jpg --ours 436,157 500,155 --sheet 149.8,870.2 213.4,844 --out ref_coat/head.png
  full figure whose head/body ratio differs - separate scales above and below the chin:
    python3 tools/align_ref.py ref_coat/sheet.jpg --chin 117,229 --scales 2.21,2.45 --center 0:211,117:216,258:210,700:220 \\
        --cx 470 --out ref_coat/front.png      (--chin sheet_y,our_y ; --scales head,body ours per sheet px ; --center sheet_y:sheet_x)"""
import argparse
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from figure import H, W  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('sheet_image'); ap.add_argument('--ours', nargs=2); ap.add_argument('--sheet', nargs=2); ap.add_argument('--chin'); ap.add_argument('--scales')
ap.add_argument('--center'); ap.add_argument('--cx', type=float); ap.add_argument('--out', required=True); a = ap.parse_args()
src = np.asarray(Image.open(a.sheet_image).convert('RGB')).astype(np.float32); bg = np.median(src[:20, :20].reshape(-1, 3), 0); Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
if a.ours:
    c = lambda s: complex(*(float(v) for v in s.split(','))); z0, z1 = map(c, a.ours); w0, w1 = map(c, a.sheet)
    r = (w1 - w0) / (z1 - z0); t = w0 - r * z0; sx, sy = r.real * X - r.imag * Y + t.real, r.imag * X + r.real * Y + t.imag
    print(f'scale {1 / abs(r):.3f}, rotation {np.degrees(np.angle(r)):.1f} deg. A third landmark (the chin) may miss yours: that is the pose, accept it.')
else:
    cr, co = (float(v) for v in a.chin.split(',')); sh, sb = (float(v) for v in a.scales.split(',')); ky, kx = zip(*((float(v) for v in p.split(':')) for p in a.center.split(',')))
    s = np.where(Y <= co, sh, sb); sy = cr + (Y - co) / s; sx = np.interp(sy, ky, kx) + (X - (a.cx if a.cx is not None else W / 2)) / s
o = np.stack([map_coordinates(src[..., i], [sy, sx], order=1, mode='constant', cval=float(bg[i])) for i in range(3)], -1)
Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(a.out); print(a.out, (W, H))
