#!/usr/bin/env bash
# Assemble the final MP4: silent render + music bed + SFX + voice-over (assets/voice.mp3).
# Music (assets/music.mp3): the sparse intro plays at a fixed level; from "intro_until" on, the
# groove is side-chained under the voice. Settings live in timeline.json ("music", "voice_offset").
# The mix is brought to -16 LUFS (web/social target) with a true-peak ceiling near -1 dBTP.
set -euo pipefail
cd "$(dirname "$0")"
VOICE=${1:-assets/voice.wav}
j() { python3 -I -c "import json;t=json.load(open('timeline.json'));print($1)"; }
DUR=$(j "t['duration']"); OFFSET=$(j "int(t['voice_offset']*1000)")
IU=$(j "t['music']['intro_until']"); IG=$(j "t['music']['intro_gain_db']"); MV=$(j "t['music']['volume']")
TH=$(j "t['music']['duck_threshold']"); RA=$(j "t['music']['duck_ratio']"); XF=0.12
ST="aformat=sample_rates=48000:channel_layouts=stereo"
[ -f "$VOICE" ] || { echo "voix absente : $VOICE introuvable" >&2; exit 1; }
[ -f assets/music.mp3 ] || { echo "musique absente : assets/music.mp3 introuvable" >&2; exit 1; }
# voice: normalise the take, compress it, then bring the result to -18 LUFS whatever the source level
loud() { ffmpeg -hide_banner -i "$1" -af loudnorm=print_format=json -f null - 2>&1 | python3 -I -c "import sys,json,re;print(json.loads(re.search(r'\{[^{}]*\}\s*$',sys.stdin.read()).group(0))['input_i'])"; }
VN=$(python3 -I -c "print(round(-23.5-($(loud "$VOICE")),2))")
ffmpeg -y -hide_banner -loglevel error -i "$VOICE" -af "$ST,volume=${VN}dB,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=1" voice-proc.wav
VG=$(python3 -I -c "print(round(-18.0-($(loud voice-proc.wav)),2))")
FC="[2]$ST,volume=${VG}dB,adelay=${OFFSET}|${OFFSET},apad=whole_dur=$DUR,atrim=0:$DUR[v];[v]asplit=2[v1][v2];\
[1]$ST,apad=whole_dur=$DUR,atrim=0:$DUR,asplit=2[m1][m2];\
[m1]volume=${IG}dB,afade=t=in:d=0.3,afade=t=out:st=$IU:d=$XF[intro];\
[m2]volume=$MV,afade=t=in:st=$IU:d=$XF[body];[body][v2]sidechaincompress=threshold=$TH:ratio=$RA:attack=30:release=450:makeup=1[duck];\
[0]$ST,volume=0.3[s];[intro][duck][s][v1]amix=inputs=4:normalize=0[a]"
ffmpeg -y -hide_banner -loglevel error -i sfx.wav -i assets/music.mp3 -i voice-proc.wav -filter_complex "$FC" -map "[a]" -ar 48000 mix-raw.wav
# measure, then apply one static gain + limiter (no pumping)
I=$(loud mix-raw.wav)
GAIN=$(python3 -I -c "print(round(-16.0-($I),2))")
ffmpeg -y -hide_banner -loglevel error -i video-silent.mp4 -i mix-raw.wav \
  -filter_complex "[1]volume=${GAIN}dB,alimiter=limit=0.84:attack=5:release=50:level=disabled[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest matijo-promo-2-en.mp4
echo "matijo-promo-2-en.mp4 (mix à ${I} LUFS, gain ${GAIN} dB)"
