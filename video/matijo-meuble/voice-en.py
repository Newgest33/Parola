#!/usr/bin/env python3
"""English voice-over, generated locally with Kokoro-82M (model files in ../matijo-pros/models).
Each phrase of timeline-en.json is synthesised on its own (the brand name is forced sound by sound so it is said
the French way), the phrases are written one after another into assets/voice-en.wav, and their cut points
("seg", "speech_from") are stored back into timeline-en.json. Pauses found inside each phrase are printed:
they give the moments for the on-screen cues.
    python3 voice-en.py
"""
import json, os, re
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
here = os.path.dirname(os.path.abspath(__file__)); os.chdir(here)
P = 'timeline-en.json'; raw = open(P).read(); tl = json.loads(raw); c = tl['voice']['local']
m = os.path.join(here, '..', 'matijo-pros', 'models'); k = Kokoro(os.path.join(m, 'kokoro-v1.0.onnx'), os.path.join(m, 'voices-v1.0.bin'))
SR = 24000; W = 240; out = [np.zeros(int(0.1 * SR))]; t = 0.1
for p in tl['voice']['phrases']:
    ph = k.tokenizer.phonemize(p['text'], c['lang'])
    for a, b in c.get('phonemes', {}).items(): ph = ph.replace(a, b)
    x, sr = k.create(ph, voice=c['voice'], speed=c.get('speed', 1.0), is_phonemes=True, trim=False); assert sr == SR
    e = np.array([np.sqrt(np.mean(x[i:i + W] ** 2)) for i in range(0, len(x) - W, W)]); loud = e > e.max() * 10 ** (-34 / 20)
    on = np.where(loud)[0]; a, b = on[0] * W, (on[-1] + 1) * W
    x = x[max(0, a - 480):b + 1440].copy(); x[:240] *= np.linspace(0, 1, 240); x[-720:] *= np.linspace(1, 0, 720)
    lead = min(a, 480) / SR
    gaps, i = [], on[0]
    while i < on[-1]:
        if not loud[i]:
            j = i
            while not loud[j]: j += 1
            if (j - i) * W / SR >= 0.08: gaps.append(((i * W - a) / SR, (j * W - a) / SR))
            i = j
        else: i += 1
    dur = (b - a) / SR
    print(f"{p['text']}\n   {ph}\n   speech {dur:.2f} s; pauses (from speech start): " + ', '.join(f'{g0:.2f}-{g1:.2f}' for g0, g1 in gaps))
    seg = [round(t, 3), round(t + len(x) / SR, 3)]; sf_ = round(t + lead, 3)
    # write the cut points back, keeping the file's layout
    raw = re.sub(r'(\{"text": ' + re.escape(json.dumps(p['text'], ensure_ascii=False)) + r', "seg": )\[[^\]]*\](, "speech_from": )[0-9.]+',
                 lambda mo: f'{mo.group(1)}{json.dumps(seg)}{mo.group(2)}{sf_}', raw)
    out += [x, np.zeros(int(0.4 * SR))]; t += len(x) / SR + 0.4
os.makedirs('assets', exist_ok=True); sf.write('assets/voice-en.wav', np.concatenate(out), SR); open(P, 'w').write(raw)
print('assets/voice-en.wav written, cut points stored in', P)
