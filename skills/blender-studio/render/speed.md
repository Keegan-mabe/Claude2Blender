# Speed

## Measured on the RTX 5070, one 4K still, 812 samples
| Change | Seconds |
|---|---|
| World fog volume on | about 180 |
| Fog off, threshold 0.003 | 87-90 |
| 0.01 | 85 |
| 0.02 | 55 |
| 0.03 | 32-40 |
| 0.05 | 15 |
| Compositor | about 3 |

Different scenes differ. Time the real one.

## In order
1. Remove volumes from stills (`render.clear_world_volume`). Biggest win, and sharper.
2. Persistent data for animation.
3. `speed` preset (threshold 0.03), after saying so.
4. Lower resolution for the delivery, if they agree.
5. Never samples, unasked.

## Long films
The full 1867-frame film at final settings was estimated at about 60 hours on this PC. Say numbers like that **before** starting, with options: fewer frames to re-render, lower resolution, speed preset, or renting.

## Renting GPUs
Their decision and their money. They create the account and pay. Test one frame first and compare it with a local one. Split by `SLICE=i/n` in `render_frames.py`. Destroy machines when frames are home, with a time cap. Never print or store API keys.
