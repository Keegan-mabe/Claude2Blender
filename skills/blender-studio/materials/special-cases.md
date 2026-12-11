# Special cases: soft goods, cords, glass, water

From the old product-render playbook (tutorial timestamps in brackets). Not tested in this studio yet: preview first.

## Soft goods and fuzz
- Hair particles with equal root and tip width and a hair shader make fibre fuzz; costly (E5 [11:49]-[15:24]).
- Deform with shape keys or one shared hook so stitching follows the surface (E13 [27:07], [35:24]).

## Cords and plugs
- Curve path; a skin-modified line with subdivision follows it by curve modifier (E4 [10:04]-[11:38]).
- Keep the rigid plug from bending: instance it on a small carrier face that follows the curve; parent carrier and cord to one empty (E4 [7:11]-[13:09]).
- Fix orientation with curve tilt, avoid tight bends, re-key the end if curve length changes (E4 [20:25]-[21:58]).

## Glass and caustics
- Glass needs thickness and enough geometry (E7 [48:28]; E24 [12:21]).
- Shadow caustics: enable cast on the glass and receive on the floor; slight roughness hides artifacts; ribs make richer patterns (E8 [2:04]-[15:50]). The light needs its own caustics switch in current Blender: check.

## Atmosphere and water
- Principled volume into the Volume socket; animate noise for drift (E23).
- Water: low-roughness plane with noise bump, animate the noise; wave modifier, non-cyclic, for one ripple on contact (AR [17:48]-[24:24]; E24 [27:54]).

