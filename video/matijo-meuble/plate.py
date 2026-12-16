#!/usr/bin/env python3
"""Cut the footage plate: the clean upper part of assets/source.mp4, clip by clip as listed in
timeline.json, lightly sharpened and graded, written as one JPEG per film frame in out/plate/.
A clip whose film slot is longer than its source is slowed down to fill it.
    python3 plate.py
"""
import json, os, subprocess, glob
here = os.path.dirname(os.path.abspath(__file__)); os.chdir(here)
tl = json.load(open('timeline.json')); fps = tl['fps']; src = tl['source']
cw, ch, cx, cy = src['crop']; bw, bh = src['box']
os.makedirs('out/plate', exist_ok=True)
for f in glob.glob('out/plate/*.jpg'): os.remove(f)
n = 0
for c in tl['footage']:
    a, b = c['src']; fa, fb = c['film']
    want = round(fb * fps) - round(fa * fps)
    speed = (b - a) / (fb - fa)                      # 1 = real time, below 1 = slowed
    vf = (f"trim={a}:{b},setpts=(PTS-STARTPTS)/{speed:.6f},fps={fps},"
          f"crop={cw}:{ch}:{cx}:{cy},scale={bw}:{bh}:flags=lanczos,unsharp=5:5:0.55:5:5:0,"
          f"eq=contrast=1.06:saturation=1.12:gamma=1.02")
    subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', src['file'], '-vf', vf, '-an',
                    '-frames:v', str(want), '-q:v', '2', '-start_number', str(n + 1), 'out/plate/%04d.jpg'], check=True)
    got = len(glob.glob('out/plate/*.jpg')) - n
    last = f'out/plate/{n + got:04d}.jpg'
    for k in range(got, want):                       # pad a short clip by holding its last frame
        subprocess.run(['cp', last, f'out/plate/{n + k + 1:04d}.jpg'], check=True)
    print(f"{c['id']:>3}: source {a:.2f}-{b:.2f} s at {speed:.2f}x -> {want} frames ({got} cut)")
    n += want
print(n, 'frames in out/plate/')
