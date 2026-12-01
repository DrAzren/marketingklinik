#!/usr/bin/env python3
"""Build audio/soundtrack.wav for the 30 s influenza promo.

Inputs (already generated, not regenerated here):
  audio/vo-raw.mp3     Dr Azren narration, one take, ElevenLabs Eleven v4 (25.3 s)
  audio/music-raw.mp3  instrumental bed, ElevenLabs Music v2.5 via Higgsfield (32 s)

The narration is cut at its natural pauses into five phrases and each phrase is placed on
its scene. The music is levelled and ducked under the voice. Sound effects are synthesised
here from oscillators and noise, so they are original and deterministic.

Run from the influenza-promo folder:  python3 tools/make_audio.py
"""
import json
import subprocess
import wave

import numpy as np

SR = 48000
DUR = 30.0
N = int(SR * DUR)
rng = np.random.default_rng(11)

# Narration phrases: (source start, source end, composition start). Keep in sync with
# the VO cue table in index.html.
VO_SEGMENTS = [
    (0.00, 3.85, 0.70),    # Seorang demam... satu keluarga boleh terkesan.
    (3.95, 9.28, 5.30),    # Influenza bukan sekadar selesema biasa. Ia mudah merebak...
    (9.30, 15.93, 11.30),  # Vaksin influenza ialah salah satu langkah perlindungan...
    (15.95, 21.48, 19.30), # Kini di Klinik Nissa, daripada harga asal RM100... hanya RM85 sahaja!
    (21.52, 25.31, 26.02), # Jaga diri, lindungi keluarga. Hubungi Klinik Nissa hari ini.
]


def decode(path, channels):
    raw = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", str(channels), "-ar", str(SR), "-"],
        capture_output=True, check=True,
    ).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    return x.reshape(-1, channels) if channels > 1 else x


def t_(d):
    return np.arange(int(SR * d)) / SR


