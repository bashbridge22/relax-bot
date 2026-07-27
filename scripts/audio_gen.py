"""
audio_gen.py
Procedurally synthesizes ambient/relaxation soundscapes as WAV files.
No samples, no copyrighted material -- everything is generated from noise
and DSP, so there's nothing to trigger a Content ID claim.

Usage:
    from audio_gen import generate
    path = generate("rain", duration_sec=3600, out_path="rain.wav")
"""

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter, sosfilt
import random

SAMPLE_RATE = 44100


# ---------------------------------------------------------------------------
# Low-level noise / filter helpers
# ---------------------------------------------------------------------------

def _white_noise(n_samples):
    return np.random.normal(0, 1, n_samples).astype(np.float64)


def _bandpass(signal, low, high, fs=SAMPLE_RATE, order=4):
    sos = butter(order, [low, high], btype="bandpass", fs=fs, output="sos")
    return sosfilt(sos, signal)


def _lowpass(signal, cutoff, fs=SAMPLE_RATE, order=4):
    sos = butter(order, cutoff, btype="lowpass", fs=fs, output="sos")
    return sosfilt(sos, signal)


def _highpass(signal, cutoff, fs=SAMPLE_RATE, order=4):
    sos = butter(order, cutoff, btype="highpass", fs=fs, output="sos")
    return sosfilt(sos, signal)


def _brown_noise(n_samples):
    """Random walk noise, normalized. Sounds like a deep rumble / ocean base."""
    white = np.random.normal(0, 1, n_samples)
    brown = np.cumsum(white)
    brown -= np.mean(brown)
    brown /= (np.max(np.abs(brown)) + 1e-9)
    return brown


def _pink_noise(n_samples):
    """Approximate pink noise via spectral shaping (1/f)."""
    white = np.random.normal(0, 1, n_samples)
    fft = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n_samples, d=1.0 / SAMPLE_RATE)
    freqs[0] = 1.0
    fft = fft / np.sqrt(freqs)
    pink = np.fft.irfft(fft, n=n_samples)
    pink /= (np.max(np.abs(pink)) + 1e-9)
    return pink


def _normalize(signal, peak=0.9):
    m = np.max(np.abs(signal)) + 1e-9
    return signal / m * peak


