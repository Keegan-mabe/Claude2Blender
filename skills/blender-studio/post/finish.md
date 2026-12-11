# Finish: Looks and LightMix without re-rendering (Render Finish)

Render a shot **once** with all its passes, then change light strengths, grade, masks and effects, and export
several versions in seconds. Our own add-on, `render_finish/` in the Claude4Blender repo, installed in Blender 5.3.

## When
- "Finish A01", "give me a few looks for this shot", "try it moodier / with more rim", "relight without re-rendering".
- The camera, model and materials are settled and you would otherwise re-render just to try light or grade.
- Not for: camera moves, material changes, new objects (those need a new capture), or animation (stills only for now).

## Trigger it for one shot
On a **saved** scene (it makes its own copy; the source is never saved over):

```
blender -b "SCENE.blend" --python "<skill>/scripts/tools/finish_shot.py" -- --camera CAMERA_NAME
```

| Option | Default | Use |
|---|---|---|
| `--looks "Studio,Moody"` | Studio, Rim Drama, Product Pop, Clean Cool | which recipes from `studio/finish.py` `LOOKS` |
| `--setup file.py` | none | project script that puts the scene in its shot state before capture (AXIOM: `projects/axiom/finish_setup_v7.py`) |
| `--percentage 50` | 100 | a half-size capture to try things fast; recapture at 100 for finals |
| `--reuse` | off | run on an existing finish copy: rebuild Looks and re-export, no capture |
| no `-b` | | Blender stays open on the copy with the Finish viewer, for the user to play |

Output: `<scene folder>/finish_<camera>/` holds the copy `.blend`, `finish/*.exr` (the capture) and `looks/<Look>/*.png`.
Capture costs one normal final render (A01 at 1920x1080, 812 samples: 65 s). Each Look then exports in under a second.
Time the capture and say the total before batching many shots.

## The recipes (`scripts/studio/finish.py`)
| Look | What | Taste |
|---|---|---|
| Studio | the approved still grade: S-curve on C with lifted black, very soft vignette, no bloom | default, matches `studio/grade.py` "still" |
| Glow | Studio plus bloom 0.25 | LED and silhouette shots only |
| Rim Drama | key 0.45, rims 2.2, fill and world down, +0.25 EV | option to show |
| Product Pop | Glow, LED x3, reflection and AO masks | bloom veils were rejected on stills: an option, not a final |
| Clean Cool | slightly cooler, CLEAN LUT at 0.5 | option |
| Moody | -0.35 EV, lower fill | option; keep product colour true |

Light groups are matched by words in their names (key, rim, fill, bounce, world, led), so name lamps clearly.
Add a recipe to `LOOKS` when the user approves a new one, and note the verdict in `taste/`.

## In Blender by hand
N panel, **Finish** tab (3D View, Image Editor or Compositor): Capture Render, then Looks (+ to add), LightMix sliders,
Enhance masks (by object or material), Grade, LUT, effects, Snapshot + Compare wipe, Export.
Presets: **Studio Still** and **Studio Glow** are the approved grade; the others are starting points.

## Check before calling it done
- Compare Studio with a normal render of the same shot at full size (should look the same).
- The capture replaces the scene's own compositor in the copy only.
- Install or update the add-on: `blender --command extension install-file -r user_default -e dist/render_finish-<ver>.zip`.
