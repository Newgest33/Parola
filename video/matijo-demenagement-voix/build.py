#!/usr/bin/env python3
"""Lay the French voice-over on the supplied video without touching the picture.
    python3 build.py      -> matijo-demenagement-voix-fr.mp4
The phrases are cut out of the recorded take (voice.json gives the cut points and where each one goes).
The video stream is copied as is. The original music is lifted, dips under the voice, and the mix ends at -16 LUFS.
"""
import json, os, re, subprocess
import numpy as np, soundfile as sf
here = os.path.dirname(os.path.abspath(__file__)); os.chdir(here)
cfg = json.load(open('voice.json')); DUR = cfg['duration']; SR = 48000
os.makedirs('out', exist_ok=True)
def run(*a): subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', *a], check=True)
def loud(path):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(json.loads(re.search(r'\{[^{}]*\}\s*$', e).group(0))['input_i'])

# 1. cut each phrase out of the take and place it on a track as long as the film
run('-i', cfg['file'], '-ar', str(SR), '-ac', '1', 'out/take.wav'); take, _ = sf.read('out/take.wav')
track = np.zeros(int(DUR * SR))
for p in cfg['phrases']:
    a, b = p['seg']; x = take[int(a * SR):int(b * SR)].copy(); lead = p['speech_from'] - a
    f = int(0.02 * SR); x[:f] *= np.linspace(0, 1, f); x[-2 * f:] *= np.linspace(1, 0, 2 * f)
    i = int(round((p['at'] - lead) * SR)); track[i:i + len(x)] += x[:len(track) - i]
    print(f"  {p['at']:5.2f} -> {p['at'] - lead + len(x) / SR:5.2f} s  {p['text']}")
sf.write('out/voice.wav', track, SR)

# 2. voice to a fixed loudness, music lifted and dipping under it, mix to -16 LUFS, picture copied
vn = -23.5 - loud('out/voice.wav')
run('-i', 'out/voice.wav', '-af', f'volume={vn:.2f}dB,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=1', 'out/voice-proc.wav')
vg = -17.5 - loud('out/voice-proc.wav')
ST = 'aformat=sample_rates=48000:channel_layouts=stereo'
run('-i', 'out/voice-proc.wav', '-i', cfg['source'], '-filter_complex',
    f"[0]{ST},volume={vg:.2f}dB,asplit=3[v1][v2][v3];[1:a]{ST},volume={cfg['music_gain_db']}dB[m];"
    f"[m][v2]sidechaincompress=threshold=0.05:ratio=2:attack=40:release=600:makeup=1,asplit=2[md][bed];[md][v1]amix=inputs=2:normalize=0[a]",
    '-map', '[a]', '-ar', str(SR), 'out/mix.wav', '-map', '[bed]', 'out/stem-bed.wav', '-map', '[v3]', 'out/stem-voice.wav')
gain = -16.0 - loud('out/mix.wav'); out = cfg['output']
run('-i', cfg['source'], '-i', 'out/mix.wav', '-filter_complex', f'[1]volume={gain:.2f}dB,alimiter=limit=0.84:attack=5:release=50:level=disabled[a]',
    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', str(SR), '-movflags', '+faststart', out)
print(out, f'(voix {vn:+.1f} dB puis {vg:+.1f} dB, gain final {gain:+.1f} dB)')
