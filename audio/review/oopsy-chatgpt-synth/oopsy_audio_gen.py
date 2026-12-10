#!/usr/bin/env python3
"""
OOPSY — Original Audio Asset Generator

Dependencies: numpy, standard-library wave.
No samples, downloads, external APIs or third-party recordings.

Generates seven original audio assets in the current directory:
    sfx_peekaboo_reveal.wav   400 ms
    sfx_monster_gulp.wav      220 ms
    sfx_dino_stomp.wav        250 ms
    sfx_wooden_tumble.wav     350 ms
    sfx_belly_giggle.wav      450 ms
    sfx_wheel_tick.wav         45 ms
    music_oopsy_signature.wav   4 s

Format: 44,100 Hz, signed 16-bit PCM, mono.
Peak: approximately -3 dBFS.

All sounds use gentle envelopes and controlled frequency content.
Digital peak levels do not guarantee safe acoustic playback levels.
Use conservative in-app volume, existing rate limits and voice ducking.
The synthesised giggle is a cartoon effect, not a human recording.
"""

import numpy as np
import wave


# ============================================================
# CONFIGURATION
# ============================================================

SR = 44100
TAU = 2.0 * np.pi
PEAK_DBFS = -3.0
TARGET_PEAK = 10.0 ** (PEAK_DBFS / 20.0)

# Deterministic synthesis: identical results on repeated runs.
RNG = np.random.default_rng(20261211)


# ============================================================
# SYNTHESIS UTILITIES
# ============================================================

def timebase(duration):
    return np.arange(int(round(duration * SR)), dtype=np.float64) / SR


def silence(duration):
    return np.zeros(int(round(duration * SR)), dtype=np.float64)


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def envelope(t, attack=0.012, release=0.035, decay=None):
    """Smooth attack, optional exponential decay and smooth release."""
    if len(t) == 0:
        return np.zeros_like(t)

    duration = len(t) / SR

    attack_curve = smoothstep(t / max(attack, 1.0 / SR))
    release_curve = smoothstep(
        (duration - 1.0 / SR - t) / max(release, 1.0 / SR)
    )

    result = attack_curve * release_curve

    if decay is not None:
        result *= np.exp(-t / max(decay, 1.0 / SR))

    return result


def oscillator(t, frequency, phase=0.0):
    """Pure sine oscillator."""
    return np.sin(TAU * frequency * t + phase)


def variable_oscillator(frequencies, phase=0.0):
    """Phase-continuous oscillator with sample-by-sample pitch control."""
    frequencies = np.asarray(frequencies, dtype=np.float64)
    integrated_phase = TAU * np.cumsum(frequencies) / SR
    return np.sin(integrated_phase + phase)


def midi_to_hz(note):
    return 440.0 * 2.0 ** ((note - 69.0) / 12.0)


def filtered_noise(duration, low_hz=180.0, high_hz=1800.0):
    """Generate soft, band-limited noise without external samples."""
    n = int(round(duration * SR))

    if n < 2:
        return np.zeros(n, dtype=np.float64)

    noise = RNG.standard_normal(n)
    spectrum = np.fft.rfft(noise)
    frequencies = np.fft.rfftfreq(n, 1.0 / SR)

    # Smooth frequency roll-offs avoid harsh broadband transients.
    highpass = 1.0 - np.exp(
        -(frequencies / max(low_hz, 1.0)) ** 4
    )
    lowpass = np.exp(
        -(frequencies / max(high_hz, 1.0)) ** 4
    )

    spectrum *= highpass * lowpass
    result = np.fft.irfft(spectrum, n=n)

    peak = np.max(np.abs(result))

    if peak > 1e-12:
        result /= peak

    return result


def mix_at(destination, source, start, gain=1.0):
    """Mix a sound into a buffer without exceeding its boundaries."""
    offset = int(round(start * SR))

    if offset < 0:
        source = source[-offset:]
        offset = 0

    if offset >= len(destination):
        return

    count = min(len(source), len(destination) - offset)

    if count > 0:
        destination[offset:offset + count] += source[:count] * gain


