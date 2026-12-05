---
name: effets-vfx
description: Effets visuels sur une vidéo existante (présentateur) : détourage de la personne, texte derrière elle, flou automatique des visages, stabilisation, débruitage — MediaPipe CPU.
---

# Effets VFX

## Outils (testés)
- `python3 -m soifa_studio.vfx texte IN.mp4 OUT.mp4 "SOLAIRE"` : texte derrière la personne (modèle selfie_segmenter).
- `python3 -m soifa_studio.vfx visages IN.mp4 OUT.mp4` : floute les visages détectés (règle : visages des ouvriers).
- `python3 -m soifa_studio.vfx stab IN.mp4 OUT.mp4` : stabilisation vidstab 2 passes.
- `soifa_studio.vfx.debruiter_audio` : afftdn.
- Modèles : `studio/modeles_ia/` (téléchargés depuis storage.googleapis.com par `studio/setup_studio.sh`).

## Limites
Testé techniquement sur un extrait sans personne (aucun rush de présentateur disponible au 30/11/2026) : à valider sur votre première vidéo. SAM2, Real-ESRGAN et les modèles Hugging Face sont inaccessibles (réseau) et demandent un GPU.

## Vérification
Regarder 10 images de sortie : contour propre, aucun visage d'ouvrier lisible, aucune marque tierce.
## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
