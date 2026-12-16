#!/usr/bin/env python3
"""Music edit and sound effects for the film.
Music: two stretches of assets/music-raw.mp3 joined on a bar line (see "music" in timeline.json), so that the
track's lift lands on the second section and its final chord on the button. Brought to -15.4 LUFS-ish level by RMS.
Effects: a soft whoosh on each section change, a small tick on each list item.
    python3 audio.py   -> out/music.wav, out/sfx.wav      (TL=timeline-en.json python3 audio.py -> out/sfx-en.wav)
"""
import json, os, subprocess
import numpy as np, soundfile as sf
here = os.path.dirname(os.path.abspath(__file__)); os.chdir(here)
TL = json.load(open(os.environ.get('TL', 'timeline.json'))); TAG = TL.get('tag', ''); DUR = TL['duration']; SR = 48000
os.makedirs('out', exist_ok=True)
subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', TL['music']['file'], '-ar', str(SR), '-ac', '2', 'out/music-src.wav'], check=True)
src, _ = sf.read('out/music-src.wav')
M = TL['music']; n = int(DUR * SR); out = np.zeros((n, 2))
def take(offset, f0, f1):                       # film interval [f0, f1) read at music time film+offset
    i0, i1 = int(round(f0 * SR)), int(round(f1 * SR)); j0 = int(round((f0 + offset) * SR))
    seg = src[j0:j0 + (i1 - i0)]; buf = np.zeros((i1 - i0, 2)); buf[:len(seg)] = seg; return i0, buf
X = 0.04; sp = M['splice_at'] - 0.012           # 40 ms equal-power crossfade just ahead of the downbeat
i0, a = take(M['first_offset'], 0, sp + X / 2); k = int(X * SR)
a *= 10 ** (M.get('first_gain_db', 0) / 20)        # the track's intro is quiet: lift it a little
a[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None]; out[i0:i0 + len(a)] += a
i0, b = take(M['second_offset'], sp - X / 2, DUR)
b[:k] *= np.sin(np.linspace(0, np.pi / 2, k))[:, None]; out[i0:i0 + len(b)] += b[:n - i0]
out[:int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))[:, None]
f = int(1.1 * SR); out[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
rms = np.sqrt(np.mean(out[int(9 * SR):int(14 * SR)] ** 2)); out *= 10 ** (-17.0 / 20) / rms
out = np.clip(out, -0.98, 0.98)
sf.write('out/music.wav', out, SR)

rng = np.random.default_rng(7); fx = np.zeros((n, 2))
def place(sig, at, gain=1.0, pan=0.0):
    i = int(round(at * SR)); sig = sig[:max(0, n - i)]
    fx[i:i + len(sig), 0] += sig * gain * (1 - max(0, pan)); fx[i:i + len(sig), 1] += sig * gain * (1 + min(0, pan))
def whoosh(d=0.42):
    m = int(d * SR); t = np.arange(m) / SR; noise = rng.standard_normal(m)
    spec = np.fft.rfft(noise); fr = np.fft.rfftfreq(m, 1 / SR)
    spec *= np.exp(-((np.log2(np.maximum(fr, 1) / 1800)) ** 2) / 1.6); x = np.fft.irfft(spec, m)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2 * (0.4 + 0.6 * t / d)
    x = x / np.max(np.abs(x)) * env; return x
def tick():
    m = int(0.16 * SR); t = np.arange(m) / SR
    return (np.sin(2 * np.pi * 1320 * t) * 0.6 + np.sin(2 * np.pi * 1980 * t) * 0.3) * np.exp(-t * 38)
for w in TL['sfx']['whoosh']: place(whoosh(), w - 0.30, 0.16)
for i, k2 in enumerate(TL['sfx']['tick']): place(tick(), k2, 0.11, pan=-0.2)
sf.write(f'out/sfx{TAG}.wav', np.clip(fx, -0.98, 0.98), SR)
print(f'out/music.wav, out/sfx{TAG}.wav written')
