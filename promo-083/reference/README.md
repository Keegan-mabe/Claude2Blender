# Reference: previous Claude2Blender promo (v0.8.2, Dec 9 2026)

Gathered 2026-12-11 for the 0.8.3 promo. Read-only: nothing in the original folders was changed.

## The video
- **File:** `~/Documents/LinkedIn/Claude2Blender-LinkedIn.mp4` (18,256,211 bytes, written 2026-12-09 20:09); copy here as `Claude2Blender-LinkedIn.mp4`
- **Cover still:** `~/Documents/LinkedIn/Claude2Blender-cover.png` (2,145,962 bytes); copy here
- **Specs:** 1080 x 1350 (4:5 LinkedIn portrait), 30 fps, 632 frames = 21.07 s, H.264 in MP4 (CRF "high", preset "best", GOP 30), ~6.7 Mb/s video, AAC stereo 48 kHz 256 kb/s, sRGB / Standard view transform. Full probe in `probe.txt` / `probe.json`.
- **Frames:** `frames/tNNs_fFFFF.png`, one per second (t=0..21 s, frame 1+30k), full 1080x1350.

## Structure (from frames + scripts)
| time | shot | content |
|---|---|---|
| 0-1 s | s1 | macro of ribbed glass lamp shade |
| 2-3 s | s1 | "Claude2 / Blender" title, lamp on dark red |
| 4-7 s | s1 | material swaps, vertical labels: Hammered pewter, Terrazzo, Brushed copper |
| 7-10 s | s3 | environment swaps: After rain, Morning, Studio color, Late sun (blinds) |
| 11-14 s | s4 | Claude2Blender sidebar UI (Refine with Claude, Review/Preview/Apply), exploded view |
| 14-15 s | s4 | Blender UI + "Nothing changes until you say so." |
| 16-21 s | s6 | desk scene with sketch; "Another tool on your bench." + "Claude2Blender / Free on GitHub" |

## Tools
- **3D:** Blender (Cycles GPU, OpenImageDenoise), scenes driven by Python scripts in `scripts/`, built with the Claude2Blender 0.8.2 add-on (`tooling/claude2blender-0.8.2-blender45-test.zip`; renders ran on Blender 4.5.3 LTS, /Applications/Blender.app, per scripts/render_all.sh).
- **Compositing / type:** `scripts/comp.py`, Python + Pillow (PIL) frame-by-frame compositing of the Cycles PNG renders and UI screenshots (`ui/*.png`, captured by `scripts/ui_capture.py`).
- **Sound:** `scripts/sound.py` (NumPy synthesis to `renders/sound.wav`, 48 kHz).
- **Encode:** `scripts/encode.py` (Blender VSE image sequence + WAV -> FFmpeg H.264/AAC).
- No Remotion, After Effects or HTML motion sources were found.

## Fonts
- **DIN Condensed Bold** (`/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf`, macOS system font): every caption, label and title, in both comp.py (2D) and common.py `text3d` (3D text). No other fonts referenced.

