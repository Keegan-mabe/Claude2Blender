# Product film production: lessons from a real 4K launch film

Written from building a 29-second, 697-frame, 3840x2160 launch film for a physical product (Blender 5.3, Cycles on one RTX 5070, headless). Treat
the numbers as one data point, not a promise. It sits under the `saas-animation` workflow: storyboard, approval, then build.

## Set up so a note is a quick edit

- Work from a **read-only snapshot**; every step saves a numbered file (`_v02`, `_v03`...) and a script that rebuilds it from the snapshot. Never touch the user's
  source `.blend`, packaging renders or CAD folders.
- Keep a short brief file with the **true claims** allowed on screen, the real dimensions, the real logo and CAD files. No invented numbers.
- Use the product's *real* CAD. AI-generated or invented geometry is for set dressing only.

## Per-part materials, not whole-part

- Split one mesh into zones with per-face material slots: flood-fill "smooth islands" with `bmesh` (about 25 degrees) and refine with bounding-box rules in CAD coordinates;
  keep logo faces in vertex groups. Logo areas black ABS, body white ABS, grips soft-touch were all done this way.
- Internal parts inherit materials by name from the original model; do not restyle them one by one.

## Exposure and light

- A bright studio with film-style light values overexposes a first render: set a global view exposure (AgX, Medium High Contrast; about -2.7 EV was right for that scene) and
  re-judge, instead of lowering every light.
- **Light linking** keeps the product's lights off the box and props: the box falls into darkness as the product rises.
- Studio to lab transition: lock the camera, dim the key, swap the floor for the bench at the darkest frame with a keyed `hide_render`, raise lab lights, screens and a weak HDRI
  together. A dark bench makes the transition a lighting change rather than a cut.
- Volumetrics: one thin cube with a Principled Volume (density about 0.0045, anisotropy 0.35, volume bounces 0). At 0.010 the blacks lifted and the picture looked foggy. The haze
  object is linked into the light-link collection or it will not be lit.

## Animation

- **Bake every channel per frame** from monotone cubic (PCHIP) interpolators. Camera azimuth only increases; quaternions keep sign continuity; a lid or door can be baked from the
  original armature action. Baked keys are predictable to re-time and cannot overshoot.
- Show functions working: a six-axis control moved one axis at a time (tilt, roll, lift, twist, slide X, slide Y) with a small label row lighting up; buttons pressed about 1.7 mm
  with a clear depth and a visible effect on screen. Say what each move *is* in words on screen (true claims only).
- Keyframing a collection while iterating it: loop over `list(collection.all_objects)`. The live collection yields `None` or skips items when keys are inserted, and objects missed
  that way stayed visible in the wrong shot.

## Rendering at length

- **Time one frame first** and multiply: about 37 s/frame at 4K and 128 samples before haze and assets, 55-70 s after: about 12 h for 697 frames. Dark frames render faster.
- Use `scripts/film_render.py` (skips finished frames, prints `FRAME n`) from a small `.bat`, started **detached** so the session ending does not kill it
  (`Start-Process cmd -ArgumentList '/c','render.bat'`). The PC must not sleep; a keep-awake lapses soon after a session goes idle.
- Check the first frames of each shot at full size, then let it run. Scan finished frames for streaks, pops at hand-overs and unlit corners before assembling.
- Assemble with `scripts/film_assemble.py` (VSE, H.264, captions as text strips) so no ffmpeg install is needed. Preview with `STEP=2` at 640 px first.

## Blender 5.x API reminders that bit

`sequence_editor.strips` (not `.sequences`); `scene.compositing_node_group`; slotted actions (`action.layers[].strips[].channelbags[].fcurves`);
`image_settings.media_type = "VIDEO"` before choosing FFMPEG; Glare Type is an input socket. See `api-changes-5x.md` for the full table.

## Windows shell notes

Write long Python to files with the editor tool (a long heredoc in Git Bash fails); foreground `sleep` may be blocked, so wait on a background loop or a log; scratch folders you
cannot delete from a sandboxed shell are for the user to remove; use forward slashes or `cygpath -m` for paths passed to Blender.

## Honest finish

Say what was verified (stills, a rough motion preview, specific frames) and what was not (full-rate playback, sound, other aspect ratios). Sound comes last, once the picture is approved.
