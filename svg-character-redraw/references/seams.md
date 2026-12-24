# Seams, fixes, feedback

Most visible faults sit between parts or come from a fix.

## Look at every joint, enlarged 5-8x, in every view
Ear - face - hair · side hair - shoulder hair · neck - collar · shoulder - arm · elbows · wrists and cuffs · waist · hair behind
hand and sleeve · hem corners · ankles · chains and ribbons that pass under something.

Typical: hooks and kinks, double lines, skin beyond a garment edge, a flat-cut end, a sliver of a third colour.

- **Move it to find it.** `look.py --pose "hair-hair_front=rotate(4 468 30)" --bg '#ff00ff'` swings a part; magenta, a stub or a lash that
  suddenly shows is a gap that is only covered by luck. Worth doing even if nothing will ever be animated.
- **One owner per edge.** If hair already forms the visible edge of the arm, do not draw the arm's contour beside it. Two
  nearly parallel lines read as a stray line.
- **Limbs are one outline across the joint**, not two capped pieces.
- **Half-covered outlines:** a fill drawn later hides the inner half of an earlier line, which suddenly gets thin. Draw that
  piece of outline again on top.
- `check.py holes` lists page colour showing through and whether the reference is open there too. Close the others by letting
  the lower part run on underneath, not with a patch on top.
- Filler patches from earlier versions stay behind when the real part arrives. Search for them and remove them.
- Pieces made to hide under something (a flat wrist, a neck flare) become visible when that thing changes.

## Fixing
1. Look at the spot enlarged, beside the reference.
2. Decide what is wrong in the **drawing** (shape, order, line, tone), not only in the picture.
3. Note what must stay as it is.
4. Change it, render the spot and its neighbours, then the whole figure.
5. Wrong twice: trace the whole mass again.

Before a fix that touches the body, think it through in 3D. "Align the nails with the fingers" once put nails on fingers whose
backs face away.

Keep a copy of the part before every requested change (`backup/`). After editing a file by replacing a range of text,
render at once; a range that was too wide has silently deleted a neighbouring function before.

## When the person points at something
- They see the picture, not your layers. Isolate it first: `look.py --without part:layer`, one layer at a time, until it
  disappears.
- If two things could be meant, mark both on a picture with A and B and ask.
- A question is not an order. Answer it before changing anything.
- Thorough people zoom in. Zoom in before they do, and report what you know is still off.
- Show reference, new and old side by side, with the same crop.
