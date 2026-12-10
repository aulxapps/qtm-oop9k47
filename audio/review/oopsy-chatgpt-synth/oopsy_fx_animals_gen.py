#BEGIN
#!/usr/bin/env python3
# OOPSY Original Audio — Part B: Cartoon Animal Voices
# NumPy + wave only. Fully original formant-based synthesis.
# 44100 Hz, 16-bit PCM, mono, approximately -3 dBFS peak.
# Stylised animal voices, not recordings of real animals.

import numpy as np
import wave

SR = 44100
TAU = 2 * np.pi
PEAK = 10 ** (-3 / 20)
RNG = np.random.default_rng(20261213)

def timebase(d):
    return np.arange(round(d * SR), dtype=np.float64) / SR

def silence(d):
    return np.zeros(round(d * SR), dtype=np.float64)

def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)

def env(t, attack=.025, release=.080, decay=None):
    e = smooth(t / attack)
    e *= smooth((t[-1] - t) / release)
    if decay is not None:
        e *= np.exp(-t / decay)
    return e

def noise(d, lo=180, hi=2200):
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

def voice(f0, formants, breath=.035, rolloff=1.15):
    # Time-varying harmonic source and vocal-tract resonances.
    # Each formant: centre frequency, bandwidth, strength.
    f0 = np.asarray(f0, dtype=np.float64)
    phase = TAU * np.cumsum(f0) / SR
    x = np.zeros_like(f0)
    for h in range(1, 25):
        hf = h * f0
        weight = np.full_like(f0, .12)
        for centre, width, gain in formants:
            weight += gain * np.exp(-.5 * ((hf-centre)/width)**2)
        weight *= np.exp(-(hf / 3900)**4)
        x += weight * np.sin(h * phase + .11*h) / h**rolloff
    x /= max(np.max(np.abs(x)), 1e-12)
    x += breath * noise(len(x)/SR, 250, 2300)
    return x

