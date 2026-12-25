"""Stack the parts of a project into one SVG.   python3 tools/assemble.py out/figure.svg [set]

Part contract (parts/<name>.py):   layers() -> {layer: svg}   and optionally   defs() -> svg
layers() is called first, so gradients collected while drawing (svgkit.Ink) are complete when defs() is asked.
Also used as a library by look.py and check.py: build(), raster(), svg_box()."""
import glob
import importlib.util
import io
import os
import re
import sys
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import figure  # noqa: E402   the project's size, layer order and outfit sets

W, H = figure.W, figure.H


def load_parts(set_name='main'):
    mods = {}
    for d, allowed in figure.SETS[set_name]['dirs'].items():
        sys.path.insert(0, os.path.join(ROOT, d))
        for fn in sorted(glob.glob(os.path.join(ROOT, d, '*.py'))):
            name = os.path.splitext(os.path.basename(fn))[0]
            if name.startswith('_') or (allowed is not None and name not in allowed):
                continue
            try:
                spec = importlib.util.spec_from_file_location(f'part_{name}', fn); m = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(m)
                if hasattr(m, 'layers'):
                    mods[name] = m
            except Exception:
                print(f'[assemble] cannot load {name}', file=sys.stderr); traceback.print_exc(limit=3)
    return mods


def build(set_name='main', view='outfit', only=None, without=(), skip_parts=(), box=None, bg=None, desc=None):
    """view: 'outfit' (everything except base-only layers) or 'base' (the set's base_layers).
    only / without: 'layer', 'part:layer', 'part:' or just 'part' (if no layer has that name). skip_parts: parts.
    A name that matches nothing stops the program: a typo must not look like a passed test. bg: page colour, None = transparent."""
    cfg = figure.SETS[set_name]; drawn = []; defs = []; parts = load_parts(set_name)
    for name, m in parts.items():
        try:
            got = m.layers()
            d = m.defs() if hasattr(m, 'defs') else ''
        except Exception:
            print(f'[assemble] {name} failed', file=sys.stderr); traceback.print_exc(limit=4); continue
        if name not in skip_parts:
            defs.append(d)
        for ln, svg in got.items():
            if name in cfg.get('layer_filter', {}) and ln not in cfg['layer_filter'][name]:
                continue
            if ln not in cfg['order']:
                print(f'[assemble] {name}: layer {ln!r} is not in the order of set {set_name}', file=sys.stderr); continue
            drawn.append((name, ln, svg))
    layers = {ln for _, ln, _ in drawn} | set(cfg['order'])
    known = layers | set(parts) | {f'{n}:' for n in parts} | {f'{n}:{ln}' for n, ln, _ in drawn}
    wrong = [n for n in (*(only or ()), *without) if n not in known] + [n for n in skip_parts if n not in parts]
    if wrong:
        sys.exit(f'[assemble] nothing is called {", ".join(wrong)}. Parts: {", ".join(parts)}. Layers: '
                 + ', '.join(dict.fromkeys(f'{n}:{ln}' for n, ln, _ in drawn)))
    hit = lambda names, part, ln: bool({ln, f'{part}:{ln}', f'{part}:'} & set(names)) or (part in names and part not in layers)
    stacks = {k: [] for k in cfg['order']}
    for name, ln, svg in drawn:
        if name in skip_parts or (view == 'base' and ln not in cfg.get('base_layers', ())):
            continue
        if view == 'outfit' and ln in cfg.get('base_only', ()) and not only:
            continue
        if (only and not hit(only, name, ln)) or hit(without, name, ln):
            continue
        stacks[ln].append(f'<g id="{name}-{ln}">{svg}</g>')
    x0, y0, x1, y1 = box or (0, 0, W, H)
    page = f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="{bg}"/>' if bg else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {x1 - x0} {y1 - y0}" width="{x1 - x0}" '
            f'height="{y1 - y0}"><title>{figure.TITLE}</title><desc>{desc or figure.CREDIT}</desc><defs>{"".join(defs)}</defs>'
            + page + ''.join(''.join(stacks[k]) for k in cfg['order']) + '</svg>\n')


def svg_box(svg, box):
    """the same SVG text showing only box = (x0, y0, x1, y1)"""
    x0, y0, x1, y1 = box; m = re.search(r'<svg[^>]*>', svg); head = m.group(0)
    head = re.sub(r'\s(?:viewBox|width|height)="[^"]*"', '', head)
    head = head[:-1] + f' viewBox="{x0} {y0} {x1 - x0} {y1 - y0}" width="{x1 - x0}" height="{y1 - y0}">'
    return svg[:m.start()] + head + svg[m.end():]


def raster(svg, box=None, scale=1.0, bg='#ffffff'):
    """PIL image of (a box of) an SVG text; bg=None keeps transparency"""
    import cairosvg
    from PIL import Image
    box = box or (0, 0, W, H)
    png = cairosvg.svg2png(bytestring=svg_box(svg, box).encode(), output_width=round((box[2] - box[0]) * scale),
                           output_height=round((box[3] - box[1]) * scale), background_color=bg)
    return Image.open(io.BytesIO(png)).convert('RGB' if bg else 'RGBA')


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'figure.svg')
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    s = build(sys.argv[2] if len(sys.argv) > 2 else 'main', bg=figure.PAGE); open(out, 'w', encoding='utf-8').write(s)
    print(out, len(s), 'bytes')
