---
name: animation-technique-solaire
description: Animations pédagogiques d'énergie solaire : flux panneaux → onduleur → batterie → appareils, jour/nuit, réseau/batterie, protections AC/DC, comparaisons de configurations.
---

# Animation technique solaire

## Contenu autorisé
Principes généraux exacts (kVA = puissance simultanée ; kWh = énergie stockée ; la batterie alimente la nuit ; l'onduleur hybride gère les sources ; protections AC/DC). Caractéristiques produit : uniquement celles du catalogue v19.
Jamais présenter une animation comme un plan électrique certifié : mention « schéma pédagogique ».

## Outils
- Flux lumineux, jauges, réservoirs, timelines 24 h : `deux_maisons/film.py` (gauge, tank, timeline, curve).
- Profils de consommation : marqués « SIMULATION ».
- Rendu réaliste des équipements : `animation-3d`.

## Vérification
Relecture technique de chaque phrase (vrai en général ? écrit dans le catalogue ?) avant le rendu.
## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
