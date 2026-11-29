# CLAUDE.md — instructions permanentes du projet SOIFA SOLAR EXPERT

Ce fichier est lu automatiquement par Claude Code au début de chaque session.
Lire aussi : `PROJECT_STATUS.md` (état actuel), `ROADMAP.md` (modules futurs), `TEST_REPORT.md` (derniers tests).

## Contexte

- Propriétaire : **SoifaSolaïR SARL**, énergie solaire et équipements professionnels, France – Comores.
- Slogan officiel : « Nous construisons. Nous équipons. Nous alimentons. »
- Produit : **SOIFA SOLAR EXPERT**, futur logiciel professionnel modulaire. Le module 01 (bilan énergétique, `estimation.html`) est en version 1.0.
- Langue : **tout en français** (interface, messages, documentation, commits).
- Le responsable travaille surtout depuis un **téléphone Android et une tablette** : toujours penser mobile d'abord.

## Règles commerciales (impératives)

1. **Aucun prix** dans l'application ni dans les messages : ni kits, ni panneaux, ni batteries, ni onduleurs, ni installation, ni prix fournisseurs, marges, remises, estimations financières ou promesses de financement. Un test automatique vérifie l'absence de ces termes dans le code et l'interface.
2. Le bilan est une **estimation préliminaire**, jamais une étude technique définitive. L'avertissement technique officiel doit rester affiché (texte dans `assets/js/estimation/app.js`, constante `AVERTISSEMENT`).
3. Ne jamais recommander automatiquement un onduleur, une puissance en kVA ou une économie chiffrée.
4. Numéro WhatsApp officiel : **+33 7 45 01 69 13** (`33745016913`), défini dans `assets/js/config.js`. Le bouton s'intitule exactement « Envoyer à SoifaSolaïR sur WhatsApp ». Ne jamais prétendre qu'un message a été envoyé automatiquement.
5. **Logo officiel** : `assets/img/logo-soifasolair.png` est le fichier original. Ne jamais le redessiner, le recadrer, le recompresser ou le modifier (empreinte SHA-256 vérifiée par `tests/e2e.test.js`).

## Règles techniques

- HTML5, CSS3, JavaScript natif, SVG. **Aucune dépendance d'exécution**, aucun framework, aucun serveur, aucune API payante, aucun compte client.
- L'application doit fonctionner en `file://` **et** sur un hébergement statique. Donc : scripts classiques (pas de modules ES), espace de noms global `window.SoifaExpert`.
- Les modules de calcul (`format.js`, `catalogue.js`, `calcul.js`, `conseils.js`, `message.js`) sont **purs et testables sous Node** (enveloppe UMD). Ne pas y accéder au DOM.
- Affichage : toujours via `SoifaExpert.dom.h()` / `textContent`. **Jamais d'`innerHTML` avec des données saisies.**
- CSP stricte dans `estimation.html` : pas de script ni de style en ligne. Les styles dynamiques passent par `element.style.setProperty()`.
- Aucun arrondi dans les calculs ; arrondir uniquement à l'affichage (`format.js`).
- Couleurs de marque : vert #075E56, turquoise #00A69C, jaune #FFD600, anthracite #1E1E1E, gris clair #F5F7FA. Respecter un contraste WCAG AA (≥ 4,5:1 pour le texte).
- Cibles tactiles ≥ 40 px, aucun défilement horizontal de 360 à 1440 px.
- Données personnelles : non sauvegardées sans consentement explicite (case « Mémoriser mes coordonnées »).

## Architecture

```
assets/js/config.js        configuration générale
assets/js/commun/          modules réutilisables par tous les futurs modules
assets/js/estimation/      module 01 (un dossier par module)
assets/css/soifa.css       socle visuel commun ; un fichier CSS par module
index.html                 registre des modules (ajouter une carte par module livré)
```

Un futur module N = une page `<nom>.html` + `assets/js/<nom>/` + `assets/css/<nom>.css`, en réutilisant `commun/` et `soifa.css`. Ne pas développer les modules 02 à 10 sans demande explicite (voir `ROADMAP.md`).

## Tests (à lancer avant chaque commit)

```bash
node tests/calcul.test.js     # 24 tests, aucune dépendance
node tests/e2e.test.js        # 21 tests navigateur (Playwright ; axe-core facultatif via AXE_PATH)
CAPTURES=1 node tests/e2e.test.js   # régénère docs/captures/
```

Les tests 1 à 10 du cahier des charges sont couverts : ne jamais les supprimer ni les affaiblir pour obtenir un résultat vert.

## Git et autorisations

- Travailler sur une branche de fonctionnalité (`feature/...`) et ouvrir une Pull Request. **Ne jamais fusionner dans `main` sans validation** du responsable.
- Demander l'autorisation avant toute dépense, intégration payante, modification sensible, publication publique (GitHub Pages compris), modification des autorisations ou fusion dans `main`.
- Commits clairs, en français. Aucune donnée confidentielle dans les commits.
- Après chaque évolution importante, mettre à jour : `CHANGELOG.md`, `PROJECT_STATUS.md`, `TEST_REPORT.md` (et `ROADMAP.md` si besoin).