def soft_marimba(frequency, duration):
    """Warm wooden mallet tone with restrained upper partials."""
    t = timebase(duration)

    fundamental = (
        oscillator(t, frequency)
        * np.exp(-t / 0.22)
    )

    partial_2 = (
        0.14
        * oscillator(t, frequency * 2.0)
        * np.exp(-t / 0.065)
    )

    partial_3 = (
        0.055
        * oscillator(t, frequency * 3.01)
        * np.exp(-t / 0.035)
    )

    wood_texture = (
        0.025
        * filtered_noise(duration, 350.0, 1600.0)
        * np.exp(-t / 0.025)
    )

    sound = fundamental + partial_2 + partial_3 + wood_texture

    return sound * envelope(
        t,
        attack=0.010,
        release=min(0.075, duration * 0.30)
    )


def soft_bell(frequency, duration):
    """Rounded, mellow bell without piercing metallic overtones."""
    t = timebase(duration)

    sound = (
        oscillator(t, frequency) * np.exp(-t / 0.27)
        + 0.13
        * oscillator(t, frequency * 2.01)
        * np.exp(-t / 0.11)
        + 0.035
        * oscillator(t, frequency * 2.76)
        * np.exp(-t / 0.055)
    )

    return sound * envelope(
        t,
        attack=0.018,
        release=min(0.090, duration * 0.30)
    )


def soft_felt_piano(frequency, duration):
    """Quiet harmonic accompaniment for the Oopsy signature."""
    t = timebase(duration)

    sound = (
        oscillator(t, frequency)
        + 0.16 * oscillator(t, frequency * 2.0)
        + 0.045 * oscillator(t, frequency * 3.0)
    )

    return sound * envelope(
        t,
        attack=0.025,
        release=min(0.120, duration * 0.35),
        decay=0.38
    )


def finalise(audio, fade_in=0.005, fade_out=0.018):
    """
    Remove DC and excessive sub-bass/high-frequency content.
    Apply smooth boundary fades and normalise to -3 dBFS.
    """
    audio = np.asarray(audio, dtype=np.float64).copy()

    if len(audio) == 0:
        return audio

    audio = np.nan_to_num(
        audio,
        nan=0.0,
        posinf=0.0,
        neginf=0.0
    )

    audio -= np.mean(audio)

    # Padding reduces circular-filter artefacts at clip boundaries.
    pad = int(round(0.050 * SR))
    padded = np.pad(audio, (pad, pad), mode="constant")

    frequencies = np.fft.rfftfreq(len(padded), 1.0 / SR)
    spectrum = np.fft.rfft(padded)

    # Remove sub-bass rumble and soften high-frequency content.
    highpass = 1.0 - np.exp(-(frequencies / 85.0) ** 4)
    lowpass = np.exp(-(frequencies / 4800.0) ** 4)

    spectrum *= highpass * lowpass

    padded = np.fft.irfft(spectrum, n=len(padded))
    audio = padded[pad:pad + len(audio)].copy()

    # Raised-cosine fades with exact zero-valued endpoints.
    fade_in_samples = min(
        int(round(fade_in * SR)),
        len(audio) // 3
    )

    fade_out_samples = min(
        int(round(fade_out * SR)),
        len(audio) // 3
    )

    if fade_in_samples > 1:
        ramp = np.linspace(0.0, np.pi, fade_in_samples)
        audio[:fade_in_samples] *= 0.5 - 0.5 * np.cos(ramp)

    if fade_out_samples > 1:
        ramp = np.linspace(0.0, np.pi, fade_out_samples)
        audio[-fade_out_samples:] *= 0.5 + 0.5 * np.cos(ramp)

    peak = np.max(np.abs(audio))

    if peak > 1e-12:
        audio *= TARGET_PEAK / peak

    audio[0] = 0.0
    audio[-1] = 0.0

    return audio


