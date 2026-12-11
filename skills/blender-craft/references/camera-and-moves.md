# Camera and moves

Merges EL4CTEO's camera rules (in `lighting-lookdev.md`), arjun988's camera-cinematography, and kevinbadi's six move recipes (turntable,
slow zoom, dolly-rotate, crane, dynamic loop, perfect loop), plus what held up in a real 4K product film. The scripted turntable rig is
`scripts/turntable.py`; `scripts/film_render.py` renders any of these.

## Lens and framing

| Intent | Lens (full-frame mm) | Notes |
|---|---|---|
| Product hero, close-up, portrait | **85-135** | no distortion; the default for a product |
| Product in context, story shot | 35-50 | natural; use when the surroundings matter |
| Establishing, interiors | 18-35 | keep verticals straight: keep the camera level and use shift, not tilt |
| Compression, flat space | 150+ | |

- Silhouette must read. 3/4 view at 10-25 degrees elevation shows the form. Centre or thirds; headroom and lead room on purpose; no tangents
  on the frame edge; foreground, middle and background planes.
- Depth of field: f/2.8-5.6 for products *at real scale* (a wrong scene scale ruins it). Focus on the target empty. Never hunt focus mid-shot
  without a reason.
- Clip start and end tight around the subject. Set the sensor and aspect on purpose.
- Name `CAM_<Shot>_<Angle>` with an `EMPTY_CamTarget_<Shot>`; the camera uses a Track To constraint on the empty.
- CAD products often have no obvious front: render four low-resolution views (front, right, back, left) and ask which is the front before
  building a move around it.

## Moves (starting values for a subject about 1 m across; scale distances by the subject's bounding radius)

| Move | Setup | Notes |
|---|---|---|
| Turntable | 5 s, 24 fps, distance 4.5, height 2.0, 50 mm; **camera** orbits a pivot, the asset never rotates | rotating the asset changes its transforms and animation data |
| Perfect loop | static distance, height and lens; 360 degrees keyed one frame *past* the last frame; **linear** interpolation | with ease-in/out the speed dips to zero at the loop point and the loop pulses |
| Slow zoom (push-in) | 5 s, distance 4.0 to 1.8, height 3.0 to 1.2, lens 35 to 65 on a hero detail | start about 1.5 off-axis for a diagonal approach; Bezier ease |
| Dolly-rotate | 5 s, rotate 90 degrees, distance 4.0 to 2.5, height 2.0 to 1.5, lens 40 to 50 | more dynamic than a straight push |
| Crane reveal | 5 s, height -0.2 to 3.5, distance 3.0 to 4.0, lens 45 to 35 | start low and covered; for a pedestal reveal |
| Dynamic full loop | 10 s, distance 4.0, height 1.8, 45 mm; uneven keyframe spacing for slow reveals and fast whips | shows top and bottom too |
| Locked off | no keys | product purity, archviz, and the moment a studio dissolves into a room |

Choose one move per shot and **drive it with one continuous curve**: no zoom-in-then-out, no orbit that stops and reverses, no join between
two paths (it shows as a kink). Fast, then slower for longer. Changing lens and distance together makes a dolly-zoom: do it only on purpose.

## What worked in a long camera path (697 frames, 12 shots)

- Bake the camera per frame from a monotone cubic interpolator (PCHIP) through key poses. It cannot overshoot, unlike a Bezier handle.
- Keep the orbit azimuth *only increasing* across the whole film, so the viewer's eye never feels the camera reverse. Plan the story order
  around the sides of the product that become visible, not the other way round.
- Keep quaternion signs continuous when baking rotations, or the camera flips.
- Lock the camera during a transition (studio to room) and let light and set change instead.
- Check framing at the start, middle and end of every move, in stills, and render a few frames either side of a hand-over.

Checklist before rendering: aspect matches delivery, subject centred where intended, target set, DOF focus set, move checked at three points,
no direction change, nothing clips the near plane.