def onepole_lp(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def hp(x, cutoff):
    return x - onepole_lp(x, cutoff)


def smooth(x, seconds):
    """Moving average, used for envelopes."""
    n = max(1, int(SR * seconds))
    k = np.ones(n) / n
    return np.convolve(x, k, mode="same")


# ------------------------------------------------------------------ narration
vo_src = decode("audio/vo-raw.mp3", 1)
vo = np.zeros(N)
fade = int(0.012 * SR)
for s0, s1, at in VO_SEGMENTS:
    seg = vo_src[int(s0 * SR): int(s1 * SR)].copy()
    seg[:fade] *= np.linspace(0, 1, fade)
    seg[-fade:] *= np.linspace(1, 0, fade)
    i = int(at * SR)
    seg = seg[: N - i]
    vo[i: i + len(seg)] += seg
vo = hp(vo, 70)
vo *= 0.89 / np.max(np.abs(vo))

# ------------------------------------------------------------------ music
mu = decode("audio/music-raw.mp3", 2)[:N]
if len(mu) < N:
    mu = np.vstack([mu, np.zeros((N - len(mu), 2))])
tt = np.arange(N) / SR
# The track starts very quiet and builds. Lift the opening, hold the climax back a little.
level_db = np.interp(tt, [0, 9, 19, 26, 30], [15.0, 13.0, 8.5, 8.0, 9.5])
# Duck under the voice: follow the narration envelope, about -6 dB while speaking.
env = smooth(np.abs(vo), 0.25)
env = np.clip(env / (0.05 + 1e-9), 0, 1)
env = smooth(env, 0.35)
duck_db = -6.0 * env
gain = 10 ** ((level_db + duck_db) / 20)
gain *= np.clip(tt / 0.4, 0, 1)                       # fade in
gain *= np.clip((DUR - tt) / 1.1, 0, 1) ** 1.5        # fade out to the last frame
mu = mu * gain[:, None]

# ------------------------------------------------------------------ sound effects
L = np.zeros(N)
R = np.zeros(N)


def place(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N or i < 0:
        return
    sig = sig[: N - i] * gain
    L[i: i + len(sig)] += sig * np.sqrt(0.5 * (1 - pan)) * 1.414
    R[i: i + len(sig)] += sig * np.sqrt(0.5 * (1 + pan)) * 1.414


def whoosh(d=0.6, lo=300, hi=3800, up=True):
    t = t_(d)
    n = rng.standard_normal(len(t))
    sweep = np.linspace(lo, hi, len(t)) if up else np.linspace(hi, lo, len(t))
    out = np.empty_like(n)
    acc = 0.0
    for i, v in enumerate(n):
        a = np.exp(-2 * np.pi * sweep[i] / SR)
        acc = (1 - a) * v + a * acc
        out[i] = acc
    return hp(out, 180) * np.sin(np.pi * t / d) ** 2


def sub_hit(d=1.4, f0=95, f1=36, decay=0.5):
    t = t_(d)
    f = f1 + (f0 - f1) * np.exp(-t / 0.07)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / decay)
    thump = onepole_lp(rng.standard_normal(len(t)), 900) * np.exp(-t / 0.04)
    return body + 0.35 * thump


def soft_thud(d=0.3):
    t = t_(d)
    return np.sin(2 * np.pi * np.cumsum(60 + 70 * np.exp(-t / 0.03)) / SR) * np.exp(-t / 0.09)


def shimmer(notes, d=2.2, spread=0.06):
    t = t_(d)
    s = np.zeros_like(t)
    for k, n in enumerate(notes):
        f = 440 * 2 ** ((n - 69) / 12)
        off = k * spread
        tk = np.clip(t - off, 0, None)
        on = t >= off
        s += on * np.sin(2 * np.pi * f * tk) * np.exp(-tk / 0.7) * (0.9 - 0.08 * k)
        s += on * 0.22 * np.sin(2 * np.pi * f * 2.005 * tk) * np.exp(-tk / 0.35)
    return s / len(notes) * np.minimum(t / 0.004, 1)


def riser(d=0.8):
    t = t_(d)
    air = hp(rng.standard_normal(len(t)), 2500) * (t / d) ** 2.5
    tone = np.sin(2 * np.pi * np.cumsum(np.linspace(220, 880, len(t))) / SR) * (t / d) ** 2
    return 0.5 * air + 0.25 * tone


def swish(d=0.22):
    return whoosh(d, 1500, 7000, up=True)


# Scene 1: soft title hits
place(soft_thud(), 0.84, 0.30)
place(soft_thud(), 2.34, 0.34)
# Shot changes
place(whoosh(0.55), 4.72, 0.16, -0.2)
place(soft_thud(), 5.38, 0.28)
place(whoosh(0.5, up=False), 7.74, 0.13, 0.2)
# Mood change into the solution
place(whoosh(0.7, 400, 5200), 10.55, 0.20)
place(shimmer([74, 78, 81], 1.8), 10.95, 0.10)
place(whoosh(0.45), 13.0, 0.11, 0.25)
# Protection graphic
place(whoosh(0.6, 300, 4500), 15.15, 0.18)
place(shimmer([69, 74, 78, 81], 2.0), 15.62, 0.11)
place(shimmer([81, 86], 1.2), 16.45, 0.07, 0.3)
place(soft_thud(), 17.0, 0.22)
# Price reveal
place(riser(0.5), 18.55, 0.16)
place(sub_hit(1.0, 80, 40, 0.3), 19.05, 0.30)
place(whoosh(0.6, 400, 5000), 18.8, 0.2)
place(soft_thud(), 21.2, 0.34)
place(swish(), 22.18, 0.22, 0.3)
place(riser(0.62), 22.32, 0.30)
place(sub_hit(), 22.95, 0.62)
place(shimmer([74, 78, 81, 86, 90], 2.6, 0.05), 22.97, 0.22)
place(soft_thud(), 24.24, 0.30)
place(shimmer([86, 90], 1.0), 24.26, 0.08, -0.3)
# Closing
place(whoosh(0.6, 400, 5000), 25.6, 0.18)
place(sub_hit(1.2, 70, 38, 0.4), 26.02, 0.32)
place(shimmer([62, 69, 74, 78, 81], 3.0, 0.07), 26.1, 0.16)
place(soft_thud(), 28.16, 0.2)

sfx = np.stack([L, R], axis=1)

# ------------------------------------------------------------------ mix
mix = mu + sfx + vo[:, None] * 1.0
mix = np.tanh(mix * 0.95) / 0.95  # gentle safety saturation, well below clipping in practice
pre = "audio/.premaster.wav"
with wave.open(pre, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(3)
    w.setframerate(SR)
    q = np.clip(mix, -1, 1)
    i32 = (q * (2 ** 23 - 1)).astype(np.int32)
    b = i32.astype("<i4").tobytes()
    w.writeframes(b"".join(b[i: i + 3] for i in range(0, len(b), 4)))

# Two-pass EBU R128 loudness: -14 LUFS integrated, -1.5 dBTP, applied as a static gain.
TARGET = "I=-14:TP=-1.5:LRA=11"
p = subprocess.run(
    ["ffmpeg", "-hide_banner", "-i", pre, "-af", f"loudnorm={TARGET}:print_format=json", "-f", "null", "-"],
    capture_output=True, text=True,
)
m = json.loads(p.stderr[p.stderr.rindex("{"):])
af = (
    f"loudnorm={TARGET}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
    f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
)
subprocess.run(
    ["ffmpeg", "-y", "-loglevel", "error", "-i", pre, "-af", af, "-ar", str(SR), "-c:a", "pcm_s16le", "audio/soundtrack.wav"],
    check=True,
)
subprocess.run(["rm", "-f", pre])
print("measured before mastering:", m["input_i"], "LUFS,", m["input_tp"], "dBTP")
print("wrote audio/soundtrack.wav")
