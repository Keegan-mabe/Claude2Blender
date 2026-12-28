# Scene setup

## Start safe
- Copy the `.blend` (or assets) into a new numbered version folder. Never save over a source.
- Find the current model version; ask if two could be it.
- Real scale: 1 unit = 1 m. Check the product's dimensions against the real object.
- Give the product one root object: origin on the floor under its middle, front toward +Y. The sets and colour tools expect this.
- Separate collections for product, set, lights, cameras; one collection per set so a set can be switched on alone.
- If assets are linked from outside, pack a copy before moving machines, and check for missing textures.

## Headless

Windows (PowerShell):

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b "C:\path\copy.blend" --python "C:\path\script.py"
```

macOS (Terminal):

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b ~/path/copy.blend --python ~/path/script.py
```

The other PowerShell snippets in this skill translate the same way on a Mac: use the Blender path above, `/` paths, and
`ls frames/*.png | wc -l` in place of `(Get-ChildItem ... -Filter *.png).Count`.

## Blender 5.x traps
| Old | Now |
|---|---|
| `action.fcurves` | `action.layers[].strips[].channelbags[].fcurves` (`anim.fcurves`) |
| `scene.node_tree` (compositor) | `scene.compositing_node_group` with a `NodeGroupOutput` |
| Compositor node properties | input sockets (`glare.inputs["Strength"]`) |
| `sequence_editor.sequences` | `.strips` |
| Boolean `FAST` | `FLOAT`; use `MANIFOLD` if `EXACT` empties a mesh |
| Looking up nodes by name | by `type` (names are localised) |

- Keyframing while iterating a live collection skips objects: iterate `list(...)`.
- Object copies share mesh data: set `material_slot.link = "OBJECT"` before recolouring.
- Save polygon material indices before `materials.clear()`.
- Full table: `blender-craft/references/api-changes-5x.md`.
