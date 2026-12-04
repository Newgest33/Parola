#!/usr/bin/env python3
"""Compose and synthesise the film's score and its sound effects with numpy only.

    python3 music.py        → out/music.wav (original Christmas underscore, D major) and out/sfx.wav

The piece is written on the film's grid: ten bars of 3.4 s (timeline.json "bar"). Bars 1–3 are a
solo celesta with a soft piano, the full arrangement (strings, bass, sleigh bells, glockenspiel)
enters on bar 4 when the shop window lights up, bar 8 lands on the logo, bar 10 is the last chord.
Sound-effect times come from timeline.json, so they follow the picture if the timing changes.
"""
import json, pathlib
import numpy as np
import soundfile as sf

here = pathlib.Path(__file__).resolve().parent
TL = json.load(open(here / 'timeline.json'))
SR = 48000
BAR = TL['bar']; BEAT = BAR / 4
DUR = TL['duration'] + 1.5
N = int(DUR * SR)
rng = np.random.default_rng(7)
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
def hz(name): return 440.0 * 2 ** ((NOTE[name[:-1]] + 12 * (int(name[-1]) + 1) - 69) / 12)

def put(buf, x, t0, pan=0.0, gain=1.0):
    i = int(t0 * SR)
    if i >= N: return
    x = x[:N - i] * gain
    buf[i:i + len(x), 0] += x * np.sqrt((1 - pan) / 2)
    buf[i:i + len(x), 1] += x * np.sqrt((1 + pan) / 2)

def env_attack(n, a=0.004):
    e = np.ones(n); k = max(1, int(a * SR)); e[:k] = np.linspace(0, 1, k); return e

def celesta(f, dur=2.6):
    t = np.arange(int(dur * SR)) / SR
    x = (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.95) + 0.32 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.5)
         + 0.10 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / 0.3) + 0.07 * np.sin(2 * np.pi * 4.07 * f * t) * np.exp(-t / 0.22)
         + 0.05 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t / 0.06))
    return x * env_attack(len(t))

def glock(f, dur=2.2):
    t = np.arange(int(dur * SR)) / SR
    x = (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.9) + 0.28 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t / 0.35)
         + 0.16 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t / 0.16) + 0.07 * np.sin(2 * np.pi * 8.93 * f * t) * np.exp(-t / 0.07))
    return x * env_attack(len(t), 0.002)

def piano(f, dur=2.4):
    t = np.arange(int(dur * SR)) / SR; x = np.zeros(len(t))
    for n in range(1, 9):
        fn = n * f * np.sqrt(1 + 0.0004 * n * n)
        if fn > 9000: break
        x += np.sin(2 * np.pi * fn * t + rng.uniform(0, 6.28)) / n ** 1.9 * np.exp(-t * (0.9 + 0.5 * n))
    return x * env_attack(len(t), 0.008)

