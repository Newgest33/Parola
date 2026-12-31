# « Bonne année 2027 » — voix off et musique posées sur la vidéo d'origine (18,4 s)

La vidéo fournie (720 × 1280, 25 i/s, sans piste son) n'est pas modifiée : montage, textes et logo restent
tels quels (le flux vidéo est copié sans réencodage). On ajoute une voix off française et une musique.

| Scène | À l'écran | Voix off |
|---|---|---|
| 0 – 4,6 s | De nouvelles idées. De petits gestes, de grands projets. | De nouvelles idées. De petits gestes, de grands projets. |
| 4,6 – 9,2 s | De beaux projets à réaliser. Ensemble, allons de l'avant. | De beaux projets à réaliser. Ensemble, allons de l'avant. |
| 9,2 – 13,8 s | Et de vrais moments de joie. | Et de vrais moments de joie. Voilà ce que Matijo vous souhaite. |
| 13,8 – 18,4 s | Bonne année 2027 · Merci pour votre confiance. · matijo.com | Bonne année, et merci pour votre confiance. |

La voix se termine à 16,6 s ; l'accord final de la musique tombe à 17,25 s.

Deux fichiers sortent de `build.py` : `matijo-voeux-2027-fr.mp4` (voix et musique) et
`matijo-voeux-2027-musique.mp4` (musique seule).

## Voix

Le compte ElevenLabs n'avait plus de crédits le jour du montage (« out of credits »), et aucune phrase déjà
enregistrée avec la voix Nico ne convenait à des vœux. La voix est donc produite ici, gratuitement, par
Kokoro-82M (`voice.py`, voix française `ff_siwis`, vitesse 0,9 ; fichiers du modèle dans `../matijo-pros/models`).
C'est une voix féminine, différente de celle des autres pubs. Pour la refaire avec Nico : enregistrer le
même texte, le déposer dans `assets/`, et mettre à jour `voice` et les `seg` de `voice.json`.

## Musique

Morceau instrumental funk-pop ElevenLabs Music v2.5 de la pub « On règle le problème » (generation
`1XEID0rO4GhUsQy06xsw`, flow `RSym2WNvBrpbSlXwj1b8`, 30 s, 104 BPM), remonté pour ce film :

- vitesse ajustée de 0,3 % : une mesure dure 2,3 s, chaque scène fait exactement deux mesures ;
- introduction discrète (claquements de doigts, guitare) pendant la première scène, un peu remontée ;
- la batterie entre exactement sur la coupe de 4,6 s ; les coupes de 9,2 s et 13,8 s tombent sur un premier temps ;
- un seul raccord, sur la barre de mesure de 16,1 s, vers les deux derniers temps du morceau ;
- l'accord final tombe à 17,25 s, après la voix, puis s'éteint.

Mixage : voix vers −19,5 dB, musique vers −29 dB sous la voix et −24 dB entre les phrases, ensemble à −16 LUFS.

```
pip install kokoro-onnx numpy soundfile
python3 voice.py          # → assets/voice-fr.wav et les points de coupe dans voice.json
python3 build.py          # → matijo-voeux-2027-fr.mp4 et matijo-voeux-2027-musique.mp4
```
Phrases, moments et réglages de la musique : `voice.json`. Les fichiers audio et la vidéo d'origine
(`assets/source.mp4`) ne sont pas versionnés.