## Source files: `~/BlenderAI/claude2blender-promo/` (~1.9 GB total)
| path | bytes |
|---|---|
| `blend/base.blend` | 61908010 |
| `blend/comp_explode.blend` | 62145469 |
| `blend/env_blinds.blend` | 62252692 |
| `blend/env_dark.blend` | 62194152 |
| `blend/env_gradient.blend` | 62268009 |
| `blend/env_highkey.blend` | 62223921 |
| `blend/env_leaves.blend` | 62514495 |
| `blend/env_leaves2.blend` | 62514495 |
| `blend/env_night.blend` | 62302667 |
| `blend/env_night2.blend` | 62305289 |
| `blend/ui_exploded.blend` | 62315350 |
| `blend/ui_exploded.blend1` | 62315350 |
| `blend/base.c2b/state.json` | 19578 |
| `blend/base.c2b/state.lock` | 1 |
| `blend/base.c2b/state.previous.json` | 12479 |
| `scripts/common.py` | 6891 |
| `scripts/comp.py` | 8059 |
| `scripts/encode.py` | 1011 |
| `scripts/gen.py` | 1324 |
| `scripts/gen_scene.py` | 1604 |
| `scripts/lamp.py` | 3965 |
| `scripts/look1.py` | 1739 |
| `scripts/look2.py` | 758 |
| `scripts/look2b.py` | 758 |
| `scripts/make_base.py` | 1075 |
| `scripts/make_env.py` | 698 |
| `scripts/patch1.py` | 674 |
| `scripts/patch2.py` | 618 |
| `scripts/patch3.py` | 25 |
| `scripts/rr.py` | 230 |
| `scripts/setup_gpu.py` | 1007 |
| `scripts/sheet.py` | 313 |
| `scripts/shot1.py` | 4230 |
| `scripts/shot3.py` | 1367 |
| `scripts/shot4.py` | 1691 |
| `scripts/shot6.py` | 9775 |
| `scripts/sound.py` | 4666 |
| `scripts/ui_capture.py` | 5004 |
| `scripts/envs2.sh` | 1740 |
| `scripts/render_all.sh` | 992 |
| `renders/blinds.log` | 292714 |
| `renders/gradient.log` | 202309 |
| `renders/leaves.log` | 192156 |
| `renders/night.log` | 192454 |
| `renders/s1.log` | 368097 |
| `renders/s1b.log` | 862519 |
| `renders/s1emerald.log` | 239401 |
| `renders/s1fix.log` | 15953 |
| `renders/s4.log` | 449479 |
| `renders/s6.log` | 916081 |
| `renders/sound.wav` | 4044844 |
| `tooling/claude2blender-0.8.2-blender45-test.zip` | 126610 |
| `ui/01_ready.png` | 2020239 |
| `ui/02_processing.png` | 2016199 |
| `ui/03_staged.png` | 2052953 |
| `ui/04_preview.png` | 2009216 |
| `ui/04b_preview.png` | 1993106 |
| `ui/05_original.png` | 2037031 |
| `ui/06_proposed.png` | 1990092 |
| `ui/07_applied.png` | 1979019 |
| `ui/log.json` | 6799 |

### Folders (summarised)
| folder | size |
|---|---|
| `blend/mats/` (28 files) | 4480 KiB |
| `look/` (106 files) | 115496 KiB |
| `renders/s1/` (204 files) | 372296 KiB |
| `renders/s3_blinds/` (57 files) | 104028 KiB |
| `renders/s3_gradient/` (39 files) | 68472 KiB |
| `renders/s3_leaves/` (37 files) | 63064 KiB |
| `renders/s3_night/` (37 files) | 67524 KiB |
| `renders/s4/` (69 files) | 119820 KiB |
| `renders/s6/` (133 files) | 237708 KiB |

`refs/` is empty. `look/` holds review stills and contact sheets; `renders/s*/` hold the Cycles PNG sequences per shot. The final composited frames are not on disk (comp.py writes to a temp out_dir).

## Related, not part of this video
- `~/seniorcad/PromotionalVideo.mp4`, `~/seniorcad/TALUS_Kickstarter_Pitch/04_Assets/footage/Talus_Promo_Complete_0001-1464.mp4`, `~/seniorcad/TalusTechVid_with_sound_v7.mp4`: Talus promos
- `~/Documents/LinkedIn/Hush-LinkedIn.mp4`, `~/HUSH/Hush-LinkedIn*.mp4`: Hush project

## Added in second commit
- `scripts/`: text copies of every .py and .sh from `~/BlenderAI/claude2blender-promo/scripts/` (no .blend, no renders, no __pycache__). render_all.sh and envs2.sh contain absolute local paths.
- `ui/`: 4 sidebar screenshots (01_ready, 03_staged, 04_preview, 07_applied; 1800x2250, add-on v0.8.2 in Blender 4.5.3).
- `promo-083-folder-listing.md`: everything in ~/BlenderAI/promo-083/ with sizes and dates.
