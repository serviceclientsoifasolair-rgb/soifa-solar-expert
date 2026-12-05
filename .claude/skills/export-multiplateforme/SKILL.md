---
name: export-multiplateforme
description: Décliner une vidéo en 9:16, 16:9, 1:1 et 4:5 et en durées 6 à 180 s, avec mise en page adaptée (pas un simple recadrage).
---

# Export multiplateforme

## Méthodes
1. **Vraie mise en page** (meilleure) : re-rendre au format visé (compositions Remotion `-16x9`, `-1x1` ; moteur PIL avec W, H adaptés ; Blender avec `--res`).
2. **Habillage rapide** (testé) : `python3 -m soifa_studio.export MASTER.mp4 base 16x9 1x1 4x5` → fond flouté du master + master centré + logo sur carte.
3. **Durées courtes** (6/15/30 s) : re-monter à partir des scènes (accroche + 1 démonstration + appel à l'action), pas d'accélération.

## Formats
TikTok, Shorts, Reels : 1080×1920 · YouTube : 1920×1080 · carré 1080×1080 · vertical 1080×1350. 4K : possible en rendu (lent sur CPU).

## Vérification
`qc` sur chaque fichier avec le bon `--format`.
## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
