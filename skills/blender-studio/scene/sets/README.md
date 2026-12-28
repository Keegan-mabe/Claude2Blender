# Sets

Pick by what the picture has to say.

| Want | Use | Verdict |
|---|---|---|
| Hero, features, film | [studio-dark.md](studio-dark.md) | Basis of the approved finals |
| Lifestyle calm, social posts | [windowsill.md](windowsill.md) | Favourite |
| Two colours, editorial | [stairs-beam.md](stairs-beam.md) | "absolutely perfect" |
| Two colours, quieter | [plinth-pair.md](plinth-pair.md) | Approved after fixes |
| Pure shape | [float-silhouette.md](float-silhouette.md) | Approved |
| What is in the box | [box-and-product.md](box-and-product.md) | "looks great" |

All builders are in `scripts/studio/sets.py`:

```python
shots = [sets.windowsill(root), sets.stairs_beam(root)]
sets.activate(shots[0], shots, hide=[root, *root.children_recursive])
size = shots[0].size(3840)
grade.clean_studio(size, "still")
render.still(r"C:\out\windowsill.png", shots[0].camera, size)
```

Dimensions fit a product about 18 cm long; pass `scale=length/0.18` otherwise. The unit's facing angles assume front = +Y. Preview first: a very different shape needs its own placement.

For a new set, keep the shared rules: white matte paper surfaces, round-bevelled blocks that stand on something and run off frame, one clear light direction, no props that were not asked for.
