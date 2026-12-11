# Moulded plastics

Match the real part's material and finish; ask for photos and the finish spec.

| Part | Roughness | Notes |
|---|---|---|
| Satin shell (white PC/ABS) | about 0.45-0.52 | not too rough on the top face |
| Dark knob body | 0.48-0.56 | |
| Polished chamfer ring | 0.15-0.22 | the finish contrast that helped most |
| Soft-touch / TPE grip | 0.68-0.80, a little sheen | |
| Rubber feet | 0.85 | |

- Add +0.06 with `materials.less_gloss` if it looks mirror-like.
- Brand colours go in as linear values: `materials.lin("#3080E0")`. Typing sRGB numbers into base colour washes them out.
- Charcoal needs its own gentler grain (bump 0.12 / 0.08, roughness 0.55-0.57), or it speckles.
- Blend two finishes **inside one material** with a position or normal mask. Assigning by face on tessellated CAD gives sawtooth edges.
- Lacquer settings (roughness 0.02, full clear coat) are wrong for ABS, soft-touch and rubber.
- Edges: a 0.2-0.6 mm bevel (geometry or shader) gives the highlight that reads as manufactured.

Grain and wear: [imperfections.md](imperfections.md).
