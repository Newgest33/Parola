# « Un robinet qui goutte ? » — voix off posée sur la vidéo d'origine (19,2 s)

La vidéo fournie n'est pas modifiée : montage, textes et logo restent tels quels (le flux vidéo est copié
sans réencodage). On ajoute seulement une voix off française, et la musique d'origine reste en fond.
La pub tutoie, la voix aussi.

| Scène | À l'écran | Voix off |
|---|---|---|
| 0 – 4 s | Un robinet qui goutte ? Ce petit bruit qu'on finit par remarquer. | Un robinet qui goutte ? Ce petit bruit qu'on finit par remarquer. |
| 4 – 8,4 s | Décris le problème. Ajoute ta commune à ta demande. | Décris le problème, et ajoute ta commune. |
| 8,4 – 13,2 s | Trouve un prestataire. Matijo te met en relation au Luxembourg. | Trouve un prestataire : Matijo te met en relation. |
| 13,2 – 19,2 s | Un plombier au Luxembourg ? Décris ton besoin · matijo.com | Un plombier au Luxembourg ? Décris ton besoin sur Matijo point com. |

La voix se termine à 17,4 s. La musique d'origine (−28 LUFS) est remontée de 4 dB
et s'efface sous la voix ; le mixage final est à −16 LUFS.

Voix : ElevenLabs, voix Nico, modèle eleven_v4 (`assets/voice-fr.mp3`, non versionné). Texte envoyé :
> [warmly] [upbeat] Un robinet qui goutte ? Ce petit bruit qu'on finit par remarquer. [pause] Décris le problème, et ajoute ta commune. [pause] Trouve un prestataire : Matijo te met en relation. [pause] Un plombier au Luxembourg ? Décris ton besoin sur Matijo point com.

```
pip install numpy soundfile
python3 build.py          # → matijo-robinet-voix-fr.mp4
```
Textes, coupes et moments : `voice.json`. La vidéo d'origine se place dans `assets/source.mp4`.
