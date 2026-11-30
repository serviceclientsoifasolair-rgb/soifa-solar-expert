---
name: sous-titrage
description: Sous-titres : découpage ≤ 34 caractères calé sur la voix, SRT et VTT, incrustation lisible en bas de l'écran, mots-clés mis en valeur.
---

# Sous-titrage

## Outils (testés)
- `soifa_studio.soustitres.ecrire([(début, durée, texte_écran)], base)` → `base.srt` + `base.vtt`.
- Incrustation : fonction `caption()` des films (pastille sombre, y = 1745, Inter Bold 44).
- Transcription d'une vidéo existante : Speko `audio_transcribe` (API, coût à annoncer) ; Whisper inaccessible ici.

## Règles
Orthographe relue ; « SoifaSolaïR » à l'écran ; zone sûre réseaux sociaux respectée.

## Vérification
Aucune ligne > 34 caractères ; sous-titre visible pendant toute la phrase.
## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
