#!/usr/bin/env python3
"""Move every timing of this ad from one voice-over take to another.

    python3 retime.py old-timeline.json old-index.html words.json

The old take is described by the word times kept in the old timeline; the new one by words.json
(written by ../matijo-pros/tts-local.py). Each old word start is paired with the new start of the
same word, and every other time (animation starts "@x" in index.html, typing, counter, sound cues)
is moved by interpolating between those pairs. Scene cuts are placed in the pauses of the new take,
on whole tenths of a second; the first cut stays on the music's groove entry.
"""
import json, re, sys, bisect
old_tl = json.load(open(sys.argv[1])); old_html = open(sys.argv[2]).read(); new_words = json.load(open(sys.argv[3]))['words']
spec = json.load(open('voice.json'))
LINES = [[1], [2], [3], [4], [5], [6], [7], [8], [9], [10], [11, 12], [13]]       # subtitle line → phrases
SCENES = spec['scenes']; DROP, LEAD = 6.9, 0.2
is_word = lambda s: bool(re.sub(r'[\W_]+', '', s))
counts = [len([w for w in p.split() if is_word(w)]) for p in spec['phrases']]
first = [sum(counts[:k]) for k in range(len(counts))]                              # index of each phrase's first word
ns = [w['start'] for w in new_words]; ne = [w['end'] for w in new_words]
p_start = [ns[first[k]] for k in range(len(counts))]; p_end = [ne[first[k] + counts[k] - 1] for k in range(len(counts))]

# anchors: old word start → new word start, for every word shown in the subtitles
pairs, new_line_words = [], []
for li, phr in enumerate(LINES):
    idx = [first[p - 1] + k for p in phr for k in range(counts[p - 1])]
    olds = old_tl['words'][li]; idx = idx[:len(olds)]                              # the last line shows "matijo.com" as one word
    new_line_words.append([round(ns[i], 2) for i in idx])
    pairs += list(zip(olds, [ns[i] for i in idx]))
OLD_ENDS = [1.08, 3.64, 5.56, 8.93, 12.33, 15.52, 17.93, 18.83, 20.57, 23.03, 23.95, 25.04, 26.84]
pairs += list(zip(OLD_ENDS, p_end))
pairs.sort(); xs = [a for a, _ in pairs]; ys = [b for _, b in pairs]
for k in range(1, len(ys)): ys[k] = max(ys[k], ys[k - 1])
def mp(x):
    if x <= xs[0]: return ys[0] + (x - xs[0])
    if x >= xs[-1]: return ys[-1] + (x - xs[-1])
    i = bisect.bisect_right(xs, x); x0, x1, y0, y1 = xs[i - 1], xs[i], ys[i - 1], ys[i]
    return y0 + (y1 - y0) * (x - x0) / (x1 - x0) if x1 > x0 else y0

off = round(DROP + LEAD - p_start[SCENES[1][0] - 1], 2)
grid = lambda x: round(round(x * 10) / 10, 1)
cuts_t = [DROP]
for a, b in zip(SCENES[1:], SCENES[2:]):
    e, s = p_end[a[-1] - 1] + off, p_start[b[0] - 1] + off
    cuts_t.append(grid(min(s - 0.08, max((e + s) / 2, s - 0.25))))
old_cuts = [c['t'] for c in old_tl['cuts']]
ids = list(old_tl['scenes']); bounds = [0] + cuts_t + [old_tl['duration']]
tl = dict(old_tl)
tl['voice_offset'] = off
tl['scenes'] = {i: [bounds[k], bounds[k + 1]] for k, i in enumerate(ids)}
tl['cuts'] = [dict(c, t=t) for c, t in zip(old_tl['cuts'], cuts_t)]
tl['typing'] = [round(mp(v), 2) for v in old_tl['typing']]
tl['counter'] = [round(mp(old_tl['counter'][0]), 2), round(mp(old_tl['counter'][1]), 2), old_tl['counter'][2]]
tl['words'] = new_line_words
scene_end = {p: bounds[k + 1] for k, g in enumerate(SCENES) for p in g}
starts = [round(w[0] + off - 0.1, 2) for w in new_line_words]
tl['subs'] = [[s, round(min(nxt - 0.05, scene_end[phr[-1]]), 2)] for s, nxt, phr in zip(starts, starts[1:] + [old_tl['duration'] - 0.35], LINES)]
o_off = old_tl['voice_offset']; sfx = []
for n, t, v in old_tl['sfx']:
    near = [k for k, c in enumerate(old_cuts) if abs(t - (c - 0.3)) < 0.06]
    if n == 'whoosh-short' and near: t2 = cuts_t[near[0]] - 0.3
    elif n == 'impact-bass-1' and abs(t - old_cuts[0]) < 0.01: t2 = cuts_t[0]
    elif n == 'impact-bass-1' and abs(t - (old_cuts[-1] + 0.15)) < 0.01: t2 = cuts_t[-1] + 0.15
    else: t2 = mp(t - o_off) + off
    sfx.append([n, round(max(0, t2), 2), v])
tl['sfx'] = sfx
tl.pop('voice_gain_db', None)
tl['_comment'] = ("English version of ad 2 (“Get it fixed.”). Voice-over generated locally with Kokoro-82M, voice bm_george "
                  "(see voice.json): the name is forced to the French sounds matiʒˈo. Video time = audio time + voice_offset, set so "
                  "that the music's groove (6.9 s, first cut) lands 0.2 s before “On Matijo”. Scene starts sit on whole frames (30 fps). "
                  "words, typing and counter are in audio seconds; word times inside a phrase are estimates.")
order = ["_comment", "duration", "voice_offset", "lead", "scenes", "wipe", "cuts", "typing", "counter", "subs", "words", "music", "sfx"]
out = "{\n" + ",\n".join(" " + json.dumps(k) + ": " + (("[\n  " + ",\n  ".join(json.dumps(x, ensure_ascii=False) for x in tl[k]) + "\n ]") if k in ("cuts", "words") else json.dumps(tl[k], ensure_ascii=False)) for k in order) + "\n}\n"
json.loads(out); open('timeline.json', 'w').write(out)
n = [0]
def rep(m): n[0] += 1; return '@%g' % round(mp(float(m.group(1))), 2)
open('index.html', 'w').write(re.sub(r'@(\d+(?:\.\d+)?)(?=[",])', rep, old_html))
print(f"offset {off} · cuts {cuts_t} · {n[0]} animation starts moved · voice ends {round(p_end[-1] + off, 2)} s · subs {tl['subs']}")
