#!/usr/bin/env python3
"""sound.py - synthesize the sound for probe_sphere_light -> sound/mix.wav.

3.0 s stereo, 48 kHz, 16-bit. Needs numpy (scipy optional).
Layers:
  - air whoosh: band-passed noise, pans left -> right with the light, peaks at 1.5 s
  - low pad: two low sines, soft swell
  - ting: small bell at 1.55 s (highlight crosses the sphere)
"""
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SR = 48000
DUR = 3.0
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)


def smooth(u):
    u = np.clip(u, 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def bandpass(x, lo, hi, soft=0.25):
    """Zero-phase FFT band-pass (no scipy needed)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1.0 / SR)
    lo_w, hi_w = lo * (1 - soft), hi * (1 + soft)
    H = np.clip((f - lo_w) / (lo - lo_w + 1e-9), 0, 1) * np.clip((hi_w - f) / (hi_w - hi + 1e-9), 0, 1)
    H = 0.5 - 0.5 * np.cos(np.pi * H)
    return np.fft.irfft(X * H, n=len(x))


def pan(sig, p):
    """Equal-power pan, p in [-1, 1] (scalar or array). p<0 left, p>0 right."""
    ang = (np.clip(p, -1, 1) + 1) * np.pi / 4
    return np.stack([sig * np.cos(ang), sig * np.sin(ang)], axis=1)


# ---- whoosh (pans left -> right, follows the light x(t))
u = t / DUR
env = np.sin(np.pi * np.clip(u, 0, 1)) ** 2.2
noise = rng.standard_normal(N)
whoosh = bandpass(noise, 320, 1500, 0.4)
whoosh /= np.max(np.abs(whoosh))
whoosh = whoosh * env * 0.30
whoosh_st = pan(whoosh, -0.85 + 1.7 * smooth(u))

# subtle low rumble of the move, follows the same envelope
rumble = bandpass(rng.standard_normal(N), 45, 110, 0.3)
rumble /= np.max(np.abs(rumble))
rumble = rumble * env * 0.16
rumble_st = pan(rumble, 0.4 * (-1 + 2 * smooth(u)))

# ---- low pad (E2 + B2), slow swell with soft edges
pad_env = np.sin(np.pi * np.clip(u, 0, 1)) ** 0.7
pad = (0.5 * np.sin(2 * np.pi * 82.41 * t + 0.3)
       + 0.35 * np.sin(2 * np.pi * 123.47 * t + 1.1)
       + 0.12 * np.sin(2 * np.pi * 164.81 * t + 2.0))
pad = pad * pad_env * 0.085
pad_st = np.stack([pad * 0.9, pad * 0.9], axis=1)

# ---- ting at 1.55 s (highlight passes the front of the sphere)
t0 = 1.55
dt = t - t0
on = dt >= 0
ting = np.zeros(N)
for freq, amp, decay in ((1568.0, 1.0, 0.38), (3136.0, 0.35, 0.22), (4327.0, 0.18, 0.14)):
    ting += amp * np.sin(2 * np.pi * freq * dt) * np.exp(-np.clip(dt, 0, None) / decay) * on
attack = np.clip(dt / 0.004, 0, 1)
ting = ting * attack * 0.052
ting_st = np.stack([ting * 0.75, ting * 0.75], axis=1)

mix = whoosh_st + rumble_st + pad_st + ting_st

# master: fade edges, normalize to -1 dBFS
fade = int(0.02 * SR)
mix[:fade] *= np.linspace(0, 1, fade)[:, None]
mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
peak = np.max(np.abs(mix))
mix = mix / peak * 0.891
pcm = np.int16(np.clip(mix, -1, 1) * 32767)

out = HERE / "sound" / "mix.wav"
out.parent.mkdir(parents=True, exist_ok=True)
import wave
with wave.open(str(out), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print(f"sound: {out}  ({DUR:.1f}s, stereo, {SR} Hz, peak before norm {peak:.3f})")
