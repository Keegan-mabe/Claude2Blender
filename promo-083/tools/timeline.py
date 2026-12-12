"""Shared choreography for the 0.8.3 promo.

Every image of the render in the video is a Render Finish result of ONE capture.
This file says which Render Finish settings each moment uses. The same file drives
the UI screenshots on the Mac (ui_capture_083.py) and the compositor frames in the
cloud (rf_frames.py), so the slider on screen and the image always agree.

Paths: "lm.<group>.<prop>" LightMix item, "en.<i>.<prop>" Enhance layer,
"st.<prop>" scene state (Looks / Compare), anything else a Look setting.
"""
import math

FPS = 30

# Raw capture: Render Finish defaults (what you get straight after Capture Render).
CAPTURE = {}

# Base finish every edit builds on: the Halo LED and backdrop accent sit at 1.0.
DUSK = {  # "Nightfall": exactly where the edits in the video end, plus vignette and denoise
    "lm.Key.strength": 0.12,
    "lm.Halo_LED.strength": 4.8,
    "lm.Rim.strength": 2.6,
    "lm.Rim.tint": (1.0, 0.45, 0.12),
    "en.0.intensity": 2.0,
    "warmth": -0.6,
    "bloom_enabled": True,
    "bloom_strength": 0.6,
    "bloom_threshold": 1.6,
    "bloom_size": 0.6,
    "vignette_enabled": True,
    "vignette_amount": 0.3,
    "denoise": "ACCURATE",
}

LAVENDER_HOUR = dict(DUSK, **{
    "lm.Rim.strength": 1.0,
    "lm.Key.strength": 0.8,
    "lm.Key.tint": (0.8, 0.78, 1.0),
    "lm.Halo_LED.strength": 2.2,
    "lm.Halo_LED.tint": (0.55, 0.5, 1.0),
    "lm.Accent.strength": 4.5,
    "lm.Accent.tint": (0.5, 0.42, 1.0),
    "lm.Fill.strength": 2.4,
    "lm.Fill.tint": (0.8, 0.75, 1.0),
    "lm.Rim.strength": 1.4,
    "lm.Rim.tint": (0.85, 0.85, 1.0),
    "exposure": 0.15,
    "warmth": -0.45,
    "contrast": 0.95,
    "highlights": 0.92,
    "lut": "CLEAN",
    "lut_strength": 0.8,
    "bloom_strength": 0.25,
})

EMBER_NOIR = dict(DUSK, **{
    "lm.Key.strength": 0.18,
    "lm.Key.tint": (1.0, 0.8, 0.6),
    "lm.Fill.strength": 0.0,
    "lm.Top.strength": 0.5,
    "lm.World.strength": 0.2,
    "lm.Accent.strength": 0.7,
    "lm.Rim.strength": 3.0,
    "lm.Rim.tint": (1.0, 0.6, 0.28),
    "lm.Halo_LED.strength": 3.2,
    "lm.Reflector.strength": 1.4,
    "lm.Reflector.tint": (1.0, 0.75, 0.5),
    "contrast": 1.3,
    "shadows": 0.85,
    "saturation": 0.9,
    "warmth": 0.3,
    "lut": "WARM_FILM",
    "lut_strength": 0.7,
    "bloom_strength": 0.45,
    "vignette_amount": 0.5,
    "grain_enabled": True,
    "grain_amount": 0.025,
})

LOOKS = [("Capture", CAPTURE), ("Nightfall", DUSK), ("Lavender Hour", LAVENDER_HOUR), ("Ember Noir", EMBER_NOIR)]

ENHANCE_LAYER = {"kind": "REFLECT", "target": "OBJECT", "names": "Knob", "intensity": 0.0, "feather": 2.0}


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * t * (t * (6 * t - 15) + 10)  # smootherstep: slow in, slow out


