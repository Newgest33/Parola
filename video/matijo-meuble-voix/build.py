#!/usr/bin/env python3
"""Lay a voice-over on the supplied video without touching the picture.
    python3 build.py fr      -> matijo-meuble-voix-fr.mp4
    python3 build.py en      -> matijo-meuble-voix-en.mp4
French: the phrases are cut out of the recorded take (voice.json gives the cut points).
English: each phrase is synthesised locally with Kokoro (model files in ../matijo-pros/models, see its README);
the brand name is forced sound by sound so it is said the French way.
The video stream is copied as is. The original music is lifted, dips under the voice, and the mix ends at -16 LUFS.
"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
here = os.path.dirname(os.path.abspath(__file__)); os.chdir(here)
lang = sys.argv[1]; cfg = json.load(open('voice.json')); L = cfg[lang]; DUR = cfg['duration']; SR = 48000
os.makedirs('out', exist_ok=True)
def run(*a): subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', *a], check=True)
def loud(path):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(json.loads(re.search(r'\{[^{}]*\}\s*$', e).group(0))['input_i'])

# 1. one mono 48 kHz clip per phrase, starting exactly where the speech starts
clips = []
if 'file' in L:
    run('-i', L['file'], '-ar', str(SR), '-ac', '1', 'out/take.wav'); take, _ = sf.read('out/take.wav')
    for p in L['phrases']:
        a, b = p['seg']; x = take[int(a * SR):int(b * SR)].copy(); lead = p['speech_from'] - a
        f = int(0.02 * SR); x[:f] *= np.linspace(0, 1, f); x[-2 * f:] *= np.linspace(1, 0, 2 * f)
        clips.append((x, lead))
else:
    from kokoro_onnx import Kokoro
    m = os.path.join(here, '..', 'matijo-pros', 'models')
    k = Kokoro(os.path.join(m, 'kokoro-v1.0.onnx'), os.path.join(m, 'voices-v1.0.bin')); c = L['local']
    for n, p in enumerate(L['phrases'], 1):
        ph = k.tokenizer.phonemize(p['text'], c['lang'])
        for a, b in c.get('phonemes', {}).items(): ph = ph.replace(a, b)
        print(f'  {n}: {ph}')
        x, sr = k.create(ph, voice=c['voice'], speed=c.get('speed', 1.0), is_phonemes=True, trim=False)
        sf.write('out/k.wav', x, sr); run('-i', 'out/k.wav', '-ar', str(SR), '-ac', '1', 'out/k48.wav'); x, _ = sf.read('out/k48.wav')
        w = int(0.01 * SR); e = np.array([np.sqrt(np.mean(x[i:i + w] ** 2)) for i in range(0, len(x) - w, w)])
        on = np.where(e > e.max() * 10 ** (-36 / 20))[0]; a = max(0, on[0] * w - int(0.02 * SR)); b = min(len(x), (on[-1] + 1) * w + int(0.06 * SR))
        x = x[a:b].copy(); f = int(0.01 * SR); x[:f] *= np.linspace(0, 1, f); x[-3 * f:] *= np.linspace(1, 0, 3 * f)
        clips.append((x, 0.02))

# 2. place them on a 20 s track
track = np.zeros(int(DUR * SR))
for (x, lead), at, p in zip(clips, L.get('at', cfg['at']), L['phrases']):
    i = int(round((at - lead) * SR)); track[i:i + len(x)] += x[:len(track) - i]
    print(f"  {at:5.2f} -> {at - lead + len(x) / SR:5.2f} s  {p['text']}")
sf.write(f'out/voice-{lang}.wav', track, SR)

# 3. voice to a fixed loudness, music lifted and dipping under it, mix to -16 LUFS, picture copied
vn = -23.5 - loud(f'out/voice-{lang}.wav')
run('-i', f'out/voice-{lang}.wav', '-af', f'volume={vn:.2f}dB,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=1', f'out/voice-{lang}-proc.wav')
vg = -17.5 - loud(f'out/voice-{lang}-proc.wav')
ST = 'aformat=sample_rates=48000:channel_layouts=stereo'
run('-i', f'out/voice-{lang}-proc.wav', '-i', cfg['source'], '-filter_complex',
    f"[0]{ST},volume={vg:.2f}dB,asplit=2[v1][v2];[1:a]{ST},volume={cfg['music_gain_db']}dB[m];"
    f"[m][v2]sidechaincompress=threshold=0.03:ratio=3:attack=40:release=600:makeup=1[md];[md][v1]amix=inputs=2:normalize=0[a]",
    '-map', '[a]', '-ar', str(SR), f'out/mix-{lang}.wav')
gain = -16.0 - loud(f'out/mix-{lang}.wav'); out = f'matijo-meuble-voix-{lang}.mp4'
run('-i', cfg['source'], '-i', f'out/mix-{lang}.wav', '-filter_complex', f'[1]volume={gain:.2f}dB,alimiter=limit=0.84:attack=5:release=50:level=disabled[a]',
    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', str(SR), '-movflags', '+faststart', out)
print(out, f'(voix {vn:+.1f} dB puis {vg:+.1f} dB, gain final {gain:+.1f} dB)')
