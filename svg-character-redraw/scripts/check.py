"""Measured checks. They catch what the eye skips; they do not say whether the drawing looks good - look at it for that.

  python3 tools/check.py ids        out/figure.svg         missing or duplicate ids, XML validity
  python3 tools/check.py silhouette out/figure.svg [--zones head=0,0,937,210 hem=0,1200,937,1500] [--save renders/s.png]
  python3 tools/check.py values     out/figure.svg [--zones ...]     lightness (L*) of darks, mids and lights against the reference
  python3 tools/check.py holes      [set]                  page colour showing through inside the figure
  python3 tools/check.py peek       [set] [--part body]    base body visible in the outfit view (must be ~0); --part = module that draws it
  python3 tools/check.py same       old.svg new.svg [--zones ...]    what changed between two versions
  python3 tools/check.py browser    out/figure.svg         render in Chrome/Chromium and compare with cairosvg"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, ROOT)
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from scipy import ndimage  # noqa: E402
from assemble import H, W, build, figure, raster  # noqa: E402

read = lambda p: open(p, encoding='utf-8').read()


def ref_img(st='main'):
    return Image.open(os.path.join(ROOT, figure.SETS[st].get('ref', 'ref/front.png'))).convert('RGB')


def zones(a):
    z = {'all': (0, 0, W, H)}
    for s in a.zones or []:
        n, b = s.split('='); z[n] = tuple(int(float(v)) for v in b.split(','))
    return z


def page_colour(a):
    return np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]), 0)


def figure_mask(im, tol=30):
    """everything that is not page background connected to the border (white or any even page colour)"""
    a = np.asarray(im.convert('RGB')).astype(int); lab, _ = ndimage.label(abs(a - page_colour(a)).max(2) <= tol)
    b = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); return ~np.isin(lab, b[b > 0])


def lightness(im):
    c = np.asarray(im.convert('RGB')).astype(float) / 255; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    y = c @ np.array([.2126, .7152, .0722]); return np.where(y > .008856, 116 * np.cbrt(y) - 16, 903.3 * y)


def ids(a):
    s = read(a.args[0]); have = re.findall(r'\sid="([^"]+)"', s)
    used = set(re.findall(r'href="#([^"]+)"', s)) | set(re.findall(r'url\(#([^)]+)\)', s))
    import xml.dom.minidom
    xml.dom.minidom.parseString(s.encode())
    print('xml ok | missing:', sorted(used - set(have)) or 'none', '| duplicates:', sorted({i for i in have if have.count(i) > 1}) or 'none',
          '| paths:', s.count('<path'), '| bytes:', len(s))


def silhouette(a):
    R, G = figure_mask(ref_img(a.set)), figure_mask(raster(read(a.args[0])))
    for n, (x0, y0, x1, y1) in zones(a).items():
        p, q = R[y0:y1, x0:x1], G[y0:y1, x0:x1]
        print(f'{n:12s} overlap {(p & q).sum() / max(1, (p | q).sum()):.3f}   area ours/reference {q.sum() / max(1, p.sum()):.2f}')
    if a.save:
        o = np.full((H, W, 3), 255, np.uint8); o[R & G] = (205, 205, 210); o[R & ~G] = (40, 110, 230); o[G & ~R] = (230, 70, 50)
        Image.fromarray(o).save(a.save); print(a.save, '- blue: missing in ours, red: too much in ours')


def values(a):
    im = ref_img(a.set); R, G = lightness(im), lightness(raster(read(a.args[0]))); m = figure_mask(im)
    print('L* percentiles, reference -> ours'); q = (1, 5, 25, 50, 75, 95)
    for n, (x0, y0, x1, y1) in zones(a).items():
        k = m[y0:y1, x0:x1]; r, g = (np.percentile(v[y0:y1, x0:x1][k], q) for v in (R, G))
        print(f'{n:12s}', '  '.join(f'p{p}: {u:.0f}->{v:.0f}' for p, u, v in zip(q, r, g)))


def holes(a):
    st = a.args[0] if a.args else a.set; key = (255, 0, 255)
    g = np.asarray(raster(build(st), bg='#ff00ff')).astype(int); lab, n = ndimage.label((abs(g - np.array(key)).sum(2) < 12))
    b = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))); r = np.asarray(ref_img(st)).astype(int); page = page_colour(r); found = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        k = lab[sl] == i
        if i in b or k.sum() < 4: continue
        c = np.median(r[sl][k], 0); found.append((int(k.sum()), int(sl[1].start), int(sl[0].start), 'also open in the reference' if abs(c - page).max() < 32 else 'NOT open in the reference: rgb(%d,%d,%d)' % tuple(c)))
    for q in sorted(found, reverse=True)[:40]: print(f'{q[0]:5d} px at x {q[1]} y {q[2]}  {q[3]}')
    print(len(found), 'openings')


def report(d, label):
    m = d > 24; lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=2)); print(label, int(m.sum()), 'px')
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        c = int((m[sl] & (lab[sl] == i)).sum())
        if c > 2: print(f'  {c:5d} px  x {sl[1].start}-{sl[1].stop}  y {sl[0].start}-{sl[0].stop}')


def peek(a):
    st = a.args[0] if a.args else a.set; r = lambda sk: np.asarray(raster(build(st, skip_parts=sk))).astype(int)
    report(abs(r(()) - r((a.part,))).max(2), f'{a.part} visible in the outfit view:')


def same(a):
    p, q = (np.asarray(raster(read(s))).astype(int) for s in a.args[:2])
    for n, (x0, y0, x1, y1) in zones(a).items(): report(abs(p - q).max(2)[y0:y1, x0:x1], f'{n}: changed')


def browser(a):
    exe = next((e for e in ('google-chrome', 'chromium', 'chromium-browser', 'chrome', 'microsoft-edge') if shutil.which(e)), None)
    if not exe: print('no Chrome/Chromium here: ask the person to open the SVG in their browser'); return
    with tempfile.TemporaryDirectory() as t:
        shutil.copy(a.args[0], os.path.join(t, 'f.svg')); open(os.path.join(t, 'p.html'), 'w').write(f'<body style="margin:0"><img src="f.svg" style="width:{W}px;display:block">')
        png = os.path.join(t, 's.png')
        subprocess.run([exe, '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--disable-background-networking', '--disable-component-update', '--no-first-run', f'--window-size={W},{H + 200}', f'--screenshot={png}', 'file://' + os.path.join(t, 'p.html')], capture_output=True, timeout=120)
        s = Image.open(png).convert('RGB').crop((0, 0, W, H)); c = raster(read(a.args[0]))
        if a.save: s.save(a.save)
        d = abs(np.asarray(s).astype(int) - np.asarray(c)); print(f'{exe} against cairosvg: mean difference {d.mean():.2f} of 255 (below about 1 is anti-aliasing only)')
        report(np.where(d.max(2) > 90, 255, 0), 'strongly different:')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    F = dict(ids=ids, silhouette=silhouette, values=values, holes=holes, peek=peek, same=same, browser=browser)
    ap.add_argument('what', choices=F); ap.add_argument('args', nargs='*'); ap.add_argument('--zones', nargs='*'); ap.add_argument('--set', default='main')
    ap.add_argument('--save'); ap.add_argument('--part', default='body'); a = ap.parse_args(); F[a.what](a)
