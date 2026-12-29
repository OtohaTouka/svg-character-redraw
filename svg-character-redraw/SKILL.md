---
name: svg-character-redraw
description: Redraw a character illustration as hand-written, layered SVG that closely matches a reference image (anime or game character sheets, standing portraits, mascots). Use whenever someone wants a character, person or detailed figure turned into SVG or vector art, wants an existing SVG character fixed or brought closer to its reference (hair, face, hands, clothes, seams, "it looks wrong when I zoom in"), wants a base body under the clothes, or wants another outfit or hairstyle put on the same figure. Includes the drawing kit, comparison tools and checks. Not for icons, logos, charts or loose doodles.
license: MIT
---

# SVG character redraw

You look at the reference, read outlines straight off enlarged crops, and rebuild the figure from three marks: **colour
masses without outlines, open lines whose width changes, and locks whose shading follows their own edges**. Then you put
the picture next to the reference, look, and correct. The result is a layered SVG of named parts, not an automatic trace.

Two things decide the quality, in this order:
1. **Getting the big shapes and proportions right before any detail.** No amount of rendering rescues a wrong shape.
2. **Looking at your own output, enlarged, next to the reference, every round.** The areas you never enlarged are where the
   person will find the mistakes.

## Before starting
- Draw only characters the person owns, has a licence for, or that are clearly licensed for derivative work. Credit the
  creator, source and licence in `figure.py` (it goes into the SVG `<desc>`). Decline protected commercial characters.
- Say what to expect: clean cel shading and line art come out very close. Soft painterly blending and single-hair texture
  stay the ceiling; enlarged far enough, tones are visible as shapes.
- Another outfit for an existing figure? If its sheet is still to be generated, have it made **in our pose** from a picture of the base
  body (`outfits.md`, "Same pose first"). A sheet in another pose means guessed sleeves and coat fronts; say so before starting.
- Will it be animated later (blinking, swaying hair, a moving page)? If the person hints at it, settle it now: separate eyelids,
  mouths and locks are easy to draw from the start and tedious to add.
- If it is unclear, ask one question: close match, or a stylised redraw? A realistic figure drawn half-well looks uncanny;
  a stylised one does not.
- Get the largest reference there is. Expression sheets and detail crops often show the same hair or hand at 2-3 times the
  resolution of the full figure.

## What to read when

| File | Read it |
|---|---|
| `references/tracing.md` | before tracing anything: how to read coordinates, line weights, values |
| `references/hair.md` | before drawing hair - the largest and most visible area of most characters |
| `references/figure.md` | before faces, hands, bodies, cloth or boots |
| `references/seams.md` | when assembling, and before answering any "this looks wrong" |
| `references/outfits.md` | only for a base body under the clothes, or an outfit / hairstyle from another sheet |
| `references/trimmings.md` | only if the figure wears embroidery, braid or lace |
| `references/animation.md` | only if it should move one day - **before drawing**, because it changes how parts are split |

## Workflow

### 1. Set up
```bash
python3 -c "import cairosvg, PIL, numpy, scipy"    # no error: skip the next two lines and write python3 instead of .venv/bin/python
python3 -m venv .venv
.venv/bin/python -m pip install "cairosvg>=2.9.1" "pillow>=13.0.0" numpy scipy
.venv/bin/python <this skill>/scripts/new_project.py my_figure --ref sheet.png --box x0,y0,x1,y1 --name "Name"
```
With `uv`, use `uv venv` and `uv pip install --python .venv` with the same packages for those two lines. If you made `.venv`, use `.venv/bin/python` (on Windows `.venv/Scripts/python`) wherever this skill says `python3`, and stay in the folder that holds `.venv`. From there, put `my_figure/` before every path (the tool, `--out`, `--ref`, `--old`, SVG and image files) in the other commands of this skill, which are written from inside the project folder: `.venv/bin/python my_figure/tools/look.py ... --out my_figure/renders/t.png`. For the source archive in step 6 use `tar czf my_figure/out/name_source.tar.gz -C my_figure --exclude=renders --exclude=backup --exclude=out --exclude=__pycache__ .`; without `-C my_figure` it packs `.venv` and everything beside the project. Paths inside the project's own `.py` files (`SETS`, `take()`) count from the project folder: leave them as they are. `pillow` 13 needs Python 3.11 or newer. `cairosvg` also needs the cairo system library (Debian/Ubuntu: `libcairo2`).

This crops the reference to the figure and makes **its pixels the canvas units**. Everything is drawn in these coordinates
and never rescaled. Head smaller than about 150 px in the reference: add `--zoom 2` or so. The tools are copied into the project, so it can be handed over and rebuilt later.

### 2. Understand the picture
Look at the whole figure, then write into `BRIEF.md` and `construction.py`:
- **Camera height.** Are the tops or the soles of the shoes visible, how round are the hem, collar and cuffs? A sheet drawn
  slightly from above changes every ellipse, the length of the shafts and the visible part of the shoulders.
