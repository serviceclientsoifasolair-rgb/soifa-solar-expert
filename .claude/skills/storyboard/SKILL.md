---
name: storyboard
description: Découper une vidéo plan par plan (timing calé sur la voix), puis valider par une planche d'images clés avant le rendu.
---

# Storyboard

## Méthode
1. Timing : `VOT` = début de chaque phrase (durée réelle du fichier + 1,1 à 1,3 s d'écart, jamais de chevauchement).
2. Scènes : `SC = [(début, fin, nom)]`, une scène commence 0,4 à 0,45 s avant sa phrase.
3. Synchroniser les apparitions sur les mots : `wt(i, "mot")` (instant où le mot est prononcé).
4. Planche : `python3 planche.py planche.png t1,t2,…` (images 270×480) et la regarder.

## Vérification
Aucun texte coupé, rien sous y = 1680 sauf les sous-titres, pas plus de 2 informations par écran.
## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
