#!/usr/bin/env python3
"""Original ambient pad + bell chimes for Astral Age pilot (60 s, stereo WAV).
All tones synthesised here; no samples, no borrowed music."""
import numpy as np
import wave
import struct

SR = 44100
DUR = 60.0
t = np.arange(int(SR * DUR)) / SR

# --- pad: slow-breathing Am9 chord -------------------------------------
freqs = [110.00, 164.81, 220.00, 277.18, 329.63]  # A2 E3 A3 C#4 E4
amps = [0.16, 0.12, 0.10, 0.07, 0.05]
pad = np.zeros_like(t)
for f, a in zip(freqs, amps):
    lfo = 0.75 + 0.25 * np.sin(2 * np.pi * (1 / 23.0) * t + f)
    pad += a * lfo * np.sin(2 * np.pi * f * t)
# slow global swell in/out
env = np.minimum(1.0, t / 4.0) * np.minimum(1.0, (DUR - t) / 4.0)
pad *= env

# --- shimmer: very high soft sine with slow tremolo ---------------------
shimmer = 0.02 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t)) * np.sin(2 * np.pi * 1760.0 * t)
pad += shimmer * env

# --- bell chimes at each shot boundary ----------------------------------
bells = np.zeros_like(t)
for k in range(8):
    t0 = k * 7.5
    idx = t >= t0
    dt = t - t0
    tone = (np.sin(2 * np.pi * 880.0 * dt) * 0.5
            + np.sin(2 * np.pi * 1318.5 * dt) * 0.25
            + np.sin(2 * np.pi * 1760.0 * dt) * 0.12)
    decay = np.exp(-dt * 1.1)
    bells[idx] += tone[idx] * decay[idx] * 0.10
pad += bells

# stereo: slight detune chorus on right channel
right = pad * 0.97 + 0.03 * np.sin(2 * np.pi * 110.7 * t) * env
stereo = np.stack([pad, right], axis=1)
stereo = np.clip(stereo, -0.9, 0.9)
pcm = (stereo * 32767).astype(np.int16)
with wave.open("audio.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("audio.wav", pcm.shape, pcm.dtype)
