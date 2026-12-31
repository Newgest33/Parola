#!/usr/bin/env python3
"""Compose and synthesise the film's music with numpy only.

    python3 music.py        -> out/music.wav (original calm underscore, D major)

Four bars of 4.85 s (voice.json "music.bar"), eight slow steps per bar. Bars 2, 3 and 4 start on the
three dissolves of the picture. Plucked strings play a pentatonic line over a soft pad and a low bass
(D, B minor, G then A, back to D); a singing bowl and a rolled chord open the last bar, on the
greeting card, and the piece rings out.
"""
import json, pathlib
import numpy as np
import soundfile as sf

here = pathlib.Path(__file__).resolve().parent
cfg = json.load(open(here / 'voice.json'))
SR = 48000; DUR = cfg['duration']; BAR = cfg['music']['bar']; STEP = BAR / 8
N = int((DUR + 0.5) * SR)
rng = np.random.default_rng(11)
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
def hz(name): return 440.0 * 2 ** ((NOTE[name[:-1]] + 12 * (int(name[-1]) + 1) - 69) / 12)
def at(bar, step=0.0): return bar * BAR + step * STEP

def put(buf, x, t0, pan=0.0, gain=1.0):
    i = int(t0 * SR)
    if i >= N: return
    x = x[:N - i] * gain
    if x.ndim == 2: buf[i:i + len(x)] += x; return
    buf[i:i + len(x), 0] += x * np.sqrt((1 - pan) / 2); buf[i:i + len(x), 1] += x * np.sqrt((1 + pan) / 2)

def pluck(f, dur=4.5):
    """Soft plucked string: partials that die faster the higher they are, a short second strike for a dulcimer colour."""
    t = np.arange(int(dur * SR)) / SR; x = np.zeros(len(t))
    for n in range(1, 14):
        fn = n * f * np.sqrt(1 + 0.0003 * n * n)
        if fn > 7000: break
        x += np.sin(2 * np.pi * fn * t + rng.uniform(0, 6.28)) / n ** 1.25 * np.exp(-t * (0.5 + 0.28 * n))
    k = int(0.004 * SR); x[:k] *= np.linspace(0, 1, k)
    d = int(0.021 * SR); y = x.copy(); y[d:] += 0.35 * x[:-d]
    return y

def pad(f, dur, attack=2.0, release=2.8, voices=5):
    """Warm sustained layer on one note: a few detuned, dark voices with a slow swell. Returns stereo."""
    n = int((dur + release) * SR); t = np.arange(n) / SR; out = np.zeros((n, 2))
    env = np.ones(n); a = int(attack * SR); r = int(release * SR)
    env[:a] = 0.5 - 0.5 * np.cos(np.pi * np.arange(a) / a); env[-r:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(r) / r)
    nh = int(min(12, 6000 // f))
    for v in range(voices):
        ph = 2 * np.pi * f * 2 ** (rng.uniform(-7, 7) / 1200) * t + rng.uniform(0, 6.28)
        x = sum(np.sin(k * ph) / k * np.exp(-k * f / 1800) for k in range(1, nh + 1))
        x *= 1 + 0.12 * np.sin(2 * np.pi * rng.uniform(0.12, 0.3) * t + rng.uniform(0, 6.28))
        pan = rng.uniform(-0.8, 0.8)
        out[:, 0] += x * np.sqrt((1 - pan) / 2); out[:, 1] += x * np.sqrt((1 + pan) / 2)
    return out * env[:, None] / voices

def bass(f, dur):
    n = int((dur + 1.2) * SR); t = np.arange(n) / SR
    env = np.clip(t / 0.5, 0, 1) * np.clip((dur + 1.2 - t) / 1.2, 0, 1)
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) + 0.1 * np.sin(2 * np.pi * 3 * f * t)) * env

def bowl(f, dur=6.0):
    """Singing bowl: a few inharmonic partials, each doubled a fraction of a hertz apart so that it slowly beats."""
    t = np.arange(int(dur * SR)) / SR; x = np.zeros(len(t))
    for r, a, d in ((1, 1.0, 3.0), (2.71, 0.45, 2.0), (5.15, 0.16, 1.1), (8.2, 0.05, 0.6)):
        for det in (-0.45, 0.45):
            x += a * np.sin(2 * np.pi * (f * r + det * np.sqrt(r)) * t + rng.uniform(0, 6.28)) * np.exp(-t / d)
    k = int(0.02 * SR); x[:k] *= np.linspace(0, 1, k) ** 2
    return x / 2

def chime(f, dur=2.5):
    t = np.arange(int(dur * SR)) / SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.9) + 0.25 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t / 0.3)
    k = int(0.003 * SR); x[:k] *= np.linspace(0, 1, k); return x

