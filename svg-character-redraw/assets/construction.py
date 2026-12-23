"""The body inside the drawing: volumes and joints in canvas pixels. Overlay it with  look.py --show guide,ours .
TODO: replace every number. Correct this file whenever a later step corrects a landmark: it is the shared truth."""
CAMERA = 'eye level'      # or 'slightly from above' ... decided from the soles, the hem ellipse and the shoulders
SKULL = dict(cx=470, cy=110, rx=62, ry=78)
PARTING = (466, 16)
EYES = [(436, 157), (500, 155)]
CHIN = (468, 229)
JOINTS = dict(neck=(468, 262), shoulder_l=(330, 310), shoulder_r=(606, 310), elbow_l=(290, 500), elbow_r=(646, 500),
              wrist_l=(225, 760), wrist_r=(708, 760), hip_l=(420, 640), hip_r=(516, 640), knee_l=(424, 1060),
              knee_r=(512, 1060), ankle_l=(424, 1500), ankle_r=(512, 1500))
BONES = [('neck', 'shoulder_l'), ('neck', 'shoulder_r'), ('shoulder_l', 'elbow_l'), ('elbow_l', 'wrist_l'), ('shoulder_r', 'elbow_r'),
         ('elbow_r', 'wrist_r'), ('hip_l', 'hip_r'), ('hip_l', 'knee_l'), ('knee_l', 'ankle_l'), ('hip_r', 'knee_r'), ('knee_r', 'ankle_r')]
# (centre x, centre y, half width, half depth as seen) - cross-sections: how round a collar, waist or hem looks from this camera
SECTIONS = []


def guide_svg():
    s = [f'<ellipse cx="{SKULL["cx"]}" cy="{SKULL["cy"]}" rx="{SKULL["rx"]}" ry="{SKULL["ry"]}"/>']
    s += [f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}"/>' for x, y, a, b in SECTIONS]
    s += [f'<path d="M{JOINTS[a][0]} {JOINTS[a][1]}L{JOINTS[b][0]} {JOINTS[b][1]}"/>' for a, b in BONES]
    s += [f'<circle cx="{x}" cy="{y}" r="5"/>' for x, y in list(JOINTS.values()) + EYES + [CHIN, PARTING]]
    return f'<g fill="none" stroke="#1a8cff" stroke-width="2">{"".join(s)}</g>'
