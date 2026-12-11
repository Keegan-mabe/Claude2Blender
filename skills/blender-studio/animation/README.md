# Animation

Order: [../workflow/storyboard.md](../workflow/storyboard.md) (stop for approval) → build live → playback notes → test frames → long render.

| Working on | Open |
|---|---|
| Camera | [camera-movements/principles.md](camera-movements/principles.md) |
| Which move for which shot | [camera-movements/move-library.md](camera-movements/move-library.md) |
| A jerk, whip, tilt or jump | [camera-movements/fixing-motion.md](camera-movements/fixing-motion.md) |
| Knob, buttons, moving parts | [product-motion/mechanisms.md](product-motion/mechanisms.md) |
| Unboxing | [product-motion/packaging-open.md](product-motion/packaging-open.md) |
| Opening, transitions, ending | [sequences/opening-and-ending.md](sequences/opening-and-ending.md) |
| Exploded view | [sequences/exploded-view.md](sequences/exploded-view.md) |
| Colour split and spiral | [sequences/colorway-spiral.md](sequences/colorway-spiral.md) |
| Words on screen | [callouts-and-type/callouts.md](callouts-and-type/callouts.md) |

## Settings
24 fps. `render.settings("final", animation=True)` adds motion blur (shutter 0.4) and persistent data. Frames go to PNGs, never straight to video: [../render/long-renders.md](../render/long-renders.md).
