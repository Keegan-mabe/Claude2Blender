# Other aspect ratios

"This exact same shot" in a new shape: same camera, light, brightness and product size.

| Format | Pixels | Use |
|---|---|---|
| 4:5 | 3072 x 3840 | Instagram post |
| 9:16 | 2160 x 3840 | stories, reels |
| 16:9 | 3840 x 2160 | wide |
| 5:4 | 3840 x 3072 | gentle landscape |
| 1:1 | 3840 x 3840 | square |

```python
camera.recrop(shot.camera, shot.size(3840), (3072, 3840))     # widen=1.1 shows a little more
grade.clean_studio((3072, 3840), "still")                      # resize the vignette too
render.settings("social")                                      # 1200 samples, if asked
```

- Rebuild the grade at the new size: a fixed-size vignette drew a circle on the wall.
- Say how you read an unclear ratio.
- Preview one crop before rendering every colour.
- 1200 samples at 3840 x 3072 took about 3.7 minutes on the RTX 5070.
