# Colour split and spiral

## Beats (24 fps, from the approved version)
| Frames from start | Event |
|---|---|
| 0-44 | white original lifts, turns up to centre |
| 44-78 | flash, split into the four colours, fan settles |
| 120-288 | spiral builds, spin slow then faster |
| 288-338 | copies wind back into one and fade as they reach it |
| 338-352 | the one unit drops back to the bench, room returns |

## Look
- Empty black, **no floor**.
- The line of text sits exactly in the middle of the spiral, one sentence per line, and fades as they merge.
- Copies fade and grow in gradually (about 16-20 frames). No instant pop, no ghosting.
- The white original stays primary: larger and always there. The later version mixed the hero in rather than leaving it centre stage, with a slow push.
- Level camera, no abrupt whips.

## Method
- Linked-data copies, colour per object (`product.duplicate`, `product.recolor`).
- Spiral layout: unit i at angle i x 47°, radius 0.05 x e^(0.115 i) m, depth 0.03 i, scale 0.26 + 0.032 i.
- Fade by object colour alpha driving each copied material's transparency, so one material fades per object.
- Bake every frame from a pose function; key alpha only where it changes.
- For the centred text, project the spiral's centre to screen each frame and place the 2D text there.

Source script: `film/axiom_launch/work/scripts/v7_stage2.py` ([../../projects/axiom/files.md](../../projects/axiom/files.md)).
