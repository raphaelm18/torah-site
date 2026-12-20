"""Builds content/audio-music/meditation-pad.mp3: an original, slow ambient pad played
quietly under the guided meditations (no melody, no noise layer). Every tone and swell
completes a whole number of cycles in LOOP seconds, so the file loops without a seam.

Run once: python3 scripts/make-meditation-pad.py   (needs numpy and ffmpeg)
"""
import subprocess
import numpy as np

SR = 44100
LOOP = 240  # seconds
t = np.arange(SR * LOOP) / SR

def f(hz):
    return round(hz * LOOP) / LOOP

def swell(period, phase):
    return 0.5 - 0.5 * np.cos(2 * np.pi * t / period + phase)

voices = [  # D major add9: (Hz, level, swell period s, phase, pan)
    (73.42, 0.55, 60, 0.0, 0.0),
    (110.00, 0.40, 48, 1.1, -0.3),
    (146.83, 0.35, 80, 2.3, 0.3),
    (185.00, 0.22, 40, 0.7, -0.5),
    (220.00, 0.22, 60, 3.0, 0.5),
    (329.63, 0.12, 48, 4.2, -0.2),
    (293.66, 0.12, 120, 5.0, 0.2),
]
L = np.zeros_like(t); R = np.zeros_like(t)
for hz, lvl, per, ph, pan in voices:
    tone = np.zeros_like(t)
    for det in (-1, 0, 1):
        fr = f(hz + det * 0.35)
        tone += np.sin(2 * np.pi * fr * t) + 0.25 * np.sin(2 * np.pi * f(fr * 2) * t + 0.5)
    sig = tone * (0.35 + 0.65 * swell(per, ph)) * lvl
    L += sig * np.sqrt((1 - pan) / 2); R += sig * np.sqrt((1 + pan) / 2)
st = np.stack([L, R], 1); st *= 0.5 / np.abs(st).max()
subprocess.run(
    ["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-",
     "-af", "lowpass=f=1800,loudnorm=I=-24:TP=-3",
     "-c:a", "libmp3lame", "-b:a", "128k", "content/audio-music/meditation-pad.mp3"],
    input=(st * 32767).astype("<i2").tobytes(), check=True)
print("wrote content/audio-music/meditation-pad.mp3")
