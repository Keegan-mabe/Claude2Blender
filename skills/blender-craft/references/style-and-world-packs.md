# Style, mood, world and genre packs (from arjun988/blender-skills, condensed)

55 art-direction packs, one section each. They set the *look* (shape language, palette, lighting, camera, materials) and sit
on top of the technical references. Pick one style, then optionally a mood, world or genre pack, and keep them consistent.
Technical work (modeling, materials, lighting values, rendering) still follows the other references and scripts. The originals'
tiny sub-reference files are not included: ask to fetch the source repo if one is needed.

## Index
- analog-found-footage-horror
- anime-style
- apocalypse-worlds
- biome-worlds
- body-horror-style
- brutalist-mood
- cartoon-style
- chibi-style
- comic-book-style
- cosmic-eldritch-horror
- cozy-wholesome-mood
- dark-gritty-mood
- dream-surreal-mood
- dream-weirdcore-style
- environment-artist
- fantasy-worlds
- folk-horror-style
- frutiger-aero-style
- genre-action-combat
- genre-card-party-idle
- genre-metroidvania-roguelike
- genre-narrative-vn
- genre-open-world-sandbox
- genre-puzzle-platformer
- genre-racing-sports
- genre-rpg
- genre-shooter
- genre-soulslike
- genre-stealth
- genre-strategy-sim
- genre-survival
- hand-painted-style
- hd-2d-style
- historical-worlds
- horror-style
- indie-horror-aesthetics
- liminal-space-style
- lowpoly-style
- manga-style
- mascot-puppet-horror
- minimalist-style
- neon-retrofuturism
- noir-style
- painterly-style
- pixel-art-style
- psx-horror-style
- realistic-style
- retro-16bit-style
- retro-8bit-style
- sci-fi-punk-worlds
- stop-motion-craft-style
- stylized-style
- vector-style
- visual-console-eras
- voxel-style

---

## analog-found-footage-horror
_Analog, VHS, CRT, and found-footage horror aesthetics for Blender shots including camera imperfections and documentary framing._

Documentary camera. Tape damage. Dead channels. Corporate/educational uncanny.

### Tenets
1. Handheld / locked security cam language
2. Timestamp / tracking UI optional (comp)
3. VHS blur, chroma bad, tracking lines
4. Mundane spaces made wrong
5. Less monster, more implication

---

## anime-style
_Anime and cel-shaded art direction for Blender with hard color breaks, toon shaders, clean silhouettes, and anime proportion language._

Hard color breaks. Clean silhouettes. Cel shading. Anime proportion language.

### Core Tenets

1. **Flat tonal regions** — 2–4 value steps max per material
2. **Hard shadow terminators** — Specular as graphic shapes
3. **Line / silhouette clarity** — Optional freestyle or inverted hull
4. **Proportion language** — Eyes, hair masses, simplified anatomy
5. **Palette discipline** — Limited hues; accent sparingly

### Shading Approach

| Method | Use |
|--------|-----|
| Shader Toon / ColorRamp on diffuse | Fast Eevee/Cycles toon |
| Emission + ramp | Graphic unlit regions |
| Freestyle / grease pencil lines | Contours |
| Solidify inverted hull | Thick outlines |

### Modeling Notes

- Simplify secondary forms; hair as masses
- Creases where color breaks need support
- Avoid noisy micro detail fighting flat shading

### Lighting

- Single clear key for graphic shadows
- Rim optional for separation
- Avoid heavy soft GI wash unless intentional

### Vs stylized-style

- `stylized-style` = broad NPR / hand-painted
- `anime-style` = cel breaks, anime proportions, toon stack

### Constraints

#### MUST DO
- Limit value steps
- Keep silhouette iconic
- Test with toon lighting early

#### MUST NOT DO
- Full PBR roughness noise as primary look
- Over-subsurface that melts cel breaks

---

## apocalypse-worlds
_Apocalyptic and dystopian world art direction for Blender including post-apocalyptic, zombie, alien invasion, post-human, dystopian, and utopian contrast sets._

Collapse language: scavenged materials, faded brands, improvised repairs.

### Lanes
Post-apoc wasteland · Zombie cities · Alien invasion damage · Dystopian control · Utopian veneer · Post-human ruins

---

## biome-worlds
_Biome and setting art direction for Blender covering underwater, desert, arctic, jungle, underground, and floating-island environments._

Climate drives palette, fog, vegetation density, and material wear.

---

## body-horror-style
_Body horror art direction for Blender focusing on flesh wrongness, mutation, fusion, and visceral material storytelling._

Flesh as wrong material. Fusion. Mutation. Uncomfortable sympathy.

### Tenets
1. Anatomy almost-right then broken
2. Material transitions: skin→meat→metal→plastic
3. Moist specular sparingly (not gore porn by default)
4. Human recognition remains (uncanny)
5. Coordinate with creature-artist / sculpting

---

## brutalist-mood
_Brutalist and concrete-monument mood direction for Blender architecture and scenes with raw concrete, monumental scale, and austere composition._

Monumental concrete. Austere. Human small. Few materials.

