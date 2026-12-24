# Base body and further outfits

## Base body under the clothes
A plain base layer (fitted top, leggings, socks), not nude, on the construction skeleton. The outfit view must not change.
- Layers: `body` just above the back hair, `body_top` for what must lie above the neck, and base-only layers. `figure.py`
  lists them in `base_layers` and `base_only`.
- After every change `check.py peek` (body visible in the outfit view: a few edge pixels at most) and `check.py same` against
  the last outfit SVG.
- Layers above cape or sleeves stay inside the footprint of what covers them, e.g. the collar.
- Cuffs: opening centred on the wrist, about 2 px wider each side, turned square to the hand, covering its flat upper edge.
  Turtleneck: 3-4 px wider than the neck each side, centred on the neck axis.
- A shadow that belongs to one garment lives in that garment's layer, so hands and neck stay neutral.
- **The base must stand on its own.** Everything an outfit covers today - the chest outline, the side of the head under an ornament,
  hair behind the skirt - is visible here and has to be drawn.
- Views: `look.py --show ref,ours,base,ghost`.

## Another outfit or hairstyle on the same figure
The other sheet has other proportions, another pose and style: this is fitting, not tracing.
1. Agree what transfers (hair, clothes) and what stays (face, pose, rendering). If the sheet shows variants, let the person pick.
2. **Same pose first** (next section). It decides whether sleeves and coat fronts can be traced or have to be guessed.
3. Add a set to `SETS` in `figure.py`: shared folder limited to body, face and arms, a new folder `parts_<set>/`, its own
   layer order, `layer_filter` for shared modules, its own `ref`. Order can flip: a tucked-in sweater goes under the skirt.
4. Source of the accepted parts gone, or they must stay untouched? `keep.py` takes layers out of an existing SVG with the
   definitions they need: `python3 keep.py old.svg` lists the groups, `take()` returns them as layers of a part.
5. Align the sheet (`align_ref.py`):
   - close-ups from **two** landmarks, the irises: rotation and uniform scale. Forcing the chin onto yours as a third point
     stretched a head by 16 % and sheared it 6 degrees, and the person saw it at once;
   - full figures with separate scales above and below the chin. The change is spread over 60 px (`--blend`); distrust exact
     collar positions in that strip.
6. Fit garments to **your** body by landmarks: hem at the knee, cuff at the wrist. Not to the sheet's pixels.
7. **Remove the sheet's pose** where it still differs. Hands in pockets had pulled the coat fronts apart; traced as they
   were, they left a kink at the waist of a figure whose arms hang free.
8. Check the hair on the base body too. Hair that flows around wide sleeves looks odd without them; offer one length that works in
   both, or a base-only variant.
9. After each change compare all other sets with `check.py same`: they must be unchanged.

### Same pose first
**The outfit sheet does not exist yet and will be generated:** get it in our pose instead of correcting the pose afterwards.
1. Export the base body and give it to the image model as reference image, not only a description:
   `look.py --show base --scale 1 --out out/base_for_sheet.png`
2. Ask for: exactly this pose and these head-to-body proportions, full figure from head to soles, front view, head upright, arms
   hanging free beside the body, **hands visible and not in pockets**, plain white background, no props, no text, one figure. Then
   describe the outfit and hairstyle. A second, larger picture of head and collar in the same pose helps with the hair.
3. Before tracing anything, bring the result to canvas size (`align_ref.py`, landmarks chin and one ankle: far apart, so a
   small reading error does not rescale the figure) and lay it over the base body:
   `look.py --show ref,fit --ref ref_new/front.png --scale .8 --out renders/fit.png`
   Compare eyes, chin, shoulders, elbows, wrists, waist, knees, soles. A tilted head, bent arms or shifted feet show at once.
4. **It does not fit: generate again** rather than bend the picture. Image models often drift in head size, arm angle and leg length
   even with a reference image. Off by more than about half the width of the limb at that spot is not worth tracing.
5. Licence and origin still go into `CREDIT`: say that the outfit sheet was generated.

**Only a sheet in another pose exists** (finished artwork, no way to generate another): say so before starting. Colours, cut,
trims, hem length and everything on the torso can be taken over. **The folds of sleeves and coat fronts, and whatever a hand or
a pocket hides, are guesses.** Name these places to the person again on delivery.
