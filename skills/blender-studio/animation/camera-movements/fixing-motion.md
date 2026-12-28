# Fixing motion

1. Find the frame. `anim.check_motion(cam, first, last, target)` lists speed jumps, orbit reversals and one-frame teleports. It finds candidates; watching confirms.
2. Render a small playblast of 2 s either side.
3. Fix only that stretch, then re-check the joins.

| Problem | Fix |
|---|---|
| Abrupt whip | `anim.remove_whip(cam, start, hold, end, via, amount=0.4)` |
| Tilted when it should be square | `anim.level(cam, blend_in, full, release, end, height)` |
| Spin stops dead then reverses | ease the spin down over about 10 frames |
| Product changes size or place across a join | match the end pose of one section to the start of the next; ease over about 18 frames |
| Object pops in | fade or scale it in over 16-20 frames |
| Quaternion flips | negate when the dot with the previous frame is below 0 |
| Dull stretch | move through it faster, or cut it |

## Fixing in post instead of re-rendering
When a hitch is in finished frames and a re-render costs hours, a frame-level repair can work (time ease, or moving and scaling the product on a black background). Only on plain backgrounds, say that it is a post fix, and have them watch it.

Keep a copy of the blend before every fix pass.