def swell(dur):
    """Breath of filtered noise that rises, then lets go."""
    n = int((dur + 1.2) * SR); x = rng.standard_normal(n); f = np.fft.rfftfreq(n, 1 / SR)
    x = np.fft.irfft(np.fft.rfft(x) * np.exp(-((np.log(np.maximum(f, 1)) - np.log(2500)) ** 2) / 1.0), n)
    t = np.arange(n) / SR; env = np.where(t < dur, (t / dur) ** 2.2, np.exp(-(t - dur) / 0.45))
    return x / np.abs(x).max() * env

def reverb(buf, decay=1.7, length=4.0, wet=0.36):
    n = int(length * SR); t = np.arange(n) / SR; out = buf.copy()
    for ch in range(2):
        ir = rng.standard_normal(n) * np.exp(-t / decay); f = np.fft.rfftfreq(n, 1 / SR)
        ir = np.fft.irfft(np.fft.rfft(ir) * np.exp(-f / 4200), n); ir[:int(0.015 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum())
        m = len(buf) + n; y = np.fft.irfft(np.fft.rfft(buf[:, ch], m) * np.fft.rfft(ir, m), m)[:len(buf)]
        out[:, ch] = buf[:, ch] * (1 - wet * 0.3) + y * wet
    return out

# ------------------------------------------------------------------ the score (D major)
#          bar, step, steps, bass, pad notes
CHORDS = [(0, 0, 8, 'D2', ['D3', 'A3', 'E4', 'F#4']),
          (1, 0, 8, 'B2', ['F#3', 'B3', 'D4', 'A4']),
          (2, 0, 4, 'G2', ['G3', 'B3', 'D4', 'F#4']),
          (2, 4, 4, 'A2', ['A3', 'D4', 'E4', 'A4']),
          (3, 0, 9, 'D2', ['D3', 'A3', 'D4', 'F#4', 'A4'])]
MEL = [['D4', 'A4', 'E5', 'F#5', None, 'A5', 'F#5', 'E5'],
       ['B3', 'F#4', 'D5', 'F#5', None, 'B5', 'A5', 'F#5'],
       ['G3', 'D4', 'B4', 'D5', 'A3', 'E4', 'A4', 'E5'],
       [None, None, 'E5', 'F#5', 'A5', None, 'D6', None]]
layers = {k: np.zeros((N, 2)) for k in ('pluck', 'pad', 'bass', 'bowl', 'air')}
for b, s, n, root, notes in CHORDS:
    first = (b, s) == (0, 0)
    for f in notes:
        put(layers['pad'], pad(hz(f), n * STEP, attack=1.0 if first else 2.0), at(b, s) - (0 if first else 0.9), gain=0.22)
    put(layers['pad'], pad(hz(notes[-1]) * 2, n * STEP, attack=2.4), at(b, s) - (0 if first else 0.9), gain=0.08)   # a thin octave above, for air
    put(layers['bass'], bass(hz(root), n * STEP), at(b, s), gain=0.14)
for b, mel in enumerate(MEL):
    for s, name in enumerate(mel):
        if name:
            vel = (1.0 if s == 0 else 0.72 + 0.2 * (s % 2 == 0)) * rng.uniform(0.93, 1.05)
            put(layers['pluck'], pluck(hz(name)), at(b, s) + (rng.uniform(-0.006, 0.01) if s else 0), pan=0.45 * (-1) ** s * (s > 0), gain=0.32 * vel)
for k, name in enumerate(['D3', 'A3', 'D4', 'F#4', 'A4', 'D5']):                       # rolled chord that opens the last bar
    put(layers['pluck'], pluck(hz(name), 6.0), at(3) + k * 0.05, pan=-0.5 + 0.2 * k, gain=0.26 + 0.015 * k)
put(layers['bowl'], bowl(hz('A3')), at(3), pan=0.1, gain=0.3)
put(layers['air'], swell(1.4), at(3) - 1.4, gain=0.035)
for s, name in ((4.5, 'F#6'), (5.5, 'A6'), (7.0, 'D6'), (8.0, 'A6')):                   # a few last chimes
    put(layers['air'], chime(hz(name)), at(3, s), pan=rng.uniform(-0.6, 0.6), gain=0.06)
music = reverb(sum(layers.values()))
music *= 0.89 / np.abs(music).max()
(here / 'out').mkdir(exist_ok=True)
sf.write(here / 'out' / 'music.wav', music, SR, subtype='PCM_24')
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
print(f'out/music.wav: {N / SR:.2f} s, bars at ' + ', '.join(f'{at(b):.2f}' for b in range(4)) + ' s;  layers (dB RMS): ' + '  '.join(f'{k} {db(v):.0f}' for k, v in layers.items()))
