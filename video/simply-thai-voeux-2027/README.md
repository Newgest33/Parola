# Simply Thai Massage, « Belle année 2027 » : voix off et musique posées sur la vidéo d'origine (20 s)

La vidéo fournie (720 × 1280, 25 i/s, sans piste son) n'est pas modifiée : montage, textes et logo restent
tels quels (le flux vidéo est copié sans réencodage). On ajoute une voix off française et une musique.

| Scène | À l'écran | Voix off |
|---|---|---|
| 0 – 4,7 s | Une nouvelle année pour prendre soin de soi. | Une nouvelle année, pour prendre soin de soi. |
| 4,7 – 9,85 s | Des instants de paix et des moments à partager. | Des instants de paix, et des moments à partager. |
| 9,85 – 14,4 s | Merci pour votre confiance tout au long de l'année. | Merci pour votre confiance, tout au long de l'année. |
| 14,4 – 20 s | Simply Thai Massage · Belle année 2027 · Paix, bonheur et sérénité. | Simply Thai Massage vous souhaite une belle année : paix, bonheur et sérénité. |

La voix se termine à 19,4 s. Deux fichiers sortent de `build.py` : `simply-thai-voeux-2027-fr.mp4`
(voix et musique) et `simply-thai-voeux-2027-musique.mp4` (musique seule).

## Voix

Le compte ElevenLabs n'avait plus de crédits le jour du montage. La voix est produite ici, gratuitement, par
Kokoro-82M (`voice.py`, voix française féminine `ff_siwis`, vitesse 0,85 ; fichiers du modèle dans
`../matijo-pros/models`). Le nom du salon est donné au synthétiseur sous la forme « Simmpli Taille Massage »
(champ `say`) pour qu'il soit prononcé « simm-pli taï ». Le mot « Paix » dit seul était mal compris par la
reconnaissance vocale ; il est donc rattaché à la phrase des vœux.

## Musique

Musique originale, écrite et synthétisée par `music.py` (numpy seul, aucun échantillon) : cordes pincées sur
une ligne pentatonique en ré majeur, nappe douce, basse discrète, bol chantant et accord égrené sur le carton
final. Quatre mesures de 4,85 s : les mesures 2, 3 et 4 commencent sur les trois fondus de l'image
(4,85 / 9,70 / 14,55 s).

Mixage : voix vers −20 dB, musique environ 11 dB sous la voix et 6,5 dB entre les phrases, ensemble à −16 LUFS
(version musique seule à −18 LUFS).

```
pip install kokoro-onnx numpy soundfile
python3 voice.py          # → assets/voice-fr.wav et les points de coupe dans voice.json
python3 music.py          # → out/music.wav
python3 build.py          # → les deux MP4
```
Phrases, moments et réglages : `voice.json`. La vidéo d'origine (`assets/source.mov`) et les fichiers audio
ne sont pas versionnés.
