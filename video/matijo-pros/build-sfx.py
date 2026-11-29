#!/usr/bin/env python3
"""Build out/sfx-<lang>.wav from the cues in comp.json.
A cue time is "@anchor±d" (voice anchor, shifted by the voice offset) or "cutN±d" (N-th scene cut).
Effects come from sfx-synth/ (python3 synth-sfx.py sfx-synth). Usage: python3 build-sfx.py fr"""
import sys, json, re, subprocess, pathlib
here = pathlib.Path(__file__).resolve().parent
code = sys.argv[1]
comp = json.load(open(here / 'comp.json'))
tl = json.load(open(here / 'lang' / f'{code}.timing.json'))
S = here / 'sfx-synth'
def when(expr):
    m = re.fullmatch(r'(@?)([a-z0-9]+)([+-][\d.]+)?', expr)
    d = float(m.group(3) or 0)
    if m.group(1): return tl['anchors'][m.group(2)] + tl['voice_offset'] + d
    return tl['cuts'][int(m.group(2)[3:]) - 1]['t'] + d
dur = tl['duration']
cues = [(n, max(0.0, when(t)), v) for n, t, v in comp['sfx']]
args = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]; fc = []
for i, (n, t, v) in enumerate(cues):
    args += ["-i", str(S / f"{n}.mp3")]; ms = int(t * 1000)
    fc.append(f"[{i}]aformat=sample_rates=48000:channel_layouts=stereo,volume={v},adelay={ms}|{ms}[c{i}]")
fc.append("".join(f"[c{i}]" for i in range(len(cues))) + f"amix=inputs={len(cues)}:normalize=0:dropout_transition=0,apad=whole_dur={dur},atrim=0:{dur}[out]")
(here / 'out').mkdir(exist_ok=True)
subprocess.run(args + ["-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", str(here / 'out' / f"sfx-{code}.wav")], check=True)
print(f"out/sfx-{code}.wav ok,", len(cues), "cues")
