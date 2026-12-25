"""Take finished layers over from an existing SVG: the source is gone, or the person wants them left untouched.

  python3 keep.py old.svg                      list the groups of the file with their size
In a part module:
  from keep import take
  LAYERS, DEFS = take('ref/old.svg', {'face': 'face-face', 'hands': 'arms-hands'}, 'old-')      {our layer: group id in the file}
  def layers(): return LAYERS
  def defs(): return DEFS

Only the definitions these groups need come along, and every id gets the prefix, so nothing collides with new parts. What a
group inherits from the groups around it (position, mirroring, colour, opacity, clipping) comes along too."""
import copy
import os
import re
import sys
import xml.etree.ElementTree as ET

SVG, XL = 'http://www.w3.org/2000/svg', 'http://www.w3.org/1999/xlink'
ET.register_namespace('', SVG); ET.register_namespace('xlink', XL)
HERE = os.path.dirname(os.path.abspath(__file__))
REF = re.compile(r'url\(#([^)]+)\)')
# attributes of a surrounding group that change how its content looks
HANDED_DOWN = re.compile(r'transform|opacity|clip-path|clip-rule|mask|filter|style|class|display|visibility|color|fill.*|stroke.*|font.*|text-anchor|paint-order')


def refs(el):
    r = set()
    for e in el.iter():
        for k, v in e.attrib.items():
            r |= set(REF.findall(v))
            if k in ('href', f'{{{XL}}}href') and v.startswith('#'): r.add(v[1:])
    return r


def prefixed(el, p):
    el = copy.deepcopy(el)
    for e in el.iter():
        for k, v in list(e.attrib.items()):
            if k == 'id': e.set(k, p + v)
            elif k in ('href', f'{{{XL}}}href') and v.startswith('#'): e.set(k, '#' + p + v[1:])
            elif 'url(#' in v: e.set(k, REF.sub(lambda m: f'url(#{p}{m.group(1)})', v))
    return el


def around(el, up):
    """the groups around el, innermost first, reduced to the attributes that change how el looks"""
    o = []; p = up.get(el)
    while p is not None:
        k = {a: v for a, v in p.attrib.items() if HANDED_DOWN.fullmatch(a)}
        if k: o.append(ET.Element(f'{{{SVG}}}g', k))
        p = up.get(p)
    return o


def text(el):
    return re.sub(r'\sxmlns(:xlink)?="[^"]*"', '', ET.tostring(el, encoding='unicode')).replace('xlink:href', 'href')


def take(path, wanted, prefix):
    root = ET.parse(path if os.path.isabs(path) else os.path.join(HERE, path)).getroot(); ids = {e.get('id'): e for e in root.iter() if e.get('id')}
    miss = [g for g in wanted.values() if g not in ids]
    if miss: raise KeyError(f'{path}: no group {miss}. Run  python3 keep.py {path}  to see what is there')
    inside = set()                      # ids that already travel inside the taken groups
    for g in wanted.values(): inside |= {e.get('id') for e in ids[g].iter() if e.get('id')}
    up = {c: p for p in root.iter() for c in p}; outer = {g: around(ids[g], up) for g in wanted.values()}
    need, todo = [], set().union(*(refs(e) for g in wanted.values() for e in [ids[g]] + outer[g]))
    css = ''.join(e.text or '' for e in root.iter(f'{{{SVG}}}style')) if any(e.get('class') for g in wanted.values() for w in [ids[g]] + outer[g] for e in w.iter()) else ''
    todo |= set(REF.findall(css))
    while todo:
        i = todo.pop()
        if i in need or i in inside or i not in ids: continue
        need.append(i); todo |= refs(ids[i])
    order = [i for i in ids if i in need]                 # keep the order of the file

    def placed(g):
        s = text(prefixed(ids[g], prefix))
        for e in outer[g]: s = text(prefixed(e, prefix)).replace(' />', '>') + s + '</g>'
        return s
    style = f'<style>{REF.sub(lambda m: f"url(#{prefix}{m.group(1)})", css)}</style>' if css else ''
    return {l: placed(g) for l, g in wanted.items()}, style + ''.join(text(prefixed(ids[i], prefix)) for i in order)


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    root = ET.parse(sys.argv[1]).getroot(); print(root.get('viewBox'))
    for e in root.iter(f'{{{SVG}}}g'):
        if e.get('id'): print(f"{e.get('id'):36s} {sum(1 for _ in e.iter()) - 1:5d} elements")
