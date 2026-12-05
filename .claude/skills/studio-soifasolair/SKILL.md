---
name: studio-soifasolair
description: Chef d'orchestre du SOIFASOLAÏR AI CREATIVE STUDIO V3.0 : analyse une demande (vidéo, campagne, visuel, effet) et enchaîne les compétences du studio dans le bon ordre. À utiliser pour toute demande audiovisuelle ou marketing de SoifaSolaïR.
---

# SOIFASOLAÏR AI CREATIVE STUDIO V3.0 — chef d'orchestre

## Quand l'utiliser
Toute demande de vidéo, publicité, campagne, visuel, effet sur vidéo existante, sous-titres ou déclinaison multiformat.

## Méthode (dans cet ordre)
1. **Brief** → compétence `marketing-digital` (cible, problème, solution, objections, canal, objectif).
2. **Vérité produit** → lire `studio/catalogue_v19/SOIFASOLAIR_Liste_produits_v19.csv` ; n'utiliser que ces descriptions et points forts.
3. **Concept et style** → `direction-artistique` (design nouveau à chaque vidéo, registre `studio/styles_utilises.md`).
4. **Script** → `scenarisation`, puis **découpage** → `storyboard`.
5. **Voix** → `voix-off` (Speko/Cartesia, une phrase par fichier, timings réels).
6. **Images** selon le besoin :
   - rendu réaliste de produit ou de lieu → `animation-3d` (Blender/Cycles) ;
   - photo produit du catalogue → `detourage-intelligent` puis `traitement-images` ;
   - schémas d'énergie → `animation-technique-solaire` ;
   - titres, cartes, interfaces → `motion-design` (moteur PIL) ou `remotion` (modèles React) ;
   - vidéo avec présentateur → `effets-vfx`.
7. **Montage** → `montage-video` ; **son** → `production-audio` ; **sous-titres** → `sous-titrage`.
8. **Contrôle** → `controle-qualite` (obligatoire, corriger avant livraison).
9. **Déclinaisons** → `export-multiplateforme` ; **textes** → `marketing-digital` ; **coûts** → `optimisation-couts`.
10. **Livraison** dans `studio/kit_studio_video/livraison/<nom>/` + commit sur la branche de travail. Ne jamais publier sur les comptes sans accord écrit.

## Une seule question au maximum
Après validation du concept, produire sans redemander. Signaler toute phrase ajoutée ou tout argument non validé.
## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
