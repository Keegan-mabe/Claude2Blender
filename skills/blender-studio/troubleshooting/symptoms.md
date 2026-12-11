# Symptom → cause → fix

| Symptom | Likely cause | Fix |
|---|---|---|
| Everything blurry | aperture too wide at this scale | `camera.stop_for` |
| Soft or hazy though focused | world volume, bloom, fringing, denoise | grade "still", remove volume |
| Renders take hours | volume, 0.003 threshold at 4K | [render/speed.md](../render/speed.md) |
| Transparent cutout comes out opaque | world volume; backdrop left visible | remove volume; hide all non-product |
| Circle or halo on a wall | fixed-size vignette | rebuild grade at the new size |
| Ripples on a tray or thin wall | coincident faces | offset about 0.35 mm |
| Box stepped or out of square | film nudges baked into the still | restore the asset's shape |
| Speckled or sawtooth finishes | materials per face on CAD | blend in one material |
| Texture swims on a moving part | world-space coordinates | object coordinates |
| Smeared grain | no UVs | object-space or box projection |
| Camera under the floor after lens change | `to_lens` moved it | check z, adjust angle |
| Colour copies missing LED ring | duplicated before the ring existed | add ring, then duplicate |
| All copies change colour together | mesh-linked slots | object-linked slots (`product.recolor`) |
| Boolean empties the mesh | EXACT solver | MANIFOLD |
| Batch died when the session ended | agent background task | detached `.cmd` |
| Old script still rendering | orphan process | list blender processes, stop the right one |
| Output not re-rendered | skip-existing | move the old file aside |
| No PNG yet | Blender writes at the end | wait |
| Files land in a strange folder | relative or mangled path | absolute paths |
| Path broke inside a bash heredoc | `\5`, `\b` escapes | forward slashes, or write the file with the editor tool |
| `AttributeError` on fcurves or node_tree | Blender 5.x API | [scene/setup.md](../scene/setup.md) |

If two attempts at the same fix fail, show the crop, say what you think it is, and ask.
