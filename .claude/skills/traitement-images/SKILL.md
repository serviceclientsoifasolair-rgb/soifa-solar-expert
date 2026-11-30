---
name: traitement-images
description: Préparer des images (photos catalogue, rushes) : extraction depuis les PDF, redimensionnement, netteté, couleurs, floutage de zones sensibles.
---

# Traitement d'images

## Outils
- Pages du catalogue en images : `pdftoppm -r 150 -png studio/catalogue_v19/SOIFASOLAIR_Catalogue_Complet_v19.pdf pages/p` (pages raster ~910×1287 : qualité moyenne ; demander les photos originales `03_Images_produits_par_collection/` pour la vidéo).
- OpenCV / PIL : recadrage, `unsharp`, correction de couleurs, flou par zones.
- Agrandissement : seulement interpolation lanczos + netteté (Real-ESRGAN inaccessible ici).

## Règles
Flouter étiquettes, codes-barres, numéros de série, références de modèles fournisseurs, textes chinois, documents ; aucune autre marque que SoifaSolaïR, Solis, Deye.

## Vérification
Comparer avant/après à 100 % ; aucune déformation des proportions.
## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