---

## cartoon-style
_Cartoon art direction for Blender with squash-stretch readable shapes, bold colors, and graphic silhouettes for games and animation._

Bold shapes. Graphic color. Readability over realism.

### Tenets
1. Silhouette first
2. Exaggerated proportions
3. Limited palette, bold accents
4. Soft or graphic shading (project choice)
5. Detail in shapes, not micro-PBR

---

## chibi-style
_Chibi and SD proportion art direction for Blender characters with oversized heads, simplified anatomy, and cute silhouette rules._

Big head. Short body. Maximum appeal silhouette.

### Ratios
Head often 1/2 to 1/3 of total height. Simplify fingers. Large eyes optional by genre.

---

## comic-book-style
_Comic book and graphic-novel art direction for Blender with ink-line emphasis, halftone cues, and high-contrast framing._

Ink-ready contrast. Panel-friendly staging. Halftone optional.

### Tenets
1. High contrast lighting for ink read
2. Strong contour / crease support
3. Limited screentone / hatch language in textures or comp
4. Hero poses and camera angles
5. Speeds lines / impacts as FX meshes when needed

---

## cosmic-eldritch-horror
_Cosmic, eldritch, and Lovecraftian horror art direction for Blender with non-Euclidean cues, impossible scale, and incomprehensible forms._

Incomprehensible scale. Wrong geometry. Void pressure.

### Tenets
1. Scale mismatch (tiny human vs vast form)
2. Suggestive detail — never fully explain the monster
3. Non-Euclidean architecture cues
4. Color: abyssal blues, sickly golds, void blacks
5. Sound-design-friendly spaces (long falls, vast chambers)

---

## cozy-wholesome-mood
_Cozy, cute, wholesome, relaxing, and peaceful mood direction for Blender assets and scenes._

Warm light. Soft shapes. Safe clutter. Low threat.

### Tenets
1. Warm keys / soft fill
2. Rounded prop language
3. Clutter = comfort, not hazard
4. Gentle palettes
5. Cameras at friendly eye height

---

## dark-gritty-mood
_Dark, grim, gritty, rusty, abandoned, decayed, industrial, lonely, and melancholic mood direction for Blender._

Wear as story. Low key lighting. Melancholy palettes. Industrial weight.

---

## dream-surreal-mood
_Dreamlike, surreal, mysterious, mystical, hopeful, and chaotic mood direction for Blender scenes._

Logic bent. Scale play. Soft physics. Symbolic props.

---

## dream-weirdcore-style
_Dreamcore, weirdcore, and traumacore-inspired art direction for Blender with nostalgic wrongness, liminal nostalgia, and surreal childhood spaces._

Nostalgic spaces. Soft dread. Surreal edits. Childhood UI/objects out of place.

### Tenets
1. Soft fog / bloom
2. Childhood objects oversized or abandoned
3. Text overlays / cryptic captions optional (comp)
4. Unclear geography
5. Emotion > logic

---

## environment-artist
_AAA environment art for modular kits, buildings, terrain, vegetation, architecture, and scene composition. Use for game-optimized environments, storytelling through space, and modular asset pipelines in Blender via MCP._

Modular, scalable environment production for games. Storytelling through space. Performance-conscious.

### Core Principles

1. **Modularity** — Pieces snap to grid; reusable across scenes
2. **Storytelling** — Environment communicates history and mood
3. **Scale** — Human reference always present
4. **Performance** — Instancing, LODs, texture atlases
5. **Composition** — Guide player eye with shapes and value

### Modular Kit Workflow

```
Grid Definition → Corner/Edge/Fill Pieces → Trim Sheets
    → UV Atlas → Material Variants → Instance Placement
    → Hero Overrides → Optimization → Export
```

### Grid Standards

| Kit Type | Grid Unit | Snap |
|----------|-----------|------|
| Interior walls | 2m or 4m | 0.5m sub-grid |
| Exterior facades | 4m modules | 1m sub-grid |
| Roads | 4m lane width | Centerline snap |
| Props | 0.5m | Free placement |

Name modules: `SM_Env_[Type]_[Role]_[Size]`
Example: `SM_Env_Wall_Corner_2m`

### Kit Piece Categories

| Role | Purpose | Count Target |
|------|---------|--------------|
| Corner | 90° turns | 2–4 variants |
| Edge | Straight runs | 2–3 lengths |
| Fill | Blank panels | 3–5 variants |
| Door/Window | Breakups | 2–4 types |
| Trim | Transitions | Shared trim sheet |

### Terrain & Natural Forms

- Hero rocks: sculpted or photogrammetry cleanup
- Background rocks: geometry nodes scatter
- Cliffs: modular cliff face pieces + blend shapes
- Ground: displacement or geo nodes with texture blending

### Vegetation

| Type | Approach | Poly Budget |
|------|----------|-------------|
| Hero tree | Hand model + cards | 5k–15k tris |
| Mid tree | Simplified + impostor LOD | 2k–5k tris |
| Bush | Cards + cluster | 500–2k tris |
| Grass | Cards or geo nodes scatter | 2–50 tris per blade |

