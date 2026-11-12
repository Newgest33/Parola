# Promo Matijo.com — 30 s, 1080p

Composition HTML rendue image par image (Playwright + ffmpeg), dans l'esprit HyperFrames.

## Fichiers
- `index.html` — la composition (5 scènes, sous-titres). Prévisualiser : servir le dossier en http et ouvrir `index.html?t=12.5`.
- `timeline.json` — tous les minutages (scènes, sous-titres, mots du karaoké, frappe, transition, décalage de la voix). À ajuster sur la narration.
- `render.cjs` — `node render.cjs 0 video-silent.mp4` rend la vidéo ; `node render.cjs 0 x 3.5,12` sort des images fixes.
- `build-sfx.py` — effets sonores (depuis `.claude/skills/media-use/audio/assets/sfx`, licence Pixabay ; à défaut, les effets synthétisés de `synth-sfx.py`, dossier `sfx-synth/`).
- `synth-sfx.py` — repli : synthétise les 8 effets avec ffmpeg seul (`python3 synth-sfx.py sfx-synth`).
- `build-pad.py` — nappe musicale synthétisée.
- `mux.sh [voix.mp3]` — assemblage final : vidéo + musique (`assets/music.mp3`, à défaut la nappe synthétisée) baissée sous la voix + effets + voix, mix ramené à −16 LUFS.
- `assets/` — logo officiel (SVG), police Bricolage Grotesque (Google Fonts, OFL).

## Mise en scène
- Transitions : un panneau bleu marine (liserés bleu et vert) balaie l'écran à chaque changement de scène ; la coupe a lieu quand il couvre toute l'image.
- Sous-titres karaoké : chaque mot s'allume quand le narrateur le prononce (`words` dans `timeline.json`, en secondes audio).
- Fond : grille qui dérive lentement ; scène finale avec halo qui respire et reflet sur le bouton.
- Animations enchaînées sur un même élément (`data-anim="a …, b …"`) : seule la première remplit « avant » ; les suivantes ne s'appliquent qu'à partir de leur début.

## Voix off et musique (ElevenLabs)
Flow : https://elevenlabs.io/app/flows/oVc7cJhJkaBvOpl461Mq
- **Voix** « Nico », français, 28 s, nœud TTS `oamdAD8DEitXgr5F1VNq`, **prise 1, generation `pMMa4thWlxoSFnYZXenh`** → `assets/voice.mp3`.
- **Musique** instrumentale 30 s (eleven_music_v2_5, ré majeur, ~110 BPM), generation `TllqqpTeyoBkx3i7RuKL` → `assets/music.mp3`.

Les deux fichiers ne sont pas versionnés. Les URL signées s'obtiennent via l'outil ElevenLabs `creative_get_generations`
(flow + generation ci-dessus) et pointent sur `elevenlabsusercontent.com`, qui doit figurer dans les domaines
autorisés de l'environnement Claude Code (c'est le cas de l'environnement « Par défaut »).

Le montage est calé sur les vraies pauses de la prise 1 (`silencedetect`, temps vidéo = temps audio + `voice_offset`) :
fin de « rattraper ? » 3,84 s · « Matijo. » 6,05 s · « gratuit. » 9,14 s · « scolaire. » 16,10 s · « travail. » 22,43 s · fin 27,95 s.

```
python3 synth-sfx.py sfx-synth   # seulement si les effets Pixabay du skill media-use sont absents
python3 build-sfx.py && python3 build-pad.py
node render.cjs 0 video-silent.mp4
bash mux.sh                      # → matijo-promo.mp4
```

Si une autre prise est retenue : `ffmpeg -i assets/voice.mp3 -af silencedetect=noise=-35dB:d=0.25 -f null -`
donne les pauses entre phrases ; reporter les débuts de scène (sur des images entières, multiples de 1/30 s),
les sous-titres et les mots dans `timeline.json`, puis relancer le rendu.
