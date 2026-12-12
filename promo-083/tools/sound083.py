"""Sound for the 0.8.3 promo: a warm, slow pad, soft UI clicks and air on the transitions.
python3 sound083.py out.wav
All synthesis, no samples. 48 kHz stereo.
"""
import sys
import wave

import numpy as np

SR = 48000
FPS = 30
PN, IX, LX = 96, 50, 40   # Presets beat, intro hold, Looks hold (see comp083)
TOTAL = 777 + PN + IX + LX
SC = TOTAL / 777          # stretch for the pad, which was written for the 777-frame cut


def tm(f):
    """Frame in the original 777-frame numbering -> frame in this cut."""
    if f >= 90:
        f += IX
    if f >= 557 + IX:
        f += PN
    if f >= 627 + IX + PN:
        f += LX
    return f
N = int(TOTAL / FPS * SR) + SR
t = np.arange(N) / SR
rng = np.random.default_rng(7)


def env(a, b, attack, release):
    e = np.zeros(N)
    i0, i1 = int(a * SR), int(b * SR)
    n = i1 - i0
    x = np.arange(n) / SR
    e[i0:i1] = np.minimum(1, x / attack) * np.minimum(1, (b - a - x) / release)
    return np.clip(e, 0, 1)


def lp(x, cutoff):
    """One-pole low pass, cutoff may vary over time."""
    a = np.exp(-2 * np.pi * np.broadcast_to(cutoff, x.shape) / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(0, len(x), 256):  # block-wise with per-block coefficient
        ai = a[i]
        blk = x[i:i + 256]
        out = np.empty_like(blk)
        for j, v in enumerate(blk):
            acc = (1 - ai) * v + ai * acc
            out[j] = acc
        y[i:i + 256] = out
    return y


def note(f):
    return 440 * 2 ** ((f - 69) / 12)


L = np.zeros(N)
R = np.zeros(N)

# Pad: D major 9 voicing that opens up, moves to B minor / G for the middle, resolves to D.
chords = [(0.0, 9.6, [50, 57, 62, 64, 69]), (9.6, 14.0, [47, 54, 59, 62, 66]),
          (14.0, 18.6, [43, 50, 55, 59, 64]), (18.6, 22.0, [45, 52, 57, 61, 64]),
          (22.0, 26.5, [50, 57, 62, 66, 69, 74])]
chords = [(a * SC, b * SC, ns) for a, b, ns in chords]
for a, b, ns in chords:
    e = env(max(0, a - 0.4), min(b + 0.6, N / SR), 0.9, 1.1)
    for k, m in enumerate(ns):
        fr = note(m)
        for det, pan in ((-0.07, 0.25), (0.07, 0.75)):
            ph = rng.random() * 6.28
            s = (np.sin(2 * np.pi * fr * (1 + det / 100) * t + ph) * 0.6 +
                 np.sin(2 * np.pi * fr * 2 * (1 + det / 100) * t + ph) * 0.12)
            amp = 0.022 / (1 + 0.25 * k)
            L += s * e * amp * (1 - pan) * 2
            R += s * e * amp * pan * 2
# slow swell of brightness: low-passed noise "air" under the pad
air = rng.standard_normal(N)
air = np.convolve(air, np.ones(40) / 40, mode="same")
L += air * 0.02 * env(0, N / SR - 0.5, 2, 2)
R += np.roll(air, 977) * 0.02 * env(0, N / SR - 0.5, 2, 2)

# Sub on the title and the close
for a, b, m in ((0.7, 3.4, 38), (tm(717) / FPS + 0.2, TOTAL / FPS, 38)):
    e = env(a, b, 0.05, 1.6)
    s = np.sin(2 * np.pi * note(m) * t) * e * 0.10
    L += s
    R += s


def click(at, gain=0.12, pitch=2400):
    i = int(at * SR)
    n = int(0.03 * SR)
    x = np.arange(n) / SR
    s = (np.sin(2 * np.pi * pitch * x) * np.exp(-x * 260) + rng.standard_normal(n) * np.exp(-x * 900) * 0.4) * gain
    L[i:i + n] += s
    R[i:i + n] += s * 0.9


def whoosh(a, dur, gain=0.08):
    i = int(a * SR)
    n = int(dur * SR)
    x = np.linspace(0, 1, n)
    nz = rng.standard_normal(n)
    nz = np.convolve(nz, np.ones(12) / 12, mode="same")
    e = np.sin(np.pi * x) ** 2
    L[i:i + n] += nz * e * gain * (1 - x * 0.6)
    R[i:i + n] += nz * e * gain * (0.4 + x * 0.6)


def slide(a, dur, gain=0.035, fc=1500):
    """Soft continuous slide: band-passed noise whose loudness follows the slider's speed
    (the derivative of the smootherstep easing), brightening a little as it travels."""
    i = int(a * SR)
    n = int(dur * SR)
    nz = rng.standard_normal(n + SR // 4)
    F = np.fft.rfft(nz)
    fr = np.fft.rfftfreq(len(nz), 1 / SR)
    F *= np.exp(-0.5 * ((fr - fc) / 700) ** 2) + 0.35 * np.exp(-0.5 * ((fr - 450) / 250) ** 2)
    nz = np.fft.irfft(F, len(nz))[:n]
    nz /= np.abs(nz).max() + 1e-9
    x = np.linspace(0, 1, n)
    speed = 30 * x ** 2 * (1 - x) ** 2 / 1.875        # 0..1, peak mid-move
    e = np.sqrt(speed) * np.minimum(1, x * n / (0.03 * SR)) * np.minimum(1, (1 - x) * n / (0.06 * SR))
    L[i:i + n] += nz * e * gain
    R[i:i + n] += np.roll(nz, 37) * e * gain * 0.92


# Timeline (frames -> seconds), frames in the original numbering through tm()
s = lambda f: tm(f) / FPS  # noqa: E731
whoosh(s(56), 1.2, 0.06)          # inset to capture card
for f0, frames in ((105, 40), (167, 44), (229, 40), (333, 44), (439, 38), (491, 40), (637, 70)):
    slide(s(f0), frames / FPS)
for f in (90, 291, 421, 557, 627, 717):
    whoosh(s(f) - 0.25, 0.7, 0.05)
whoosh((557 + IX) / FPS - 0.25, 0.7, 0.05)      # into Presets
for k in range(4):                               # Presets: Apply Preset (a button, one soft click)
    click((557 + IX + 12 + 22 * k + 6) / FPS, 0.05, 1600)

mix = np.stack([L, R], 1)
mix = mix[: int(TOTAL / FPS * SR)]
fade = np.ones(len(mix))
fade[-SR:] = np.linspace(1, 0, SR) ** 2
fade[:2400] = np.linspace(0, 1, 2400)
mix *= fade[:, None]
mix /= max(1e-6, np.abs(mix).max()) / 0.7
pcm = (mix * 32767).astype(np.int16)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("wrote", sys.argv[1], len(pcm) / SR, "s")
