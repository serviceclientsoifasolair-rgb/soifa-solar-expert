---
name: detourage-intelligent
description: Détourer un produit (photo sur fond uni) et le mettre en scène en vidéo 2,5D : studio, ombre, reflet, travelling, reflet lumineux, textes fournis.
---

# Détourage intelligent

## Outils (testés)
- `soifa_studio.photo2video.detourer(photo)` : canal alpha si présent, sinon OpenCV GrabCut + plus grande composante + lissage. Idéal pour les photos catalogue sur fond blanc.
- `python3 -m soifa_studio.photo2video PHOTO OUT.mp4 --titre "…" --ligne "…"` : vidéo 9:16 (studio, ombre de contact, reflet au sol, travelling + parallaxe, reflet lumineux, particules).
- Personnes : `effets-vfx` (MediaPipe). rembg/SAM2 : modèles inaccessibles (GitHub releases et Hugging Face bloqués).

## Règles
Ne jamais modifier l'apparence réelle du produit ; textes = uniquement description et points forts du catalogue. Pas de faux 360° sans photos multi-angles.

## Vérification
Regarder le PNG détouré sur fond sombre et sur fond clair (franges, morceaux manquants).
## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