Use geometry nodes for scatter; see geometry-nodes skill.

### Architecture

**Interior:**
- Ceiling height: 2.4m–3.5m standard
- Door: 2.1m × 0.9m
- Window sill: 0.9m from floor
- Corridors: minimum 1.5m playable width

**Exterior:**
- Floor count readable in silhouette
- Roof forms distinguish building type
- Weathering tells climate story

### Composition Guidelines

- **Focal point** — One hero element per vista
- **Leading lines** — Roads, walls, light guide movement
- **Value hierarchy** — Contrast draws attention
- **Negative space** — Rest areas between detail clusters
- **Silhouette layers** — Foreground/mid/background separation

### Storytelling Details

| Detail | Narrative Signal |
|--------|------------------|
| Peeling paint | Neglect, age |
| Barricades | Conflict, danger |
| Personal items | Former inhabitants |
| Damage patterns | Event history |
| Lighting state | Occupied vs abandoned |

### Game Optimization

- Instance repeated modules (walls, floors)
- Shared trim sheet across kit
- Single material with vertex colors for variation
- LODs: 50%/25%/10% per module
- Occlusion: don't model unseen backsides

### Constraints

#### MUST DO
- Design for grid snapping from blockout
- Create minimum viable kit before hero pieces
- Use instancing for all repeated geometry
- Maintain consistent texel density across kit
- Include scale reference human figure

#### MUST NOT DO
- Unique geometry for every wall segment
- Ignore backface culling opportunities
- Over-detail background-only areas
- Mix grid sizes within same kit
- Skip LOD planning

### Style Integration

| Style | Approach |
|-------|----------|
| horror-style | Claustrophobic corridors; sparse lighting |
| lowpoly-style | Large flat shapes; minimal modules |
| stylized-style | Exaggerated proportions; bold colors |
| realistic-style | High detail hero; scanned textures |

---

## fantasy-worlds
_Fantasy world-building art direction for Blender covering medieval, high fantasy, dark fantasy, and urban fantasy asset language._

Pick fantasy subgenre and keep material language consistent.

### Subgenres
Medieval low-magic · High fantasy · Dark fantasy · Urban fantasy

### Tenets
1. Material honesty (wood/stone/leather/magic emissive rules)
2. Silhouette heraldry readable
3. Magic FX gated by `vfx-fx`
4. Architecture matches tech level

---

## folk-horror-style
_Folk horror art direction for Blender with rural ritual uncanny, pastoral daylight dread, and community-wrongness storytelling._

Daylight dread. Pastoral beauty wrong. Ritual objects. Closed communities.

### Tenets
1. Beautiful nature + wrong customs
2. Handmade ritual props
3. Village scale, fields, woods
4. Warm daylight can be scarier than night
5. Symbols repeating

---

## frutiger-aero-style
_Frutiger Aero art direction for Blender with glossy skeuomorphism, aqua UI cues, nature-tech optimism, and mid-2000s futurism._

Glossy bubbles. Fresh greens/blues. Nature + tech optimism. Soft skeuomorphic forms.

---

## genre-action-combat
_Art direction for action, hack-and-slash, beat 'em up, and fighting-game readable combat spaces and prop language in Blender._

Readable arenas. Attack silhouettes. Breakables clear. Camera-friendly volumes.

---

## genre-card-party-idle
_Art direction for card games, deck builders, party games, idle/incremental, educational, and rhythm game presentational spaces in Blender._

Table clarity. Readable icons in 3D. Stages for UI. Low distraction backgrounds.

---

## genre-metroidvania-roguelike
_Art direction for metroidvania, roguelike, and roguelite games in Blender with biome gates, room modules, and run-readable props._

Modular rooms. Ability gates. Biome mastery. Run-to-run readable modifiers.

---

## genre-narrative-vn
_Art direction for visual novel, interactive movie, walking simulator, and story-driven presentation spaces in Blender._

Emotion cameras. Backgrounds plate-ready. Sparse interaction highlights.

---

## genre-open-world-sandbox
_Art direction for open world and sandbox games in Blender with biome landmarks, traversable scale, and discovery props._

Landmarking. Biome borders. Traversal toys. Discovery crumbs without clutter walls.

---

## genre-puzzle-platformer
_Art direction for puzzle and platformer games in Blender with readable interactables, jump volumes, and clear hazard language._

Interactables pop. Hazards unique color/shape. Jump distances honest in mesh.

---

## genre-racing-sports
_Art direction for racing and sports games in Blender with track landmarks, stadium kits, and high-speed readability._

Landmarks for speed. Track edge clarity. Stadium modular kits. Team color systems.

---

## genre-rpg
_Art direction for RPG, JRPG, CRPG, ARPG, and MMORPG worlds in Blender including loot rarity reads and region identity._

Region identity. Quest hubs. Loot rarity visual language. Class-readable gear.

---

## genre-shooter
_Art direction for FPS, TPS, shooter, battle royale, and extraction-shooter maps and props in Blender with sightline and cover language._

