#!/usr/bin/env python3
"""Original, fully synthesised sound-effect CANDIDATES for OOPSY (review only, not bundled, not approved).

Everything is generated from maths in this file: sine/noise oscillators, envelopes and simple filters with a fixed
random seed. No samples, no recordings, no third-party audio, no voices, no network, no paid service.
Requires only numpy (already used by the repo's offline tools). Deterministic: same file every run.

  oopsy_fx_egg_tap.wav       a tiny soft eggshell tap with a faint crackle          (spec: single crack, <=0.3 s; 0.16 s)
  oopsy_fx_munch.wav         a baby dinosaur happily munching leaves: 3 soft munches (spec: <=1 s, cute)
  oopsy_fx_polish_squeak.wav shiny polish "squeak-squeak" on a toy car             (spec: <=1 s, cute, short)

Output: mono 44.1 kHz 16-bit PCM WAV, 8 ms edge fades, peak -8 dBFS (the level scripts/ingest_effects.py would set).
Usage: python3 make_fx.py [out_dir]"""
import os
import sys
import wave

import numpy as np

SR = 44100
PEAK_DBFS = -8.0
rng = np.random.default_rng(20261207)


def t(sec):
    return np.arange(int(SR * sec)) / SR


def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc; y[i] = acc
    return y


def bandpass(x, lo, hi):
    """Gentle band-pass: one-pole low-pass at hi minus one-pole low-pass at lo (6 dB/oct skirts, very soft)."""
    return onepole_lp(x, hi) - onepole_lp(x, lo)


def resonator(x, f, q):
    """Two-pole resonant band-pass (biquad, constant 0 dB peak gain)."""
    w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q)
    b0, b2, a0, a1, a2 = al, -al, 1 + al, -2 * np.cos(w), 1 - al
    y = np.zeros_like(x); x1 = x2 = y1 = y2 = 0.0
    for i, v in enumerate(x):
        o = (b0 * v + b2 * x2 - a1 * y1 - a2 * y2) / a0
        x2, x1, y2, y1 = x1, v, y1, o; y[i] = o
    return y


def place(buf, clip, at):
    """Mix a clip in at `at` s with 2 ms in / 10 ms out fades, so no part ever starts or stops abruptly (no clicks)."""
    clip = clip.copy(); a, b = min(len(clip), int(0.002 * SR)), min(len(clip), int(0.010 * SR))
    clip[:a] *= np.linspace(0, 1, a); clip[len(clip) - b:] *= np.linspace(1, 0, b) ** 2
    i = int(at * SR); buf[i:i + len(clip)] += clip[:max(0, len(buf) - i)]


def finish(x):
    x = x - np.mean(x)
    f = int(0.008 * SR); ramp = np.linspace(0, 1, f)
    x[:f] *= ramp; x[-f:] *= ramp[::-1]
    return x / np.max(np.abs(x)) * 10 ** (PEAK_DBFS / 20)


# --- egg tap ------------------------------------------------------------------------------------------------------
def egg_tap():
    out = np.zeros(int(SR * 0.16))
    # the tap: a short hollow "tok" (two damped partials of a thin shell) + a soft click of bright noise
    tt = t(0.06)
    tok = (np.sin(2 * np.pi * 1650 * tt) + 0.45 * np.sin(2 * np.pi * 2730 * tt)) * np.exp(-tt / 0.012)
    click = bandpass(rng.standard_normal(len(tt)), 2500, 6500) * np.exp(-tt / 0.004)
    place(out, 0.8 * tok + 0.3 * click, 0.010)
    # the crack: a few tiny, quieter crackles right after (shell fracturing), each 1-3 ms, decaying
    for k, at in enumerate([0.034, 0.048, 0.057, 0.071, 0.090]):
        n = int(SR * rng.uniform(0.001, 0.003))
        c = bandpass(rng.standard_normal(n + 64), 3000, 8000)[:n] * np.hanning(n)
        place(out, c * 0.45 * 0.72 ** k, at)
    return finish(onepole_lp(out, 6500))      # rounded top end: a soft tap, not a sharp click


# --- munch --------------------------------------------------------------------------------------------------------
def munch():
    out = np.zeros(int(SR * 0.95))
    for k, at in enumerate([0.03, 0.31, 0.58]):
        d = 0.22; tt = t(d)
        # soft cheek "pomf": low thump with a small downward glide (mouth closing), no vowel/formant, no pitch melody
        f0 = 150 - 40 * tt / d
        ph = 2 * np.pi * np.cumsum(f0) / SR
        thump = np.sin(ph) * (1 - np.exp(-tt / 0.006)) * np.exp(-tt / 0.045)
        body = onepole_lp(rng.standard_normal(len(tt)), 500) * np.exp(-tt / 0.05) * 1.6
        # leafy crunch: granular bursts of band-passed noise (crisp lettuce-like leaves), gentle and short
        crunch = np.zeros(len(tt))
        for g in range(int(rng.integers(7, 11))):
            gt = rng.uniform(0.01, 0.13); n = int(SR * rng.uniform(0.004, 0.012))
            gr = bandpass(rng.standard_normal(n + 64), 1800, 5200)[:n] * np.hanning(n) * rng.uniform(0.4, 1.0)
            i = int(gt * SR); crunch[i:i + n] += gr[:len(crunch) - i]
        crunch *= np.exp(-tt / 0.07)
        place(out, (0.9 * thump + 0.35 * body + 0.55 * crunch) * (1.0 - 0.12 * k), at)
    return finish(onepole_lp(out, 7000))


# --- polish squeak ---------------------------------------------------------------------------------------------------
def squeak(d, f_lo, f_hi):
    tt = t(d); x = tt / d
    f = f_lo + (f_hi - f_lo) * np.sin(np.pi / 2 * x) ** 1.3       # rising rub, like a cloth on a shiny surface
    f *= 1 + 0.012 * np.sin(2 * np.pi * 23 * tt)                  # tiny wobble of the rub
    ph = 2 * np.pi * np.cumsum(f) / SR
    stick = 0.75 + 0.25 * np.sin(2 * np.pi * 62 * tt)             # stick-slip friction flutter
    tone = (np.sin(ph) + 0.30 * np.sin(2 * ph) + 0.10 * np.sin(3 * ph)) * stick
    env = np.sin(np.pi * np.clip(x, 0, 1) ** 0.7) ** 2.2 * (1 - np.exp(-tt / 0.01))   # quick swell, soft tail
    rub = bandpass(rng.standard_normal(len(tt)), 1500, 4500) * 0.08
    return (tone + rub) * env


def polish_squeak():
    out = np.zeros(int(SR * 0.62))
    place(out, squeak(0.15, 1250, 1750), 0.02)
    place(out, squeak(0.16, 1400, 1950) * 0.95, 0.25)
    # a faint shine "ting" at the end (very soft, tuned bell partials)
    tt = t(0.14)
    ting = (np.sin(2 * np.pi * 3136 * tt) + 0.4 * np.sin(2 * np.pi * 4699 * tt)) * np.exp(-tt / 0.035) * 0.18
    place(out, ting, 0.43)
    return finish(onepole_lp(out, 10000))


def write(path, x):
    pcm = np.round(np.clip(x, -1, 1) * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    for name, fn in [('oopsy_fx_egg_tap', egg_tap), ('oopsy_fx_munch', munch), ('oopsy_fx_polish_squeak', polish_squeak)]:
        write(os.path.join(out, name + '.wav'), fn()); print('wrote', name + '.wav')
