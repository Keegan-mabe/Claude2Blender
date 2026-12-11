# Windowsill (favourite)

`sets.windowsill(root)`

- White sill, white wall behind, a jamb at the right edge (casts no shadow), a mullion and transom outside the frame throwing bar shadows on the wall.
- Sun 14 W/m², 0.5° (crisp shadows), slightly warm, from the right and above. Soft room area light from the front.
- White world at 0.14. Exposure -2.3; the matched social set used -2.05. Match the brightness of the image the user points at.
- Camera 55 mm, near eye level, unit small in a portrait frame with the knob to the right.
- Focus: f/8 on the front of the LED ring, where the knob meets the body. f/2.8 was too harsh.

```python
ring_front = ...  # world point on the front edge of the feature
camera.focus(shot.camera, ring_front)
```

Crops: [../../stills/social-formats.md](../../stills/social-formats.md).