Sightlines. Cover. Landmarking. Loot readability. Scale for camera height (FPS vs TPS).

---

## genre-soulslike
_Art direction for soulslike games in Blender with monumental melancholy spaces, fog gates, bonfire landmarks, and lethal readability._

Monumental ruins. Melancholy grandeur. Fog gates. Landmark shortcuts. Enemy silhouettes lethal-clear.

---

## genre-stealth
_Art direction for stealth-game spaces in Blender with shadow volumes, patrol-friendly layouts, and concealment materials._

Shadows are gameplay. Noise materials. Vertical infiltration routes.

---

## genre-strategy-sim
_Art direction for strategy, RTS, turn-based strategy, tower defense, MOBA, city builder, colony sim, and simulation games in Blender._

Iconic buildings. Tile clarity. Unit read at camera distance. Sim props tell systems.

---

## genre-survival
_Art direction for survival and survival-horror gameplay spaces in Blender emphasizing resource props, crafting readability, and tension routes._

Resources must read at speed. Safe vs unsafe zones. Crafting benches iconic.

---

## hand-painted-style
_Hand-painted texture art direction for Blender with brushwork albedo, soft value transitions, and stylized PBR restraint._

Brushwork in albedo. Geometry supports paint, not microdetail.

### Tenets
1. Paint values in albedo
2. Low roughness variation unless wet/metal accents
3. Soft bevels for paint catch
4. Atlas-friendly for kits
5. Avoid photoreal photo-bashed noise

---

## hd-2d-style
_HD-2D art direction combining pixel characters/sprites with 3D environments, depth of field, and theatrical lighting._

Pixel actors. 3D stage. Tilted theatrical camera. Creamy DoF.

### Tenets
1. Characters: pixel/billboard or texel-locked
2. Environments: soft 3D with painted textures
3. Strong DoF / god rays
4. Ortho-leaning perspective
5. Warm theatrical keys

---

## historical-worlds
_Historical and period world art direction for Blender including Western, pirate, samurai/ninja, Viking, ancient Egypt/Greece/Rome, Victorian, modern, and military eras._

Period-accurate silhouettes and materials. Document era before kitbashing.

### Groups
Western · Pirate · Samurai/Ninja · Viking · Ancient (Egypt/Greece/Rome) · Victorian · Modern · Military/WW/Cold War

---

## horror-style
_Psychological horror art direction for Blender assets inspired by Silent Hill, Resident Evil, Chilla's Art, Fear to Fathom, and Iron Lung. Use for sparse industrial environments, analog aesthetics, and tension-driven lighting._

Psychological tension over jump scares. Environmental storytelling. Sparse detail. Industrial decay.

### Design Philosophy

Inspired by: Fear to Fathom, Chilla's Art, Puppet Combo, Silent Hill, Resident Evil, Iron Lung

**Core tenets:**
1. **Less is more** — Absence creates tension
2. **Familiar made wrong** — Recognizable spaces with subtle wrongness
3. **Light as enemy** — Darkness hides; light reveals uncomfortably
4. **Industrial analog** — CRT screens, fluorescent hum, concrete, rust
5. **Environmental narrative** — Story told through objects, not exposition

### Visual Language

| Element | Horror Treatment |
|---------|------------------|
| Architecture | Brutalist, institutional, repetitive |
| Materials | Stained concrete, peeling paint, rust, yellowed plastic |
| Lighting | Single source, flickering, cold fluorescent |
| Detail density | Sparse foreground, empty midground, obscured background |
| Color | Desaturated, sickly greens, cold blues, blood accent sparingly |
| Scale | Slightly wrong proportions (low ceilings, narrow corridors) |

### Modeling Guidelines

- **Corridors:** Narrow (1.2–1.5m) for claustrophobia
- **Ceilings:** Low (2.2–2.4m institutional)
- **Doors:** Slightly oversized or undersized — uncanny
- **Detail:** Concentrate on hero interactive objects; walls mostly bare
- **Damage:** Water stains > bullet holes; neglect > destruction
- **Technology:** 80s–90s analog — CRT monitors, tape recorders, rotary phones

### Sparse Detail Rule

```
Foreground: 1–2 narrative objects (key, note, blood stain)
Midground: Architectural structure only
Background: Fog/darkness obscures incomplete geometry
```

Do not over-model backgrounds visible only in darkness.

### Lighting (Horror)

Coordinate with lighting skill:
- High contrast ratio (8:1 minimum key:fill)
- Visible light source meshes (bare bulb, fluorescent tube)
- Volumetric fog mandatory for depth
- Color temperature clash: warm interior vs cold exterior
- Flicker animation on 1–2 lights only

### Audio-Visual Sync Points

Design geometry supporting:
- Long empty hallways (footstep echo)
- Door slow-open clearance
- Corner blind spots
- Mirror/reflection placements

### Material Palette

| Material | Parameters |
|----------|------------|
| Stained concrete | Roughness 0.9, desaturated gray-green |
| Peeling paint | Vertex color mask, exposed concrete under |
| Rust metal | Roughness 0.85, dark orange-brown |
| Yellowed plastic | Subsurface slight, warm yellow |
| CRT screen | Emission: green/phosphor, low intensity |
| Blood (sparingly) | Dark dried red, roughness 0.7 |

