"""Writes footstep.wav beside this file: python make_footstep.py (needs NumPy).

The same run gives the same sound: a short, soft thump, 16-bit mono at 22.05 kHz. A low tone that falls in pitch is the
body, and a little filtered noise the paw's touch on the ground.
"""

import wave
from pathlib import Path

import numpy as np

RATE = 22050
SECONDS = 0.16
PEAK = 0.5

t = np.arange(round(RATE * SECONDS)) / RATE
pitch = 55.0 + 60.0 * np.exp(-t / 0.02)
body = np.sin(2.0 * np.pi * np.cumsum(pitch) / RATE) * np.exp(-t / 0.035)
noise = np.random.default_rng(1).standard_normal(t.size)
touch = np.convolve(noise, np.hanning(24) / np.hanning(24).sum(), mode="same") * np.exp(-t / 0.012)
# A few milliseconds in and out, so it neither clicks as it starts nor as it ends
edges = np.minimum(1.0, np.minimum(t / 0.003, (SECONDS - t) / 0.02))
sound = (body + 1.5 * touch) * edges
samples = np.round(sound / np.abs(sound).max() * PEAK * 32767.0).astype("<i2")

with wave.open(str(Path(__file__).resolve().parent / "footstep.wav"), "wb") as file:
    file.setnchannels(1)
    file.setsampwidth(2)
    file.setframerate(RATE)
    file.writeframes(samples.tobytes())
