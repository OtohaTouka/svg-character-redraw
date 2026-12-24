# Hair

## What drawn hair really is
Enlarge the reference before deciding. In most anime-style art hair is **one mass** (or a few) with:
- long lines that converge toward the parting and swell only where two clumps separate;
- a dark wedge at the apex of every gap, and dark hollows under arches at the parting;
- a light band across all clumps at the same height on the skull, torn into points along the strands;
- shade where one mass passes under another;
- tips that thin out to nothing, single strands escaping at the outside.

It is **not** a stack of outlined leaves. That was the mistake of our first version: 126 of 127 fringe shapes were closed
and outlined. From afar it passed, enlarged it fell apart. Redrawn as masses plus open lines, it used 40 % fewer elements and
held at 7x.

## Choosing a method

| Hair in the reference | Method |
|---|---|
| Clean anime rendering, clear clumps | **A: masses + tapering lines.** Default. |
| Painterly, many loose strands, messy ends | **A for fringe and crown, bundles for everything loose** (see "Loose, messy hair") |
| Complex soft tones inside large clumps | A, plus 2-3 larger tone shapes per clump. Never a full automatic trace |

## Fringe and crown
Order from back to front. Draw what lies behind first.
1. **Back hair** behind neck and ears: darker, few details, a broad gradient.
2. **Fringe**, one `closed()` mass with a run boundary at every tip and gap apex. Its root disappears into shadow.
3. **Hollows** under the arches where the side hair lifts off the parting: darkest at the top, `Ink.grad`.
4. **Side hair and crown** as shells over the fringe roots, one mass left, one right.
5. **Lines:** 2-4 long cuts per mass, darkest at the gap apex, then the lower edges strand by strand, each fading at its tip.
6. **Highlight band** (`band`): give each clump its left and right edge as `edge_x(points)`, then the torn upper and lower
   border in strand coordinates. All clumps share one height curve, so it reads as one light on a round head. A single
   concave dome on the middle clump and small second glints near the parting are enough.
7. **Outer silhouette** last, heaviest at the crown, thinner toward the parting dip.
8. Lashes, brows and ornaments that the reference draws over the hair go on top again.

Around the face, follow the reference's clump widths and gaps. Solid curtains on both sides box the face in.

## Long hair
- Each lock: two traced edges, `ink.lock(...)` or `ink.ribbon(...)`. Shade `(u, t0, t1, width)` on the side away from the
  light, one light where the lock turns toward it, 0-3 strands. Because they are placed on `flow()`, they bend with the curl.
- **Vary widths a lot:** a main curl 30 px wide next to 8 px strands. Equal widths look like noodles, and a light streak down
  the middle of every lock looks like tubes.
- **Forked tips:** one trunk, outline split into runs: outer edge to the lower tip, back to the fork, out to the upper tip, back
  up the inner edge. Shade the trunk along edges that ignore the fork.
- **Roots vanish.** Where a lock grows out of a mass, let both edges start in one point inside the mass, start the gradient
  with the mass colour, and begin its outline 20-30 px further down. A root with a flat end looks cut off.
- **Strands that go behind a mass** end 10-15 px inside it, and the mass is drawn after them.
- **Hand over the silhouette:** where the outline of the mass meets a strand that leaves it, run the mass line on along
  the strand and taper it out. Stopping exactly at the crossing leaves a nick.
- **The colour tells the depth:** hair behind arms and body darker and redder, outer curls lighter, tips a little paler, the
  very end dark because its two outlines merge.
- Fill the whole region behind arm, waist and hand; enter real gaps as `holes=`. Check with `look.py --without hair:
  --bg '#00c878'` where other parts really end - clothes rarely sit exactly where the sheet has them.
- Keep clumps from passing directly behind spread fingers; it reads as a hand gripping hair.

## Loose, messy hair
Drawn with the method for clean locks, messy hair turns into garden hoses: same width, two outlines, a light stripe in the
middle. What makes it look loose:
- **A lock is a bundle.** `ink.bundle(name, centre_line, widths, colour, n=3, spread=7)` draws one body and n thinner strands
  that leave it and part further toward the tip. Trace the centre lines of the 8-12 big swings on each side; the strands
  come by themselves.
- **Roots fade in** instead of starting: the body is transparent at the root and solid after a fifth of its length. Start the
  centre line 20-40 px inside the mass behind it.
- **Lines much softer than at the crown**: about 1 px for the body, .6 for the strands. Full silhouette weight on every thin
  strand is what makes it look like wire.
- Mix lengths and directions; let some cross. All tips curling the same way at the same height reads as a pattern.
- Put a dark, plain mass behind the bundles, narrower than their spread. Without it the background shows between the roots.
- A handful of single hairs, `taper(P, (.2, .8, .7, .15))` in the lock colour, at the outside only.
- The head outline goes **under** the locks that cross it, otherwise it cuts them off.

## Two-tone hair
One vertical gradient per tone, shared by all locks, with 2-3 variants whose change sits at different heights. It then reads
as dyed ends instead of a cut. Keep the lightness level through the change; a darker middle looks like a dirty stripe.

## If it should move later
Keep 4-8 clumps as separate groups that run on under their neighbours, and give the scalp mass its own colour, so nothing
opens when a clump swings.

## Look for
Flat-cut roots · spurs at tips and forks · blunt line starts · highlights that ignore the strand direction · coloured slivers
beside a crossing · skin or background showing at temples and ears · the same line weight everywhere.