### Reference Mood Board Targets

- Empty school hallways after hours
- Abandoned medical facilities
- Submarine interiors (Iron Lung)
- Fog-shrouded streets with single streetlight
- Apartment with one room lit by TV glow

### Polycount Approach

Horror benefits from lowpoly-style efficiency:
- Simple geometry + strong lighting = effective horror
- See lowpoly-style for budget alignment
- Budget saved on geo → spend on lighting/volumetrics

### Constraints

#### MUST DO
- Prioritize atmosphere over detail
- Design readable paths with unsettling alternatives
- Use environmental storytelling objects sparingly
- Coordinate with lighting skill always
- Test scene from player eye height (1.6m)

#### MUST NOT DO
- Over-detail every surface
- Bright even lighting
- Jump-scare gore everywhere
- Modern smartphone/tech unless anachronism intentional
- Dense vegetation (breaks institutional mood unless forest horror)

### Related Horror Packs
- `psx-horror-style`, `cosmic-eldritch-horror`, `body-horror-style`, `analog-found-footage-horror`
- `liminal-space-style`, `folk-horror-style`, `mascot-puppet-horror`, `dream-weirdcore-style`
- `indie-horror-aesthetics`

---

## indie-horror-aesthetics
_Indie horror aesthetic pack for Blender covering Silent Hill, Fear to Fathom, Puppet Combo, corporate horror, cabin/forest/hospital horror, and related looks._

Reference-driven indie horror looks. Pick a lane; don’t mash all at once.

### Load subtype refs
Silent Hill fog/rust; Fear to Fathom domestic analog; Puppet Combo PSX crunch; corporate/empty office; cabin/forest; hospital; urban decay.

---

## liminal-space-style
_Liminal space and Backrooms art direction for Blender with empty transitional architecture, wrong familiarity, and endless repetition._

Familiar architecture without people. Repetition. Wrong lighting. Endless continuation.

### Subplaces
Backrooms, empty mall, empty school, poolrooms, hotels, offices

### Tenets
1. Repetitive modular kits
2. Fluorescent hum lighting
3. Stained carpet / yellowed walls (variant-dependent)
4. No narrative clutter — emptiness is the story
5. Soft wrongness over jump scares

---

## lowpoly-style
_Low-poly art direction for Blender inspired by PS1/PS2, Lethal Company, Mouthwashing, and Fear to Fathom. Use for readable silhouettes, minimal polygons, simple materials, and strong atmosphere._

Readable silhouettes. Large shapes. Minimal polygons. Atmosphere over detail.

### Core Rules

1. **Readable silhouettes** — Shape reads at distance without detail
2. **Minimal polygons** — Every face must earn its place
3. **Large shapes** — Primary forms dominate; micro-detail forbidden
4. **Simple materials** — Flat or lightly textured; 512px default
5. **Limited texture sizes** — 256–512px most assets; 1024 hero only
6. **Strong atmosphere** — Lighting and fog carry visual weight

### Polygon Guidelines

| Asset | Triangle Target |
|-------|-----------------|
| Character | 500–3,000 |
| Prop | 50–500 |
| Environment module | 100–800 |
| Tree | 200–800 |
| Vehicle | 2,000–8,000 |

See `../references/polycount-budgets.md` — apply 50–90% reduction.

### Modeling Approach

- No subdivision surface
- No micro-bevels (0 bevel or single segment max)
- Flat shading OR auto smooth at 60°+
- Merge coplanar faces where possible
- Texture carries detail, not geometry

### PS1 Authenticity (Optional)

| Effect | Technique |
|--------|-----------|
| Affine texture warp | Engine-side; note in export docs |
| Vertex jitter | Slight snap to low grid |
| Low resolution | 320×240 render target reference |
| No filtering | Nearest neighbor textures |
| Z-fighting aesthetic | Intentional minimal offset (use carefully) |

### PS2 Era

- Slightly higher poly budgets
- Basic normal maps allowed
- Single directional light + ambient
- 512–1024 textures

### Material Approach

- Vertex colors for variation (preferred)
- Single texture atlas per scene/kit
- Minimal roughness variation
- Emissive for screens/lights
- No PBR micro-detail

### Silhouette Test

Before approving any asset:
1. Solid flat color material
2. View at gameplay distance
3. Silhouette must communicate identity
4. If unreadable → simplify geometry, not add detail

### Lethal Company Influence

- Industrial sci-fi interiors
- High contrast lighting
- Chunky readable props
- Fog-heavy environments
- Multiplayer-readable shapes (clear at distance)

### Mouthwashing Influence

- Soft pastel palette option
- Surreal but simple geometry
- Strong color blocking
- Uncanny but low-detail characters

### Constraints

#### MUST DO
- Enforce strict poly budgets
- Prioritize silhouette over surface detail
- Use vertex colors and atlases
- Test at gameplay camera distance
- Coordinate atmosphere with lighting skill

