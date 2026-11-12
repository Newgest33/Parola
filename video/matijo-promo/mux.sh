#!/usr/bin/env bash
# Assemble the final MP4: silent render + music bed (ducked under the voice) + SFX + voice-over.
# Music: assets/music.mp3 when present, else the synthesized pad (build-pad.py). Voice: assets/voice.mp3.
# The mix is brought to -16 LUFS (web/social target) with a true-peak ceiling near -1 dBTP.
set -euo pipefail
cd "$(dirname "$0")"
VOICE=${1:-assets/voice.mp3}
DUR=$(python3 -I -c "import json;print(json.load(open('timeline.json'))['duration'])")
OFFSET=$(python3 -I -c "import json;print(int(json.load(open('timeline.json')).get('voice_offset',0.25)*1000))")
if [ -f assets/music.mp3 ]; then BED=assets/music.mp3; BEDVOL=0.55; else BED=pad-norm.wav; BEDVOL=0.9; fi
FADE="afade=t=in:d=0.4,afade=t=out:st=$(python3 -I -c "print($DUR-1.6)"):d=1.6"
STEREO="aformat=sample_rates=48000:channel_layouts=stereo"
if [ -f "$VOICE" ]; then
  OUT=matijo-promo.mp4
  # voice: gentle high-pass, light compression, +7 dB; bed: side-chained to the voice
  FC="[2]$STEREO,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=1,volume=7dB,adelay=${OFFSET}|${OFFSET},apad=whole_dur=$DUR,atrim=0:$DUR[v];[v]asplit=2[v1][v2];\
[1]$STEREO,volume=$BEDVOL,apad=whole_dur=$DUR,atrim=0:$DUR,$FADE[m];[m][v2]sidechaincompress=threshold=0.015:ratio=8:attack=30:release=450:makeup=1[md];\
[0]$STEREO,volume=0.3[s];[md][s][v1]amix=inputs=3:normalize=0[a]"
  INPUTS=(-i sfx.wav -i "$BED" -i "$VOICE")
else
  OUT=matijo-promo-sans-voix.mp4
  echo "voix absente : $VOICE introuvable" >&2
  FC="[1]$STEREO,volume=$BEDVOL,apad=whole_dur=$DUR,atrim=0:$DUR,$FADE[m];[0]$STEREO,volume=0.3[s];[m][s]amix=inputs=2:normalize=0[a]"
  INPUTS=(-i sfx.wav -i "$BED")
fi
ffmpeg -y -hide_banner -loglevel error "${INPUTS[@]}" -filter_complex "$FC" -map "[a]" -ar 48000 mix-raw.wav
# measure, then apply one static gain + limiter (no pumping)
I=$(ffmpeg -hide_banner -i mix-raw.wav -af loudnorm=print_format=json -f null - 2>&1 | python3 -I -c "import sys,json,re;print(json.loads(re.search(r'\{[^{}]*\}\s*$',sys.stdin.read()).group(0))['input_i'])")
GAIN=$(python3 -I -c "print(round(-16.0-($I),2))")
ffmpeg -y -hide_banner -loglevel error -i video-silent.mp4 -i mix-raw.wav \
  -filter_complex "[1]volume=${GAIN}dB,alimiter=limit=0.89:attack=5:release=50:level=disabled[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$OUT"
echo "$OUT (mix à ${I} LUFS, gain ${GAIN} dB)"
