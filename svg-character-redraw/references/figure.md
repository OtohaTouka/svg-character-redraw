# Face, body, hands, cloth

Measurements are for orientation. The reference and its style decide.

## Proportions
Count in heads (skull top to chin) and check **widths as well as heights**. A slender adult anime figure is about 7.5-8 heads
tall; elbow near the waist, wrist near the crotch (3.8-4 heads down), knee near 5.8. Widths: hips about 1.4 heads, waist .85,
thigh at the top .7, knee .36, calf .4, ankle .2, upper arm .29, forearm .25 thinning to .16 at the wrist. A figure that
passes only the height check looks like a coat hanger.

Axes may differ: in a slightly turned pose face, torso and legs have different centre lines. Measure each.

## Face
- Cheek and jaw are one convex curve that ends at the ear lobe. When attaching the ear, say so explicitly, or the jaw
  turns into a straight line to the ear.
- A sheet can hide an inconsistency (an ear 13 px outside the jaw, covered by a lock). If a fix keeps feeling wrong, measure
  whether the reference is coherent. Then resolve it, or hide it the way the reference does, and tell the person.
- A coloured patch shares its edge with a line. A shade whose border runs somewhere else reads as a second, slipped outline.
- Soft shade at an edge: `soft(P, W, colour)` along the edge, clipped to the skin.
- **Compare lids, iris and mouth corners on their own**, at 8-12x beside the reference, before calling the face done. A
  pixel changes the mood here, and a face that is "almost right" is what people notice first. In order:
  1. Upper lid and lashes: thickness in the middle and at both ends. Ours are usually too heavy.
  2. Iris: lightness of the upper and lower half **separately**. In one figure the average matched while the upper half was 6-11
     L* too light and the lower half 4-7 too dark, and the eyes looked glassy.
  3. Extras we invented: rays, a ring, extra sparkles. If the reference has none, remove them.
  4. Mouth corners: up, level or down, and how dark. An accidental smile changes the character.

## Hands
- Think the 3D orientation through first, then draw: which way do palm and thumb point? Nails, creases and knuckle shade
  all follow from that. (An arm hanging at rest shows the thumb side; finger nails face away and are not visible.)
- Broad back of the hand up to a line of knuckles, three-part fingers of different lengths, thumb from the ball of the palm.
  Tubes of equal width look like noodles.

## Torso and chest
Keep it matter-of-fact, clothed and as modest as the reference.
- Volumes under cloth show through the silhouette, the direction of the folds and one soft shade **below and to the side
  away from the light**, not through lines around them.
- The upper slope runs smoothly into the chest. In front view the outer line falls almost straight and is fullest low
  outside; an even bulge at mid height looks like a rib cage.
- Light follows the cloth: along ridges and where the garment is stretched. **No round glow on each side** - it reads as two
  spotlights.
- Cloth bridges the middle; no centre line. No long vertical streaks across the form.

## Soft tone without filters
`soft(P, W, colour, op)` stacks the same stroke from wide and faint to narrow; it renders the same everywhere.
- **Both ends run out to nothing.** A stroke with a flat end looks like tape. Where a tone should reach a hem or a sleeve edge, start
  it outside the clipped shape and pass `fade=(0, 1)`.
- **Run it along the form**, never across: with the fold, with the hair, around the arm.
- **No ellipses for shade.** Their rim stays visible however faint they are. That goes for elbows and knees too: draw the bright
  long folds and leave the shade between them.
- Two or three large tones per garment first, then folds. Many small tones look dirty.

## Cloth
- Folds start where cloth is held, gathered or pressed, and wrap around volumes. A fold never crosses a volume in a straight
  line; end it above, resume below.
- Name the profile of a garment before drawing it: straight, convex (bell) or concave (saddle). A folded turtleneck is a saddle:
  wide roll, slightly pinched middle, flare onto the shoulders.
- Hems, bands and borders follow the measured hem curve. A straight hem is the first thing viewers notice.
- `ink.fold(P, w)` gives line, valley and ridge in one go; type P from where the cloth is held to where it runs out. **Vary
  them:** one large group at the elbow, one small one above the cuff, different lengths and angles, some joining in a Y. Evenly
  spaced arcs of the same size turn a sleeve into a caterpillar.
- Only one or two folds break the silhouette of a sleeve. If every fold does, the outline wobbles.
- Surface: one faint dark and one fainter light `hatch()` pass along the grain gives wool or linen; ribbed knit is the same idea with
  longer lines that follow the body. Keep it below the level where single lines are noticed at normal size.
- White cloth needs real shade. Compare the values; pale beige is not enough.
- Repeats (ruffles, lacing, buttons) vary a little. Draw a motif once, well, and reuse it.

## Boots
The camera height decides how much of the shaft shows; compare shaft and foot lengths with the reference before drawing.
Shaft slightly narrower at the ankle, foot as its own rounded volume toward the viewer, sole inside the outline. A tube that
ends in a bell looks like an elephant's foot.
