---
name: controle-qualite
description: Contrôle qualité obligatoire avant toute livraison : résolution, cadence, décodage complet, sonie, crête, passages noirs, images figées, planche visuelle, orthographe, exactitude.
---

# Contrôle qualité

## Automatique (testé)
`cd studio && python3 -m soifa_studio.qc VIDEO.mp4 --format 9x16` → JSON : résolution, ips, yuv420p, décodage complet, LUFS, crête, passages noirs, images figées, planche `_planche.png`, verdict OK / À CORRIGER.
Suite de tests de la boîte à outils : `python3 tests/run_tests.py`.

## Manuel
Regarder la planche ; relire l'orthographe de chaque texte écran ; vérifier prix, coordonnées, mentions « illustration / simulation » ; logo intact ; aucune autre marque ; synchronisation voix-image sur 3 points.

## Règle
Corriger et relancer le contrôle avant de livrer. Ne jamais annoncer « OK » sans l'avoir vérifié.
## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
