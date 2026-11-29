# Matijo ad 2 — “Get it fixed.” (English version), 29.4 s, 1080p

English version of `../matijo-promo-2` (« On règle le problème »): same six scenes, same music,
all on-screen text and the voice-over in English. Wording follows the English site
(https://matijo.com/en): “Get it fixed.”, “free of charge”, “real quotes, not estimates”,
“your money stays held”, “the pro is paid when you approve the work”.

## Differences from the French project
- `index.html` — texts translated, every `@x` start timed on the English voice; headline sizes adjusted for English lengths.
- `timeline.json` — cuts, subtitles, karaoke words, typing, counter and sound cues for the English voice.
- `voice.json` — the script, the voice and the forced pronunciation, read by `../matijo-pros/tts-local.py`.
- `retime.py` — moves every timing from one voice take to another (used when the voice changed).
- `mux.sh` — brings the voice to a fixed loudness before mixing; output is `matijo-promo-2-en.mp4`.
- Quote amounts use the English format (€120). Names and amounts on the quotes are fictional examples.

## Voice and music
- **Voice: generated locally, free**, with the open Kokoro-82M model (Apache-2.0 weights), British voice
  `bm_george`, speed 1.18 → `assets/voice.wav` and `words.json`.
- **Music**: same ElevenLabs track as the French version, generation `1XEID0rO4GhUsQy06xsw` → `assets/music.mp3`.

### Pronunciation of “Matijo”
The name must sound as in French, “ma-ti-jo” with a soft j. English voices read it “ma-TIDGE-oh”
(`matˈɪdʒəʊ`), so `voice.json` replaces those sounds with `matiʒˈəʊ` (soft j, closed “oh”).
An independent speech recogniser (Whisper small, `../matijo-pros/asr-check.py`) hears the finished video as
“On Matizhou, describe what you need … Matizhou, get it fixed. Visit matizhou.com.”

History: the first version used the ElevenLabs voice “James” (`kHUsi3JLpwDyttbfMAJ0`, generation
`Mw7bJSO5dhwbsTrY4O29`), which anglicised the name. Re-recording three sentences with the name in IPA
between slashes (generation `oK9hHd5QwuaCwtP7G0Ak`) was unreliable: the model dropped a word and read
a slash aloud. The local voice replaced it.

Voice-over text:
> Need work done at home? The hardest part is finding the right pro. And paying with peace of mind.
> On Matijo, describe what you need, free of charge.
> Plumbing, cleaning, I.T. services, gardening: twenty-one service categories, in Luxembourg.
> Get real quotes, not estimates.
> Choose. Your money stays held: the pro is paid when you approve the work.
> Matijo. Get it fixed. Visit matijo dot com.

## Re-render
```
python3 ../matijo-pros/tts-local.py --spec voice.json   # voice (install Kokoro as described in ../matijo-pros/README.md)
python3 synth-sfx.py sfx-synth                          # only when the Pixabay effects are missing
python3 build-sfx.py
node render.cjs 0 video-silent.mp4
bash mux.sh                                             # → matijo-promo-2-en.mp4
```
After changing the voice (speed, pauses, another voice), keep a copy of `timeline.json` and `index.html`
from before, generate the voice, then run `python3 retime.py old-timeline.json old-index.html words.json`.
