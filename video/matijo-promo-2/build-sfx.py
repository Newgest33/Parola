#!/usr/bin/env python3
"""Build sfx.wav from the cues in timeline.json ("sfx": [[name, video seconds, volume], ...]).
Effects come from the Pixabay-licensed set bundled with the media-use skill when present,
else from the synthesized fallback (python3 synth-sfx.py sfx-synth)."""
import sys, json, subprocess, pathlib
here = pathlib.Path(__file__).resolve().parent
tl = json.load(open(here / 'timeline.json'))
S = sys.argv[1] if len(sys.argv) > 1 else str(here.parents[1] / '.claude/skills/media-use/audio/assets/sfx')
if not pathlib.Path(S).is_dir():
    S = str(here / 'sfx-synth')
dur = tl['duration']; cues = tl['sfx']
args = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]; fc = []
for i, (n, t, v) in enumerate(cues):
    args += ["-i", f"{S}/{n}.mp3"]; ms = int(t * 1000)
    fc.append(f"[{i}]aformat=sample_rates=48000:channel_layouts=stereo,volume={v},adelay={ms}|{ms}[c{i}]")
fc.append("".join(f"[c{i}]" for i in range(len(cues))) + f"amix=inputs={len(cues)}:normalize=0:dropout_transition=0,apad=whole_dur={dur},atrim=0:{dur}[out]")
subprocess.run(args + ["-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", str(here / "sfx.wav")], check=True)
print("sfx.wav ok,", len(cues), "cues")
