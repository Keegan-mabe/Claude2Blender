# Sets, interiors and isometric views

How to build the place a product sits in: a lab bench, an office desk, a showroom. Merges arjun988's archviz, set-dressing and isometric skills
(condensed below) with what worked building a scientific-lab desk scene for a product film. Pair with `polyhaven.md` for real assets,
`lighting-lookdev.md` and `time-of-day.md` for light and haze, and `camera-and-moves.md` for the shot.

## Building a believable lab or desk scene

1. **Decide what the room says in one second** (a pathology lab: dark bench, two monitors, microscope, slide boxes, soft ceiling light) and add nothing that does not
   support it. Three to seven props sell a beat; stop before the surface is full.
2. **The bench is the stage.** A dark epoxy or laminate top gives a lit product contrast; a white top made a white product vanish. Add smudges and wipe marks as roughness
   variation plus a light clear coat, so it catches reflections instead of looking like plastic.
3. **Screens carry the story.** Give monitors real content (an interface with a thumbnail rail, selection, a scale bar), slightly emissive, and key it to the action
   (next slide, zoom). Keep the brightness below the hero so they do not steal the eye.
4. **Practical light first**: ceiling panels, an under-shelf strip, a desk lamp; then a soft key and a rim for the product. Real room ambience comes from a weak HDRI.
5. **Show the cables.** A USB cable from the device to the machine, monitor leads, trunking and wall sockets make a set read as lived in. They also solve "where does
   it plug in" questions.
6. **Depth of field and haze** push the background back: long lens, shallow DOF, and a very thin volume (see `fog-volumetrics.md`; a density near 0.0045 worked, 0.010 lifted the blacks).
7. **Keep set pieces out of the product's light.** Light linking (`light_obj.light_linking.receiver_collection`) stops product lights from lighting packaging or props.
8. **Hide what the camera cannot see.** Key `hide_render` for objects that belong to another shot, and iterate over `list(collection.all_objects)` when keyframing (the live
   collection changes under you and yields `None`).

## Isometric-style views of a scene

A true isometric camera is orthographic with rotation near 54.7 degrees from vertical and 45 degrees around; for a "isometric-esque" product-in-room look, a *perspective*
camera with a long lens (70-135 mm) at a similar angle and a large distance gives the same readable diagonal with natural reflections. Lock the angle for the set, make the
top and side planes carry the detail, separate the product from the bench with edge contrast, and add a soft ground shadow for lift.

# Condensed originals (arjun988/blender-skills)

## archviz
_Architectural visualization in Blender for interiors/exteriors with real-world scale, camera composition, PBR materials, and still/animation delivery via MCP._

Real-world scale architecture. Clean cameras. Believable materials. Delivery stills.

### Workflow

```
CAD/scale check → Greybox → Final modeling → Materials
  → Cameras → Lighting (HDRI + practicals) → Render → Comp
```

### Scale & Modeling

- Millimeter–meter accuracy where specs exist
- Straight verticals; controlled bevels on visible edges
- Separate glass, frames, furniture collections

### Cameras

- Verticals corrected (shift) for exteriors when needed
- 24–35mm interiors common; avoid extreme wide unless intentional
- Use `camera-cinematography`

### Lighting

- HDRI for exteriors / window light
- Practical lamps as mesh lights
- Soft GI; avoid game-style single harsh key unless styled

### Delivery

- High-res stills; optional depth/mist for comp
- `compositing` for exposure polish
- Keep layered EXR for revisions

### Constraints

#### MUST DO
- Verify real-world scale early
- Lock cameras before heavy grade
- Keep glass/IOR plausible

#### MUST NOT DO
- Game lowpoly shortcuts on hero archviz plates
- Over-saturate materials

---

## set-dressing
_Set dressing and environmental storytelling placement for interiors and exteriors using prop density, narrative clusters, and readability rules via MCP._

Story through placement. Controlled clutter. Readable clusters.

### Workflow

```
Layout locked → Hero narrative props → Secondary clusters
  → Background filler → Decals/wear → Lighting check → QA
```

### Density Rules

| Zone | Density |
|------|---------|
| Hero interact zone | High intent, low noise |
| Midground | Supporting story clusters |
| Background | Sparse; silhouette only |
| Traversal path | Clearance for player/camera |

### Cluster Method

1. Pick a story beat (meal abandoned, workbench used, escape rushed)
2. Place 3–7 props that sell the beat
3. Add 1–2 wear/decal cues
4. Stop — do not fill every surface

### Prop Sources

- `prop-artist` for unique pieces
- Kitbash / modular libraries for filler
- Instance repeats; vary rotation/scale slightly

### Horror / Sparse Styles

- Fewer props, more meaning
- Negative space intentional
- Coordinate with `horror-style` / `psx-horror-style`

### Constraints

#### MUST DO
- Dress after greybox navigation works
- Keep player/camera paths clear
- Instance repeated meshes

#### MUST NOT DO
- Uniform clutter wallpaper
- Block doors/windows without story reason

---

## isometric-style
_Isometric and strategy-game art direction for Blender including diorama framing, true-iso camera setup, readable silhouettes, and tile asset rules._

Readable dioramas. True iso framing. Tile-aware assets.

### Camera Setup

```
Camera type: Orthographic
Rotation: typically 54.736° / 30° patterns (true iso) OR project-specific dimetric
Scale: frame subject with padding for UI
CAM_Iso_[Shot]
```

Match project’s exact iso angles — do not invent per asset.

### Asset Rules

1. **Readable from iso angle first** — Not perspective hero camera
2. **Tile footprint** — Document cell size (e.g. 1×1, 2×2)
3. **Height clarity** — Vertical read without confusion
4. **Edge contrast** — Separate from ground plane
5. **LOD for dense maps** — Far tiles cheaper

### Modeling

- Avoid detail only visible from ground FPS view
- Strong top/side planes
- Anchor pivot to tile corner or center per kit standard

### Presentation

- Soft key + cool fill common for dioramas
- Slight AO / ground shadow for lift
- Optional `compositing` grade for portfolio

### Constraints

#### MUST DO
- Lock camera angle for the set
- Document tile size and pivot rule
- Check readability at game ortho scale

#### MUST NOT DO
- Detail undersides invisible in iso
- Mix perspective cameras into iso kits without reason
