#!/usr/bin/env python3
"""French voice-over, generated locally with Kokoro-82M (model files in ../matijo-pros/models).
Each phrase of voice.json is synthesised on its own; the phrases are written one after another into
assets/voice-fr.wav and their cut points ("seg", "speech_from") are stored back into voice.json.
    pip install kokoro-onnx numpy soundfile
    python3 voice.py
"""
import json, os
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
here = os.path.dirname(os.path.abspath(__file__)); os.chdir(here)
cfg = json.load(open('voice.json')); c = cfg['voice']
m = os.path.join(here, '..', 'matijo-pros', 'models'); k = Kokoro(os.path.join(m, 'kokoro-v1.0.onnx'), os.path.join(m, 'voices-v1.0.bin'))
SR = 24000; W = 240; out = [np.zeros(int(0.1 * SR))]; t = 0.1
for p in cfg['phrases']:
    ph = p.get('phonemes') or k.tokenizer.phonemize(p.get('say', p['text']), c['lang'])
    x, sr = k.create(ph, voice=c['voice'], speed=c['speed'], is_phonemes=True, trim=False); assert sr == SR
    e = np.array([np.sqrt(np.mean(x[i:i + W] ** 2)) for i in range(0, len(x) - W, W)]); on = np.where(e > e.max() * 10 ** (-34 / 20))[0]
    a, b = on[0] * W, (on[-1] + 1) * W
    x = x[max(0, a - 480):b + 1440].copy(); x[:240] *= np.linspace(0, 1, 240); x[-720:] *= np.linspace(1, 0, 720)
    p['seg'] = [round(t, 3), round(t + len(x) / SR, 3)]; p['speech_from'] = round(t + min(a, 480) / SR, 3); p['speech'] = round((b - a) / SR, 2)
    print(f"{(b - a) / SR:5.2f} s  {p['text']}   [{ph}]")
    out += [x, np.zeros(int(0.4 * SR))]; t += len(x) / SR + 0.4
os.makedirs('assets', exist_ok=True); sf.write(c['file'], np.concatenate(out), SR)
head = json.dumps({k_: v for k_, v in cfg.items() if k_ != 'phrases'}, ensure_ascii=False, indent=1)[:-2]
open('voice.json', 'w').write(head + ',\n "phrases": [\n' + ',\n'.join('  ' + json.dumps(p, ensure_ascii=False) for p in cfg['phrases']) + '\n ]\n}\n')
print(c['file'], 'written, cut points stored in voice.json')
