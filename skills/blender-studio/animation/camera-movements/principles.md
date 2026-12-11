# Camera movement principles

1. **One continuous curve.** Bake from a few keys with `anim.bake_orbit` (monotone cubic: no stalls, no overshoot).
2. **Direction never reverses** without a reason the viewer can see. Keep orbit azimuth moving one way.
3. **Fast then slower** into each new thing; something is always moving, even a slow drift.
4. Calm by default. Slow pans were what they liked; energy comes from a few moments, not constant motion.
5. Level camera for front-on, symmetrical compositions.
6. Hold framing steady while a callout is being read.
7. Never let the camera or a part pass through geometry or below the floor.
8. Lens stays 55 mm. Move the camera, do not zoom.
9. Few keys, shaped curves. More keys make wobble.
10. Group things under an empty at their visual centre and move that.

```python
anim.bake_orbit(cam, [
    # frame, azimuth, elevation, distance, target x, y, z
    (0,   250, 25, 0.80, 0, 0.00, 0.03),
    (96,  272, 22, 0.70, 0, 0.01, 0.03),
    (180, 292, 18, 0.62, 0, 0.03, 0.04),
])
anim.check_motion(cam, 1, 179, target=(0, 0, 0.03))
```
