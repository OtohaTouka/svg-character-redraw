"""Template of a part. Copy to parts/<name>.py. Files starting with _ are ignored by the assembler.
This one draws a single curled hair lock, to show the kit; it is not part of any figure."""
from svgkit import Ink, closed, rv
from figure import P

ink = None


def layers():
    global ink
    ink = Ink('demo', out=P['out'], line=P['line'])            # the id prefix must be unique per part
    # the two edges of the lock, both typed root -> tip
    L = [(160, 60), (128, 120), (104, 190), (98, 260), (112, 318), (146, 352), (188, 356), (214, 332), (218, 306)]
    R = [(160, 60), (158, 122), (142, 190), (138, 252), (148, 300), (170, 324), (194, 326), (210, 316), (218, 306)]
    col = ink.grad('g', 0, 60, 0, 356, (0, '#c9683f'), (.4, '#ea8a58'), (.8, '#d98a6c'), (1, '#b8614b'))
    s = ink.lock('a', closed(L, rv(R)), col, L, R,
                 shade=[(.82, .1, .7, 7, .35)],                 # one shade band on the side away from the light
                 light=[(.3, .22, .42, 6, .7)],                 # one highlight where the lock turns to the light
                 lines=[(.55, .15, .7, .9)])                    # few strands
    s += ink.tip(R, (.4, 1.6, 2, 2, 1.8)) + ink.tip(L, (.4, 1.8, 2.3, 2.3, 2.2))   # both edges end in the same tip
    return {'hair_back': s}


def defs():
    return ink.svg_defs()