- **Volumes:** skull, rib cage, pelvis, limb axes, joints. Use the side and back views if the sheet has them. Hair wraps
  the skull and sleeves wrap arms; without a body inside, parts look like cut-outs.
- **Light, values, lines:** where shade falls, how dark the darkest line really is, which edges have no line at all.
- **Where the reference is inconsistent** with itself; decide now how to resolve it.

Overlay the construction (`look.py --show guide`) and correct it by eye.

### 3. Block in the whole figure, then show it
Draw `parts/blockin.py`: 15-25 flat masses for the entire figure, sampled colours, no lines, no shading:
```python
from svgkit import closed, fill
def layers():
    return {'blockin': fill(closed([(…), (…)], [(…), (…)]), '#c4613f')      # back hair; one line per mass, back to front
                     + fill(closed([…]), '#f3e9df')}                          # dress …
```
Let every mass run on under the one in front of it; slits left here come back later as seams. Compare at thumbnail size and as an overlay, run `check.py silhouette`, and fix every proportion now. **Show this to the person before
going on**: a wrong head size costs one minute here and a day later. Replace the masses part by part as real parts appear.

### 4. Draw the parts, back to front
One module per part in `parts/`, each owning its layers (contract: `parts/_template.py`). For each part:
1. Trace from ticked crops at 6-12x (`tracing.md`): edges, gaps, the few lines that matter.
2. Masses first, then silhouette lines, then tone, then the few strands or folds.
3. Render next to the reference at about 3x and at 6x. Name the biggest difference, fix it, repeat. Expect 3-5 rounds.
4. Fix in this order: silhouette and placement, then structure, then tone, then detail.

Hidden areas count: hair runs on behind the arm, the arm runs on inside the sleeve. Check what lies behind a part with
`look.py --without <part>: --bg '#00c878'`.

### 5. Look with fresh eyes
- `--flip` (mirrored), `--scale .3` (thumbnail), at 1x, 3x and 6x, and `check.py silhouette` for what sticks out.
- `check.py values`: are the darkest lines as dark and the white cloth shaded as strongly as in the reference? Pale,
  brownish lines and unshaded white cloth are the usual reason a faithful drawing still looks weak.
- Eyelids, iris and mouth corners at 8-12x beside the reference (`figure.md`, Face).
- Zoom into **every** joint and seam (`seams.md`), in every view you deliver. Swing hair and arms once with `--pose` on magenta.
- **If a shape is still wrong after two corrections, stop correcting.** Trace that whole mass again from a new crop.
  Nudging points keeps producing variations of the same mistake.

### 6. Deliver
```bash
python3 tools/assemble.py out/name.svg && python3 tools/check.py ids out/name.svg && python3 tools/check.py browser out/name.svg
python3 tools/look.py --show ref,ours,old --old out/previous.svg --labels Reference,New,Before --scale .9 --out out/compare.png
tar czf out/name_source.tar.gz --exclude=renders --exclude=backup --exclude=out --exclude=__pycache__ .
```
Send the SVG, a labelled comparison with enlarged views of the areas that were criticised, **and the source archive every
time** - working folders disappear, and a figure without its source can only be patched. Leave the reference image out of
the archive if its licence does not allow sharing it. Say plainly what still differs.

## Rules worth remembering
- **Masses have no outline.** Lines are separate, open, and change width: thick where a mass meets the background or a deep
  gap, thin or absent inside. An outline around every shape turns hair into leaves and cloth into tiles.
- **Shade and light follow the form's own edges** (`Ink.lock`, `flow`, `band`, `soft`), never free-floating blobs or ellipses, and
  they run out at both ends.
- **Regularity is what looks generated.** Equal spacing, equal widths, mirrored halves, all tips curling alike. Vary by looking at
  the reference, not by adding random noise.
- **Gaps are real holes** (`holes=`), never paint in the page colour.
- **Replace, do not patch.** When a new part closes a gap, delete the old filler shapes: leftovers resurface as odd blocks.
- **Trace left and right separately** unless the design is truly symmetric. Drawn figures rarely are.
- **Follow your own figure, not the sheet, where they differ.** If the ear sits 7 px further in, the hair next to it moves too.
- **State what must stay** along with what must change, for yourself and for helpers. A fix that forgets this breaks a neighbour.
- **Keep what the person has accepted.** Compare with `check.py same old.svg new.svg` and explain any change outside the task.
- **Numbers support the eye, they do not replace it.** 0.98 silhouette overlap says nothing about whether the hair looks like hair.

## Working with others
- With helpers (only if the person wants them or the setup expects it): split by what overlaps whom, give each layer one
  owner, hand over `BRIEF.md`, the crop boxes and coordinates rather than adjectives, and enlarge every result yourself
  before accepting it. One hand drawing hair, face and body in sequence gives a more consistent style.
- When the person points at something, find out exactly what it is before changing it (`seams.md`, last section).
- Large redraws: do one representative area first, show it beside the old version and the reference, then continue.
