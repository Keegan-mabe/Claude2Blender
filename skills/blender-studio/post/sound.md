# Sound

Model: the Logitech MX Master 3S ad. Real, close, quiet.

- **Recorded foley** (Pixabay or similar), not synthesised. Synth whooshes and clicks were rejected as "gamey". Ask before downloading; keep a sources file.
- Sound only things that make sound. No knob sound.
- Subtle whooshes only for real movement, loudest moment on the move itself.
- Use the user's own track if they have one. The music build and ending were liked; let it finish.
- Put the music's drop on the colour reveal, with a short dip just before.

## Levels that landed (dBFS peaks, before a further -4 dB on packaging, whooshes, clicks)
| Cue | Level |
|---|---|
| Sleeve / lid | -17 / -16 |
| Hotkey click | -9 |
| Part release / seat | -19 / -18 |
| Reveal hit | -8 |
| Whooshes | -20 to -24 |

Master about -14.5 LUFS, limiter -2.3 dBFS, fade in 0.9 s, out 2.2 s. Under lab foley, low-pass the bed.

## Honesty
You cannot hear it. Check timing and levels by measurement and say a person needs to listen. Offer two or three variants as separate files.

Working example: `film/axiom_launch/post/make_sound_v5.py` (run with Blender's bundled Python, which has numpy).
