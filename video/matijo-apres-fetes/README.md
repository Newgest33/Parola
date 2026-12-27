# « La fête est finie. Le ménage, aussi ? » — voix off et musique posées sur la vidéo d'origine (18 s)

La vidéo fournie (720 × 1280, sans piste son) n'est pas modifiée : montage, textes et logo restent tels quels
(le flux vidéo est copié sans réencodage). On ajoute une voix off française et une musique.

| Scène | À l'écran | Voix off |
|---|---|---|
| 0 – 4 s | La fête est finie. Le ménage, aussi ? | Besoin d'un coup de main pour le ménage ? |
| 4 – 9 s | Sols. Surfaces. Un nouveau départ. Décrivez ce dont vous avez besoin. | Décrivez ce qu'il faut nettoyer. |
| 9 – 14 s | Vous cherchez un coup de main ? Découvrez les services de nettoyage. | Trouvez de l'aide au Luxembourg, avec Matijo. |
| 14 – 18 s | Une maison propre. Un esprit plus léger. · Décrivez votre besoin · matijo.com | Rendez-vous sur Matijo point com. |

La voix se termine à 16,3 s ; l'accord final de la musique tombe à 16,8 s.

## Pourquoi des phrases déjà enregistrées

Le compte ElevenLabs n'avait plus de crédits le jour du montage (voix refusée : « out of credits » ;
musique refusée : « Insufficient funds »). La voix off est donc assemblée à partir de phrases entières de la
voix Nico (eleven_v4) déjà enregistrées pour deux autres pubs, sans couper à l'intérieur d'une phrase :

- `assets/voice-fetes.mp3` = `../matijo-fetes-voix/assets/voice-fr.mp3` (phrases 1, 2 et 4) ;
- `assets/voice-demenagement.mp3` = `../matijo-demenagement-voix/assets/voice-fr.mp3` (phrase 3).

Texte prévu pour une prise neuve, quand les crédits seront revenus :
> [warmly] [upbeat] La fête est finie. [pause] Le ménage, aussi ? [pause] Sols, surfaces : un nouveau départ. [pause] Décrivez ce dont vous avez besoin. [pause] Vous cherchez un coup de main ? [pause] Découvrez les services de nettoyage sur Matijo. [pause] Une maison propre, un esprit plus léger. [pause] Matijo point com.

## Musique

Morceau instrumental ElevenLabs Music v2.5 de la première pub Matijo (generation `TllqqpTeyoBkx3i7RuKL`,
flow `oVc7cJhJkaBvOpl461Mq`, 30 s, 110 BPM, ré majeur), remonté pour ce film :

- lecture ralentie de 1,8 % (108 BPM) : les coupes de 4 s, 9 s et 14 s tombent sur un temps ;
- introduction douce pendant la première scène ; le rythme entre exactement sur la coupe de 4 s ;
- un seul raccord, sur une barre de mesure (12,9 s), vers les deux dernières mesures du morceau ;
- l'accord final tombe à 16,8 s, juste après « Matijo point com », puis s'éteint.

Mixage : voix vers −19,5 dB, musique vers −30 dB sous la voix et −25 dB entre les phrases, ensemble à −16 LUFS.

```
pip install numpy soundfile
python3 build.py          # → matijo-apres-fetes-fr.mp4
```
Phrases, moments et réglages de la musique : `voice.json`. Les fichiers audio et la vidéo d'origine
(`assets/source.mp4`) ne sont pas versionnés.
