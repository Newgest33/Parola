#!/usr/bin/env bash
# Assemble the ad: picture + voice-over (each phrase cut out of the take and placed at its time in
# timeline.json) + score + sound effects. The voice is brought to a fixed loudness, the score dips
# gently under it, and the mix is finished at -16 LUFS with a true-peak ceiling near -1.5 dBTP.
# The picture is re-encoded for phones and in-app players (H.264 High, level 4.1, capped bitrate).
#   bash mux.sh   → matijo-meuble.mp4
set -euo pipefail
cd "$(dirname "$0")"
export TLF="${TL:-timeline.json}"      # TL=timeline-en.json bash mux.sh → the English version
TAG=$(python3 -I -c "import json;print(json.load(open('$TLF')).get('tag',''))")
loud() { ffmpeg -hide_banner -i "$1" -af loudnorm=print_format=json -f null - 2>&1 | python3 -I -c "import sys,json,re;print(json.loads(re.search(r'\{[^{}]*\}\s*$',sys.stdin.read()).group(0))['input_i'])"; }
DUR=$(python3 -I -c "import json;print(json.load(open('$TLF'))['duration'])")
ST="aformat=sample_rates=48000:channel_layouts=stereo"
# 1. voice: place the phrases
FC=$(python3 -I - <<'PY'
import json, os
t=json.load(open(os.environ['TLF'])); ph=t['voice']['phrases']; parts=[]
for i,p in enumerate(ph):
    a,b=p['seg']; d=b-a; delay=int(round((p['at']-(p['speech_from']-a))*1000))
    parts.append(f"[s{i}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={d-0.04:.3f}:d=0.04,volume={p.get('gain_db',0)}dB,adelay={delay}:all=1[p{i}]")
split=f"[0]asplit={len(ph)}"+"".join(f"[s{i}]" for i in range(len(ph)))
# a silent bed as first input pins the mix to time zero (otherwise it starts at the first phrase)
base=f"anullsrc=r=48000:cl=mono:d={t['duration']}[base]"
print(base+";"+split+";"+";".join(parts)+";[base]"+"".join(f"[p{i}]" for i in range(len(ph)))+f"amix=inputs={len(ph)+1}:normalize=0:dropout_transition=0,apad=whole_dur={t['duration']},atrim=0:{t['duration']}[v]")
PY
)
VOICE=$(python3 -I -c "import json;print(json.load(open('$TLF'))['voice']['file'])")
ffmpeg -y -hide_banner -loglevel error -i "$VOICE" -filter_complex "$FC" -map "[v]" -ar 48000 out/voice-placed.wav
VN=$(python3 -I -c "print(round(-23.5-($(loud out/voice-placed.wav)),2))")
ffmpeg -y -hide_banner -loglevel error -i out/voice-placed.wav -af "$ST,volume=${VN}dB,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=1" out/voice-proc.wav
VG=$(python3 -I -c "print(round(-17.5-($(loud out/voice-proc.wav)),2))")
# 2. mix: the score dips under the voice
ffmpeg -y -hide_banner -loglevel error -i out/voice-proc.wav -i out/music.wav -i out/sfx$TAG.wav -filter_complex "\
[0]$ST,volume=${VG}dB,asplit=2[v1][v2];\
[1]$ST,volume=0.6,atrim=0:$DUR[m];[m][v2]sidechaincompress=threshold=0.03:ratio=3.5:attack=40:release=700:makeup=1[md];\
[2]$ST,volume=1.0,atrim=0:$DUR[s];[md][s][v1]amix=inputs=3:normalize=0,afade=t=out:st=$(python3 -I -c "print($DUR-1.2)"):d=1.2[a]" -map "[a]" -ar 48000 out/mix.wav
I=$(loud out/mix.wav); GAIN=$(python3 -I -c "print(round(-16.0-($I),2))")
ffmpeg -y -hide_banner -loglevel error -i out/video$TAG.mp4 -i out/mix.wav \
  -filter_complex "[1]volume=${GAIN}dB,alimiter=limit=0.84:attack=5:release=50:level=disabled[a]" \
  -map 0:v -map "[a]" -c:v libx264 -preset slow -profile:v high -level:v 4.1 -refs 3 -crf 23 -maxrate 6M -bufsize 12M \
  -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest matijo-meuble$TAG.mp4
echo "matijo-meuble$TAG.mp4 (voix ${VN} dB puis ${VG} dB, mix à ${I} LUFS, gain ${GAIN} dB)"
