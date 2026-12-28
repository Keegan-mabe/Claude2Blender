# Checking before saying "done"

## Stills
- Open the actual file. Look at 100% crops: logo, edges, seams, contact with the floor, every part you changed **and** the ones you did not.
- Dark areas: boost contrast on a crop to find holes, black patches, floating parts.
- Same shot as a reference: put them side by side.
- Count files against the list; check sizes are not zero.

## Motion
- Stills do not prove motion. Run `anim.check_motion` for candidates, then render a low-resolution playblast.
- If nobody has watched it at full speed, say so. If nobody has heard the mix, say so.

## Geometry
- Nothing through the floor or through another part, at every frame where parts move.
- `blender-craft/scripts/qa_check.py` and `review_shots.py` for mesh problems.

## Habits that saved time
- Prove on the real file, not a stand-in, and say which file a result came from.
- When a look stalls, check what is actually in frame before tuning lights.
- Pin a flaw by hiding half the suspects and rendering the same frame.
- Send the user one thing to look at, with the one question about it.
- After a late fix, re-check its neighbours.
- Report skipped or failed steps plainly.