def write_wav(filename, audio, expected_duration):
    """Write and verify a 44.1 kHz, 16-bit, mono PCM WAV."""
    expected_samples = int(round(expected_duration * SR))

    if len(audio) != expected_samples:
        raise ValueError(
            f"{filename}: expected {expected_samples} samples, "
            f"received {len(audio)}"
        )

    if not np.all(np.isfinite(audio)):
        raise ValueError(f"{filename}: non-finite audio samples")

    if np.max(np.abs(audio)) > 1.0:
        raise ValueError(f"{filename}: clipping detected")

    pcm = np.round(
        np.clip(audio, -1.0, 1.0) * 32767.0
    ).astype("<i2")

    with wave.open(filename, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SR)
        wav.setcomptype("NONE", "not compressed")
        wav.writeframes(pcm.tobytes())

    # Verify the written file, not just the synthesis buffer.
    with wave.open(filename, "rb") as wav:
        assert wav.getnchannels() == 1
        assert wav.getsampwidth() == 2
        assert wav.getframerate() == SR
        assert wav.getnframes() == expected_samples
        assert wav.getcomptype() == "NONE"

        decoded = np.frombuffer(
            wav.readframes(expected_samples),
            dtype="<i2"
        ).astype(np.float64) / 32768.0

    peak = np.max(np.abs(decoded))
    rms = np.sqrt(np.mean(decoded ** 2))

    peak_db = 20.0 * np.log10(max(peak, 1e-12))
    rms_db = 20.0 * np.log10(max(rms, 1e-12))

    assert abs(peak_db - PEAK_DBFS) < 0.1
    assert decoded[0] == 0.0
    assert decoded[-1] == 0.0

    print(
        f"OK  {filename:<30} "
        f"{expected_duration * 1000:7.1f} ms  "
        f"Peak {peak_db:6.2f} dBFS  "
        f"RMS {rms_db:6.2f} dBFS"
    )


# ============================================================
# 01 — PEEKABOO REVEAL
# Duration: 400 ms
# Three ascending notes: C5, E5, A5.
# Soft magical surprise, without a startling transient.
# ============================================================

def make_peekaboo_reveal():
    duration = 0.400
    audio = silence(duration)

    notes = [
        (0.000, 72, 0.180, 0.75),
        (0.085, 76, 0.180, 0.85),
        (0.170, 81, 0.230, 1.00),
    ]

    for start, note, length, gain in notes:
        frequency = midi_to_hz(note)

        tone = (
            0.75 * soft_marimba(frequency, length)
            + 0.25 * soft_bell(frequency, length)
        )

        mix_at(audio, tone, start, gain)

    return finalise(audio, fade_in=0.006, fade_out=0.025)


# ============================================================
# 02 — MONSTER GULP
# Duration: 220 ms
# Rounded descending cartoon swallow with a tiny bubbly finish.
# ============================================================

def make_monster_gulp():
    duration = 0.220
    t = timebase(duration)

    # Smooth downward pitch glide, with a small playful rebound.
    frequency = (
        175.0
        + 240.0 * np.exp(-t / 0.047)
        + 55.0 * np.exp(-((t - 0.115) / 0.025) ** 2)
    )

    body = variable_oscillator(frequency)

    harmonics = (
        0.18 * variable_oscillator(frequency * 2.0)
        + 0.055 * variable_oscillator(frequency * 3.0)
    )

    throat_envelope = (
        0.75 * np.exp(-((t - 0.050) / 0.035) ** 2)
        + 0.35 * np.exp(-((t - 0.125) / 0.030) ** 2)
    )

    bubbly_texture = (
        0.09
        * filtered_noise(duration, 250.0, 1100.0)
        * np.exp(-((t - 0.075) / 0.035) ** 2)
    )

    audio = (
        (body + harmonics) * throat_envelope
        + bubbly_texture
    )

    audio *= envelope(t, attack=0.014, release=0.045)

    # Small rounded finish, like a satisfied cartoon swallow.
    finish_t = timebase(0.065)
    finish_frequency = 330.0 - 100.0 * finish_t / 0.065

    finish = (
        variable_oscillator(finish_frequency)
        * envelope(
            finish_t,
            attack=0.009,
            release=0.025,
            decay=0.030
        )
    )

    mix_at(audio, finish, 0.145, gain=0.16)

    return finalise(audio, fade_in=0.008, fade_out=0.025)


# ============================================================
# 03 — DINO STOMP
# Duration: 250 ms
# Two padded impacts, warm and bouncy rather than heavy.
# ============================================================

def padded_thump(duration, start_hz, end_hz):
    t = timebase(duration)

    frequency = (
        end_hz
        + (start_hz - end_hz) * np.exp(-t / 0.035)
    )

    body = variable_oscillator(frequency)

    upper_body = (
        0.18
        * variable_oscillator(frequency * 2.0)
        * np.exp(-t / 0.040)
    )

    padding = (
        0.13
        * filtered_noise(duration, 180.0, 850.0)
        * np.exp(-t / 0.025)
    )

    sound = body + upper_body + padding

    return sound * envelope(
        t,
        attack=0.012,
        release=0.035,
        decay=0.045
    )


