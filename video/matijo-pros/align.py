#!/usr/bin/env python3
"""Compute lang/<code>.timing.json from the voice take and its word-level transcript.

Inputs : comp.json, lang/<code>.json (phrases, marks, subtitle lines), lang/<code>.words.json
         (ElevenLabs Scribe words), the voice file (pauses measured with ffmpeg silencedetect).
Output : anchors in voice seconds (pN = start of phrase N, pNe = its end, named marks), scene cuts
         on whole tenths of a second (a multiple of the 30 fps frame grid), karaoke subtitles, and
         the music placement that puts the groove entry on the first cut.
Usage  : python3 align.py fr            → writes lang/fr.timing.json
         python3 align.py it --script   → prints the text to send to the voice generator

A language file may hold "say": {"Matijo": "/matiˈʒo/"} to force how a word is spoken: eleven_v4 reads
IPA between slashes as a pronunciation. --script applies it, and the transcript check accepts either form.
"""
import json, re, subprocess, sys, pathlib
here = pathlib.Path(__file__).resolve().parent
code = sys.argv[1]
comp = json.load(open(here / 'comp.json'))
lang = json.load(open(here / 'lang' / f'{code}.json'))
say = lang.get('say', {})
if '--script' in sys.argv:
    def spoken_form(tok):
        m = re.fullmatch(r'(\W*)(.*?)(\W*)', tok, flags=re.S)
        return m.group(1) + say.get(m.group(2), m.group(2)) + m.group(3)
    for sc in comp['scenes']:
        print(' '.join(' '.join(spoken_form(t) for t in lang['phrases'][n - 1].split()) for n in sc['phrases']) + '\n')
    sys.exit(0)
words = json.load(open(here / 'lang' / f'{code}.words.json'))['words']

def is_word(s): return bool(re.sub(r'[\W_]+', '', s))
def norm(s): return re.sub(r'[\W_]+', '', s).lower()
spoken = [w for w in words if is_word(w['text'])]
script = [[t for t in p.split() if is_word(t)] for p in lang['phrases']]
flat = [t for p in script for t in p]
assert len(flat) == len(spoken), f'{code}: script has {len(flat)} words, transcript {len(spoken)}'
forms = lambda tok: {norm(tok)} | {norm(tok.replace(k, v)) for k, v in say.items() if k in tok}
bad = [(a, b['text']) for a, b in zip(flat, spoken) if norm(b['text']) not in forms(a)]
assert not bad, f'{code}: transcript differs from script: {bad}'

# pauses actually present in the audio, to tighten the transcript's phrase boundaries
voice = here / lang['voice']['file']
err = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(voice), '-af', 'silencedetect=noise=-35dB:d=0.12', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
sil = [(float(a) - float(d), float(a)) for a, d in re.findall(r'silence_end: ([\d.]+) \| silence_duration: ([\d.]+)', err)]
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(voice)],
                           capture_output=True, text=True).stdout)

phr, i = [], 0
for toks in script:
    ws = spoken[i:i + len(toks)]; i += len(toks)
    start, end = ws[0]['start'], ws[-1]['end']
    for s0, s1 in sil:                       # snap to a real pause when one sits at the boundary
        if start - 0.35 <= s1 <= start + 0.15: start = s1
        if end - 0.45 <= s0 <= end + 0.3: end = s0
    times = [w['start'] for w in ws]; times[0] = start
    phr.append({'start': round(start, 3), 'end': round(max(end, times[-1] + 0.1), 3), 'times': [round(t, 3) for t in times]})
phr[0]['start'] = phr[0]['times'][0] = max(0.0, phr[0]['start'])

A = {}
for n, p in enumerate(phr, 1): A[f'p{n}'] = p['start']; A[f'p{n}e'] = p['end']
for name, (n, k) in lang['marks'].items(): A[name] = phr[n - 1]['times'][k]

off = comp['voice']['offset']
m = comp['music']
grid = lambda x: round(round(x * 10) / 10, 1)          # tenths of a second = whole frames at 30 fps
scenes, cuts = {}, []
for k, sc in enumerate(comp['scenes']):
    if k == 0: start = 0.0
    else:
        prev_end = phr[comp['scenes'][k - 1]['phrases'][-1] - 1]['end'] + off
        nxt = phr[sc['phrases'][0] - 1]['start'] + off
        start = grid(nxt - m['drop_lead']) if k == 1 else grid(min(nxt - 0.08, max((prev_end + nxt) / 2, nxt - 0.25)))
        cuts.append(dict(comp['cuts'][k - 1], t=start))
    scenes[sc['id']] = [start, None]
ids = [s['id'] for s in comp['scenes']]
duration = grid(min(31.0, phr[-1]['end'] + off + comp['voice']['tail']))
for a, b in zip(ids, ids[1:]): scenes[a][1] = scenes[b][0]
scenes[ids[-1]][1] = duration

# music: video_time = (music_time - trim) / tempo ; groove entry on the first cut, final chord near the slogan
cut1 = cuts[0]['t']
lo, hi = m['tempo_range']
tempo = (m['final_chord'] - m['drop']) / (phr[10]['start'] + off - cut1)
tempo = min(tempo, (m['end'] - m['drop']) / (phr[-1]['end'] + off + 0.2 - cut1))   # keep music under the last words
tempo = min(hi, max(lo, tempo))
trim = m['drop'] - cut1 * tempo
assert trim >= 0, 'music groove would start after the first cut'
music = {'trim': round(trim, 3), 'tempo': round(tempo, 4), 'intro_until': round(cut1 - 0.05, 3),
         'final_chord_at': round((m['final_chord'] - trim) / tempo, 2), 'ends_at': round((m['end'] - trim) / tempo, 2)}

bg = {s['id']: s['bg'] for s in comp['scenes']}
scene_of = {n: s['id'] for s in comp['scenes'] for n in s['phrases']}
subs = []
for line in lang['subs']:
    times = [t for n in line['phrases'] for t in phr[n - 1]['times']]
    toks = line['text'].split(' ')
    idx = line.get('map', list(range(len(toks))))
    assert len(idx) == len(toks) and max(idx) < len(times), f"{code}: subtitle {line['text']!r} does not match its phrase"
    subs.append({'start': round(times[0] + off - 0.12, 2), 'end': None, 'dark': bg[scene_of[line['phrases'][0]]] != 'cream',
                 'tokens': toks, 'times': [times[k] for k in idx], '_end': phr[line['phrases'][-1] - 1]['end'] + off})
for a, b in zip(subs, subs[1:]): a['end'] = round(min(b['start'] - 0.04, a['_end'] + 1.2), 2)
subs[-1]['end'] = round(min(duration - 0.3, subs[-1]['_end'] + 1.0), 2)
for s in subs: del s['_end']

out = {'lang': code, 'duration': duration, 'voice_offset': off, 'lead': comp['lead'], 'voice_seconds': round(dur, 2),
       'anchors': A, 'scenes': scenes, 'wipe': comp['wipe'], 'cuts': cuts, 'music': music, 'subs': subs}
json.dump(out, open(here / 'lang' / f'{code}.timing.json', 'w'), ensure_ascii=False, indent=1)
print(f"{code}: {duration} s · cuts {[c['t'] for c in cuts]} · music trim {music['trim']} tempo {music['tempo']} "
      f"(final chord at {music['final_chord_at']} s, ends {music['ends_at']} s) · voice ends {round(phr[-1]['end'] + off, 2)} s")
