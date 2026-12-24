"""Take finished layers over from an existing SVG: the source is gone, or the person wants them left untouched.

  python3 keep.py old.svg                      list the groups of the file with their size
In a part module:
  from keep import take
  LAYERS, DEFS = take('ref/old.svg', {'face': 'face-face', 'hands': 'arms-hands'}, 'old-')      {our layer: group id in the file}
  def layers(): return LAYERS
  def defs(): return DEFS

Only the definitions these groups need come along, and every id gets the prefix, so nothing collides with new parts."""
import copy
import os
import re
import sys
import xml.etree.ElementTree as ET

SVG, XL = 'http://www.w3.org/2000/svg', 'http://www.w3.org/1999/xlink'
ET.register_namespace('', SVG); ET.register_namespace('xlink', XL)
HERE = os.path.dirname(os.path.abspath(__file__))
REF = re.compile(r'url\(#([^)]+)\)')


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


def text(el):
    return re.sub(r'\sxmlns(:xlink)?="[^"]*"', '', ET.tostring(el, encoding='unicode')).replace('xlink:href', 'href')


def take(path, wanted, prefix):
    root = ET.parse(path if os.path.isabs(path) else os.path.join(HERE, path)).getroot(); ids = {e.get('id'): e for e in root.iter() if e.get('id')}
    miss = [g for g in wanted.values() if g not in ids]
    if miss: raise KeyError(f'{path}: no group {miss}. Run  python3 keep.py {path}  to see what is there')
    inside = set()                      # ids that already travel inside the taken groups
    for g in wanted.values(): inside |= {e.get('id') for e in ids[g].iter() if e.get('id')}
    need, todo = [], set().union(*(refs(ids[g]) for g in wanted.values()))
    while todo:
        i = todo.pop()
        if i in need or i in inside or i not in ids: continue
        need.append(i); todo |= refs(ids[i])
    order = [i for i in ids if i in need]                 # keep the order of the file
    return {l: text(prefixed(ids[g], prefix)) for l, g in wanted.items()}, ''.join(text(prefixed(ids[i], prefix)) for i in order)


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    root = ET.parse(sys.argv[1]).getroot(); print(root.get('viewBox'))
    for e in root.iter(f'{{{SVG}}}g'):
        if e.get('id'): print(f"{e.get('id'):36s} {sum(1 for _ in e.iter()) - 1:5d} elements")