def make_dino_stomp():
    duration = 0.250
    audio = silence(duration)

    first = padded_thump(
        duration=0.155,
        start_hz=245.0,
        end_hz=135.0
    )

    second = padded_thump(
        duration=0.140,
        start_hz=215.0,
        end_hz=125.0
    )

    mix_at(audio, first, 0.000, gain=1.00)
    mix_at(audio, second, 0.105, gain=0.48)

    return finalise(audio, fade_in=0.008, fade_out=0.025)


# ============================================================
# 04 — WOODEN TUMBLE
# Duration: 350 ms
# Three soft wooden block collisions, decreasing in strength.
# ============================================================

def wooden_clack(frequency, duration):
    t = timebase(duration)

    body = (
        oscillator(t, frequency)
        + 0.26
        * oscillator(t, frequency * 1.47)
        * np.exp(-t / 0.020)
        + 0.10
        * oscillator(t, frequency * 2.13)
        * np.exp(-t / 0.012)
    )

    texture = (
        0.15
        * filtered_noise(duration, 400.0, 1800.0)
        * np.exp(-t / 0.015)
    )

    return (body + texture) * envelope(
        t,
        attack=0.007,
        release=0.028,
        decay=0.032
    )


def make_wooden_tumble():
    duration = 0.350
    audio = silence(duration)

    impacts = [
        (0.000, 440.0, 0.135, 1.00),
        (0.105, 515.0, 0.120, 0.70),
        (0.205, 395.0, 0.145, 0.43),
    ]

    for start, frequency, length, gain in impacts:
        mix_at(
            audio,
            wooden_clack(frequency, length),
            start,
            gain
        )

    return finalise(audio, fade_in=0.005, fade_out=0.025)


# ============================================================
# 05 — BELLY GIGGLE
# Duration: 450 ms
# Three rounded, voice-like cartoon giggle syllables.
# Fully synthetic; no human voice samples.
# ============================================================

def giggle_syllable(duration, base_frequency, bend):
    t = timebase(duration)
    progress = t / duration

    frequency = (
        base_frequency
        + bend * np.sin(np.pi * progress)
        - 35.0 * progress
        + 8.0 * np.sin(TAU * 7.0 * t)
    )

    phase = TAU * np.cumsum(frequency) / SR

    # Restrained formant-shaped harmonic synthesis.
    # Creates a soft cartoon vowel rather than a buzzy oscillator.
    sound = np.zeros_like(t)

    formant_1 = 760.0
    formant_2 = 1450.0

    for harmonic in range(1, 9):
        harmonic_frequency = harmonic * frequency

        resonance = (
            0.65 * np.exp(
                -0.5 * ((harmonic_frequency - formant_1) / 270.0) ** 2
            )
            + 0.30 * np.exp(
                -0.5 * ((harmonic_frequency - formant_2) / 360.0) ** 2
            )
            + 0.15
        )

        amplitude = resonance / (harmonic ** 1.25)

        sound += amplitude * np.sin(
            harmonic * phase + harmonic * 0.13
        )

    breath = (
        0.055
        * filtered_noise(duration, 650.0, 2200.0)
    )

    return (sound + breath) * envelope(
        t,
        attack=0.016,
        release=0.030,
        decay=0.120
    )


def make_belly_giggle():
    duration = 0.450
    audio = silence(duration)

    syllables = [
        (0.000, 0.145, 350.0, 85.0, 0.85),
        (0.135, 0.145, 395.0, 95.0, 1.00),
        (0.270, 0.180, 365.0, 70.0, 0.72),
    ]

    for start, length, frequency, bend, gain in syllables:
        sound = giggle_syllable(length, frequency, bend)
        mix_at(audio, sound, start, gain)

    return finalise(audio, fade_in=0.010, fade_out=0.030)


# ============================================================
# 06 — WHEEL TICK
# Duration: 45 ms
# Small, padded wooden mechanical tick.
# Keep existing in-app maximum of six ticks per second.
# ============================================================

