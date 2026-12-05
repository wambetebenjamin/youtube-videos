#!/usr/bin/env python3
"""
Fallback offline ambient pad generator for Psalm 23.
Creates a warm C — Am — F — G progression with soft sine pads,
high-pass/low-pass filtered, with gentle swell. 100% offline, no external downloads.
Uses only numpy/scipy which are preinstalled in the imageio-ffmpeg path;
if scipy missing, falls back to raw numpy + ffmpeg filtering.
"""
import numpy as np, pathlib, subprocess, sys
FFMPEG = "/usr/local/lib/python3.11/dist-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2"

# Chord progression: C major, A minor, F major, G major — each 8s = 32s loop
# Frequencies (C4=261.63, E4=329.63, G4=391.99 etc) but use softer pad voicings
chords = [
    [261.63, 329.63, 392.00],  # C
    [220.00, 261.63, 329.63],  # Am (A C E)
    [174.61, 220.00, 261.63],  # F (F A C) lower octave for warmth
    [196.00, 246.94, 293.66],  # G (G B D)
]
sr = 44100
duration_per_chord = 8.0
total = len(chords) * duration_per_chord
samples = int(sr * total)
t = np.linspace(0, total, samples, endpoint=False)

# Build pad
audio = np.zeros(samples)
for i, chord in enumerate(chords):
    start = int(i * duration_per_chord * sr)
    end = int((i+1) * duration_per_chord * sr)
    seg_t = np.linspace(0, duration_per_chord, end-start, endpoint=False)
    # Add slight detune for warmth
    env = 0.5*(1 - np.cos(2*np.pi*seg_t/duration_per_chord))  # hann window swell
    env = env * 0.9 + 0.1
    seg = np.zeros(end-start)
    for f in chord:
        seg += 0.33 * np.sin(2*np.pi*f*seg_t)
        seg += 0.12 * np.sin(2*np.pi*(f*2)*seg_t)  # octave
        seg += 0.08 * np.sin(2*np.pi*(f*0.5)*seg_t)  # sub
    # Add slow tremolo for living pad
    seg *= (1 + 0.06*np.sin(2*np.pi*0.18*seg_t))
    seg *= env
    audio[start:end] += seg

# Normalize
audio = audio / np.max(np.abs(audio)) * 0.7
# Save as wav
import wave, struct, pathlib
pathlib.Path("assets/music").mkdir(parents=True, exist_ok=True)
wav_path = pathlib.Path("assets/music/background.wav")
with wave.open(str(wav_path), "w") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.setnframes(samples)
    # Convert to int16
    ints = (audio * 32767).astype(np.int16)
    w.writeframes(ints.tobytes())
print(f"Wrote {wav_path} {samples/sr}s")

# Convert to mp3 via ffmpeg with filtering for warmth
mp3_path = pathlib.Path("assets/music/background.mp3")
cmd = [FFMPEG, "-y", "-i", str(wav_path), "-af", "lowpass=f=2200,highpass=f=60,volume=0.55,afade=t=in:st=0:d=3,afade=t=out:st=29:d=3", "-c:a", "libmp3lame", "-b:a", "128k", str(mp3_path)]
subprocess.run(cmd, check=True)
print(f"Wrote {mp3_path}")
