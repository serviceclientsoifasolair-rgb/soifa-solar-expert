---
name: animation-3d
description: Rendu 3D réaliste (Blender 5.3 / Cycles CPU + débruiteur OIDN) : produits, armoires, panneaux, studios, travellings, profondeur de champ, pour des animations propres et professionnelles.
---

# Animation 3D réaliste (Blender)

## Installation (testée)
`pip install bpy==5.3.0` (Blender en module Python, Python 3.13). Pas de GPU : Cycles CPU + débruitage OpenImageDenoise.

## Utilisation
- Scènes : `studio/blender3d/scenes.py` (studio sombre premium, éclairage par softbox et contours, sol miroir, armoire batterie stylisée sans marque, panneau solaire procédural, caméra avec profondeur de champ).
- Rendu d'un plan : `cd studio/blender3d && ./rendre_plan.sh hero 120 720x1280 20 ../demos/plan.mp4` (4 processus ; ~17 s par image à 540×960 / 32 échantillons ; prévoir ~30 min pour 4 s en 720p).
- Ajouter une scène : fonction `scene_xxx(n_frames)` dans `scenes.py` (objets, `camera()`, `key()`), puis l'ajouter au dictionnaire `__main__`.

## Vraie photo produit en studio 3D (recommandé, testé)
`PHOTO=studio/kit_studio_video/media/produits/1000124958.png python3 scenes.py photo DOSSIER --n 150 --frames 1-150 --samples 16 --res 720x1280`
(~10 s par image) puis `python3 habiller.py DOSSIER sortie.mp4 "Titre" "Sous-ligne"`. Le produit garde ses couleurs exactes (émission), le sol miroir, l'ombre, les contre-jours et la profondeur de champ rendent le plan réaliste. Mouvement de caméra limité (±7°) car la photo est plate.

## Règles
- Toujours afficher « rendu 3D » ou « illustration » ; un objet 3D stylisé ne doit pas imiter un produit réel d'une autre marque ni inventer des caractéristiques.
- Pour un produit réel : partir de la photo du catalogue (photo détourée posée en carte dans la scène 3D) ou demander des photos sous plusieurs angles.
- Coût : réserver le 3D aux plans « héros » (4 à 8 s) ; le reste en motion design.

## Vérification
Rendre d'abord les images 1 et N à 540×960 et les regarder (exposition, reflets, cadrage), puis le plan complet.
## Vraie photo produit en studio 3D (recommandé, testé)
`PHOTO=studio/kit_studio_video/media/produits/1000124958.png python3 scenes.py photo DOSSIER --n 150 --frames 1-150 --samples 16 --res 720x1280`
(~10 s par image) puis `python3 habiller.py DOSSIER sortie.mp4 "Titre" "Sous-ligne"`. Le produit garde ses couleurs exactes (émission), le sol miroir, l'ombre, les contre-jours et la profondeur de champ rendent le plan réaliste. Mouvement de caméra limité (±7°) car la photo est plate.

## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
