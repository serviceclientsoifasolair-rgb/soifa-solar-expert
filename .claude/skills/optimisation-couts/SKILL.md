---
name: optimisation-couts
description: Réduire les coûts de production : rendu local, réutilisation des voix et des scènes, rendu sélectif, annonce des coûts d'API avant usage.
---

# Optimisation des coûts

## Gratuit (local)
Moteur PIL/numpy, Remotion, Blender/Cycles CPU, OpenCV, MediaPipe, ffmpeg, musique composée par le code.

## Payant (demander l'accord avant)
Speko (voix Cartesia, transcription) : facturé à l'usage par le compte Speko. Générateurs vidéo IA des connecteurs (ElevenLabs, Adobe, Canva, Picsart…) : crédits du compte, jamais sans accord.

## Bonnes pratiques
- Réutiliser les phrases déjà générées (`vo/`), ne régénérer que le texte modifié.
- Rendu sélectif : `python3 film.py part.mp4 t0 t1` pour une scène, puis re-concat.
- 3D réservée aux plans héros ; aperçus à 540×960 avant le rendu final.
## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
