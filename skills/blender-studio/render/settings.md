# Render settings

The user's words: "cycles on my gpu only never cpu, and then 812 samples .003 noise threshold, and denoise off."

| | Value |
|---|---|
| Engine | Cycles, GPU only (OptiX on the RTX 5070) |
| Samples | 812, adaptive, threshold 0.003 |
| Denoise | off for anything delivered |
| Colour | Filmic, Medium High Contrast |
| Animation | motion blur, shutter 0.4; persistent data |
| Stills | 4K (3840 long side), PNG |
| Film | 2560 x 1440 or 3840 x 2160, PNG frames |

`render.settings("final")` or `render.settings("final", animation=True)`.

| Preset | For |
|---|---|
| `final` | deliverables |
| `speed` | threshold 0.03, same 812: accepted when stills were taking hours. Say you are using it |
| `social` | 1200 samples, no adaptive, when asked |
| `preview` | 48 samples, denoised, look checks only |

## Do not
- Lower samples to save time without asking. This was called out directly.
- Fall back to the CPU. `render.gpu_only` raises instead.
- Apply "denoise finals" or AgX advice from other Blender material. (Earlier tests here did show OpenImageDenoise keeps grain better than OptiX, so if they ever want denoising, use that one.)

Light paths for clear parts: enough transmission bounces. Fireflies: clamp indirect, bigger lamps.
