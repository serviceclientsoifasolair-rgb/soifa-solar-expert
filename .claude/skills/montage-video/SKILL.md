---
name: montage-video
description: Monter une vidéo : assemblage des parties, transitions, synchronisation voix-image, ajout de la piste audio finale, extraits de rushes sans réutilisation.
---

# Montage vidéo

## Commandes
- Assemblage : `ffmpeg -f concat -safe 0 -i list.txt -c copy video_muette.mp4`.
- Muxage final : `livrer.sh` (vidéo copiée + AAC 256 kb/s 48 kHz + `+faststart`).
- Lecture de rushes : classe `Clip` (`kit_studio_video/scripts/coul.py`) : recadrage, plein cadre, flou par zones, ralenti.
- Registre obligatoire : `studio/kit_studio_video/media/usage.json` (fichier, début, fin, vidéo) — ne jamais réutiliser un extrait.

## Règles rushes
Inventaire préalable (planche ffmpeg de 12 images par fichier) ; couper/flouter toute autre marque, étiquettes, codes-barres, visages d'ouvriers, documents ; ne jamais utiliser 1000154970 ni 1000154969 ; voir PROMPT_CLAUDE_CODE.md §3.

## Vérification
Durée vidéo = durée audio (± 0,1 s), `qc` OK, quelques images de l'export final regardées.
## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
