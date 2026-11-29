#!/usr/bin/env python3
"""Generate a voice-over locally, for free, with the open Kokoro-82M model (Apache-2.0 weights).

    python3 tts-local.py it                    → assets/voice-it.wav + lang/it.words.json
    python3 tts-local.py --spec voice.json     → for another project: a JSON file holding "phrases",
                                                 "local", "scenes" (lists of phrase numbers that belong
                                                 together), "out_audio" and "out_words", paths relative to it

Needs `pip install kokoro-onnx soundfile` and the two model files in models/ (see README).
Settings come from "local" in lang/<code>.json:
    voice     a Kokoro voice (im_nicola, if_sara, ff_siwis, pm_alex, …)
    lang      espeak language used to turn the text into sounds (it, fr-fr, pt, en-gb, …)
    speed     1.0 = the model's natural pace
    phonemes  {"sounds as phonemised": "sounds wanted"} — applied after phonemisation, so a name
              can be forced sound by sound (Italian reads "Matijo" as matˈijo; we want matiʒˈo).

Each phrase is synthesised on its own and the phrases are joined with set pauses, so phrase
boundaries are exact. Word timings inside a phrase are estimated: the phrase is split at its commas
and colons, matched to the pauses found in the audio, and each word gets a share of its clause in
proportion to its number of sounds. That is accurate enough for karaoke subtitles and animation cues.
"""
import json, re, sys, pathlib
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

here = pathlib.Path(__file__).resolve().parent
if sys.argv[1] == '--spec':
    spec_path = pathlib.Path(sys.argv[2]).resolve(); base = spec_path.parent
    spec = json.load(open(spec_path))
    phrases, cfg, scenes = spec['phrases'], spec['local'], spec['scenes']
    out_audio, out_words = base / spec['out_audio'], base / spec['out_words']
else:
    code = sys.argv[1]; base = here
    lang = json.load(open(here / 'lang' / f'{code}.json'))
    phrases, cfg = lang['phrases'], lang['local']
    scenes = [s['phrases'] for s in json.load(open(here / 'comp.json'))['scenes']]
    out_audio, out_words = here / lang['voice']['file'], here / 'lang' / f'{code}.words.json'
PAUSE_IN_SCENE, PAUSE_BETWEEN_SCENES = cfg.get('pause', 0.34), cfg.get('scene_pause', 0.5)

kokoro = Kokoro(str(here / 'models' / 'kokoro-v1.0.onnx'), str(here / 'models' / 'voices-v1.0.bin'))
SR = 24000

def is_word(s): return bool(re.sub(r'[\W_]+', '', s))

def phonemise(text):
    ph = kokoro.tokenizer.phonemize(text, cfg['lang'])
    for a, b in cfg.get('phonemes', {}).items(): ph = ph.replace(a, b)
    return ph

def speech_bounds(x, floor_db=-36.0, win=240):
    """(start, end) samples of the audible part, and the internal pauses as (start, end) samples."""
    n = len(x) // win
    e = 10 * np.log10(np.maximum((x[:n * win].reshape(n, win) ** 2).mean(1), 1e-12))
    loud = e > max(e.max() + floor_db, -60)
    idx = np.where(loud)[0]
    a, b = idx[0], idx[-1] + 1
    gaps, i = [], a
    while i < b:
        if not loud[i]:
            j = i
            while j < b and not loud[j]: j += 1
            if (j - i) * win / SR >= 0.07: gaps.append((i * win, j * win))
            i = j
        else: i += 1
    return a * win, b * win, gaps

scene_of = {n: k for k, group in enumerate(scenes) for n in group}
audio, words, t = [], [], 0.0
for n, phrase in enumerate(phrases, 1):
    ph = phonemise(phrase)
    x, sr = kokoro.create(ph, voice=cfg['voice'], speed=cfg.get('speed', 1.0), is_phonemes=True, trim=False)
    assert sr == SR
    a, b, gaps = speech_bounds(x)
    a = max(0, a - int(0.02 * SR)); b = min(len(x), b + int(0.05 * SR))
    seg = x[a:b].copy()
    seg[:240] *= np.linspace(0, 1, 240); seg[-480:] *= np.linspace(1, 0, 480)
    # clauses of the text ↔ stretches of speech between the pauses found in the audio
    toks = [w for w in phrase.split() if is_word(w)]
    clauses, cur = [], []
    for w in phrase.split():
        if is_word(w): cur.append(w)
        if re.search(r'[,;:]$', w) or (not is_word(w) and re.search(r'[,;:]', w)):
            if cur: clauses.append(cur); cur = []
    if cur: clauses.append(cur)
    cuts = [(g0 - a, g1 - a) for g0, g1 in gaps]
    if len(cuts) != len(clauses) - 1:                       # pauses do not match the punctuation: one stretch
        clauses, cuts = [toks], []
    edges = [0] + [v for c in cuts for v in c] + [len(seg)]
    spans = list(zip(edges[0::2], edges[1::2]))
    for cl, (s0, s1) in zip(clauses, spans):
        wts = [max(1, len(re.sub(r'[\sˈˌː.,;:!?]', '', phonemise(w)))) for w in cl]
        acc = 0.0
        for w, wt in zip(cl, wts):
            w0 = s0 + (s1 - s0) * acc / sum(wts); acc += wt; w1 = s0 + (s1 - s0) * acc / sum(wts)
            words.append({'text': w, 'type': 'word', 'start': round(t + w0 / SR, 3), 'end': round(t + w1 / SR, 3)})
    print(f'p{n:<2d} {t:6.2f}–{t + len(seg) / SR:6.2f}  {ph}')
    audio.append(seg); t += len(seg) / SR
    if n < len(phrases):
        gap = PAUSE_IN_SCENE if scene_of[n] == scene_of[n + 1] else PAUSE_BETWEEN_SCENES
        audio.append(np.zeros(int(gap * SR), dtype=seg.dtype)); t += gap
out = np.concatenate(audio + [np.zeros(int(0.15 * SR), dtype=np.float32)])
out = out / max(1e-9, np.abs(out).max()) * 0.89
sf.write(out_audio, out, SR, subtype='PCM_16')
json.dump({'words': words, 'source': f"estimated by tts-local.py ({cfg['voice']}, Kokoro-82M)"}, open(out_words, 'w'), ensure_ascii=False)
print(f'{out_audio}: {len(out) / SR:.2f} s · {len(words)} words → {out_words}')
