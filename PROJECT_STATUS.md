# État du projet — SOIFA SOLAR EXPERT

_Dernière mise à jour : 2026-11-29_

## Résumé

| Élément | État |
|---|---|
| Module 01 — Bilan énergétique | **V1.0 terminée**, en attente de validation par SoifaSolaïR |
| Branche | `feature/estimation-energetique-v1` |
| Pull Request | Ouverte vers `main`, **non fusionnée** (validation requise) |
| Tests | 24/24 moteur, 22/22 navigateur, 0 violation axe-core WCAG 2.1 AA ([TEST_REPORT.md](TEST_REPORT.md)) |
| Mise en ligne publique | **Non faite** : en attente d'autorisation |
| Prévisualisation privée | Artifact claude.ai privé (visible uniquement par le propriétaire du compte) : https://claude.ai/artifact/VMEkNrRhLDAd3ftXpMSTh5 |
| PR #1 (premier prototype) | Remplacée par cette version ; peut être fermée après validation |

## Décisions prises
- Application 100 % statique (HTML/CSS/JS natif), fonctionnant aussi en `file://` : scripts classiques et espace de noms `window.SoifaExpert` (les modules ES ne se chargent pas en `file://`).
- Mode de calcul « standard » par défaut. Le coefficient de fonctionnement n'est jamais appliqué automatiquement : c'est un choix explicite du client, affiché dans les hypothèses.
- Puissances du catalogue indicatives, choisies parmi les valeurs courantes. Climatiseurs : 9 000 BTU ≈ 800 W, 12 000 ≈ 1 100 W, 18 000 ≈ 1 700 W, 24 000 ≈ 2 300 W électriques.
- Durées par défaut des réfrigérateurs et congélateurs exprimées en **heures effectives de compresseur** (par exemple 6 h de jour et 4 h de nuit pour un réfrigérateur), indiquées comme hypothèse.
- Nom et île obligatoires avant l'ouverture de WhatsApp ; tout le reste est facultatif.
- Données personnelles non sauvegardées sans consentement.
- Couleur WhatsApp assombrie (#0F7A38) pour respecter le contraste WCAG AA.
- Logo : fichier original non modifié. La marge transparente du fichier est compensée en CSS (taille d'affichage), sans retouche de l'image.

## Limites connues
1. **Valeurs indicatives** : les puissances et durées par défaut sont des moyennes. Elles ne remplacent pas un relevé réel (c'est signalé au client).
2. **Lien WhatsApp** : au-delà d'environ 4 000 caractères, le message est automatiquement condensé, puis réduit au projet et au bilan. Le récapitulatif complet reste disponible via « Copier ». L'ouverture effective de WhatsApp dépend de l'appareil du client ; elle n'a été testée qu'en simulation (aucun message réel envoyé).
3. **Sauvegarde locale** : propre à un navigateur sur un appareil. Indisponible en navigation privée stricte (l'application fonctionne quand même, sans reprise).
4. **Pas de transmission automatique** : par conception, le client envoie lui-même le message. SoifaSolaïR ne reçoit rien tant que le client n'a pas appuyé sur « Envoyer ».
5. **Copie dans le presse-papiers** : nécessite HTTPS sur certains navigateurs. Une solution de secours est prévue ; en dernier recours, le texte de l'aperçu est sélectionnable.
6. **Tests navigateur** : réalisés sous Chromium (moteur d'Android Chrome). Safari iOS et Firefox n'ont pas été testés automatiquement ; un test manuel sur iPhone est recommandé.
7. **Puissance simultanée** : somme simple des appareils cochés (toutes unités comprises), hors pointes de démarrage. Ce n'est pas un dimensionnement d'onduleur.
8. Le logo original pèse 291 Ko (2016 × 448 px). Une version allégée pour le web pourrait accélérer le chargement sur réseau lent, mais seulement si SoifaSolaïR fournit ou approuve une telle version.
9. Langue unique : français.
10. **Aperçu claude.ai** : le cadre de prévisualisation bloque l'impression (`window.print()`). Le bouton « Imprimer ou enregistrer en PDF » ne fonctionne donc que dans l'application réellement hébergée ou ouverte dans un navigateur. La sauvegarde locale de l'aperçu est propre à claude.ai.

## Prochaines étapes proposées
1. Le responsable teste le parcours complet sur Android et sur tablette (lien de prévisualisation privé).
2. Corrections éventuelles demandées, puis validation.
3. Fusion de la PR dans `main` (après accord), puis mise en ligne (après accord).
4. Fermeture de la PR #1 (prototype).
