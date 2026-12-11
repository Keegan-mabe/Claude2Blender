# Focal length

| Shot | Lens | Why |
|---|---|---|
| Almost everything | **55 mm** | Matches the user's real photos of the product; natural proportions |
| Front, side, top "drawing" views | 80 mm | The user allowed it for orthographic-style views |
| Floating silhouette | 135 mm | Flattens the shape on purpose |

General advice elsewhere says 85-135 mm for products. Not here.

## Changing an existing camera
`camera.to_lens(cam, 55)` moves the camera along its view axis so the framing holds. Afterwards check it is still above the floor and not inside geometry (this happened once), then re-check depth of field.

For an animated camera, apply the same move to every keyed frame: new location, lens and focus distance.
