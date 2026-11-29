# Pub Matijo n° 2 — « On règle le problème », 29,6 s, 1080p

Deuxième pub, concept différent de `../matijo-promo` : typographie animée sur aplats de couleur,
autour de la signature du site, « On règle le problème. ». Le rendu reste image par image
(Playwright + ffmpeg).

## Déroulé
1. **Le problème** (bleu marine) — « Des travaux à la maison ? » puis deux cases à résoudre : trouver le bon pro, payer l'esprit tranquille.
2. **Décrivez votre besoin** (crème) — téléphone avec la demande qui se tape, tampon « Gratuitement. ».
3. **21 catégories** (bleu) — quatre métiers cités, compteur jusqu'à 21, bandeaux défilants avec les catégories du site.
4. **De vrais devis** (crème) — trois devis chiffrés, « estimations » barré, puis « Choisissez. ».
5. **Votre argent reste bloqué** (bleu marine) — fonds bloqués, validation, pro payé.
6. **Signature** (crème) — logo, « On règle le problème. », les deux cases cochées, matijo.com.

Tous les faits affichés viennent de matijo.com (publication gratuite, 21 catégories, vrais devis,
fonds bloqués jusqu'à validation, paiement Stripe, versement automatique après 7 jours sans litige).
Les noms et montants des devis sont des exemples fictifs.

## Fichiers
- `index.html` — la composition. `data-anim="nom durée début"` : `début` en secondes depuis le début de la scène, ou `@x` = x secondes de la voix off.
- `timeline.json` — scènes, coupes (couleur et sens du panneau), sous-titres karaoké, frappe, compteur, réglages musique, effets sonores.
- `render.cjs` — `node render.cjs 0 video-silent.mp4` rend la vidéo ; `node render.cjs 0 x 3.5,12` sort des images fixes.
- `synth-sfx.py` / `build-sfx.py` — effets sonores (effets Pixabay du skill media-use s'ils existent, sinon effets synthétisés), placés d'après `sfx` dans `timeline.json`.
- `mux.sh` — voix + musique + effets, mix ramené à −16 LUFS → `matijo-promo-2.mp4`.

## Voix et musique (ElevenLabs)
Flow : https://elevenlabs.io/app/flows/RSym2WNvBrpbSlXwj1b8
- **Voix** « Nico », français, 27,2 s : **prise A, generation `OauaR2OqQR0iqRA5oCq6`** → `assets/voice.mp3` (prise B : `CKFyjfyeZNO76zrRUDDx`).
- **Musique** instrumentale funk-pop 30 s (eleven_music_v2_5) : generation `1XEID0rO4GhUsQy06xsw` → `assets/music.mp3`.
  Introduction dépouillée jusqu'à 6,9 s, puis la rythmique entre : c'est la première coupe de la vidéo.

Les deux fichiers ne sont pas versionnés. Les URL signées s'obtiennent via l'outil ElevenLabs
`creative_get_generations` et pointent sur `elevenlabsusercontent.com` (domaine autorisé dans l'environnement « Par défaut »).

Texte de la voix :
> Des travaux à la maison ? Le plus dur, c'est de trouver le bon pro. Et de payer l'esprit tranquille.
> Sur Matijo, décrivez votre besoin, gratuitement.
> Plomberie, ménage, informatique, jardinage : vingt-et-une catégories de services, au Luxembourg.
> Recevez de vrais devis, pas des estimations.
> Choisissez. Votre argent reste bloqué : le pro est payé quand vous validez le travail.
> Matijo. On règle le problème. Rendez-vous sur matijo point com.

## Refaire le rendu
```
python3 synth-sfx.py sfx-synth   # seulement si les effets Pixabay sont absents
python3 build-sfx.py
node render.cjs 0 video-silent.mp4
bash mux.sh                      # → matijo-promo-2.mp4
```
Si une autre prise de voix est retenue, relever ses pauses avec
`ffmpeg -i assets/voice.mp3 -af silencedetect=noise=-35dB:d=0.22 -f null -`, puis ajuster dans
`timeline.json` les coupes (sur des dixièmes de seconde), les sous-titres et les mots, et dans
`index.html` les débuts `@x`.
