---
name: production-audio
description: Bande son complète : musique originale composée en numpy, effets sonores, chaîne voix, ducking, normalisation -16 LUFS / -1,5 dBTP, signature sonore.
---

# Production audio

## Outils
- `soifa_studio.audio` : `voix()`, `couper_silences()`, `mix(musique, voix, effets, out)`.
- Compositions musicales de référence : `projets/deux_maisons/audio.py` (88 BPM, fa mineur, pads + verre FM) et `projets/karim_amina_1min/audio.py` (104 BPM, si bémol, piano + pizzicato). Nouvelle musique à chaque vidéo.
- Effets : whoosh, ting, tick, relay, stamp, bell, pop, click.

## Normes
Voix -16 LUFS, musique -22, effets -24 ; ducking `sidechaincompress` ratio 6 ; final -16 LUFS, crête ≤ -1,5 dBTP.
Droits : tout est composé par le code (exploitation commerciale libre). Aucune musique ou voix externe sans licence.
Demucs, AudioCraft, Whisper : modèles inaccessibles ici.

## Vérification
`ffmpeg -i mix.wav -af loudnorm=print_format=summary -f null -`.
## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
