# Feuille de route — SOIFA SOLAR EXPERT

SOIFA SOLAR EXPERT a vocation à devenir le logiciel professionnel de SoifaSolaïR SARL.
Seul le module 01 est développé. Les autres modules sont **planifiés, pas commencés** : ne pas les développer sans demande explicite.

| N° | Module | Statut | Réutilisera |
|---|---|---|---|
| 01 | Bilan énergétique | ✅ V1.0 livrée (en validation) | — |
| 02 | Dimensionnement photovoltaïque | 🔜 Planifié | Bilan (kWh/jour, part de jour), données d'ensoleillement |
| 03 | Dimensionnement des batteries | 🔜 Planifié | Consommation nocturne, autonomie souhaitée |
| 04 | Sélection des onduleurs | 🔜 Planifié | Puissance simultanée, pointes de démarrage |
| 05 | Protections et câblage électrique | 🔜 Planifié | Résultats des modules 02 à 04 |
| 06 | Simulation de production solaire | 🔜 Planifié | Module 02, données météo |
| 07 | Études techniques professionnelles | 🔜 Planifié | Modules 01 à 06 |
| 08 | Génération interne des devis | 🔜 Planifié | Usage **interne uniquement** : les prix ne doivent jamais apparaître dans le module client 01 |
| 09 | Gestion des dossiers clients | 🔜 Planifié | Nécessitera un stockage sécurisé (serveur) : décision et autorisation préalables |
| 10 | Assistance technique intelligente | 🔜 Planifié | À cadrer (coût, confidentialité) avant toute intégration |

## Principes d'architecture pour les modules futurs

- Un module = `nom.html` + `assets/js/nom/` + `assets/css/nom.css`, avec un lien ajouté au registre de `index.html`.
- Réutiliser `assets/js/commun/` (format, DOM sûr, stockage) et `assets/css/soifa.css`.
- Moteurs de calcul purs, testables sous Node, et séparés de l'interface.
- Échange de données entre modules : prévoir un format JSON versionné du bilan (par exemple l'export de l'état du module 01), à définir avec le module 02.
- Les modules internes (08, 09) devront être séparés de l'application publique destinée aux clients.

## Améliorations envisagées pour le module 01 (à valider)
- Export/import du bilan au format fichier (JSON) pour le transmettre à l'équipe ou le reprendre sur un autre appareil.
- Mode hors ligne installable (PWA) pour les zones à connexion faible.
- Profils d'usage types (maison, boutique, restaurant…) proposant une liste d'appareils de départ.
- Version en comorien (shikomori) et en anglais.
- Champs pour photographier les plaques signalétiques (nécessite une réflexion sur la transmission des images).
