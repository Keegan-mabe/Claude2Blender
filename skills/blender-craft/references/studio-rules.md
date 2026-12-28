# Studio rules: naming and the do / don't list

Merged from arjun988's naming conventions and the MUST DO / MUST NOT DO lists of its modeling, material, render, rigging, animation, UV,
bake, geometry-nodes, export and QA skills. Duplicates removed; where the tested references say more, they win.

## Naming (use it everywhere, so scripts and exports stay predictable)

| Thing | Pattern | Example |
|---|---|---|
| Collections | `COL_<Name>` | `COL_Geo_Hero`, `COL_Lights`, `COL_Cameras`, `COL_Collision`, `COL_Reference` |
| Meshes | `SM_<Category>_<Descriptor>_<Variant>` | `SM_Prop_Crate_Wood_01` |
| Materials | `MAT_<Surface>_<Descriptor>` | `MAT_Metal_Brushed_Steel` |
| Textures | `T_<Asset>_<Map>` with `_BC` `_N` `_ORM` `_R` `_M` `_AO` `_E` `_H` | `T_Console_N` |
| Actions | `AN_<Name>` | `AN_Door_Open` |
| Armatures, node groups | `ARM_<Name>`, `GN_<Name>` | `GN_Scatter_Rocks` |
| Cameras and targets | `CAM_<Shot>_<Angle>`, `EMPTY_CamTarget_<Shot>` | `CAM_Hero_34` |
| Lights | `LGT_<Role>_<Descriptor>` | `LGT_Key_Main`, `LGT_Rim_Back` |
| LODs | `<Mesh>_LOD0`, `_LOD1` ... | |

Keep the add-on's own names (`C2B Key`, `C2B Match L07`) as they are: Claude2Blender looks things up by name.
Never leave defaults like `Cube.001`. Look objects up by name, not by selection.

## Always

- Real-world scale (1 unit = 1 m unless the project says otherwise); apply scale and rotation before booleans, bevels, rigging, physics, baking, export.
- Non-destructive modifiers until export. Weighted normals or sharp edges on hard-surface; bevel selectively, not uniformly.
- Instance repeated parts. Reuse master materials; unique materials only for hero parts. No unused slots, no default names.
- Motivate every light (a visible or logical source). Name lights and keep lights, cameras and geometry in separate collections.
- Exposure and colour management are set once, before judging a look. Cycles production renders use denoising and get a sample test first.
- Bake sims and caches before final renders. Test a loop before exporting it. Start rigs after topology is final.
- Reference real photography for materials and scale. Compare to the reference with pictures, not adjectives.
- Finish with `asset-qa.md`: numbers (tris, objects, materials, dimensions) and a visual check.

## Never

- Boolean on unsupported curved surfaces, a uniform bevel on a whole complex mesh, or a unique model for every bolt.
- Physically implausible PBR values in a realistic look, unmasked saturated albedo without a reference, AO baked into base colour.
- Linear interpolation on organic motion; scaling bones in bind pose; auto-weights or auto-retopo on a hero asset without cleanup.
- Smart UV Project as the final layout, overlapping UVs on unique detail, seams across primary faces, inconsistent texel density on one asset.
- Million-instance scatter with no culling plan, nested realize operations, or hard-coded values that should be inputs.
- Export with unapplied scale, without validation, or assuming default FBX settings suit every engine.
- Rubber-stamp a visual task without a screenshot, or ignore a budget overrun without approval.
- Dump everything in the Scene Collection, or duplicate hero meshes instead of instancing them.
