# Pub Matijo « Un meuble à monter ? » — version retravaillée (vertical 1080×1920, 18 s)

Reprise de la vidéo fournie (20 s, images filmées de montage de meuble, textes incrustés, sans voix).
On garde les images, on refait tout le reste : mise en page aux couleurs Matijo, typographie de la marque,
vrai logo, rythme calé sur la musique, voix off et musique.

## Ce qui change
- **Images** : seule la partie haute de la vidéo d'origine est utilisée, là où il n'y a pas d'ancien texte.
  Six plans au lieu de trois scènes de 5 s, chaque coupe tombe sur un temps de la musique (112 BPM).
- **Textes** : panneau bleu marine sous l'image, titre en Bricolage Grotesque, barre de progression en trois parties.
  La partie « infos à préparer » devient une liste cochée qui suit la voix.
- **Fin** : logo officiel, « Décrivez votre besoin », bouton matijo.com qui apparaît sur l'accord final.
- **Son** : voix off française et musique, mixées à −16 LUFS.

| Temps | Partie | Voix off |
|---|---|---|
| 0 – 3,75 s | Un meuble à monter ? | « Un meuble à monter ? Gagnez du temps sur l'assemblage. » |
| 3,75 – 8,57 s | Les infos à préparer | « Préparez une photo du meuble, et votre commune. Ajoutez la notice, si vous l'avez. » |
| 8,57 – 13,39 s | Trouvez un prestataire | « Décrivez votre besoin. Matijo vous met en relation avec un prestataire. » |
| 13,39 – 18 s | Signature | « Matijo point com. » |

## Fichiers
- `timeline.json` — durée, plans (extrait de la source → place dans le film), repères des textes, voix, musique, effets.
- `plate.py` — découpe la source en images (`out/plate/`), recadrées, légèrement accentuées et étalonnées.
- `index.html` — la mise en page et les animations, calculées image par image.
- `render.cjs` — rendu image par image (Playwright + ffmpeg) → `out/video.mp4`.
- `audio.py` — montage de la musique (deux passages raccordés sur une mesure) et effets sonores.
- `mux.sh` — voix replacée phrase par phrase, musique qui s'efface sous la voix, encodage final pour téléphone.

## Fichiers non versionnés (à placer dans `assets/`)
- `source.mp4` — la vidéo d'origine fournie par Matijo.
- `voice-raw.mp3` — ElevenLabs, voix Nico, modèle eleven_v4 (flow `Hc4w58J6xwfhwaoc14ZT`, generation `eNS0azP51trD3kAJgSaw`). Texte envoyé :
  > [warmly] [upbeat] Un meuble à monter ? Gagnez du temps sur l'assemblage. [pause] Préparez une photo du meuble, et votre commune. Ajoutez la notice, si vous l'avez. [pause] Décrivez votre besoin. Matijo vous met en relation avec un prestataire. [pause] Matijo point com.
- `music-raw.mp3` — ElevenLabs Music v2.5, instrumental, 40 s, 112 BPM, do majeur (generation `jIOBiQyjOyprhM00mfOj`).

## Refaire le rendu
```
pip install numpy soundfile
python3 plate.py          # → out/plate/*.jpg
python3 audio.py          # → out/music.wav, out/sfx.wav
node render.cjs           # → out/video.mp4   (node render.cjs 4.6,13 → images fixes)
bash mux.sh               # → matijo-meuble.mp4
```
Vérification de la voix : `python3 ../matijo-pros/asr-check.py fr out/voice-placed.wav`.

## Version anglaise (`matijo-meuble-en.mp4`)
Même montage, mêmes images, même musique. Les textes à l'écran et la voix sont en anglais.
Le texte français de la vidéo d'origine est incrusté dans l'image : on ne peut pas le remplacer dans ce fichier,
la version anglaise part donc de cette mise en page retravaillée.

| Temps | À l'écran | Voix off |
|---|---|---|
| 0 – 3,75 s | Furniture to assemble? / Save time on assembly. | « Furniture to assemble? » |
| 3,75 – 8,57 s | What to prepare : A photo of the furniture, Your town, The instructions, if you have them | « Take a photo, note your town, and attach the instructions if you have them. » |
| 8,57 – 13,39 s | Find a professional / Describe what you need. | « On Matijo, describe what you need to find a professional in Luxembourg. » |
| 13,39 – 18 s | Describe what you need / matijo.com | « Head to Matijo dot com. » |

- `timeline-en.json` — même structure que `timeline.json`, avec `tag: "-en"`, un bloc `text` (tous les textes à l'écran),
  des repères recalés sur la voix anglaise et les réglages de la voix.
- `voice-en.py` — voix locale et gratuite (Kokoro, voix `bm_george`), une phrase à la fois → `assets/voice-en.wav`.
  « Matijo » est forcé à la française (ma-ti-jo, j doux) par remplacement de phonèmes.
  Les modèles Kokoro sont attendus dans `../matijo-pros/models/`.
- `index.html`, `render.cjs`, `audio.py` et `mux.sh` lisent la timeline donnée par la variable `TL`.

```
pip install kokoro-onnx
python3 voice-en.py                          # → assets/voice-en.wav
TL=timeline-en.json python3 audio.py         # → out/music.wav, out/sfx-en.wav
TL=timeline-en.json node render.cjs          # → out/video-en.mp4
TL=timeline-en.json bash mux.sh              # → matijo-meuble-en.mp4
```
Vérification de la voix : `python3 ../matijo-pros/asr-check.py en out/voice-placed.wav`.
