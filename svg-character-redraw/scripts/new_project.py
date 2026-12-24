"""Start a drawing project.   python3 <skill>/scripts/new_project.py my_figure --ref sheet.png [--box x0,y0,x1,y1] [--name "Figure"] [--zoom 2]

Copies the tools INTO the project, so the project can be zipped, handed over and rebuilt later without the skill.
The cropped reference decides the canvas: 1 canvas unit = 1 pixel of ref/front.png. If the head is smaller than about 150 px,
use --zoom so that it ends up near 200: it adds no detail, but coordinates and line widths stay comfortable."""
import argparse
import os
import shutil
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(os.path.dirname(HERE), 'assets')
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('dir'); ap.add_argument('--ref', required=True); ap.add_argument('--box'); ap.add_argument('--name', default='Figure'); ap.add_argument('--zoom', type=float, default=1); a = ap.parse_args()
if os.path.exists(os.path.join(a.dir, 'figure.py')): sys.exit(f'{a.dir} already holds a project')
for d in ('tools', 'parts', 'ref', 'renders', 'out', 'backup'): os.makedirs(os.path.join(a.dir, d), exist_ok=True)
im = Image.open(a.ref).convert('RGBA'); page = Image.new('RGBA', im.size, 'white'); page.alpha_composite(im); im = page.convert('RGB')
if a.box: im = im.crop(tuple(int(float(v)) for v in a.box.split(',')))
if a.zoom != 1: im = im.resize((round(im.width * a.zoom), round(im.height * a.zoom)), Image.LANCZOS)
im.save(os.path.join(a.dir, 'ref', 'front.png'))
for n in ('svgkit.py', 'trimkit.py', 'keep.py'): shutil.copy(os.path.join(HERE, n), a.dir)
for n in ('assemble.py', 'look.py', 'check.py', 'palette.py', 'align_ref.py', 'snap_strokes.py'): shutil.copy(os.path.join(HERE, n), os.path.join(a.dir, 'tools'))
t = open(os.path.join(ASSETS, 'figure.py'), encoding='utf-8').read().replace('__W__', str(im.width)).replace('__H__', str(im.height)).replace('__NAME__', a.name.replace("'", ' '))
open(os.path.join(a.dir, 'figure.py'), 'w', encoding='utf-8').write(t)
for n in ('construction.py', 'BRIEF.md'): shutil.copy(os.path.join(ASSETS, n), a.dir)
shutil.copy(os.path.join(ASSETS, 'part_template.py'), os.path.join(a.dir, 'parts', '_template.py'))
print(f'{a.dir}: canvas {im.width} x {im.height}. Next: fill in CREDIT, HEAD and ORDER in figure.py, then draw parts/blockin.py')
