---
name: production-publicitaire
description: Produire une publicité ou vidéo commerciale complète (concept → livrables) pour un produit, une offre, un service ou une campagne institutionnelle SoifaSolaïR.
---

# Production publicitaire

## Narration obligatoire
1. Accroche immédiate (≤ 3 s) · 2. Problème · 3. Solution · 4. Démonstration visuelle · 5. Avantages · 6. Confiance (arguments validés seulement) · 7. Appel à l'action (coordonnées autorisées).
Structure de marque : ouverture logo (0–5 s) → … → coordonnées animées → fin « S'abonner / J'aime / Partager ».

## Modèles disponibles
- Moteur PIL « film.py » : `studio/kit_studio_video/projets/deux_maisons/` (style sombre, 3 min) et `projets/karim_amina_1min/` (style clair, 1 min) — copier le dossier, changer `texts.py`, les scènes et la palette.
- Remotion : `studio/remotion/src/` (intro de marque configurable 9:16, 16:9, 1:1).
- Blender : `studio/blender3d/scenes.py` (plans réalistes).

## Exemple
« Vidéo 30 s armoire de stockage » → brief → 6 phrases de voix → plan 3D héros 5 s (Blender) + photo catalogue détourée + cartes avantages + coordonnées → QC → 9:16 + 1:1 + 16:9.

## Vérification
`python3 -m soifa_studio.qc VIDEO.mp4` doit répondre « OK » ; relire chaque texte écran contre le catalogue.
## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
