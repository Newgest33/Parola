# « Un meuble à monter ? » — voix off posée sur la vidéo d'origine (20 s)

La vidéo fournie n'est pas modifiée : montage, textes et logo restent tels quels (le flux vidéo est copié
sans réencodage). On ajoute seulement une voix off, et la musique d'origine reste en fond.

| Scène | Français | Anglais |
|---|---|---|
| 0 – 5 s | Un meuble à monter ? | Furniture to assemble? |
| 5 – 10 s | Prenez une photo, notez votre commune, et joignez la notice si vous l'avez. | Take a photo, note your town, and attach the instructions if you have them. |
| 10 – 15 s | Sur Matijo, décrivez votre besoin pour trouver un prestataire au Luxembourg. | On Matijo, describe what you need to find a professional in Luxembourg. |
| 15 – 20 s | Rendez-vous sur Matijo point com. | Head to Matijo dot com. |

La voix se termine vers 17,5 s. La musique d'origine, très basse (−33,5 LUFS), est remontée de 10 dB
et s'efface sous la voix ; le mixage final est à −16 LUFS.

- **Français** : ElevenLabs, voix Nico (`assets/voice-fr.mp3`, non versionné).
- **Anglais** : Kokoro-82M en local, voix `bm_george`, « Matijo » prononcé à la française (ma-ti-jo).
  Modèle dans `../matijo-pros/models` (voir le README de ce dossier).

```
pip install numpy soundfile kokoro-onnx
python3 build.py fr       # → matijo-meuble-voix-fr.mp4
python3 build.py en       # → matijo-meuble-voix-en.mp4
```
Textes, moments et réglages : `voice.json`. La vidéo d'origine se place dans `assets/source.mp4`.