def finalise(x):
    x = np.asarray(x, dtype=np.float64).copy()
    x -= np.mean(x)
    p = round(.05 * SR)
    y = np.pad(x, (p, p))
    f = np.fft.rfftfreq(len(y), 1 / SR)
    mask = (1 - np.exp(-(f / 85)**4)) * np.exp(-(f / 4200)**4)
    y = np.fft.irfft(np.fft.rfft(y) * mask, n=len(y))
    x = y[p:p+len(x)].copy()
    a = min(round(.008 * SR), len(x)//3)
    b = min(round(.035 * SR), len(x)//3)
    x[:a] *= smooth(np.linspace(0, 1, a))
    x[-b:] *= smooth(np.linspace(1, 0, b))
    x *= PEAK / max(np.max(np.abs(x)), 1e-12)
    x[0] = x[-1] = 0
    return x

# 01 — Friendly cow moo, one rounded call, 1200 ms.
def moo():
    x = silence(1.200)
    t = timebase(1.100)
    u = t / 1.100
    f0 = 145 + 35*np.sin(np.pi*u) - 22*u
    f0 += 3*np.sin(TAU*4.2*t)
    opening = smooth(u/.24)
    formants = [
        (270 + 100*opening, 115, 1.0),
        (850 - 190*opening, 180, .65),
        (1450, 260, .15)
    ]
    v = voice(f0, formants, .035, 1.25)
    v *= .94 + .06*np.sin(TAU*4.2*t)
    v *= env(t, .085, .180)
    mix(x, v, .035)
    return finalise(x)

# 02 — Cheerful pig, two nasal oinks, 800 ms.
def oink():
    x = silence(.800)
    for start, d, base, gain in [
        (.025, .310, 205, 1.0),
        (.410, .330, 225, .88)
    ]:
        t = timebase(d)
        u = t/d
        f0 = base + 105*np.sin(np.pi*u) - 65*u
        f0 += 12*np.sin(TAU*15*t)
        change = smooth((u-.20)/.55)
        formants = [
            (390 - 110*change, 125, .85),
            (850 + 750*change, 230, 1.0),
            (2350, 330, .20)
        ]
        v = voice(f0, formants, .055, 1.05)
        snort = noise(d, 300, 1500)
        snort *= np.exp(-((t-.035)/.025)**2)
        v = .90*v + .12*snort
        v *= .86 + .14*np.sin(TAU*17*t)**2
        v *= env(t, .025, .070)
        mix(x, v, start, gain)
    return finalise(x)

# 03 — Gentle lamb baa, one softly trembling call, 1000 ms.
def baa():
    x = silence(1.000)
    t = timebase(.920)
    u = t/.920
    f0 = 275 + 48*np.sin(np.pi*u) - 40*u
    f0 += 13*np.sin(TAU*7.0*t)
    opening = smooth(u/.18)
    formants = [
        (400 + 330*opening, 175, 1.0),
        (1350 + 180*opening, 240, .70),
        (2450, 360, .13)
    ]
    v = voice(f0, formants, .035, 1.25)
    v *= .84 + .16*np.sin(TAU*7.0*t + .5)
    v *= env(t, .055, .150)
    mix(x, v, .030)
    return finalise(x)

# 04 — Little frog, two rounded ribbits, 800 ms.
def ribbit():
    x = silence(.800)
    for start, d, base, gain in [
        (.025, .335, 155, 1.0),
        (.420, .335, 175, .86)
    ]:
        t = timebase(d)
        u = t/d
        f0 = base + 85*np.exp(-((u-.28)/.20)**2)
        f0 += 14*np.sin(TAU*24*t)
        formants = [
            (380 + 100*np.sin(np.pi*u), 150, 1.0),
            (1050 - 260*u, 220, .55),
            (1850, 350, .10)
        ]
        v = voice(f0, formants, .045, 1.05)
        v *= .66 + .34*np.sin(TAU*24*t)**2
        syllables = (
            .90*np.exp(-((u-.28)/.20)**2)
            + .70*np.exp(-((u-.72)/.16)**2)
        )
        v *= syllables * env(t, .018, .055)
        mix(x, v, start, gain)
    return finalise(x)

# 05 — Happy hen, three gentle clucks, 1000 ms.
def cluck():
    x = silence(1.000)
    for start, d, base, gain in [
        (.035, .225, 480, .90),
        (.330, .225, 530, 1.0),
        (.625, .275, 455, .82)
    ]:
        t = timebase(d)
        f0 = base + 160*np.exp(-t/.030) - 100*t/d
        formants = [
            (850, 240, 1.0),
            (1650, 300, .65),
            (2600, 380, .10)
        ]
        v = voice(f0, formants, .035, 1.35)
        v *= env(t, .012, .060, .080)
        click = noise(d, 650, 2300)
        click *= env(t, .005, .035, .015)
        mix(x, .88*v + .12*click, start, gain)
    return finalise(x)

# 06 — Friendly pony, one gentle descending neigh, 1200 ms.
def neigh():
    x = silence(1.200)
    t = timebase(1.100)
    u = t/1.100
    f0 = 290 + 270*np.exp(-((u-.25)/.24)**2) - 90*u
    f0 += 22*np.sin(TAU*(7*t + 2*t*t))*smooth(u/.20)
    formants = [
        (650 - 210*u, 190, 1.0),
        (1500 - 420*u, 270, .70),
        (2400, 380, .12)
    ]
    v = voice(f0, formants, .040, 1.30)
    flutter = .78 + .22*np.sin(TAU*(8*t+2*t*t))**2
    v *= flutter * env(t, .065, .190)
    mix(x, v, .035)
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
    db = 20*np.log10(np.max(np.abs(y.astype(float)))/32768)
    assert abs(db+3) < .1
    assert y[0] == y[-1] == 0
    print(f"OK {name} | {duration:.3f}s | {db:.2f} dBFS")

if __name__ == "__main__":
    assets = [
        ("oopsy_fx_moo.wav", moo, 1.200),
        ("oopsy_fx_oink.wav", oink, .800),
        ("oopsy_fx_baa.wav", baa, 1.000),
        ("oopsy_fx_ribbit.wav", ribbit, .800),
        ("oopsy_fx_cluck.wav", cluck, 1.000),
        ("oopsy_fx_neigh.wav", neigh, 1.200)
    ]
    for name, generator, duration in assets:
        write_wav(name, generator(), duration)
    print("SUCCESS: All six original animal WAVs generated and verified.")

# Playback: start with gain .15-.22; neigh .12-.18.
# One animal voice at a time; never queue repeated taps.
# Minimum retrigger interval: clip duration plus 200 ms.
# Educational speech takes priority; preserve mute controls.
# No automatic animal calls while the child is idle.
# Digital peak does not guarantee safe acoustic loudness.
# Listening tests remain necessary for animal recognisability,
# perceived softness and actual iPhone/iPad playback levels.
#END