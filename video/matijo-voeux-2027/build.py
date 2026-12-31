#!/usr/bin/env python3
"""Lay the French voice-over and a music bed on the supplied silent video without touching the picture.
    python3 voice.py      -> assets/voice-fr.wav (and the cut points in voice.json)
    python3 build.py      -> matijo-voeux-2027-fr.mp4 (voice and music) and matijo-voeux-2027-musique.mp4 (music only)
The phrases are cut out of the voice file and placed where voice.json says. The video stream is copied as is.
The music is sped up by 0.3 % so that each scene lasts exactly two bars, joined once on a bar line so that its
final chord lands right after the voice, dips under the voice, and the mix ends at -16 LUFS.
"""
import json, os, re, subprocess
import numpy as np, soundfile as sf
here = os.path.dirname(os.path.abspath(__file__)); os.chdir(here)
cfg = json.load(open('voice.json')); DUR = cfg['duration']; SR = 48000; mu = cfg['music']
os.makedirs('out', exist_ok=True)
def run(*a): subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', *a], check=True)
def loud(path):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(json.loads(re.search(r'\{[^{}]*\}\s*$', e).group(0))['input_i'])

# 1. cut each phrase out of the voice file and place it on a track as long as the film
run('-i', cfg['voice']['file'], '-ar', str(SR), '-ac', '1', 'out/take.wav'); take, _ = sf.read('out/take.wav')
track = np.zeros(int(DUR * SR))
for p in cfg['phrases']:
    a, b = p['seg']; x = take[int(a * SR):int(b * SR)].copy(); lead = p['speech_from'] - a
    f = int(0.01 * SR); x[:f] *= np.linspace(0, 1, f); x[-2 * f:] *= np.linspace(1, 0, 2 * f)
    i = int(round((p['at'] - lead) * SR)); track[i:i + len(x)] += x[:len(track) - i]
    print(f"  {p['at']:5.2f} -> {p['at'] + p['speech']:5.2f} s  {p['text']}")
sf.write('out/voice.wav', track, SR)

# 2. music: slight speed change; the track from its intro up to a bar line, then its last two beats and final chord,
#    joined with a 40 ms equal-power crossfade just ahead of the beat
sp = mu['speed']
run('-i', mu['file'], '-af', f'aresample={SR},asetrate={SR * sp:.3f},aresample={SR}', '-ac', '2', 'out/music-src.wav')
src, _ = sf.read('out/music-src.wav'); n = int(DUR * SR); bed = np.zeros((n, 2))
def stretch(offset, f0, f1):                    # film interval [f0, f1) read at music time film + offset
    i0, i1 = int(round(f0 * SR)), int(round(f1 * SR)); j0 = int(round((f0 + offset) * SR))
    seg = src[j0:j0 + (i1 - i0)]; buf = np.zeros((i1 - i0, 2)); buf[:len(seg)] = seg; return i0, buf
X = 0.04; cut = mu['splice_at'] - 0.012; k = int(X * SR)
i0, a = stretch(mu['entry'] / sp - mu['entry_at'], 0, cut + X / 2)
a[:int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))[:, None]
e0, e1 = int((mu['entry_at'] - 0.06) * SR), int((mu['entry_at'] - 0.01) * SR); g = 10 ** (mu['intro_gain_db'] / 20)   # lift the quiet intro
a[:e0] *= g; a[e0:e1] *= np.linspace(g, 1, e1 - e0)[:, None]
a[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None]; bed[i0:i0 + len(a)] += a
i0, b = stretch(mu['resume_from'] / sp - mu['splice_at'], cut - X / 2, DUR)
b[:k] *= np.sin(np.linspace(0, np.pi / 2, k))[:, None]; b[-int(0.1 * SR):] *= np.linspace(1, 0, int(0.1 * SR))[:, None]
bed[i0:i0 + len(b)] += b[:n - i0]; sf.write('out/music-cut.wav', bed, SR, subtype='FLOAT')
mg = -18.0 - loud('out/music-cut.wav') + mu['gain_db']

# 3. voice to a fixed loudness, music dipping under it, mix to -16 LUFS, picture copied
vn = -23.5 - loud('out/voice.wav')
run('-i', 'out/voice.wav', '-af', f'volume={vn:.2f}dB,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=1', 'out/voice-proc.wav')
vg = -17.5 - loud('out/voice-proc.wav')
ST = 'aformat=sample_rates=48000:channel_layouts=stereo'
run('-i', 'out/voice-proc.wav', '-i', 'out/music-cut.wav', '-filter_complex',
    f"[0]{ST},volume={vg:.2f}dB,asplit=3[v1][v2][v3];[1:a]{ST},volume={mg:.2f}dB[m];"
    f"[m][v2]sidechaincompress=threshold={mu['duck_threshold']}:ratio={mu['duck_ratio']}:attack=40:release=600:makeup=1,asplit=2[md][bed];[md][v1]amix=inputs=2:normalize=0[a]",
    '-map', '[a]', '-ar', str(SR), 'out/mix.wav', '-map', '[bed]', 'out/stem-bed.wav', '-map', '[v3]', 'out/stem-voice.wav')
gain = -16.0 - loud('out/mix.wav'); out = cfg['output']
run('-i', cfg['source'], '-i', 'out/mix.wav', '-filter_complex', f'[1]volume={gain:.2f}dB,alimiter=limit=0.84:attack=5:release=50:level=disabled[a]',
    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', str(SR), '-t', str(DUR), '-movflags', '+faststart', out)
# 4. same film with the music alone (no voice, no dip), also at -16 LUFS
g2 = -16.0 - loud('out/music-cut.wav'); alt = out.replace('-fr.mp4', '-musique.mp4')
run('-i', cfg['source'], '-i', 'out/music-cut.wav', '-filter_complex', f'[1]{ST},volume={g2:.2f}dB,alimiter=limit=0.84:attack=5:release=50:level=disabled[a]',
    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', str(SR), '-t', str(DUR), '-movflags', '+faststart', alt)
print(out, f'(voix {vn:+.1f} dB puis {vg:+.1f} dB, musique {mg:+.1f} dB, gain final {gain:+.1f} dB)')