def lerp(a, b, t):
    if isinstance(a, (tuple, list)):
        return tuple(x + (y - x) * t for x, y in zip(a, b))
    if isinstance(a, bool) or isinstance(a, str):
        return b if t >= 0.5 else a
    return a + (b - a) * t


# Edits in story order. Each edit moves ONE control, eased over `frames`.
# "state" is applied first (the result of all earlier edits), then the move.
_edit_base = {"en.0.intensity": 0.0}
MOVES = []


def _move(mid, panel, path, a, b, frames, base, also=None):
    """`also`: {path: (a, b)} moved together with the slider, on the same easing."""
    MOVES.append(dict(id=mid, panel=panel, path=path, a=a, b=b, frames=frames, base=dict(base),
                      also=dict(also or {})))
    base[path] = b
    for k, (_, v) in (also or {}).items():
        base[k] = v


_b = dict(_edit_base)
_move("key", "LIGHTMIX", "lm.Key.strength", 1.0, 0.12, 40, _b)
# Every slider stays inside its soft range (LightMix 0..5): past it Blender rescales the
# slider mid-drag and the bar jumps back.
_move("halo", "LIGHTMIX", "lm.Halo_LED.strength", 1.0, 4.8, 44, _b)
_move("rim", "LIGHTMIX", "lm.Rim.strength", 1.0, 2.6, 40, _b,
      also={"lm.Rim.tint": ((1.0, 1.0, 1.0), (1.0, 0.45, 0.12))})
_move("knob", "ENHANCE", "en.0.intensity", 0.0, 2.0, 44, _b)
_move("warm", "GRADE", "warmth", 0.0, -0.6, 38, _b)
_b.update(bloom_enabled=True, bloom_threshold=1.6, bloom_size=0.6)
_move("bloom", "GLOW", "bloom_strength", 0.0, 0.6, 40, _b)
_b.update(vignette_enabled=True, vignette_amount=0.3, denoise="ACCURATE")
_move("wipe", "LOOKS", "st.compare_pos", 0.06, 0.94, 70, _b)


# Built-in presets shown on top of the finished edit (Apply Preset keeps the LightMix and
# Enhance edits, and replaces the grade and effects).
PRESETS = ["Warm Cinematic", "Bold Contrast", "Dark Moody", "Clean Commercial"]


def state_at(move, i):
    """Settings for step i (0..frames-1) of a move."""
    t = ease(i / max(move["frames"] - 1, 1))
    s = dict(move["base"])
    s[move["path"]] = lerp(move["a"], move["b"], t)
    for k, (a, b) in move.get("also", {}).items():
        s[k] = lerp(a, b, t)
    return s


def apply(scene, values, graph):
    """Push a dict of values into the active Look (and scene state) of Render Finish."""
    st = scene.render_finish
    s = graph.settings(scene)
    for k, v in values.items():
        if k.startswith("st."):
            setattr(st, k[3:], v)
        elif k.startswith("lm."):
            _, g, p = k.split(".")
            setattr(s.lightmix[g], p, v)
        elif k.startswith("en."):
            _, i, p = k.split(".")
            setattr(s.enhance[int(i)], p, v)
        else:
            setattr(s, k, v)


def reset(scene, graph):
    """Back to Render Finish defaults for every value the video touches."""
    s = graph.settings(scene)
    for it in s.lightmix:
        it.strength, it.tint, it.mute, it.solo = 1.0, (1, 1, 1), False, False
    d = dict(exposure=0.0, warmth=0.0, tint=0.0, contrast=1.0, saturation=1.0, highlights=1.0,
             shadows=1.0, lut="NONE", lut_strength=1.0, bloom_enabled=False, bloom_strength=0.3,
             bloom_threshold=1.0, bloom_size=0.5, vignette_enabled=False, vignette_amount=0.35,
             grain_enabled=False, grain_amount=0.04, denoise="OFF")
    for k, v in d.items():
        setattr(s, k, v)
    if len(s.enhance):
        s.enhance[0].intensity = 0.0
