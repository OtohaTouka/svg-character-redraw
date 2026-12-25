"""Look at the reference and the drawing side by side. The one tool for tracing, comparing and presenting.

  trace   python3 tools/look.py --box 30,480,300,720 --scale 6 --show ref --ticks 20 --out renders/t.png
  compare python3 tools/look.py --box 30,480,300,720 --scale 3.5 --show ref,ours --out renders/c.png
  check   ... --show ref,ours --flip        mirrored: a tired eye sees the drawing fresh
          ... --show ref,ours,old --scale .4 thumbnail: does it read the same from far away?
          ... --show ref,overlay            traced position against the reference
          ... --show ref,fit --ref new.png  does another outfit sheet have the pose and proportions of our base body?
          ... --show ours --without hair    what do the other parts look like behind it?  (--bg '#00c878' shows holes)
  pose    ... --show ours --bg '#ff00ff' --pose "hair-hair_front=rotate(4 468 30);arms-arms=rotate(-3 330 310)" --swap eye_open:eye_closed
          moves groups the way an animation would, on magenta: whatever opens up there is a hole
  present ... --show ref,ours,old --old out/prev.svg --labels Reference,New,Before

Panels: ref | ours (outfit) | base | ghost (outfit over base) | overlay (50 % ours on ref) | fit (50 % base body on ref)
        | guide (construction on ref) | old (--old file.svg) | a path to any image (shown at the same height, e.g. a detail crop)"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, ROOT)
from PIL import Image, ImageDraw, ImageFont, ImageOps  # noqa: E402
from assemble import H, W, build, figure, raster  # noqa: E402


def font(size):
    try:
        p = subprocess.run(['fc-match', '-f', '%{file}|%{index}', 'sans:lang=zh-tw:bold'], capture_output=True, text=True).stdout.split('|')
        return ImageFont.truetype(p[0], size, index=int(p[1] or 0))
    except Exception:
        return ImageFont.load_default(size)


def ref_path(set_name='main'):
    return os.path.join(ROOT, figure.SETS[set_name].get('ref', 'ref/front.png'))


def ref(box, k, path=None):
    im = Image.open(path or ref_path()).convert('RGB')
    if im.size != (W, H):
        print(f'[look] reference is {im.size}, canvas is {(W, H)}: coordinates will not match', file=sys.stderr)
    return im.crop(box).resize((round((box[2] - box[0]) * k), round((box[3] - box[1]) * k)), Image.LANCZOS)


def ticks(im, box, k, step):
    """canvas coordinates printed on the picture itself, so readings survive any later resizing of the image"""
    d = ImageDraw.Draw(im, 'RGBA'); fn = font(17); c = (0, 70, 255, 255)
    for x in range(-(-box[0] // step) * step, box[2] + 1, step):
        X = (x - box[0]) * k; d.line([(X, 0), (X, im.height)], fill=(0, 70, 255, 60)); d.line([(X, 0), (X, 14)], fill=c, width=2)
        d.text((X + 3, 6), str(x), fill=c, font=fn)
    for y in range(-(-box[1] // step) * step, box[3] + 1, step):
        Y = (y - box[1]) * k; d.line([(0, Y), (im.width, Y)], fill=(0, 70, 255, 60)); d.line([(0, Y), (14, Y)], fill=c, width=2)
        d.text((16, Y - 11), str(y), fill=c, font=fn)
    return im


def edit_group(svg, name, change, full):
    """apply change(tag) to the opening tag of the group called name; stops if there is none, so a typo cannot pass as a clean test.
    full: the outfit view; a garment that exists there but not in the base view is simply skipped"""
    m = re.search(rf'<g\b(?=[^>]*\sid="{re.escape(name)}")[^>]*>', svg)
    if not m and re.search(rf'<g\b[^>]*\sid="{re.escape(name)}"', full): return svg
    if not m: sys.exit(f'[look] no group {name!r}. Groups: ' + ', '.join(re.findall(r'<g\b[^>]*?\sid="([^"]+)"', svg)))
    return svg[:m.start()] + change(m.group(0)) + svg[m.end():]


def pairs(arg, between, sep, form):
    for p in filter(None, (v.strip() for v in arg.split(between))):
        a, _, b = (v.strip() for v in p.partition(sep))
        if not a or not b: sys.exit(f'[look] cannot read {p!r}, expected {form}')
        yield a, b


def posed(svg, pose, swap, full=''):
    """pose: 'id=transform;id=transform'   swap: 'shown:hidden,shown:hidden' (hides the first group, shows the second)"""
    drop = lambda t, a: re.sub(rf'\s{a}="[^"]*"', '', t)
    for i, t in pairs(pose, ';', '=', '"group=rotate(5 cx cy)"'):
        def move(tag):              # on top of a transform the group already has
            own = re.search(r'\stransform="([^"]*)"', tag); return '<g transform="' + (t + ' ' + own.group(1) if own else t) + '"' + drop(tag, 'transform')[2:]
        svg = edit_group(svg, i, move, full)
    for a, b in pairs(swap, ',', ':', '"shown:hidden"'):
        svg = edit_group(svg, a, lambda t: '<g display="none"' + drop(t, 'display')[2:], full); svg = edit_group(svg, b, lambda t: drop(t, 'display'), full)
    return svg


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--box', default=f'0,0,{W},{H}'); ap.add_argument('--scale', type=float, default=3)
    ap.add_argument('--show', default='ref,ours'); ap.add_argument('--set', default='main'); ap.add_argument('--ref')
    ap.add_argument('--old'); ap.add_argument('--only'); ap.add_argument('--without', default='')
    ap.add_argument('--ticks', type=int, default=0); ap.add_argument('--flip', action='store_true')
    ap.add_argument('--bg', default='#ffffff'); ap.add_argument('--pose', default=''); ap.add_argument('--swap', default=''); ap.add_argument('--labels'); ap.add_argument('--out', required=True)
    a = ap.parse_args(); box = tuple(round(float(v)) for v in a.box.split(',')); k = a.scale
    rp = a.ref or ref_path(a.set); kw = dict(only=a.only.split(',') if a.only else None, without=[w for w in a.without.split(',') if w])
    ours = lambda view='outfit': raster(posed(build(a.set, view, **kw), a.pose, a.swap, build(a.set, 'outfit', **kw) if view == 'base' and (a.pose or a.swap) else ''), box, k, a.bg)
    P = []
    for name in a.show.split(','):
        if name == 'ref': im = ref(box, k, rp)
        elif name == 'ours': im = ours()
        elif name == 'base': im = ours('base')
        elif name == 'ghost': im = Image.blend(ours('base'), ours(), .38)
        elif name == 'overlay': im = Image.blend(ref(box, k, rp), ours(), .5)
        elif name == 'fit': im = Image.blend(ref(box, k, rp), ours('base'), .5)
        elif name == 'old': im = raster(open(a.old, encoding='utf-8').read(), box, k, a.bg)
        elif name == 'guide':
            import construction
            g = f'<svg xmlns="http://www.w3.org/2000/svg">{construction.guide_svg()}</svg>'
            im = ref(box, k, rp).convert('RGBA'); im.alpha_composite(raster(g, box, k, None)); im = im.convert('RGB')
        else:
            im = Image.open(name).convert('RGB'); im = im.resize((round(im.width * (box[3] - box[1]) * k / im.height), round((box[3] - box[1]) * k)))
        if a.ticks and not name.count('.'): im = ticks(im, box, k, a.ticks)
        P.append(ImageOps.mirror(im) if a.flip else im)
    top = 60 if a.labels else 0; gap = 8; h = max(p.height for p in P)
    out = Image.new('RGB', (sum(p.width for p in P) + gap * (len(P) - 1), h + top), (243, 241, 238) if top else (125, 125, 130)); x = 0
    for i, p in enumerate(P):
        out.paste(p, (x, top))
        if top: ImageDraw.Draw(out).text((x + p.width / 2, top / 2), a.labels.split(',')[i], font=font(32), fill='#3a2a22', anchor='mm')
        x += p.width + gap
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True); out.save(a.out); print(a.out, out.size)
    if max(out.size) > 2600: print('[look] large image: the viewer may shrink it. For tracing use a smaller box.')


if __name__ == '__main__':
    main()
