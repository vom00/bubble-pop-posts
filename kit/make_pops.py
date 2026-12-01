"""Synthesize an original bubble-wrap popping track (no samples, no licensing).

Dense, irregular pops of different sizes so a pop lands near whatever moment a viewer pauses.
Usage: python3 make_pops.py OUT.wav [seconds] [seed]
"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 44100


def pop(rng, size):
    """One pop: a sharp filtered click, a short air hiss and a small body thump."""
    n = int(SR * (0.035 + 0.05 * size))
    t = np.arange(n) / SR
    click = rng.standard_normal(n) * np.exp(-t / (0.0025 + 0.004 * size))
    lo, hi = 900 + 1500 * rng.random(), 7000 + 4000 * rng.random()
    click = sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), click)
    hiss = rng.standard_normal(n) * np.exp(-t / (0.012 + 0.02 * size)) * 0.25
    hiss = sosfilt(butter(2, 3000, btype="high", fs=SR, output="sos"), hiss)
    f = 140 + 160 * rng.random()
    thump = np.sin(2 * np.pi * f * t) * np.exp(-t / (0.01 + 0.02 * size)) * (0.6 * size)
    out = click + hiss + thump
    return out / (np.abs(out).max() + 1e-9) * (0.25 + 0.75 * size)


def main():
    path = sys.argv[1]
    seconds = float(sys.argv[2]) if len(sys.argv) > 2 else 10
    rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else None)
    track = np.zeros(int(SR * seconds) + SR)
    # Faint crinkle bed underneath so it never goes fully silent.
    bed = sosfilt(butter(2, [2000, 9000], btype="band", fs=SR, output="sos"),
                  rng.standard_normal(track.size)) * 0.012
    track += bed
    t = 0.15
    while t < seconds:
        size = rng.choice([0.2, 0.4, 0.6, 1.0], p=[0.35, 0.35, 0.2, 0.1])
        p = pop(rng, size)
        i = int(t * SR)
        track[i:i + p.size] += p[: track.size - i]
        if rng.random() < 0.15:  # quick double pop
            t += 0.04 + 0.05 * rng.random()
        else:
            t += rng.uniform(0.07, 0.45)
    track = track[: int(SR * seconds)]
    fade = int(SR * 0.05)
    track[-fade:] *= np.linspace(1, 0, fade)
    track = track / np.abs(track).max() * 0.89
    wavfile.write(path, SR, (track * 32767).astype(np.int16))
    print(path)


if __name__ == "__main__":
    main()