def make_wheel_tick():
    duration = 0.045
    t = timebase(duration)

    body = (
        oscillator(t, 680.0)
        + 0.23 * oscillator(t, 1030.0)
        + 0.065 * oscillator(t, 1510.0)
    )

    texture = (
        0.12
        * filtered_noise(duration, 500.0, 2000.0)
    )

    audio = (body + texture) * envelope(
        t,
        attack=0.005,
        release=0.014,
        decay=0.010
    )

    return finalise(audio, fade_in=0.003, fade_out=0.009)


# ============================================================
# 07 — OOPSY SIGNATURE
# Duration: exactly 4 seconds
#
# Original musical motif:
# C5 E5 G5 E5 | A5 G5 D5 | C5
#
# Soft marimba lead, mellow bells and felt-piano accompaniment.
# Designed as a short brand sting, not a continuous music loop.
# ============================================================

def make_oopsy_signature():
    duration = 4.000
    audio = silence(duration)

    melody = [
        # Start, MIDI note, duration, gain
        (0.100, 72, 0.420, 0.83),
        (0.420, 76, 0.420, 0.86),
        (0.740, 79, 0.450, 1.00),
        (1.180, 76, 0.400, 0.75),
        (1.620, 81, 0.480, 0.90),
        (2.020, 79, 0.450, 0.82),
        (2.460, 74, 0.440, 0.72),
        (2.900, 72, 1.050, 0.95),
    ]

    for start, note, length, gain in melody:
        frequency = midi_to_hz(note)

        lead = (
            0.83 * soft_marimba(frequency, length)
            + 0.17 * soft_bell(frequency, length)
        )

        mix_at(audio, lead, start, gain)

    # Sparse, warm accompaniment; no strong bass or drums.
    accompaniment = [
        (0.100, 60, 0.700, 0.18),
        (0.740, 64, 0.650, 0.13),
        (1.620, 65, 0.650, 0.17),
        (2.020, 60, 0.650, 0.12),
        (2.460, 67, 0.600, 0.14),
        (2.900, 60, 1.050, 0.22),
        (2.900, 64, 1.050, 0.12),
        (2.900, 67, 1.050, 0.10),
    ]

    for start, note, length, gain in accompaniment:
        tone = soft_felt_piano(midi_to_hz(note), length)
        mix_at(audio, tone, start, gain)

    # Gentle bell accents establish a recognisable brand colour.
    bell_accents = [
        (0.740, 84, 0.550, 0.075),
        (1.620, 84, 0.500, 0.065),
        (2.900, 79, 0.900, 0.090),
        (3.060, 84, 0.850, 0.060),
    ]

    for start, note, length, gain in bell_accents:
        tone = soft_bell(midi_to_hz(note), length)
        mix_at(audio, tone, start, gain)

    # Very subtle synthetic room reflections.
    # No impulse responses, external recordings or samples.
    dry = audio.copy()

    for delay, gain in [
        (0.055, 0.055),
        (0.095, 0.035),
        (0.145, 0.018),
    ]:
        mix_at(audio, dry, delay, gain)

    return finalise(audio, fade_in=0.020, fade_out=0.100)


# ============================================================
# GENERATE ALL SEVEN FILES
# ============================================================

def main():
    assets = [
        (
            "sfx_peekaboo_reveal.wav",
            make_peekaboo_reveal,
            0.400
        ),
        (
            "sfx_monster_gulp.wav",
            make_monster_gulp,
            0.220
        ),
        (
            "sfx_dino_stomp.wav",
            make_dino_stomp,
            0.250
        ),
        (
            "sfx_wooden_tumble.wav",
            make_wooden_tumble,
            0.350
        ),
        (
            "sfx_belly_giggle.wav",
            make_belly_giggle,
            0.450
        ),
        (
            "sfx_wheel_tick.wav",
            make_wheel_tick,
            0.045
        ),
        (
            "music_oopsy_signature.wav",
            make_oopsy_signature,
            4.000
        ),
    ]

    print("\nOOPSY — Original Audio Generation")
    print("44.1 kHz / 16-bit PCM / Mono / -3 dBFS peak")
    print("-" * 88)

    for filename, generator, duration in assets:
        audio = generator()
        write_wav(filename, audio, duration)

    print("-" * 88)


if __name__ == "__main__":
    main()
