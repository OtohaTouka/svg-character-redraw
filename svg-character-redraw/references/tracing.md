# Tracing by eye

You can read outlines off an enlarged crop directly. At 6x, points land within 1-2 px of the reference; from a shrunken
full view they are off by 4 px and more, fingertips by 10. So the crop decides the accuracy.

## Reading coordinates
```bash
python3 tools/look.py --box 30,480,300,720 --scale 6 --show ref --ticks 20 --out renders/t.png
```
- The ticks print **canvas coordinates on the image itself**, so your readings stay right even if the viewer shrinks the
  picture. Keep a crop under about 1700 px a side. Use 6x for large curves, 9-12x for fringe tips, eyes, fingers.
- Type what you see as points in canvas coordinates. Smooth curves need few points: one every 10-15 px, closer in tight
  bends. Too many points make wobbly lines, too few cut corners.
- **Trace each lock or fold as two edges, root to tip,** ending in the same point. Everything inside is derived from them.
- **Trace the gaps too** (sky between strands, skin between fringe clumps). The eye reads those shapes as strongly as the
  hair itself, and they are easier to judge than the strands.
- Start a new run in `closed()` at every real corner: tip, fork, gap apex, hem corner. Everywhere else stay on one run.
- Note while tracing: which edge is in front, where a line fades out, where it is darkest.

Then overlay (`--show ref,overlay`) and correct what is off. One overlay round is normal. Measure with a tool only where
the overlay leaves doubt.

## Lines
Widths for a head of 210 px (skull top to chin); scale with the head.

| Line | Width | Colour |
|---|---|---|
| Silhouette against the background, deep gaps | 2.0-2.6, thinner toward light and fine tips | the reference's darkest, often almost black |
| Edge between two large masses | 1.3-1.8, fading out | dark, slightly coloured |
| Inner strands, folds | 0.5-1.0, ends at 0.2 | softer line colour, opacity .5-.8 |

- A width profile such as `(.3, 1.9, .9, .7, .8, 2.1)` says: starts from nothing, presses where the masses part, thins out
  along the way, darkest at the gap.
- Thick ends are round by default, so lines that meet close cleanly. `cap='point'` (or `'point-start'`, `'point-end'`) only
  for a line that grows out of another one: at a corner two points cross into little spurs.
- **Draw a silhouette with corners as one line:** `ink.outline(run1, run2, ...)`, runs split like in `closed()`. Separate
  strokes per side always leave a nick or a knob at some corner.
- At a fork only **one** of the two lines gets a thick start; the other begins thin.
- When in doubt draw fewer inner lines. A first pass usually has twice as many as the reference.

## Colour and values
- Sample at named spots rather than averaging an area: root, middle, tip, shaded side, hollow, highlight
  (`palette.py --points`). Averages mix line, base and light into mud.
- `check.py values` compares lightness percentiles. Typical findings: our darkest lines were L* 17 where the reference had
  2; white sleeves lacked their darkest quarter. Fix by darkening the few silhouette lines and deepening the shade shapes,
  not by adding more of them.
- Long forms change colour along their length. One gradient in canvas coordinates per lock or panel (`Ink.grad`) with 3-4
  sampled stops does more than several shade shapes.
- **An average hides contrast.** Measure the light and the dark half of a form separately (upper and lower iris, lit and
  shaded side of a sleeve). A drawing can match the mean exactly and still look flat or glaring.

## Automatic tracing
Potrace, VTracer and similar tools cut the picture by colour, not by object: thousands of shapes, no layers, nothing behind
the arm. Editing that is slower than drawing. Use it at most for a flat emblem or pattern that is not worth drawing.
