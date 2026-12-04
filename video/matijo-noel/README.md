# Film de Noël Matijo — « Une étoile sur la vitre » (vertical 1080×1920, 33 s)

Court film pour Instagram et Facebook, destiné aux prestataires qui décorent les vitrines :
dessin sur verre, mise en scène de produits, pose de décorations. Occasion : les ouvertures
dominicales des 6 et 13 décembre 2026 à Luxembourg-Ville (information fournie par Matijo).

## Les cinq plans
| Temps | Plan | Voix off |
|---|---|---|
| 0 – 3,4 s | La rue, la nuit, sous la neige. Carton « MATIJO présente », puis « Luxembourg-Ville, décembre 2026 ». Vitrine éteinte. | — |
| 3,4 – 10,2 s | Gros plan sur la vitre : un feutre blanc trace une étoile, puis une autre, puis tout le décor. La lumière monte. | « Une étoile, au feutre blanc. Puis une autre. Et toute la vitrine prend un air de fête. » |
| 10,2 – 17 s | La vitrine illuminée, guirlande, passants. Carton des dates. | « À Luxembourg-Ville, de nombreux commerces ouvrent les dimanches six et treize décembre. » |
| 17 – 23,8 s | Mise au point qui bascule : la vitrine devient floue derrière les questions et les trois métiers. | « Vous dessinez sur verre ? Vous décorez des vitrines ? Faites découvrir votre travail aux commerçants qui préparent les fêtes. » |
| 23,8 – 33 s | Signature : le logo officiel, « Proposez vos services sur », bouton matijo.com. | « Proposez vos services sur Matijo. Matijo point com. » |

Le texte important tient dans la zone que les applications laissent libre (hors des 250 px du haut
et des 360 px du bas). Les sous-titres ne s'affichent que là où l'écran ne porte pas déjà le texte.

## Fichiers
- `index.html` — l'image : décors en SVG, neige et lumières calculées image par image, textes animés.
- `timeline.json` — durée, plans, repères, placement de chaque phrase de la voix, sous-titres, dessins au feutre.
- `music.py` — la musique originale (ré majeur, dix mesures de 3,4 s) et les effets sonores, synthétisés avec numpy.
- `render.cjs` — rendu image par image (Playwright + ffmpeg, avec un léger grain de film).
- `mux.sh` — assemblage : voix découpée aux pauses et replacée, musique qui s'efface sous la voix, effets.

## Voix et musique
- **Voix** : ElevenLabs, Nico, français (flow https://elevenlabs.io/app/flows/HOhC8pTZJ5UCNrKi3bSZ,
  generation `uSvDppVwJjuOOIhzUSgH`) → `assets/voice-raw.mp3`, non versionné. Texte envoyé :

  > [warmly] [softly] Une étoile, au feutre blanc. [pause] Puis une autre. [pause] Et toute la vitrine prend un air de fête.
  > À Luxembourg-Ville, de nombreux commerces ouvrent les dimanches six et treize décembre.
  > Vous dessinez sur verre ? Vous décorez des vitrines ? Faites découvrir votre travail aux commerçants qui préparent les fêtes.
  > Proposez vos services sur Matijo.
  > Matijo point com.

- **Musique** : composée et synthétisée ici par `music.py`, donc libre de droits. Célesta seul au début,
  cordes, basse, grelots et glockenspiel quand la vitrine s'allume, accord final sur le logo.
  (La génération de musique ElevenLabs était saturée ce jour-là.)

## Refaire le rendu
```
pip install numpy soundfile
python3 music.py          # → out/music.wav, out/sfx.wav
node render.cjs           # → out/video.mp4   (node render.cjs 4.6,13 → images fixes)
bash mux.sh               # → matijo-noel-vitrines.mp4
```
Aperçu dans un navigateur : servir le dossier en http et ouvrir `index.html?t=12.5`.
Vérification de la voix (Whisper lit 30 s au plus, donc en deux moitiés de `out/voice-placed.wav`) :
`python3 ../matijo-pros/asr-check.py fr out/asr-a.wav`.
Une phrase trop douce se remonte avec `"gain_db"` dans `timeline.json`.
