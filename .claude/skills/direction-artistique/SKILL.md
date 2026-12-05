---
name: direction-artistique
description: Direction artistique SoifaSolaïR : choisir un style visuel nouveau à chaque vidéo (palette, typographies, transitions), cohérent avec la marque et lisible sur téléphone.
---

# Direction artistique

## Principes (retour direction du 30/11/2026)
- Les vidéos modèles sont « Coulisses d'une batterie V2 » et « Offre 12 fois V2 » : très lisibles, gros chiffres, une idée par écran, histoire concrète.
- Les animations doivent être **propres, réalistes et professionnelles** : privilégier le rendu 3D réaliste (`animation-3d`) et les vraies photos du catalogue ; éviter les schémas trop simples. Jamais de dessin enfantin.
- Un design **nouveau** à chaque vidéo. Styles déjà utilisés (ne pas refaire à l'identique) : plan technique, kraft et marine, graphite et orange, radiographie bleu nuit, studio noir 3D avec dominos, Aurore de verre, Ardoise et corail, sarcelle et jaune (offre 12 fois). Tenir à jour `studio/styles_utilises.md`.

## Livrable de cette étape
Une fiche de style : palette (5 couleurs RGB), polices installées (Inter Display, JetBrains Mono), règles de mise en page (marges ≥ 60 px, sous-titres vers y = 1745, zone sûre TikTok : rien d'important dans les 250 px du bas ni à droite au-delà de x = 960), type de transitions, ambiance musicale.

## Vérification
Planche de 12 à 14 images clés (`python3 planche.py`) regardée avant le rendu complet : lisibilité à 25 % de taille, contraste, logo sur fond clair.
## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
