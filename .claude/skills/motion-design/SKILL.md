---
name: motion-design
description: Créer des animations 2D programmées propres (titres, cartes, compteurs, jauges, graphiques, interfaces) avec le moteur PIL/numpy du studio.
---

# Motion design (moteur PIL/numpy)

## Outils
- `studio/kit_studio_video/projets/deux_maisons/core.py` : fond aurore, panneaux de verre dépoli, texte lumineux, révélation de texte, logo sur plaque, maison 3D filaire.
- `projets/karim_amina_1min/film.py` : cartes blanches, pastilles, graphiques en barres, batterie, jauge, boutons de fin.
- Rendu : `./render.sh` (4 parties parallèles, ~0,15 s par image), assemblage `concat`.

## Pièges connus
- Dessiner la transparence sur une image RGB et coller avec `paste(calque, pos, calque)`.
- Toujours `max(0, …)` sur les coordonnées des rectangles animés (sinon erreur PIL).
- Polices : seulement celles installées (Inter Display, JetBrains Mono) — vérifier les chemins.

## Vérification
Planche d'images clés avant rendu ; image finale relue à 100 %.
## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
