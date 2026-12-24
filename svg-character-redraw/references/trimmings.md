# Embroidery, braid, lace

Ornament is small, but it is where people zoom in. **Trace it; do not generate it.** A vine made from a wave, mirrored left to
right, with a handful of points per stroke looks like thorns, however fine the rendering. The same motif traced stroke by
stroke looks like the reference even with plain rendering.

## Embroidery
1. Crops at 9-12x (`look.py --ticks 10`). Work motif by motif.
2. Type each stroke along the **middle of the thread** with its width at every point: `x,y,width`. Curls need a point every 5-8 px. Put
   the text into a file `emb_traced.py` as `T = {'panel': '''...'''}` (format at the top of `trimkit.py`).
3. **Left and right separately.** Hand-drawn ornament is never an exact mirror.
4. A branch **starts inside the stem**, on its centre line and thinner than the stem there. Starting at the stem's edge leaves a knob or
   a gap.
5. Ends: small width = runs to a point; full width = rounded like a drop.
6. Overlay, fix by hand what is further off than 1-2 px, then `python3 tools/snap_strokes.py emb_traced.py` for the rest. It cut
   the average error of a test motif from .6 to .2 px. It cannot find a stroke that is in the wrong place.
7. `thread(*D['panel'])` for metal thread on dark cloth, `cord(*D['panel'])` for raised cord on pale cloth.

Why it looks right: all strokes form one path before the dark rim is drawn, so no outline shows at the crossings; the sheen sits
on the side facing the light; stitch flecks have slightly different directions. A regular dash pattern looks like a zip.

## Lace
- **Lace the viewer can inspect:** trace the scalloped edge arch by arch and the main scrolls line by line. Shade the folds of the cloth
  as large connected areas. Below that, a very faint ground of small loops of different sizes. Scattered dots alone look
  like dust.
- **Small repeated edges** on cuffs or hems: `lace(ink, name, P, depth, n, holes='petal' | 'round')` along the hem curve. Choose n so an
  arch is about as wide as in the reference.
- Sheer lace: what lies underneath shows through. Draw the lower layer completely, then the lace fill with opacity.
- Lace drawn more clearly than in the reference pulls the eye away from the face. Compare at normal size and lower the contrast.

## Braid and ribbon along an edge
Use the garment's edge curve and a second one offset inward, `closed(edge, inner[::-1])`, one gradient along its length with 4-5
alternating light and dark stops, a thin line on both sides. Corners of the garment are corners of the braid.