def _fade(signal, fade_sec=3.0, fs=SAMPLE_RATE):
    n = int(fade_sec * fs)
    n = min(n, len(signal) // 2)
    fade_in = np.linspace(0, 1, n)
    fade_out = np.linspace(1, 0, n)
    signal[:n] *= fade_in
    signal[-n:] *= fade_out
    return signal


# ---------------------------------------------------------------------------
# Soundscapes
# ---------------------------------------------------------------------------

def make_rain(duration_sec, intensity="medium"):
    """Layered pink/white noise bandpassed to sound like rainfall,
    with a slower-moving 'gust' amplitude envelope so it doesn't sound static."""
    n = int(duration_sec * SAMPLE_RATE)

    base = _pink_noise(n)
    base = _bandpass(base, 1000, 9000)

    fine = _white_noise(n)
    fine = _bandpass(fine, 4000, 12000)
    fine_weight = {"light": 0.15, "medium": 0.3, "heavy": 0.5}.get(intensity, 0.3)

    rumble = _brown_noise(n)
    rumble = _lowpass(rumble, 300)

    # slow amplitude wobble (simulates wind-driven gusts of rain)
    t = np.linspace(0, duration_sec, n)
    gust = 0.85 + 0.15 * np.sin(2 * np.pi * t / 47.0) + 0.05 * np.sin(2 * np.pi * t / 13.0)

    signal = (base * 0.7 + fine * fine_weight + rumble * 0.2) * gust
    signal = _normalize(signal, peak=0.85)
    return _fade(signal)


def make_thunder_clap(duration_sec=4.0):
    """A single thunder clap: sharp low-freq transient + rolling decay rumble."""
    n = int(duration_sec * SAMPLE_RATE)
    t = np.linspace(0, duration_sec, n)

    crack = _white_noise(n) * np.exp(-t * 25)
    crack = _bandpass(crack, 60, 400)

    roll = _brown_noise(n) * np.exp(-t * 0.8)
    roll = _lowpass(roll, 150)
    roll = np.roll(roll, int(0.05 * SAMPLE_RATE))

    signal = crack * 1.2 + roll * 1.5
    return _normalize(signal, peak=0.95)


def make_rain_with_thunder(duration_sec, strike_every=(20, 60)):
    """Rain bed with randomly-timed thunder claps mixed in."""
    signal = make_rain(duration_sec, intensity="medium")
    t = 0.0
    while t < duration_sec - 8:
        t += random.uniform(*strike_every)
        if t >= duration_sec - 8:
            break
        clap = make_thunder_clap(duration_sec=random.uniform(3, 6))
        start = int(t * SAMPLE_RATE)
        end = start + len(clap)
        if end <= len(signal):
            signal[start:end] += clap * random.uniform(0.5, 0.9)
    return _normalize(signal, peak=0.9)


def make_ocean_waves(duration_sec):
    """Brown noise shaped with a slow sinusoidal envelope to simulate wave sets."""
    n = int(duration_sec * SAMPLE_RATE)
    t = np.linspace(0, duration_sec, n)

    base = _brown_noise(n)
    base = _lowpass(base, 1200)

    hiss = _white_noise(n)
    hiss = _bandpass(hiss, 2000, 6000)

    wave_cycle = 0.5 + 0.5 * np.sin(2 * np.pi * t / 9.0) ** 2
    wash = 0.3 + 0.7 * np.clip(np.sin(2 * np.pi * t / 9.0 - 0.6), 0, 1)

    signal = base * 0.8 * wave_cycle + hiss * 0.25 * wash
    return _fade(_normalize(signal, peak=0.85))


def make_fireplace(duration_sec):
    """Brown noise base (fire rumble) + sparse high-frequency crackle pops."""
    n = int(duration_sec * SAMPLE_RATE)
    base = _brown_noise(n)
    base = _lowpass(base, 500)
    base = _normalize(base, peak=0.5)

    signal = base.copy()
    n_crackles = int(duration_sec * random.uniform(2, 5))
    for _ in range(n_crackles):
        pos = random.randint(0, n - 2000)
        pop_len = random.randint(200, 1200)
        pop = _white_noise(pop_len) * np.exp(-np.linspace(0, 12, pop_len))
        pop = _bandpass(pop, 1500, 8000, order=2)
        amp = random.uniform(0.15, 0.45)
        end = min(pos + pop_len, n)
        signal[pos:end] += pop[: end - pos] * amp

    return _fade(_normalize(signal, peak=0.85))


def make_wind(duration_sec):
    n = int(duration_sec * SAMPLE_RATE)
    t = np.linspace(0, duration_sec, n)
    base = _pink_noise(n)
    base = _bandpass(base, 150, 2500)
    sweep = 0.6 + 0.4 * np.sin(2 * np.pi * t / 23.0) + 0.2 * np.sin(2 * np.pi * t / 7.0)
    signal = base * sweep
    return _fade(_normalize(signal, peak=0.8))


def make_brown_noise_bed(duration_sec):
    n = int(duration_sec * SAMPLE_RATE)
    signal = _brown_noise(n)
    signal = _lowpass(signal, 2000)
    return _fade(_normalize(signal, peak=0.8))


GENERATORS = {
    "rain": lambda d: make_rain(d, intensity="medium"),
    "heavy_rain": lambda d: make_rain(d, intensity="heavy"),
    "rain_thunder": make_rain_with_thunder,
    "ocean_waves": make_ocean_waves,
    "fireplace": make_fireplace,
    "wind": make_wind,
    "brown_noise": make_brown_noise_bed,
}


def generate(sound_type, duration_sec, out_path):
    if sound_type not in GENERATORS:
        raise ValueError(f"Unknown sound_type '{sound_type}'. Options: {list(GENERATORS)}")
    signal = GENERATORS[sound_type](duration_sec)
    signal = np.clip(signal, -1.0, 1.0)
    pcm = (signal * 32767).astype(np.int16)
    wavfile.write(out_path, SAMPLE_RATE, pcm)
    return out_path


if __name__ == "__main__":
    # quick smoke test -- generates 8 seconds of each sound
    for name in GENERATORS:
        generate(name, 8, f"/tmp/test_{name}.wav")
        print(f"wrote /tmp/test_{name}.wav")
