# « Du monde pour les fêtes ? » — voix off posée sur la vidéo d'origine (18 s)

La vidéo fournie n'est pas modifiée : montage, textes et logo restent tels quels (le flux vidéo est copié
sans réencodage). On ajoute seulement une voix off française, et la musique d'origine reste en fond.

| Scène | À l'écran | Voix off |
|---|---|---|
| 0 – 5,7 s | Du monde pour les fêtes ? | Vous recevez du monde pour les fêtes ? |
| 5,7 – 12 s | Besoin d'un coup de main ? Décrivez ce qu'il faut nettoyer. | Besoin d'un coup de main pour le ménage ? Décrivez ce qu'il faut nettoyer. |
| 12 – 18 s | Services au Luxembourg · Décrivez votre besoin · matijo.com | Trouvez un prestataire au Luxembourg. Rendez-vous sur Matijo point com. |

La voix se termine à 16,7 s. La musique d'origine, très basse (−34 LUFS), est remontée de 10 dB
et s'efface sous la voix ; le mixage final est à −16 LUFS.

Voix : ElevenLabs, voix Nico, modèle eleven_v4 (`assets/voice-fr.mp3`, non versionné). Texte envoyé :
> [warmly] [upbeat] Vous recevez du monde pour les fêtes ? [pause] Besoin d'un coup de main pour le ménage ? Décrivez ce qu'il faut nettoyer. [pause] Trouvez un prestataire au Luxembourg. [pause] Rendez-vous sur Matijo point com.

```
pip install numpy soundfile
python3 build.py          # → matijo-fetes-voix-fr.mp4
```
Textes, coupes et moments : `voice.json`. La vidéo d'origine se place dans `assets/source.mp4`.
