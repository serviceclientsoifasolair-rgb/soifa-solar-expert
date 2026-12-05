---
name: voix-off
description: Générer la voix off officielle (Cartesia 2f8e82c4-cb94-4e6d-8b6a-29bf58ceb60a, fr-FR, vitesse 0,88–0,92) via Speko, une phrase par fichier, nettoyage et timings.
---

# Voix off

## Procédure (testée)
1. Outil Speko `audio_synthesize` : `{"text": "...", "intent": {"language": "fr-FR"}, "voice": "2f8e82c4-cb94-4e6d-8b6a-29bf58ceb60a", "speed": 0.9, "constraints": {"allowedProviders": {"tts": ["cartesia"]}}}`.
2. Le WAV est enregistré dans `tool-results/` (fichier `mcp-Speko-blob-*.wav`) ; vérifier `provider == cartesia`.
3. Couper les silences (`soifa_studio.audio.couper_silences`), ranger dans `vo/`.
4. Réutiliser une phrase déjà générée quand c'est le même texte (ex. la fin d'abonnement).

## Coût
Speko est un service payant à l'usage : annoncer le nombre de phrases avant une grosse génération. Aucune voix clonée. Piper/Kokoro/Coqui : modèles inaccessibles (Hugging Face bloqué).

## Vérification
Écouter / transcrire la première phrase : « Souafa Solaire » bien prononcé.
## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
