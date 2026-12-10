#!/usr/bin/env python3
# OOPSY Original Audio — Part A
# NumPy + wave only. No samples, downloads or external APIs.
# 44100 Hz, 16-bit PCM, mono, approximately -3 dBFS peak.

import numpy as np
import wave

SR = 44100
TAU = 2 * np.pi
PEAK = 10 ** (-3 / 20)
RNG = np.random.default_rng(20261212)

def timebase(d):
    return np.arange(round(d * SR), dtype=np.float64) / SR

def silence(d):
    return np.zeros(round(d * SR), dtype=np.float64)

def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)

def env(t, attack=.012, release=.035, decay=None):
    e = smooth(t / attack)
    e *= smooth((t[-1] - t) / release)
    if decay is not None:
        e *= np.exp(-t / decay)
    return e

def osc(t, f):
    return np.sin(TAU * f * t)

def sweep(f):
    return np.sin(TAU * np.cumsum(f) / SR)

def noise(d, lo=200, hi=1800):
    n = round(d * SR)
    x = RNG.standard_normal(n)
    f = np.fft.rfftfreq(n, 1 / SR)
    mask = (1 - np.exp(-(f / lo)**4)) * np.exp(-(f / hi)**4)
    x = np.fft.irfft(np.fft.rfft(x) * mask, n=n)
    return x / max(np.max(np.abs(x)), 1e-12)

def mix(dst, src, start, gain=1):
    i = round(start * SR)
    n = min(len(src), len(dst) - i)
    if n > 0:
        dst[i:i+n] += gain * src[:n]

def bell(f, d):
    t = timebase(d)
    x = osc(t, f) * np.exp(-t / .19)
    x += .12 * osc(t, f * 2.01) * np.exp(-t / .075)
    x += .025 * osc(t, f * 2.76) * np.exp(-t / .035)
    return x * env(t, .015, .055)

