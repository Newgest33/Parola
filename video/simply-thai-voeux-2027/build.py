#!/usr/bin/env python3
"""Lay the French voice-over and the music on the supplied silent video without touching the picture.
    python3 voice.py      -> assets/voice-fr.wav (and the cut points in voice.json)
    python3 music.py      -> out/music.wav
    python3 build.py      -> simply-thai-voeux-2027-fr.mp4 (voice and music) and simply-thai-voeux-2027-musique.mp4 (music only)
The phrases are cut out of the voice file and placed where voice.json says. The video stream is copied as is.
The music dips gently under the voice, fades out at the end, and the mix ends at -16 LUFS.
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
n = int(round(DUR * SR)); track = np.zeros(n)
for p in cfg['phrases']:
    a, b = p['seg']; x = take[int(a * SR):int(b * SR)].copy(); lead = p['speech_from'] - a
    f = int(0.01 * SR); x[:f] *= np.linspace(0, 1, f); x[-2 * f:] *= np.linspace(1, 0, 2 * f)
    i = int(round((p['at'] - lead) * SR)); x = x[:n - i]; track[i:i + len(x)] += x
    print(f"  {p['at']:5.2f} -> {p['at'] + p['speech']:5.2f} s  {p['text']}")
sf.write('out/voice.wav', track, SR)

# 2. music: cut to the film's length, short fade-in, fade-out at the end
src, _ = sf.read(mu['file']); bed = np.zeros((n, 2)); bed[:min(n, len(src))] = src[:n]
k = int(0.03 * SR); bed[:k] *= np.linspace(0, 1, k)[:, None]
fo, fd = mu['fade_out']; j, m = int(fo * SR), int(fd * SR); bed[j:j + m] *= (0.5 + 0.5 * np.cos(np.pi * np.arange(m) / m))[:len(bed[j:j + m]), None]; bed[j + m:] = 0
sf.write('out/music-cut.wav', bed, SR, subtype='FLOAT')
mg = -18.0 - loud('out/music-cut.wav') + mu['gain_db']

# 3. voice to a fixed loudness, music dipping under it, mix to -16 LUFS, picture copied
vn = -23.5 - loud('out/voice.wav')
run('-i', 'out/voice.wav', '-af', f'volume={vn:.2f}dB,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=1', 'out/voice-proc.wav')
vg = -17.5 - loud('out/voice-proc.wav')
ST = 'aformat=sample_rates=48000:channel_layouts=stereo'
run('-i', 'out/voice-proc.wav', '-i', 'out/music-cut.wav', '-filter_complex',
    f"[0]{ST},volume={vg:.2f}dB,asplit=3[v1][v2][v3];[1:a]{ST},volume={mg:.2f}dB[m];"
    f"[m][v2]sidechaincompress=threshold={mu['duck_threshold']}:ratio={mu['duck_ratio']}:attack=60:release=900:makeup=1,asplit=2[md][bed];[md][v1]amix=inputs=2:normalize=0[a]",
    '-map', '[a]', '-ar', str(SR), 'out/mix.wav', '-map', '[bed]', 'out/stem-bed.wav', '-map', '[v3]', 'out/stem-voice.wav')
gain = -16.0 - loud('out/mix.wav'); out = cfg['output']
def mux(audio, g, dst):
    run('-i', cfg['source'], '-i', audio, '-filter_complex', f'[1]{ST},volume={g:.2f}dB,alimiter=limit=0.84:attack=5:release=50:level=disabled[a]',
        '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', str(SR), '-t', str(DUR), '-movflags', '+faststart', dst)
mux('out/mix.wav', gain, out)
# 4. same film with the music alone (no voice, no dip), at -18 LUFS: calm music should not be pushed as loud as speech
mux('out/music-cut.wav', -18.0 - loud('out/music-cut.wav'), out.replace('-fr.mp4', '-musique.mp4'))
print(out, f'(voix {vn:+.1f} dB puis {vg:+.1f} dB, musique {mg:+.1f} dB, gain final {gain:+.1f} dB)')
