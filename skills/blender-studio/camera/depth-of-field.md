# Depth of field

The most repeated complaint. A real lens at this size blurs very fast: the Blender numbers that sound safe are not.

## Rule
The whole product in a product shot, or the whole named feature in a macro, is sharp. Background may be soft, gently.

## Measure, do not guess
```python
pts = camera.mesh_points(product.meshes(root), 200)      # or only the feature's meshes
camera.focus(cam, some_point_on_the_front_third)
camera.stop_for(cam, pts, (3840, 2160))                  # picks the f-number
camera.softness(cam, pts, (3840, 2160))                  # px, 90th percentile
```
Measured on the approved whole-product stills at 4K: **4 to 7.5 px** (90th percentile). The default target is long side / 512.

## Values that were approved
| Shot | f-number |
|---|---|
| Whole product, hero | 8-11 |
| Knob macro | 15-22 |
| Buttons, texture, seam macros | 11-18 |
| Brand still | 8-9 |
| Cutouts | 11-16 |
| Windowsill | 8, focus on knob-to-body joint |
| Packaging | off |

f/2.8-4 was rejected as far too severe. General "f/2.8-5.6 for products" advice does not apply.

## Focus
Focus distance is measured along the view axis (`camera.focus`), not straight-line to the point. Focus on what the shot is about; if the user names a place, focus exactly there.
