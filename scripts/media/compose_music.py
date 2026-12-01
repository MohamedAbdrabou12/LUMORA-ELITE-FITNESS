"""Compose an ORIGINAL ~30 s background track (no samples, no third-party audio).

Driving 116 BPM electronic bed in A minor: kick, off-beat hats, sub-bass, and a soft pad
following Am-F-C-G. Fully synthesized here, so there is no licensing question. Swap in a
licensed track later if preferred (docs/VIDEO_PRODUCTION.md).

Usage: python -I scripts/media/compose_music.py <out.wav> [seconds]
"""

import sys
import wave

import numpy as np

SR = 48_000
BPM = 116
BEAT = 60 / BPM


def env(n: int, attack: float, decay: float) -> np.ndarray:
    t = np.arange(n) / SR
    return np.minimum(1, t / max(attack, 1e-4)) * np.exp(-t / decay)


def kick(n: int) -> np.ndarray:
    t = np.arange(n) / SR
    freq = 45 + 110 * np.exp(-t * 28)  # pitch drop
    return np.sin(2 * np.pi * np.cumsum(freq) / SR) * env(n, 0.002, 0.18)


def hat(n: int, rng: np.random.Generator) -> np.ndarray:
    noise = rng.standard_normal(n)
    noise = noise - np.concatenate(([0], noise[:-1]))  # crude high-pass
    return noise * env(n, 0.001, 0.03) * 0.25


def tone(freq: float, n: int, harmonics: tuple[float, ...]) -> np.ndarray:
    t = np.arange(n) / SR
    return sum(a * np.sin(2 * np.pi * freq * (i + 1) * t) for i, a in enumerate(harmonics))


def compose(seconds: float) -> np.ndarray:
    rng = np.random.default_rng(7)
    total = int(seconds * SR)
    mix = np.zeros(total)
    beat_n = int(BEAT * SR)
    chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (261.63, 329.63, 392.0), (196.0, 246.94, 293.66)]
    roots = [55.0, 43.65, 65.41, 49.0]  # A1 F1 C2 G1

    beats = int(seconds / BEAT)
    for b in range(beats):
        start = b * beat_n
        bar, chord_idx = b // 4, (b // 4) % 4
        intro = b < 8  # first two bars: pad + hats only (cinematic opening)
        if not intro:
            n = min(int(0.4 * SR), total - start)
            mix[start:start + n] += 0.9 * kick(n)
            n = min(int(BEAT * SR * 0.9), total - start)
            mix[start:start + n] += 0.35 * tone(roots[chord_idx], n, (1.0, 0.3)) * env(n, 0.005, 0.25)
        off = start + beat_n // 2
        if off < total:
            n = min(int(0.08 * SR), total - off)
            mix[off:off + n] += hat(n, rng)
        if b % 4 == 0:  # pad on each bar
            n = min(4 * beat_n, total - start)
            pad = sum(tone(f, n, (0.6, 0.2, 0.08)) for f in chords[chord_idx]) / 3
            mix[start:start + n] += 0.22 * pad * env(n, 0.6, 2.5)
        del bar

    fade = int(2.0 * SR)  # fade out the last 2 s
    mix[-fade:] *= np.linspace(1, 0, fade)
    mix[: int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))
    mix /= np.max(np.abs(mix)) + 1e-9
    return mix * 0.85


def main(out: str, seconds: float) -> None:
    audio = compose(seconds)
    stereo = np.stack([audio, audio], axis=1)
    pcm = (stereo * 32767).astype(np.int16)
    with wave.open(out, "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(SR)
        wav.writeframes(pcm.tobytes())
    print(f"wrote {out}: {seconds:.1f}s @ {SR} Hz")


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 30.0)
