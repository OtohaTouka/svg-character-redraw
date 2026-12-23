"""The facts every part shares. 1 canvas unit = 1 pixel of ref/front.png."""
W, H = __W__, __H__
TITLE = '__NAME__'
CREDIT = 'TODO: original creator, source and licence'     # goes into the SVG <desc>
PAGE = '#ffffff'      # page colour of the exported file; None = transparent
HEAD = 210            # TODO skull top to chin in px. Line widths in the skill assume 210: multiply them by HEAD / 210
CX = W / 2            # TODO centre line of the face / torso (measure it)

# colours sampled with tools/palette.py - real values, not guesses
P = dict(
    out='#1d0b08',    # silhouette line: as dark as the reference's darkest line
    line='#5a2a1c',   # inner lines, softer
)

# layers from back to front; every layer has exactly one owner part
ORDER = ['blockin', 'hair_back', 'body', 'boots', 'skirt', 'arms_back', 'hands', 'body_cuffs', 'arms', 'torso',
         'hair_shoulder', 'neck', 'body_top', 'collar', 'face', 'hair_front', 'ornament']

# dirs: {folder: None = every module, or a list of module names}
SETS = {
    'main': dict(dirs={'parts': None}, order=ORDER, ref='ref/front.png',
                 base_layers=['hair_back', 'body', 'hands', 'body_cuffs', 'hair_shoulder', 'neck', 'body_top', 'face', 'hair_front'],
                 base_only=['body_cuffs'],      # shown only in the base view
                 layer_filter={}),              # {'arms': ['hands']} = take only these layers of a shared module
}