def finalise(x):
    x = np.asarray(x, dtype=np.float64).copy()
    x -= np.mean(x)
    p = round(.05 * SR)
    y = np.pad(x, (p, p))
    f = np.fft.rfftfreq(len(y), 1 / SR)
    mask = (1 - np.exp(-(f / 85)**4)) * np.exp(-(f / 4200)**4)
    y = np.fft.irfft(np.fft.rfft(y) * mask, n=len(y))
    x = y[p:p+len(x)].copy()
    a = min(round(.006 * SR), len(x)//3)
    b = min(round(.025 * SR), len(x)//3)
    x[:a] *= smooth(np.linspace(0, 1, a))
    x[-b:] *= smooth(np.linspace(1, 0, b))
    x *= PEAK / max(np.max(np.abs(x)), 1e-12)
    x[0] = x[-1] = 0
    return x

# 01 — Egg tap: one delicate shell tap-crack, 300 ms.
def egg_tap():
    d = .300
    x = silence(d)
    t = timebase(.155)
    tap = osc(t, 720) * np.exp(-t / .032)
    tap += .19 * osc(t, 1130) * np.exp(-t / .019)
    tap += .07 * osc(t, 1690) * np.exp(-t / .012)
    tap *= env(t, .007, .030)
    mix(x, tap, .012, .85)
    t = timebase(.095)
    crack = noise(.095, 650, 2700)
    crack *= env(t, .006, .025, .018)
    mix(x, crack, .026, .24)
    return finalise(x)

# 02 — Treasure chest: soft wooden creak and magic, 1200 ms.
def treasure_chest():
    d = 1.200
    x = silence(d)
    t = timebase(.680)
    u = t / .680
    f = 190 + 115 * np.sin(np.pi * u)
    f += 18 * np.sin(TAU * 5.5 * t)
    creak = sweep(f) + .24 * sweep(f * 2.03)
    creak += .07 * sweep(f * 3.07)
    creak *= .65 + .35 * np.sin(TAU * 8 * t)**2
    creak += .12 * noise(.680, 240, 1250)
    creak *= env(t, .055, .140)
    mix(x, creak, .025, .48)
    t = timebase(.110)
    latch = (osc(t, 420) + .18 * osc(t, 780))
    latch *= env(t, .008, .035, .028)
    mix(x, latch, .015, .35)
    for start, f, length, gain in [
        (.570, 523.25, .310, .55),
        (.710, 659.25, .340, .65),
        (.850, 783.99, .350, .75)
    ]:
        mix(x, bell(f, length), start, gain)
    return finalise(x)

# 03 — Heartbeat: two steady toy-stethoscope beats, 1000 ms.
# Each beat has a gentle lub-dub pair; 120 BPM.
def heartbeat():
    x = silence(1.000)
    for start in [.045, .545]:
        for offset, gain, f0, f1 in [
            (0, 1.0, 155, 105),
            (.125, .55, 185, 125)
        ]:
            t = timebase(.160)
            f = f1 + (f0 - f1) * np.exp(-t / .030)
            pulse = sweep(f) + .16 * sweep(f * 2)
            pulse += .055 * noise(.160, 120, 550)
            pulse *= env(t, .020, .050, .052)
            mix(x, pulse, start + offset, gain)
    return finalise(x)

# 04 — Munch: three happy leafy dinosaur bites, 800 ms.
def munch():
    x = silence(.800)
    for start, d, gain, f0 in [
        (.015, .220, .90, 245),
        (.245, .220, 1.0, 275),
        (.475, .250, .78, 225)
    ]:
        t = timebase(d)
        f = f0 + 65 * np.sin(np.pi * t / d)
        f -= 45 * t / d
        chew = sweep(f) + .14 * sweep(f * 2)
        chew *= env(t, .025, .045, .095)
        leaf = noise(d, 420, 2100)
        leaf *= env(t, .009, .045, .055)
        leaf *= .55 + .45 * np.sin(TAU * 19 * t)**2
        mix(x, .65 * chew + .25 * leaf, start, gain)
    return finalise(x)

# 05 — Polish squeak: two cute rubbing squeaks, 600 ms.
def polish_squeak():
    x = silence(.600)
    for start, d, base, gain in [
        (.020, .245, 410, .90),
        (.315, .245, 465, 1.0)
    ]:
        t = timebase(d)
        u = t / d
        f = base + 230 * np.sin(np.pi * u)
        f += 14 * np.sin(TAU * 11 * t)
        squeak = sweep(f) + .11 * sweep(f * 2)
        squeak += .025 * sweep(f * 3)
        squeak += .09 * noise(d, 500, 1900)
        squeak *= env(t, .025, .055)
        squeak *= .80 + .20 * np.sin(TAU * 9 * t)**2
        mix(x, squeak, start, gain)
    return finalise(x)

def write_wav(name, x, duration):
    assert len(x) == round(duration * SR)
    assert np.all(np.isfinite(x))
    assert np.max(np.abs(x)) < 1
    pcm = np.rint(x * 32767).astype("<i2")
    with wave.open(name, "wb") as w:
        w.setparams((1, 2, SR, 0, "NONE", "not compressed"))
        w.writeframes(pcm.tobytes())
    with wave.open(name, "rb") as w:
        assert w.getnchannels() == 1
        assert w.getsampwidth() == 2
        assert w.getframerate() == SR
        assert w.getnframes() == round(duration * SR)
        y = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
    db = 20 * np.log10(np.max(np.abs(y.astype(float))) / 32768)
    assert abs(db + 3) < .1
    assert y[0] == y[-1] == 0
    print(f"OK {name} | {duration:.3f}s | {db:.2f} dBFS")

if __name__ == "__main__":
    assets = [
        ("oopsy_fx_egg_tap.wav", egg_tap, .300),
        ("oopsy_fx_treasure_chest.wav", treasure_chest, 1.200),
        ("oopsy_fx_heartbeat.wav", heartbeat, 1.000),
        ("oopsy_fx_munch.wav", munch, .800),
        ("oopsy_fx_polish_squeak.wav", polish_squeak, .600)
    ]
    for name, generator, duration in assets:
        write_wav(name, generator(), duration)
    print("SUCCESS: All five original WAV files generated and verified.")

# Playback: conservative gain .15-.25; heartbeat .10-.15.
# Preserve existing voice ducking and global sound rate limits.
# Egg: one trigger per tap-crack event, minimum 300 ms.
# Chest: once per opening, no overlapping copies.
# Heartbeat: only during stethoscope interaction, no overlap.
# Munch: once per feeding event, minimum 800 ms.
# Polish: minimum 600 ms between triggers, no queued repeats.
# Digital peak is not an acoustic safety guarantee.
# Verify perceived loudness on actual devices before release.
