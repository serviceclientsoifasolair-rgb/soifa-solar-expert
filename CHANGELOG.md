# Historique des modifications — SOIFA SOLAR EXPERT

Format inspiré de « Keep a Changelog ». Dates au format AAAA-MM-JJ.

## [1.0.0] — 2026-11-29 — Module 01 : bilan énergétique intelligent

Branche `feature/estimation-energetique-v1`, en attente de validation (non fusionnée).

### Ajouté
- Parcours client en 5 étapes avec barre de progression, retour arrière sans perte et validation à chaque étape.
- Étape 1 : 9 types de projet et 6 objectifs.
- Étape 2 : catalogue de 41 appareils en 6 catégories, avec recherche, filtres et appareils personnalisés.
- Étape 3 : quantité, puissance, heures de jour et de nuit, fonctionnement simultané, observations ; mode avancé (coefficient de fonctionnement ou consommation mesurée) ; périodes jour/nuit modifiables ; durées décimales ; duplication et suppression ; messages d'erreur clairs.
- Étape 4 : tableau de bord (8 indicateurs), graphique jour/nuit, répartition par catégorie, classement des appareils les plus énergivores, conseils à règles explicites, hypothèses, avertissement technique.
- Étape 5 : coordonnées (champs facultatifs signalés), aperçu du message, lien WhatsApp vers +33 7 45 01 69 13 (format condensé automatique pour les listes longues).
- Sauvegarde locale avec reprise, réinitialisation, copie du récapitulatif, impression et PDF.
- Fenêtre de confirmation intégrée (suppression, retrait multiple, réinitialisation), au lieu de `window.confirm()`.
- Page d'accueil `index.html` (registre des modules).
- Architecture modulaire : `assets/js/commun/` réutilisable et un dossier par module.
- Tests : 24 tests du moteur (Node) et 22 tests de bout en bout (Chromium), plus un audit d'accessibilité axe-core.
- Documentation : README, CLAUDE.md, ROADMAP, PROJECT_STATUS, TEST_REPORT, captures d'écran et exemple de PDF.

### Remplacé
- Le premier prototype `estimation.html` (PR #1, page unique) est remplacé par cette version.
- Le logo redimensionné du prototype est remplacé par le **fichier original non modifié** (`assets/img/logo-soifasolair.png`).
