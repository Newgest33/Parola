# Pub Matijo pour les prestataires — français, portugais, italien (1080p)

Une seule composition, trois langues. Les textes, la voix et le calage de chaque version vivent
dans `lang/` ; tout le reste est commun. Le rendu se fait image par image (Playwright + ffmpeg).

## Déroulé (six scènes, douze phrases de voix off)
1. **Le quotidien** — « Chercher des clients. Courir après les paiements. » barrés, puis « Et si vous faisiez simplement votre métier ? »
2. **Les demandes viennent à vous** — une demande de particulier arrive, tampon « Sans prospection. »
3. **Votre devis, vos tarifs** — un devis de 1 000 € se remplit et part.
4. **Paiement bloqué** — les 1 000 € sont bloqués avant le début du travail, puis versés à la validation.
5. **0 € d'inscription, 9 % de commission** — avec l'exemple du site : 1 000 € → 910 € pour le pro.
6. **Signature** — « Développez votre activité. », bouton « Créer mon profil · matijo.com ».

Tous les faits viennent de la page « Devenir prestataire » de matijo.com dans chaque langue
(`/become-a-provider`, `/pt/…`, `/it/…`) : pas de frais d'inscription, 9 % de commission sur les
missions payées, paiement bloqué puis versé à la validation ou 7 jours après la fin déclarée,
demandes reçues selon le métier et la zone, sans prospection. Le site précise qu'il ne promet
aucun volume de demandes : la pub ne montre donc qu'une seule demande et n'annonce aucun chiffre
d'activité. La demande et le devis affichés sont des exemples fictifs.

## Fichiers
- `index.html` — la composition. `data-t="clé"` prend son texte dans `lang/<code>.json` ;
  `data-anim="nom durée début"` où `début` est en secondes de scène ou `@ancre±d`
  (`p4` = début de la phrase 4, `p4e` = sa fin, `p4b` = un mot marqué) ; `data-fit` réduit la police si le texte est trop large.
- `comp.json` — commun : scènes, couleurs des coupes, réglages voix et musique, effets sonores.
- `lang/<code>.json` — textes à l'écran, phrases de la voix, mots marqués, sous-titres.
- `lang/<code>.words.json` — transcription horodatée de la prise (ElevenLabs Scribe).
- `lang/<code>.timing.json` — produit par `align.py` : ancres, coupes, sous-titres karaoké, placement de la musique.
- `align.py`, `render.cjs`, `synth-sfx.py`, `build-sfx.py`, `mux.sh` — voir « Refaire le rendu ».

## Voix et musique (ElevenLabs)
Flow : https://elevenlabs.io/app/flows/2cLrB5xAwduhnzoQsJly

| Langue | Voix | Prise retenue | Autre prise |
|---|---|---|---|
| Français | Nico (`MAZdzkb78f8SA7DNBT41`) | `jTFabqVojI7GPPLabqud` | `Xu8ZUCWnIqDtHnlkkEJM` |
| Portugais du Portugal | Dinis Voz (`RROBrqjHiRb8zmRgGV11`) | `B3kHNvLqwpHjYkdj1JCQ` | `1fVTI9h7iQs9XnYCbSq9` |
| Italien | Alfio - Voce fresca e moderna (`3arxYWHh1h73mJX4m0Fi`) | `qvKl64eTfgTLtluLM5oi` | `JwvYGxVK6gtdv53piJJa` |

Musique : pop-rock instrumentale 30 s (eleven_music_v2_5), generation `DNP1EbxiFXFZIY4scIJ0`.
Sa rythmique entre à 8,55 s ; `align.py` rogne le début pour qu'elle tombe sur la première coupe,
et ralentit légèrement le morceau en italien (voix plus longue) pour qu'il couvre toute la voix.

Les fichiers audio ne sont pas versionnés : `assets/voice-<code>.mp3` et `assets/music.mp3`. Les URL
signées s'obtiennent via l'outil ElevenLabs `creative_get_generations` et pointent sur
`elevenlabsusercontent.com` (domaine autorisé dans l'environnement « Par défaut »).

## Refaire le rendu
```
python3 synth-sfx.py sfx-synth          # effets sonores synthétisés, une fois
for L in fr pt it; do
  python3 align.py $L                   # calage depuis la voix et sa transcription
  python3 build-sfx.py $L
  node render.cjs $L                    # → out/video-$L.mp4   (node render.cjs fr 3.5,12 → images fixes)
  bash mux.sh $L                        # → matijo-pros-$L.mp4
done
```

## Ajouter une langue
1. Copier `lang/fr.json`, traduire `strings`, `phrases` et `subs`, ajuster `marks` (phrase, rang du mot) et `money`.
2. Générer la voix avec les douze phrases, l'enregistrer dans `assets/voice-<code>.mp3`.
3. Transcrire la prise avec Scribe et enregistrer les mots dans `lang/<code>.words.json`.
4. Lancer les quatre commandes ci-dessus. `align.py` s'arrête si la transcription diffère du texte.