#### MUST NOT DO
- Subdivision surfaces
- High-resolution textures on background assets
- Micro-bevels or weighted normal stacks
- Sculpting detail (bake workflow unnecessary)
- Exceed triangle budgets "just a little"

---

## manga-style
_Manga-inspired art direction for Blender emphasizing monochrome value design, speed lines, screentone feel, and manga panel staging._

Value-first. Screentone feel. Panel staging. Distinct from full-color anime.

### Tenets
1. Design in grayscale values first
2. Screentone / hatch textures sparingly
3. Speed lines and emphasis FX
4. Expressive faces / eyes per demographic
5. Black-heavy compositions OK

### Vs anime-style
Anime = color cel; Manga = print value language (can still be 3D color with manga staging).

---

## mascot-puppet-horror
_Mascot and puppet horror art direction for Blender with cheerful brand characters made wrong, felt/foam materials, and uncanny performance._

Cute brand language corrupted. Felt, foam, plastic eyes. Performance uncanny.

### Tenets
1. Friendly shapes + dead/wrong eyes
2. Craft materials (felt, plush, plastic)
3. Stage/set like children’s show gone wrong
4. Bright palette with one sick shift
5. Often pairs with PSX or analog crunch

---

## minimalist-style
_Minimalist and abstract-leaning art direction for Blender with reduced forms, limited palettes, and negative space._

Reduce until it breaks — then add one thing back.

### Tenets
1. Few shapes
2. Few colors
3. Negative space intentional
4. Typography-like clarity of form
5. Abstract OK if brief asks

---

## neon-retrofuturism
_Neon, vaporwave, synthwave, and retrofuturistic mood/art direction for Blender with grid horizons, chrome, and dusk palettes._

Sunset gradients. Grid perspective. Chrome + neon. 80s future memory.

---

## noir-style
_Noir art direction for Blender with high-contrast lighting, wet streets, silhouettes, and monochrome or limited-color grading._

Shadows as design. Silhouettes. Wet ground mirrors. Limited color or mono.

### Tenets
1. Motivated hard keys / blinds / neon slash
2. Negative fill
3. Smoke/fog shafts
4. Costume readable in silhouette
5. Grade crushed but detailed shadows

---

## painterly-style
_Painterly art direction spanning watercolor and oil-painting looks for Blender using soft edges, pigment texture, and illustrative lighting._

Pigment feel. Soft edges. Illustration lighting.

### Sublooks
- Watercolor: paper grain, bleeds, light washes
- Oil: thicker strokes, richer impasto suggestion in texture

### Tenets
1. Soft terminators
2. Pigment/paper overlays in mat or comp
3. Limited harsh specular
4. Composition like a canvas, not a game HUD shot

---

## pixel-art-style
_Pixel-art and texel-constrained art direction for Blender assets destined for pixel rendering, low-res textures, or HD-2D-adjacent pixel reads._

Texel discipline. Crisp pixels. Limited palette.

### Tenets
1. Declare target texel size / texture res
2. Nearest filtering intent
3. Limited palette
4. Avoid thin triangles that shimmer
5. Ortho or locked angles help readability

---

## psx-horror-style
_PS1/PSX-era horror art direction combining low-poly affine textures, limited color depth, fog, and psychological horror staging for Blender assets._

Crunchy low-poly horror. Affine textures. Fog. Limited palette. Tension over fidelity.

### Core Tenets

1. **Low poly, high dread** — Few tris, strong shapes
2. **Texture crunch** — Low-res, nearest filtering feel
3. **Vertex / affine warping cues** — Subtle wobble optional
4. **Fog + darkness** — Hide draw distance sins
5. **Analog grit** — VHS/CRT via compositing sparingly

### Vs Related Styles

| Skill | Role |
|-------|------|
| `horror-style` | Broad psychological horror direction |
| `lowpoly-style` | General PS1/PS2 / Lethal Company |
| `psx-horror-style` | Horror + PSX crunch specifically |

### Modeling

- 100–800 tris for many props
- Characters chunky; faces minimal
- Interiors modular, repetitive, oppressive

### Materials / Textures

- 64–256px textures common
- Limited palette; indexed feel
- Flat shading or very low smooth
- Emissive screens as narrative props

### Lighting & Camera

- Single practical lights; deep shadows
- Low camera, narrow spaces
- Fog/mist mandatory for depth
- Optional handheld noise (`camera-cinematography`)

### Compositing Extras

- Slight blur / chromatic aberration
- Posterize / crush colors carefully
- Film grain / VHS overlay subtle

### Constraints

#### MUST DO
- Keep poly and texture budgets intentionally low
- Prioritize fog, sound-design-friendly spaces
- Stage sparse narrative props

#### MUST NOT DO
- Modern PBR microdetail as primary look
- Bright clean global illumination

---

## realistic-style
_Photorealistic AAA art direction for Blender including photogrammetry cleanup, real-world scale, high-poly workflows, PBR accuracy, and scan optimization. Use for cinematic and AAA game realism._

