# Matijo ad 2 — “Get it fixed.” (English version), 29.4 s, 1080p

English version of `../matijo-promo-2` (« On règle le problème »): same six scenes, same music,
all on-screen text and the voice-over in English. Wording follows the English site
(https://matijo.com/en): “Get it fixed.”, “free of charge”, “real quotes, not estimates”,
“your money stays held”, “the pro is paid when you approve the work”.

## Differences from the French project
- `index.html` — texts translated, every `@x` start re-timed on the English voice; headline sizes adjusted for English lengths.
- `timeline.json` — cuts, subtitles, karaoke words, typing, counter and sound cues for the English take; `voice_offset` 1.2 s; `voice_gain_db` and a lower `duck_threshold` because this voice is recorded louder.
- `mux.sh` — reads `voice_gain_db`; output is `matijo-promo-2-en.mp4`.
- Quote amounts use the English format (€120). Names and amounts on the quotes are fictional examples.

## Voice and music (ElevenLabs)
Flow: https://elevenlabs.io/app/flows/RSym2WNvBrpbSlXwj1b8
- **Voice** “James - UK commercial & narration” (`kHUsi3JLpwDyttbfMAJ0`), British English, 27.5 s.
  `assets/voice.mp3` is **take A, generation `Mw7bJSO5dhwbsTrY4O29`**, with the three sentences that say
  “Matijo” replaced by **generation `oK9hHd5QwuaCwtP7G0Ak`** (take B of the first recording: `eUNcxKNNOaumjriehdDo`).

### Pronunciation of “Matijo”
The English voice anglicised the name, so the three sentences that contain it were recorded again
with the name written in IPA between slashes, which eleven_v4 reads as a pronunciation:
`/matiˈʒo/` (as in French: “ma-ti-jo” with a soft j). Text sent:

> On /matiˈʒo/, describe what you need, free of charge.
> /matiˈʒo/. Get it fixed.
> Visit /matiˈʒo/ dot com.

The notation was only partly reliable: the clip dropped the word “On” and read one slash aloud
(“Visit slash Matijo dot com”), as an independent speech recogniser showed. The splice therefore keeps
the original “On” and cuts the spoken “slash” out:
take A 0–6.04 s crossfaded into clip 0.065–2.985 s, take A 8.94–23.43 s, clip 3.57–5.19 s,
take A 25.05–25.48 s, clip 5.64–5.909 s crossfaded into clip from 6.314 s; +0.9 dB on the clip.
Whisper small now hears: “On Matijo, describe what you need. … Matijo, get it fixed. Visit matijo.com.”
Check any new recording the same way (`../matijo-pros/asr-check.py`).

## Re-render
```
python3 synth-sfx.py sfx-synth   # only when the Pixabay effects are missing
python3 build-sfx.py
node render.cjs 0 video-silent.mp4
bash mux.sh                      # → matijo-promo-2-en.mp4
```
