# Packaging surfaces

| Box | Look |
|---|---|
| Printed consumer box | Smooth coated board, the artwork flat and crisp. No wavy normal-map lines, no flecks |
| Institutional / kraft | Warm tan chipboard, small fibre specks: `materials.chipboard()` |

- Chipboard base about linear (0.47, 0.27, 0.11); dark and light specks; faint cloudiness. Object coordinates, **no bump, no UVs** (UV grain smeared).
- Texture smaller and quieter than you think. If it is dull or grey, it is wrong.
- Art replacement (for example new panels from Figma): export each panel at print size, fit by the dieline UVs, check orientation and which face is which on a render from every side. Rotation mistakes are common: show the user.
- Change materials only. "Don't change the actual geometry."
