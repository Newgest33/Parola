# « Les paquets cadeaux, c'est votre spécialité ? » — voix off posée sur la vidéo d'origine (18 s)

Pub destinée aux prestataires. La vidéo fournie n'est pas modifiée : montage, textes et logo restent
tels quels (le flux vidéo est copié sans réencodage). On ajoute seulement une voix off française,
et la musique d'origine reste en fond.

| Scène | À l'écran | Voix off |
|---|---|---|
| 0 – 6,5 s | Les paquets cadeaux, c'est votre spécialité ? | Les paquets cadeaux, c'est votre spécialité ? |
| 6,5 – 13 s | Un pli précis. Un nœud soigné. | Un pli précis. Un nœud soigné. Ça se remarque. |
| 13 – 18 s | Proposez vos services d'emballage cadeau · matijo.com | Proposez vos services d'emballage cadeau, sur Matijo point com. |

La voix se termine à 16,8 s. La musique d'origine (−28 LUFS) est remontée de 3 dB
et s'efface sous la voix ; le mixage final est à −16 LUFS.

Voix : ElevenLabs, voix Nico, modèle eleven_v4 (`assets/voice-fr.mp3`, non versionné). Texte envoyé :
> [warmly] [upbeat] Les paquets cadeaux, c'est votre spécialité ? [pause] Un pli précis. Un nœud soigné. Ça se remarque. [pause] Proposez vos services d'emballage cadeau, sur Matijo point com.

```
pip install numpy soundfile
python3 build.py          # → matijo-emballage-voix-fr.mp4
```
Textes, coupes et moments : `voice.json`. La vidéo d'origine se place dans `assets/source.mp4`.
