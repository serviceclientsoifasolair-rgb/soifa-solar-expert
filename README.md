# soifa-solar-expert

Dépôt de travail de **SoifaSolaïR SARL** — énergie solaire et équipements professionnels, France – Comores.

> Nous construisons. Nous équipons. Nous alimentons.

Contact : serviceclientsoifasolair@gmail.com

---

## SOIFA SOLAR EXPERT — Module 01 : Mon bilan énergétique

### Objectif

`estimation.html` permet à un particulier, un commerçant, une entreprise ou un membre de la diaspora de réaliser **en quelques minutes** le bilan de ses besoins électriques, sans connaissances techniques, puis de le **transmettre à SoifaSolaïR sur WhatsApp** (+33 7 45 01 69 13) pour demander une étude solaire.

L'application **ne présente aucun prix, tarif, marge ni estimation financière** : elle sert uniquement à qualifier les besoins énergétiques.

### Fonctionnement (parcours en 5 étapes)

| Étape | Contenu |
|---|---|
| 1. Projet | Type de projet (9 choix) et objectif du client (6 choix). |
| 2. Appareils | Catalogue de 41 appareils en 6 catégories (cartes avec icônes, recherche, filtres) + appareils personnalisés à nom libre. |
| 3. Utilisation | Pour chaque appareil : quantité, puissance unitaire (W), heures de jour, heures de nuit, fonctionnement simultané, observations, mode avancé. Périodes jour/nuit modifiables. Duplication et suppression. |
| 4. Résultats | Tableau de bord, graphique jour/nuit, répartition par catégorie, classement des appareils les plus énergivores, conseils, hypothèses, avertissement technique. Copie, impression et PDF. |
| 5. Envoi | Coordonnées (champs facultatifs signalés), aperçu du message, bouton « Envoyer à SoifaSolaïR sur WhatsApp ». |

Autres fonctions : barre de progression cliquable, retour arrière sans perte, **sauvegarde locale automatique** avec proposition de reprise, réinitialisation avec confirmation, copie du récapitulatif, impression/PDF propre, message WhatsApp condensé automatiquement si la liste est très longue.

### Formules utilisées

```
Puissance d'un groupe       P      = Quantité × Puissance unitaire (W)
Consommation de jour        Ejour  = Quantité × Puissance × Heures jour / 1000   (kWh)
Consommation de nuit        Enuit  = Quantité × Puissance × Heures nuit / 1000   (kWh)
Consommation journalière    Etotal = Ejour + Enuit
Mensuelle indicative        Emois  = Etotal × 30
Annuelle indicative         Eannée = Etotal × 365
Puissance installée         Σ P de tous les appareils
Puissance simultanée        Σ P des appareils cochés « peut fonctionner en même temps »
```

