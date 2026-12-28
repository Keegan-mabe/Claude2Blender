# The user's model

- Never save over a source file. Open copies.
- "Adjust just very slightly... do not create a whole new model." Move or scale the offending vertices; keep topology, UVs and materials.
- A small overlap is acceptable when the alternative is changing their shape. They said so.
- If a fix needs a rebuild, say so and ask first.
- Animation tweaks (collision nudges) must not leak into stills: restore the downloaded shape.
- Design, component and manufacturing decisions are the user's. Help show them; do not redesign.

## Common defects and small fixes
| Defect | Fix |
|---|---|
| Ripples or speckle on thin walls | Inner and outer faces coincide: offset one about 0.35 mm |
| Boolean emptied a part | Use the MANIFOLD solver |
| Smeared texture on CAD | No UVs: object-space or box-projected texture |
| Facets where finishes change | Blend inside one material |
| Hollow end visible in an open sleeve | Small hidden cap block inside |

Deeper modelling, UV or retopology work: `blender-craft`.