Physically accurate materials. Real-world scale. High-poly to baked low-poly pipeline. AAA standards.

### Core Standards

1. **Real-world scale** — 1 Blender unit = 1 meter; verify all dimensions
2. **PBR accuracy** — Physically plausible material values
3. **High-poly to low-poly** — Sculpt/scan → bake → game mesh
4. **Micro-detail via textures** — Not geometry at distance
5. **Reference-driven** — Match real-world photography

### Scale Verification

| Reference | Dimension |
|-----------|-----------|
| Door height | 2.03–2.13m |
| Human eye height | 1.6–1.7m |
| Hand width | 0.08–0.1m |
| Brick | 0.065 × 0.215m |
| Car height | 1.4–1.6m |

Always place scale reference in scene.

### High-Poly Workflow

```
Scan/Sculpt High-Poly → Cleanup → UV Low-Poly → Bake Maps
    → PBR Texturing → Engine Export
```

Polycount on high-poly: unlimited for bake source; never exported to game.

### Photogrammetry Cleanup

| Issue | Fix |
|-------|-----|
| Scan holes | Fill with sculpt/mesh patch |
| Floating geometry | Delete; rebuild clean |
| Decimation artifacts | Remesh problematic areas |
| Color variation | Rebake albedo; neutralize lighting |
| Wrong scale | Measure known feature; rescale |

### PBR Accuracy

| Material | Albedo | Roughness | Metallic |
|----------|--------|-----------|----------|
| Fresh concrete | 0.5 gray | 0.85 | 0 |
| Polished chrome | 0.8 | 0.05 | 1 |
| Human skin | photographic | 0.4–0.6 | 0 |
| Clean glass | 0.9 | 0 | 0 (transmission) |
| Old iron | 0.3 dark | 0.7 | 1 |

Use photographic reference for albedo; never guess saturated colors.

### Micro-Detail Strategy

| Distance | Detail Method |
|----------|---------------|
| Hero close-up | Geometry + normal + roughness |
| Mid distance | Normal + roughness maps |
| Far distance | Albedo + roughness only |
| Background | Decal/card detail |

### AAA Asset Checklist

- [ ] Real-world scale verified
- [ ] High-poly source archived
- [ ] Clean low-poly with efficient UVs
- [ ] 2K–4K textures on hero (per budget)
- [ ] ORM packed for engine
- [ ] LODs generated
- [ ] Turntable render approved
- [ ] Engine import verified

### Cinematic vs Game Realism

| Aspect | Cinematic | Game |
|--------|-----------|------|
| Polycount | Higher hero | Strict LOD |
| Textures | 4K–8K | 2K max typical |
| Materials | Complex shaders | Standard PBR |
| Lighting | HDRI + area | Baked + dynamic |
| Detail | Full geometry | Baked normal |

### Constraints

#### MUST DO
- Reference real-world photography
- Verify scale with known dimensions
- Bake micro-detail to normal maps
- Use physically plausible PBR values
- Archive high-poly source

#### MUST NOT DO
- Export high-poly to game engine
- Saturated albedo without reference
- Skip LOD generation for game assets
- Ignore photogrammetry artifacts
- Mix stylized proportions

### Related
- Photoreal path stays here; for era crunch use `visual-console-eras` or `lowpoly-style`.

---

## retro-16bit-style
_Retro 16-bit art direction for Blender-assisted SNES/Genesis-era color richness, dither cues, and sprite-like clarity._

Richer palettes than 8-bit. Dither/gradient cues. Still texel-disciplined.

---

## retro-8bit-style
_Retro 8-bit art direction for Blender-assisted pixel/low-res aesthetics inspired by NES-era constraints._

Severe palette limits. Chunky read. Sprite logic.

### Constraints
Very low color count, high contrast characters, simple props, avoid gradients unless dithered.

---

## sci-fi-punk-worlds
_Sci-fi and punk world art direction for Blender including hard sci-fi, space, cyberpunk, steampunk, dieselpunk, atompunk, solarpunk, biopunk, and clockpunk._

Choose one punk/sci-fi lane. Don’t mix chrome cyber with brass steam unless intentional mashup.

### Lanes
Hard sci-fi · Space opera · Cyberpunk · Steampunk · Dieselpunk · Atompunk · Solarpunk · Biopunk · Clockpunk

---

## stop-motion-craft-style
_Stop-motion and craft aesthetics for Blender including claymation, paper craft, and handmade physical-material cues._

Handmade physicality. Imperfect edges. Material honesty.

### Sublooks
Claymation, paper craft, felt/plush, wooden puppet

### Tenets
1. Visible craft seams / fingerprints (subtle)
2. Real-world craft materials
3. Slight irregularity in forms
4. Practical light feel
5. Step-like motion if animating (optional)

---

## stylized-style
_Stylized art direction for Blender with shape language, exaggeration, color harmony, NPR rendering, and hand-painted asset workflows. Use for non-photorealistic game and animation projects._

Deliberate shape language. Exaggerated proportions. Color harmony. NPR rendering.

### Core Principles

