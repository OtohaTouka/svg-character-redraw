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
2. Add a set to `SETS` in `figure.py`: shared folder limited to body, face and arms, a new folder `parts_<set>/`, its own
   layer order, `layer_filter` for shared modules, its own `ref`. Order can flip: a tucked-in sweater goes under the skirt.
3. Align the sheet (`align_ref.py`):
   - close-ups from **two** landmarks, the irises: rotation and uniform scale. Forcing the chin onto yours as a third point
     stretched a head by 16 % and sheared it 6 degrees, and the person saw it at once;
   - full figures with separate scales above and below the chin.
4. Fit garments to **your** body by landmarks: hem at the knee, cuff at the wrist. Not to the sheet's pixels.
5. **Remove the sheet's pose.** Hands in pockets had pulled the coat fronts apart; traced as they were, they left a kink at the
   waist of a figure whose arms hang free.
6. Check the hair on the base body too. Hair that flows around wide sleeves looks odd without them; offer one length that works in
   both, or a base-only variant.
7. After each change compare all other sets with `check.py same`: they must be unchanged.
