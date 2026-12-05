---
name: remotion
description: Créer et rendre des modèles vidéo Remotion (React → MP4) configurables par props, avec le Chromium local, pour intros, conclusions, cartes de prix, annonces multi-formats.
---

# Remotion

## Installation (testée le 30/11/2026)
- `studio/remotion/` : `npm install` (versions figées 4.0.290, React 18.3.1). Le site remotion.dev et les CDN sont bloqués ici ; npm fonctionne.
- Rendu avec le Chromium local (pas de téléchargement) : `node render.mjs <CompositionId> <sortie.mp4> '<props JSON>'`.
  Ex. : `node render.mjs IntroMarque-9x16 out/intro.mp4 '{"annonce":"Trois kits, trois prix"}'` → ~11 s pour 5 s de vidéo. Sortie normalisée en yuv420p.
- Compositions : `IntroMarque-9x16`, `IntroMarque-16x9`, `IntroMarque-1x1` (src/Root.jsx).

## Ajouter un modèle
Créer `src/MonModele.jsx` (useCurrentFrame, interpolate, spring), l'enregistrer dans `Root.jsx` avec `defaultProps`, un `<Composition>` par format.

## Limites
`/plugin` indisponible : les Skills Remotion officiels ne s'installent pas ; ce dossier les remplace. Pas d'accès aux polices Google en ligne : utiliser Inter (installée).

## Vérification
`python3 -m soifa_studio.qc out/x.mp4 --format 9x16`.
## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