1. **Shape language** — Circles=friendly, squares=stable, triangles=danger
2. **Exaggeration** — Push proportions beyond realistic
3. **Color harmony** — Limited palette; intentional accent colors
4. **Silhouette clarity** — Strong readable shapes
5. **Detail in texture** — Not micro-geometry

### Shape Language

| Shape | Association | Use |
|-------|-------------|-----|
| Circle/Oval | Friendly, approachable | Heroes, cute creatures |
| Square/Rectangle | Stable, reliable | Architecture, guards |
| Triangle | Dynamic, dangerous | Villains, spikes, roofs |

Combine shapes consistently per character/faction.

### Proportion Exaggeration

| Feature | Stylized Approach |
|---------|-------------------|
| Head | 25–40% of height (chibi to semi-realistic) |
| Hands | Larger for expressiveness |
| Eyes | Enlarged for emotion |
| Limbs | Tapered; simplified joints |
| Weapons | Oversized for readability |

### Color Harmony

**Triadic:** Three equidistant hues — vibrant, balanced
**Complementary:** Opposite hues — high contrast accents
**Analogous:** Adjacent hues — harmonious environments

Rules:
- Limit palette to 3–5 core colors + neutrals
- Reserve saturated accents for interactive elements
- Desaturate backgrounds; saturate foreground subjects

### Material Approach

- Hand-painted albedo priority over PBR accuracy
- Flat or stepped roughness (not continuous PBR)
- Rim lighting built into texture (not just shader)
- Subsurface on skin: exaggerated warm tones
- No photoreal micro-detail

### NPR Rendering

Coordinate with rendering skill:
- Toon BSDF or Shader to RGB setups
- Stepped lighting (2–3 bands)
- Outline pass: inverted hull or Freestyle
- Bloom on emissive accents
- Flat ambient forbidden — maintain form readability

### Hand-Painted Texture Workflow

```
1. Flat base color blocks
2. Define light/shadow shapes (not gradients from bake)
3. Edge highlights (warm) and shadows (cool)
4. Detail pass: minimal; suggestive not literal
5. Ambient occlusion painted, not baked
```

### Character Stylization

- Simplified anatomy; avoid uncanny valley
- Hair as solid shapes or card clusters
- Clothing folds: painted, not simulated
- Facial features: large eyes, small nose (style dependent)

### Environment Stylization

- Exaggerated verticality in forests/mountains
- Architecture: oversized elements (doors, windows)
- Vegetation: puff/cloud shapes (not botanical accuracy)
- Water: stylized foam patterns

### Constraints

#### MUST DO
- Define shape language per asset/faction
- Maintain color palette consistency
- Exaggerate intentionally, not accidentally
- Paint detail in textures
- Test NPR render early

#### MUST NOT DO
- Mix photoreal PBR with stylized shapes without intent
- Micro-detail geometry (use texture)
- Realistic proportions unless semi-stylized target
- Full PBR roughness accuracy
- Skip outline/rim if NPR project requires

### Related Style Packs
- `cartoon-style`, `anime-style`, `comic-book-style`, `manga-style`, `hand-painted-style`, `painterly-style`
- `chibi-style`, `pixel-art-style`, `hd-2d-style`, `stop-motion-craft-style`

---

## vector-style
_Vector-clean art direction for Blender with flat fills, sharp silhouettes, and UI-like graphic clarity._

Flat fills. Clean edges. Iconic shapes. Almost no gradients unless intentional.

---

## visual-console-eras
_Visual era art direction for Blender covering PS1–PS5 stylistic cues, retro arcade, DOS, CRT, VHS, and film-grain presentation._

Match era constraints: polycount, texture filtering, lighting model, and post stack.

---

## voxel-style
_Voxel and Minecraft-adjacent art direction for Blender with block grid modeling, limited palettes, and chunk-friendly assets._

Block grid language. Limited palette. Chunk-friendly forms.

### Core Tenets

1. **Grid snap** — Occupancy on explicit voxel size (e.g. 0.1 / 1.0m)
2. **No diagonal organic bevels** — Cubes and stepped forms
3. **Palette atlas** — Few colors; readable blocks
4. **Silhouette via steps** — Not smooth curves
5. **Chunk modularity** — Pieces fit tile sizes

### Workflow

```
Choose voxel size → Block occupancy → Merge cubes
  → Palette materials → Optional GN instance → Export
```

### Modeling Tips

- Start from cubes; boolean union / merge by distance
- Characters: stepped limbs, clear head block
- Avoid subdivision surface (breaks voxel language)
- Remesh to blocks only if converting from smooth

### Materials

- Flat colors or nearest-neighbor textures
- Atlas preferred
- Emission for glow blocks sparingly

### Vs lowpoly-style

- `lowpoly-style` allows irregular low tris / PS1 vibes
- `voxel-style` enforces grid occupancy aesthetic

### Constraints

#### MUST DO
- Declare voxel size in brief
- Snap consistently
- Keep palette small

#### MUST NOT DO
- Smooth shading that hides block edges (unless intentional glass)
- Organic sculpt detail