def strings(f, dur, attack=1.5, release=2.0, voices=6):
    """A small section on one note: detuned band-limited saws, slow bow, gentle vibrato. Returns stereo."""
    n = int((dur + release) * SR); t = np.arange(n) / SR; out = np.zeros((n, 2))
    env = np.ones(n); a = int(attack * SR); r = int(release * SR)
    env[:a] = 0.5 - 0.5 * np.cos(np.pi * np.arange(a) / a); env[-r:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(r) / r)
    nh = int(min(22, 7000 // f))
    for v in range(voices):
        det = 2 ** (rng.uniform(-9, 9) / 1200); vib = 1 + 0.0028 * np.sin(2 * np.pi * rng.uniform(4.6, 5.6) * t + rng.uniform(0, 6.28)) * np.clip((t - 0.6) / 1.2, 0, 1)
        ph = 2 * np.pi * np.cumsum(f * det * vib) / SR + rng.uniform(0, 6.28)
        x = sum(np.sin(k * ph) / k * np.exp(-k * f / 2600) for k in range(1, nh + 1))
        pan = rng.uniform(-0.8, 0.8)
        out[:, 0] += x * np.sqrt((1 - pan) / 2); out[:, 1] += x * np.sqrt((1 + pan) / 2)
    return out * env[:, None] / voices

def bass(f, dur):
    n = int((dur + 0.8) * SR); t = np.arange(n) / SR
    env = np.clip(t / 0.25, 0, 1) * np.clip((dur + 0.8 - t) / 0.8, 0, 1)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) * env

def sleigh(vel=1.0):
    n = int(0.5 * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for hit, g in ((0.0, 1.0), (0.07, 0.6)):
        k = int(hit * SR); tt = t[:n - k]; y = np.zeros(len(tt))
        for _ in range(26):
            y += np.sin(2 * np.pi * rng.uniform(4200, 11500) * tt + rng.uniform(0, 6.28)) * np.exp(-tt / rng.uniform(0.03, 0.13))
        x[k:] += y * g
    return x / 26 * vel

def swell(dur, lo=600, hi=9000):
    """Soft cymbal-like rise: noise whose brightness and level grow, then a short tail."""
    n = int((dur + 0.9) * SR); x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X *= np.exp(-((np.log(np.maximum(f, 1)) - np.log(4500)) ** 2) / 1.1); x = np.fft.irfft(X, n)
    t = np.arange(n) / SR; env = np.where(t < dur, (t / dur) ** 2.4, np.exp(-(t - dur) / 0.35))
    return x / np.abs(x).max() * env

def reverb(buf, decay=1.05, length=3.2, wet=0.3):
    n = int(length * SR); t = np.arange(n) / SR; out = buf.copy()
    for ch in range(2):
        ir = rng.standard_normal(n) * np.exp(-t / decay); IR = np.fft.rfft(ir); f = np.fft.rfftfreq(n, 1 / SR)
        ir = np.fft.irfft(IR * np.exp(-f / 5200), n); ir[:int(0.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum())
        m = len(buf) + n; y = np.fft.irfft(np.fft.rfft(buf[:, ch], m) * np.fft.rfft(ir, m), m)[:len(buf)]
        out[:, ch] = buf[:, ch] * (1 - wet * 0.3) + y * wet
    return out

# ------------------------------------------------------------------ the score (D major)
CH = {'D': ['D3', 'A3', 'D4', 'F#4', 'A4'], 'Bm': ['B2', 'F#3', 'B3', 'D4', 'F#4'], 'G': ['G2', 'D3', 'G3', 'B3', 'D4'],
      'A': ['A2', 'E3', 'A3', 'C#4', 'E4'], 'Em7': ['E3', 'B3', 'D4', 'G4', 'B4'], 'A7': ['A2', 'E3', 'G3', 'C#4', 'E4']}
ROOT = {'D': 'D2', 'Bm': 'B1', 'G': 'G1', 'A': 'A1', 'Em7': 'E2', 'A7': 'A1'}
BARS = [[('D', 4)], [('Bm', 4)], [('G', 2), ('A', 2)], [('D', 4)], [('Bm', 4)], [('G', 4)], [('Em7', 2), ('A7', 2)], [('D', 4)], [('G', 2), ('A', 2)], [('D', 4)]]
MEL = [['F#5', 'A5', 'D6', 'A5'], ['B5', 'A5', 'F#5', 'D5'], ['G5', 'B5', 'C#6', 'E6'], ['F#6', None, 'E6', 'D6'], ['B5', 'D6', 'F#6', 'D6'],
       ['G5', 'B5', 'D6', 'G6'], ['E6', 'D6', 'C#6', 'E6'], ['D6', None, 'F#6', 'A6'], ['B5', 'G5', 'A5', 'C#6'], ['D6', None, None, None]]
music = np.zeros((N, 2))
for b, (chords, mel) in enumerate(zip(BARS, MEL)):
    t0 = b * BAR; full = 3 <= b <= 8; loud = {0: .55, 1: .6, 2: .7, 3: 1, 4: .95, 5: 1, 6: 1, 7: 1.1, 8: .85, 9: .8}[b]
    for k, name in enumerate(mel):                                   # melody: celesta, glockenspiel doubling when full
        if not name: continue
        put(music, celesta(hz(name)), t0 + k * BEAT, pan=-0.15, gain=0.30 * loud)
        if full: put(music, glock(hz(name) * 2), t0 + k * BEAT, pan=0.3, gain=0.075 * loud)
    beat = 0
    for chord, beats in chords:
        tc = t0 + beat * BEAT; tones = [hz(n) for n in CH[chord]]
        if b >= 1:                                                   # felt piano: rising and falling eighth notes
            pat = [0, 2, 3, 4, 3, 2, 3, 2][:beats * 2]
            for e, idx in enumerate(pat):
                if b == 9 and e > 0: break
                put(music, piano(tones[idx]), tc + e * BEAT / 2, pan=0.2, gain=(0.16 if b < 3 else 0.2) * (1.15 if e % 2 == 0 else 0.8))
        g = {1: .10, 2: .16}.get(b, 0.34 * loud) if b >= 1 else 0.0  # strings: a whisper from bar 2, full from bar 4
        if g:
            for f in tones[1:]:
                x = strings(f, beats * BEAT, attack=1.4 if b < 3 or beat == 0 and b in (3, 7) else 0.7, release=1.6 if b < 9 else 3.2)
                i = int(tc * SR); x = x[:N - i]; music[i:i + len(x)] += x * g * 0.5
        if b >= 3: put(music, bass(hz(ROOT[chord]), beats * BEAT), tc, gain=0.2 * loud)
        beat += beats
    if full:                                                         # sleigh bells on 2 and 4 (every beat on the logo bar)
        for k in (range(4) if b == 7 else (1, 3)):
            put(music, sleigh(), t0 + k * BEAT, pan=-0.4 if k % 2 else 0.4, gain=0.11 * loud)
for bar, key in ((3, ['D5', 'F#5', 'A5', 'D6', 'F#6', 'A6', 'D7']), (7, ['A4', 'D5', 'F#5', 'A5', 'D6', 'F#6', 'A6', 'D7'])):
    t0 = bar * BAR                                                   # harp-like run and cymbal rise into bars 4 and 8
    for k, name in enumerate(key):
        put(music, glock(hz(name)), t0 - 0.62 + k * 0.62 / len(key), pan=-0.5 + k / len(key), gain=0.07 + 0.012 * k)
    put(music, swell(1.5), t0 - 1.5, gain=0.10)
for k, name in enumerate(['D6', 'A6', 'F#6', 'D7', 'A6', 'F#7']):         # last sparkles over the final chord
    put(music, glock(hz(name)), 9 * BAR + 0.5 + k * 0.33, pan=0.5 - k * 0.2, gain=0.06 * (1 - k * 0.1))
music = reverb(music)
fade = np.clip((DUR - 0.3 - np.arange(N) / SR) / 2.5, 0, 1)[:, None]
music *= fade; music *= 0.89 / np.abs(music).max()
(here / 'out').mkdir(exist_ok=True)
sf.write(here / 'out' / 'music.wav', music, SR, subtype='PCM_16')

# ------------------------------------------------------------------ sound effects, timed from the picture
sfx = np.zeros((N, 2))
def squeak(dur, strokes):
    """Felt pen on glass: a narrow band of noise, one push per stroke of the drawing."""
    n = int(dur * SR); x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    x = np.fft.irfft(X * (np.exp(-((f - 2600) / 900) ** 2) + 0.4 * np.exp(-((f - 5200) / 1200) ** 2)), n)
    t = np.arange(n) / SR; env = np.zeros(n); seg = dur / strokes
    for s in range(strokes):
        u = (t - s * seg) / (seg * 0.9); env += np.where((u > 0) & (u < 1), np.sin(np.pi * np.clip(u, 0, 1)) ** 0.6, 0)
    return x / np.abs(x).max() * env * (0.75 + 0.25 * np.sin(2 * np.pi * 31 * t))
for d in TL['draw']:
    if d.get('pen'): put(sfx, squeak(d['dur'], d.get('strokes', 5)), d['t'], pan=d.get('pan', 0), gain=0.16)
for k in range(14):                                                  # lights coming on: scattered bell twinkles
    put(sfx, glock(hz(['D6', 'F#6', 'A6', 'D7', 'E7', 'F#7'][k % 6]), 1.2), TL['cues']['bloom'] + 0.05 + k * 0.085 + rng.uniform(0, 0.03), pan=rng.uniform(-0.8, 0.8), gain=0.045)
put(sfx, swell(0.9, 300, 3000), TL['cues']['focus'] - 0.9, gain=0.07)
t = np.arange(int(1.6 * SR)) / SR                                    # logo: soft low thump
put(sfx, np.sin(2 * np.pi * (52 + 30 * np.exp(-t / 0.05)) * t) * np.exp(-t / 0.35), TL['cues']['logo'], gain=0.5)
for k, name in enumerate(['A6', 'D7', 'F#7']): put(sfx, glock(hz(name), 1.4), TL['cues']['cta'] + k * 0.07, pan=0.2 * k, gain=0.06)
sfx = reverb(sfx, decay=0.7, length=2.2, wet=0.22)
sf.write(here / 'out' / 'sfx.wav', np.clip(sfx, -1, 1), SR, subtype='PCM_16')
print(f'out/music.wav and out/sfx.wav: {DUR:.1f} s, bar {BAR} s')
