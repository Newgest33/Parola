#!/usr/bin/env bash
# Assemble the final MP4 for one language: silent render + music bed + SFX + voice-over.
#   bash mux.sh fr   → matijo-pros-fr.mp4
# Voice: brought to a common loudness first, so every language is mixed the same way.
# Music: trimmed (and, if needed, slightly slowed) so the groove enters on the first cut; the sparse
# intro plays at a fixed level, the groove is side-chained under the voice. Settings: comp.json and
# lang/<lang>.timing.json. The mix is brought to -16 LUFS with a true-peak ceiling near -1.5 dBTP.
set -euo pipefail
cd "$(dirname "$0")"
L=${1:?usage: bash mux.sh <lang>}
j() { python3 -I -c "import json;c=json.load(open('comp.json'));t=json.load(open('lang/$L.timing.json'));l=json.load(open('lang/$L.json'));print($1)"; }
loud() { ffmpeg -hide_banner -i "$1" -af loudnorm=print_format=json -f null - 2>&1 | python3 -I -c "import sys,json,re;print(json.loads(re.search(r'\{[^{}]*\}\s*$',sys.stdin.read()).group(0))['input_i'])"; }
VOICE=$(j "l['voice']['file']"); MUSIC=$(j "c['music']['file']")
DUR=$(j "t['duration']"); OFFSET=$(j "int(t['voice_offset']*1000)")
TRIM=$(j "t['music']['trim']"); TEMPO=$(j "t['music']['tempo']"); IU=$(j "t['music']['intro_until']")
IG=$(j "c['music']['intro_gain_db']"); MV=$(j "c['music']['volume']"); TH=$(j "c['music']['duck_threshold']"); RA=$(j "c['music']['duck_ratio']")
XF=0.12
ST="aformat=sample_rates=48000:channel_layouts=stereo"
# voice: normalise the take, compress it, then bring the result to the same loudness in every language
VN=$(python3 -I -c "print(round($(j "c['voice']['normalize_lufs']")-($(loud "$VOICE")),2))")
ffmpeg -y -hide_banner -loglevel error -i "$VOICE" -af "$ST,volume=${VN}dB,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=1" out/voice-$L.wav
VG=$(python3 -I -c "print(round($(j "c['voice']['target_lufs']")-($(loud out/voice-$L.wav)),2))")
FC="[2]$ST,volume=${VG}dB,adelay=${OFFSET}|${OFFSET},apad=whole_dur=$DUR,atrim=0:$DUR[v];[v]asplit=2[v1][v2];\
[1]$ST,atrim=start=$TRIM,asetpts=PTS-STARTPTS,atempo=$TEMPO,apad=whole_dur=$DUR,atrim=0:$DUR,asplit=2[m1][m2];\
[m1]volume=${IG}dB,afade=t=in:d=0.4,afade=t=out:st=$IU:d=$XF[intro];\
[m2]volume=$MV,afade=t=in:st=$IU:d=$XF[body];[body][v2]sidechaincompress=threshold=$TH:ratio=$RA:attack=30:release=450:makeup=1[duck];\
[0]$ST,volume=0.3[s];[intro][duck][s][v1]amix=inputs=4:normalize=0[a]"
ffmpeg -y -hide_banner -loglevel error -i out/sfx-$L.wav -i "$MUSIC" -i out/voice-$L.wav -filter_complex "$FC" -map "[a]" -ar 48000 out/mix-$L.wav
# measure, then apply one static gain + limiter (no pumping)
I=$(loud out/mix-$L.wav); GAIN=$(python3 -I -c "print(round(-16.0-($I),2))")
ffmpeg -y -hide_banner -loglevel error -i out/video-$L.mp4 -i out/mix-$L.wav \
  -filter_complex "[1]volume=${GAIN}dB,alimiter=limit=0.84:attack=5:release=50:level=disabled[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest matijo-pros-$L.mp4
echo "matijo-pros-$L.mp4 (voix ${VN} dB puis ${VG} dB, mix à ${I} LUFS, gain ${GAIN} dB)"
