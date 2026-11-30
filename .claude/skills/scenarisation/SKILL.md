---
name: scenarisation
description: Écrire le script et la voix off d'une vidéo SoifaSolaïR : phrases courtes, une phrase par fichier audio, arguments validés uniquement.
---

# Scénarisation

## Règles d'écriture
- Français naturel et correct ; phrases de 6 à 18 mots ; une idée par phrase.
- Texte envoyé à la voix : « Souafa Solaire », nombres en lettres si besoin (« onze kVA »). Texte écran : « SoifaSolaïR », chiffres.
- Si trop long : réécrire, ne pas accélérer la voix.
- Exemples de personnes possibles (prénoms inventés) uniquement marqués « exemple illustratif » ; jamais de faux témoignage.

## Format du fichier `texts.py`
```python
VO = [("v00", "Texte voix…"), ...]
def screen(s): return s.replace("Souafa Solaire", "SoifaSolaïR")
```
## Vérification
Lister à la direction toute phrase ou tout argument ajouté hors des arguments validés.
## Règles de marque (toujours)
- Logo : uniquement `studio/kit_studio_video/LOGO_SOIFASOLAIR_officiel.png`, redimensionné proportionnellement, posé sur fond clair si le fond est sombre (`soifa_studio.logo_carte`). Jamais redessiné, recoloré, déformé ni imité par IA.
- Nom écrit « SoifaSolaïR » ; en voix off écrire « Souafa Solaire ». Slogan : « Nous construisons. Nous équipons. Nous alimentons. »
- Coordonnées autorisées uniquement : WhatsApp +33 7 45 01 69 13 · Comores +269 487 10 26 / +269 337 07 33 · serviceclientsoifasolair@gmail.com · www.soifasolair.com.
- Jamais : prix, promotions, garanties, financements, certifications, témoignages, statistiques ou caractéristiques non validés ; jamais de nom de ville ou de village (dire « aux Comores ») ; jamais d'autre marque visible (sauf « nos partenaires Solis et Deye »).
- Toute simulation, illustration ou rendu 3D est indiqué à l'écran (« SIMULATION », « illustration », « rendu 3D »).
- Source de vérité produits : `studio/catalogue_v19/` (catalogue v19 + `SOIFASOLAIR_Liste_produits_v19.csv`). Règles complètes : `studio/kit_studio_video/PROMPT_CLAUDE_CODE.md`.