Aucun arrondi intermédiaire : seuls les affichages sont arrondis (kWh à 2 décimales, W à l'unité).

**Modes de calcul par appareil** (un seul mode actif, donc pas de double comptage) :

| Mode | Heures saisies | Calcul |
|---|---|---|
| Standard (par défaut) | heures de **fonctionnement effectif** | Q × P × h / 1000 |
| Coefficient | heures de **branchement** | Q × P × h × coefficient / 1000 |
| Mesuré | servent uniquement à répartir jour/nuit | Q × kWh mesurés par jour |

### Hypothèses techniques

- Journée 06:00–18:00 et nuit 18:00–06:00 par défaut, modifiables. Durées décimales acceptées (0,25 h = 15 min). Chaque durée est limitée à la longueur de sa période, et le total à 24 h.
- Puissances du catalogue **indicatives** (valeurs courantes), toujours modifiables et signalées « Puissance indicative à vérifier sur l'étiquette de votre appareil ».
- Climatiseurs : le calcul utilise la **puissance électrique absorbée (W)**, pas la puissance frigorifique en BTU (affichée pour information).
- Aucun coefficient n'est appliqué automatiquement. Les hypothèses réellement utilisées sont listées dans les résultats, l'impression et le message WhatsApp.
- La puissance simultanée n'est affichée que si le client a coché des appareils. Les pointes de démarrage des moteurs et compresseurs sont signalées, mais aucun onduleur ni aucune puissance en kVA n'est recommandé.

### Fichiers du projet

```
index.html                       Accueil : registre des modules
estimation.html                  Module 01 : bilan énergétique
assets/
  img/logo-soifasolair.png       Logo officiel (fichier original non modifié)
  css/soifa.css                  Socle visuel commun (couleurs, boutons, champs)
  css/estimation.css             Styles du module 01 (+ impression)
  css/accueil.css                Styles de la page d'accueil
  js/config.js                   Configuration : numéro WhatsApp, clé de sauvegarde
  js/commun/format.js            Lecture et affichage des nombres en français
  js/commun/dom.js               Construction sûre du DOM et icônes SVG
  js/commun/stockage.js          Sauvegarde locale protégée
  js/estimation/catalogue.js     Catalogue des appareils et catégories
  js/estimation/calcul.js        Moteur de calcul (fonctions pures)
  js/estimation/conseils.js      Moteur de conseils à règles explicites
  js/estimation/message.js       Récapitulatif texte et lien WhatsApp
  js/estimation/app.js           Interface et parcours en 5 étapes
tests/calcul.test.js             Tests du moteur (Node, aucune dépendance)
tests/e2e.test.js                Tests navigateur (Playwright)
docs/captures/                   Captures d'écran et exemple de PDF
CLAUDE.md, CHANGELOG.md, ROADMAP.md, PROJECT_STATUS.md, TEST_REPORT.md
```

Technologies : HTML5, CSS3, JavaScript natif, SVG. Aucune dépendance externe, aucun serveur, aucune API, aucun compte. L'application fonctionne sur un hébergement statique **et** ouverte directement depuis le disque (`file://`).

### Tester l'application

**Sur ordinateur :** ouvrir `estimation.html` dans un navigateur (double-clic).

**Sur téléphone ou tablette :** ouvrir le lien de prévisualisation privé https://claude.ai/artifact/VMEkNrRhLDAd3ftXpMSTh5 (connecté au compte claude.ai du propriétaire), ou utiliser l'une des méthodes de la section « Mise en ligne ».

**Tests automatisés :**

```bash
node tests/calcul.test.js            # moteur de calcul, conseils, message (aucune dépendance)
npm install                          # installe Playwright et axe-core (tests navigateur)
npx playwright install chromium
node tests/e2e.test.js               # parcours complet dans Chromium
CAPTURES=1 node tests/e2e.test.js    # régénère docs/captures/
```

Les procédures et les résultats détaillés sont dans [TEST_REPORT.md](TEST_REPORT.md).

### Mise en ligne

L'application est un site statique : il suffit de copier `index.html`, `estimation.html` et le dossier `assets/` sur n'importe quel hébergement.

- **GitHub Pages** (gratuit) : *Settings → Pages → Deploy from a branch → `main` / `(root)`*. Adresse : `https://serviceclientsoifasolair-rgb.github.io/soifa-solar-expert/estimation.html`. ⚠️ Publication publique : à faire seulement après validation.
- **Netlify / Cloudflare Pages** (gratuits) : glisser-déposer le dossier du projet.
- **Hébergement existant** : envoyer les fichiers par FTP dans un dossier, par exemple `/bilan/`.

Aucune configuration serveur n'est nécessaire. HTTPS est recommandé (la copie dans le presse-papiers l'exige sur certains navigateurs ; une solution de secours est prévue).

### Modifier le numéro WhatsApp

Dans `assets/js/config.js` :

```js
whatsapp: '33745016913',                 // format international, sans « + » ni espaces
whatsappAffiche: '+33 7 45…',  // affichage (espaces insécables)
```

Relancer ensuite `node tests/calcul.test.js` et `node tests/e2e.test.js` (le test 8 vérifie le numéro : l'adapter si le numéro change).

### Logo officiel

`assets/img/logo-soifasolair.png` est le **fichier original fourni par SoifaSolaïR, non modifié** (2016 × 448 px, empreinte SHA-256 vérifiée par les tests). Pour le mettre à jour, remplacer ce fichier par la nouvelle version, sous le même nom, puis mettre à jour l'empreinte attendue dans `tests/e2e.test.js`. Si le fichier est absent, le nom « SoifaSolaïR » s'affiche en texte à la place.

### Confidentialité et sécurité

- Aucune donnée n'est envoyée à un serveur. Le message WhatsApp est rédigé dans le navigateur, et c'est le client qui appuie sur « Envoyer ».
- La sauvegarde locale ne contient pas les coordonnées personnelles, sauf si le client coche « Mémoriser mes coordonnées ». Le bouton « Recommencer » ou « Effacer mes données » supprime tout.
- Les textes saisis ne sont jamais interprétés comme du HTML (protection contre les injections). Une politique de sécurité du contenu (CSP) interdit tout script externe ou en ligne.
- Aucun traceur, aucune publicité, aucune clé d'API.

### Limites de la version 1.0

Voir [PROJECT_STATUS.md](PROJECT_STATUS.md#limites-connues).
