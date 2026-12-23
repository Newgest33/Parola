# « Les fêtes approchent. » — voix off et musique posées sur la vidéo d'origine (18 s)

La vidéo fournie (`.mov`, 720 × 1280) n'est pas modifiée : montage, textes et logo restent tels quels
(le flux vidéo est copié sans réencodage, dans un MP4). On ajoute une voix off française et une
nouvelle musique ; la bande-son d'origine (une musique très faible, −30 LUFS, qui s'éteint avant la fin)
est remplacée.

| Scène | À l'écran | Voix off |
|---|---|---|
| 0 – 4 s | Les fêtes approchent. Et les petits travaux s'accumulent ? | Les fêtes approchent. Et les petits travaux s'accumulent ? |
| 4 – 9 s | Montage. Réparation. Décrivez le service dont vous avez besoin. | Montage, réparation : décrivez le service dont vous avez besoin. |
| 9 – 14 s | Profitez enfin de vos proches. Trouvez de l'aide près de chez vous. | Trouvez de l'aide près de chez vous, et profitez enfin de vos proches. |
| 14 – 18 s | Vos projets. Plus simplement. · Demandez un devis · matijo.com | Demandez un devis sur Matijo point com. |

La voix se termine à 16,6 s.

## Musique

Morceau instrumental ElevenLabs Music v2.5 déjà produit pour la pub « meuble » (generation
`jIOBiQyjOyprhM00mfOj`, 40 s, 112 BPM), remonté pour ce film :

- lecture accélérée de 7 % (120 BPM, une mesure = 2 s), sans traitement autre qu'un changement de vitesse ;
- introduction calme pendant la première scène ; le rythme entre sur la coupe de 4 s ;
- cinq mesures plus loin, l'accord final tombe sur l'apparition du logo (14 s), et il est soutenu sous la
  dernière phrase avant un fondu de fin ;
- la coupe de 9 s tombe sur un temps.

Une musique neuve, aux couleurs des fêtes, a été demandée à ElevenLabs mais n'a pas pu être produite
(« Insufficient funds » : crédits du mois épuisés). Pour la remplacer plus tard : déposer le nouveau morceau
dans `assets/music.mp3` et ajuster le bloc `music` de `voice.json`.

Mixage : voix vers −19,5 dB, musique vers −29 dB sous la voix et −25 dB entre les phrases, ensemble à −16 LUFS.

## Voix

ElevenLabs, voix Nico, modèle eleven_v4 (`assets/voice-fr.mp3`, non versionné). Texte envoyé :
> [warmly] [upbeat] Les fêtes approchent. [pause] Et les petits travaux s'accumulent ? [pause] Montage, réparation : [pause] décrivez le service dont vous avez besoin. [pause] Trouvez de l'aide près de chez vous, [pause] et profitez enfin de vos proches. [pause] Demandez un devis sur Matijo point com.

```
pip install numpy soundfile
python3 build.py          # → matijo-petits-travaux-fr.mp4
```
Textes, coupes, moments et réglages de la musique : `voice.json`. La vidéo d'origine se place dans
`assets/source.mov`, la musique dans `assets/music.mp3` (copie de `../matijo-meuble/assets/music-raw.mp3`).
