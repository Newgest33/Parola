#!/usr/bin/env python3
"""Build sfx.wav (30 s) from the Pixabay-licensed effects bundled with the media-use skill."""
import sys, subprocess, pathlib
S = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parents[2] / '.claude/skills/media-use/audio/assets/sfx')
if not pathlib.Path(S).is_dir():  # fallback: synthesized effects (python3 synth-sfx.py sfx-synth)
    S = str(pathlib.Path(__file__).resolve().parent / 'sfx-synth')
cues=[("pop",0.3,.5),("pop",1.65,.5),("pop",3.1,.5),("whoosh-short",3.7,.45),("whoosh-short",4.3,.7),("impact-bass-1",5.35,.6),
("whoosh-short",6.3,.7),("typing",7.1,.3),("typing",7.5,.3),("typing",7.9,.3),("pop",8.35,.4),("pop",8.5,.4),("pop",8.75,.45),("click-soft",9.0,.7),
("whoosh-short",9.2,.7),("pop",9.95,.45),("pop",10.55,.45),("pop",11.15,.45),("pop",12.5,.4),("pop",13.15,.4),("pop",14.15,.4),("pop",15.0,.4),("pop",15.6,.4),("chime",15.95,.4),
("whoosh-short",16.2,.7),("pop",16.85,.35),("pop",17.1,.35),("pop",17.35,.35),("click-soft",20.75,.9),("chime",22.0,.55),
("whoosh-short",22.6,.7),("impact-bass-1",23.0,.6),("sparkle",23.9,.45),("pop",26.35,.5),("sparkle",27.1,.3)]
args=["ffmpeg","-y","-hide_banner","-loglevel","error"]; fc=[]
for i,(n,t,v) in enumerate(cues):
    args+=["-i",f"{S}/{n}.mp3"]; ms=int(t*1000)
    fc.append(f"[{i}]aformat=sample_rates=48000:channel_layouts=stereo,volume={v},adelay={ms}|{ms}[c{i}]")
fc.append("".join(f"[c{i}]" for i in range(len(cues)))+f"amix=inputs={len(cues)}:normalize=0:dropout_transition=0,apad=whole_dur=30,atrim=0:30[out]")
subprocess.run(args+["-filter_complex",";".join(fc),"-map","[out]","-ar","48000","sfx.wav"],check=True); print("sfx.wav ok")
