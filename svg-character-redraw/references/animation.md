# If the figure should move

Part 1 concerns the drawing and belongs at the start of the project. Part 2 is about a web page and can wait until the figure is
finished. Both come from one full figure that was drawn and animated with this skill and used on phone and computer.

## 1. Prepare the drawing
Wrap everything that will move or be swapped in `group(name, svg, hidden)`:
- **Eyes, each side:** white, iris with pupil and highlights, upper lid with lashes, closed lid, optionally a smiling closed lid. The
  iris is complete, also where the lid covers it; the page clips it to the white.
- **Mouths:** the drawn one plus 3-4 others (small open, wide open, round), all in place and hidden.
- **Brows** and blush on their own.
- **Hair:** every large lock one group; the fringe in 3-4. Each lock runs on 15-40 px under its neighbour, root included.
- **Arms, hands, skirt panels, earrings, ribbons** one group each, with rounded overlap at the joint.
- Skin continues under hair, neck under the collar, hair behind the ear. Whatever is hidden today may show.

Test before delivering: `look.py --pose "id=rotate(4 cx cy);..." --bg '#ff00ff'` with every part at its extreme in both directions, and
`--swap eye_l_open:eye_l_closed` for lids and mouths. Typical finds: root stubs, lash tips beyond the closed lid, a missing piece
of temple. If the figure is not meant to move yet, tell the person which groups exist.

## 2. A moving web page
**Do not animate the SVG itself.** Several thousand paths cannot be repainted each frame. Paint each part once into a bitmap at the
size it is shown, then only move, turn and bend the bitmaps. Repaint when the view zooms in by more than about a quarter.

- **WebGL with one texture and one small grid per part** (about 32 rows) reduced the draw calls from over 300 to about 60 a frame. Keep a
  2D canvas fallback. Premultiplied alpha, mipmaps, and handle `webglcontextlost` / `webglcontextrestored`: phones drop the
  context in the background. After setup draw one test square and read it back; a blank result means fallback.
- **Bending with a 2D canvas** (horizontal strips): strip borders must lie on whole device pixels and be clipped there. Otherwise dark
  cloth shows fine horizontal lines.
- **Bend hair along its centre line; do not shift rows sideways,** which stretches it. Root fixed, the angle adds up toward the tip, every
  step keeps its length:
  ```js
  // mid(k): x of the lock's centre on row k of its box; ang(y): turn in radians at height y, 0 at the root
  function rows(box, N, mid, ang) {
    const h = box.h / N, out = []; let x = mid(0), y = box.y, a = ang(y);
    for (let k = 0; ; k++) {
      const c = Math.cos(a), s = Math.sin(a), m = mid(k);
      out.push([x - m * c, y + m * s, c, -s]);            // a source point (X, row k) lands at (o0 + X*o2, o1 + X*o3)
      if (k === N) return out;
      const b = ang(box.y + h * (k + 1)), q = (a + b) / 2, dx = mid(k + 1) - m;
      x += dx * Math.cos(q) + h * Math.sin(q); y += h * Math.cos(q) - dx * Math.sin(q); a = b;
    }
  }
  ```
- **The tip follows late:** feed `ang(y)` with the swing the root had a moment ago (up to about .3 s at the tip of a long lock).
- **How much:** a tip travel of 1 % of the figure's height is hardly visible, about 2.5 % reads as movement. Keep the fringe small.
- **Response:** sluggishness is often a slow spring, not slow drawing. Eyes reach their target almost at once, the head follows a little
  later (spring around 1.5-2.5 Hz, damping .8-.9), hair last (around .5 Hz, damping .3).
- **Breathing** scales the upper body by about half a percent around the waist. Blink every 2-6 s, .24 s long, sometimes twice.
- **Phone:** `-webkit-tap-highlight-color: transparent`, otherwise the whole page flashes on each tap; `touch-action: none` on the
  canvas; limit the canvas to about 4 million pixels.
- Honour `prefers-reduced-motion`. Label the canvas for screen readers.
- Measure the frame rate on a real phone before promising one.
