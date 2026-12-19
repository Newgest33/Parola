# « Les cartons, c'est fait. » — voix off posée sur la vidéo d'origine (20 s)

La vidéo fournie n'est pas modifiée : montage, textes et logo restent tels quels (le flux vidéo est copié
sans réencodage). On ajoute seulement une voix off française, et la musique d'origine reste en fond.

| Scène | À l'écran | Voix off |
|---|---|---|
| 0 – 5 s | Les cartons, c'est fait. Et pour les transporter ? | Les cartons, c'est fait. Et pour les transporter ? |
| 5 – 11 s | Vous avez un déménagement prévu ? Trouvez de l'aide au Luxembourg. | Vous avez un déménagement prévu ? Trouvez de l'aide au Luxembourg, avec Matijo. |
| 11 – 15 s | Deux adresses. Une date. Décrivez votre déménagement. | Deux adresses, une date : décrivez votre déménagement. |
| 15 – 20 s | On passe aux cartons ? Demandez un devis · matijo.com | Demandez un devis sur Matijo point com. |

La voix se termine à 18 s. La musique d'origine (−23 LUFS) est baissée de 3,5 dB
et s'efface sous la voix ; le mixage final est à −16 LUFS.

Voix : ElevenLabs, voix Nico, modèle eleven_v4 (`assets/voice-fr.mp3`, non versionné). Texte envoyé :
> [warmly] [upbeat] Les cartons, c'est fait. Et pour les transporter ? [pause] Vous avez un déménagement prévu ? Trouvez de l'aide au Luxembourg, avec Matijo. [pause] Deux adresses, une date : décrivez votre déménagement. [pause] Demandez un devis sur Matijo point com.

```
pip install numpy soundfile
python3 build.py          # → matijo-demenagement-voix-fr.mp4
```
Textes, coupes et moments : `voice.json`. La vidéo d'origine se place dans `assets/source.mp4`.
