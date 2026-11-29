# Rapport de tests — SOIFA SOLAR EXPERT, module 01 (V1.0)

_Exécution : 2026-11-29. Environnement : Linux, Node.js 22.23, Playwright 1.63, Chromium 158, axe-core 4.10.2._
Tous les résultats ci-dessous ont réellement été obtenus en exécutant les tests. **Aucun message WhatsApp réel n'a été envoyé** : les requêtes vers wa.me et whatsapp.com sont bloquées pendant les tests.

## Synthèse

| Suite | Commande | Résultat |
|---|---|---|
| Moteur de calcul, conseils, message, catalogue | `node tests/calcul.test.js` | **24 / 24 réussis** |
| Parcours complet dans le navigateur | `node tests/e2e.test.js` | **22 / 22 réussis** |
| Audit d'accessibilité axe-core (WCAG 2.1 A et AA, 5 étapes, 390 px) | inclus dans `e2e` | **0 violation** |
| Contrôle de sécurité du code (recherche statique) | voir § Sécurité | Conforme |

## Tests obligatoires du cahier des charges

| N° | Exigence | Attendu | Obtenu | Où |
|---|---|---|---|---|
| 1 | 1 × 100 W, 4 h jour, 2 h nuit | 0,40 / 0,20 / 0,60 kWh | 0,40 / 0,20 / 0,60 kWh | moteur + carte appareil (UI) |
| 2 | 3 × 60 W, 5 h jour, 3 h nuit | 0,90 / 0,54 / 1,44 kWh | 0,90 / 0,54 / 1,44 kWh | moteur + carte appareil (UI) |
| 3 | Addition 1 + 2 | jour 1,30, nuit 0,74, total 2,04 kWh, 280 W, 61,20 kWh/mois | identique ; annuel 744,60 kWh ; 4 appareils | moteur + tableau de bord + message WhatsApp |
| 4 | 1 000 W pendant 15 min | 0,25 kWh | 0,25 kWh (saisie « 0,25 » avec virgule ; aide « = 15 min ») | moteur + UI |
| 5 | Coefficients, pas de double comptage | — | Coefficient 50 % sur 10 h de branchement → 5 h effectives ; coefficient ignoré en mode standard ; mesure (2 × 1,2 kWh) = 2,40 kWh sans addition puissance × durée ; hypothèses affichées | moteur + UI |
| 6 | Champs vides, négatifs, quantités invalides, durées hors limites | erreurs claires | Erreurs affichées par champ ; passage à l'étape suivante bloqué ; quantité 0, 1,5, « abc », 1000 refusées ; 12,5 h de jour refusé ; périodes 05:30–19:00 → 13,5 h / 10,5 h | moteur + UI |
| 7 | Sauvegarde et restauration | — | Reprise après rechargement (étape, appareils, île) ; nom **non** conservé sans consentement, conservé avec ; effacement complet du stockage ; JSON corrompu ou malveillant ignoré sans erreur | UI |
| 8 | Lien WhatsApp, numéro, accents, sauts de ligne | — | `https://wa.me/33745016913?text=…` ; aucun espace ni saut de ligne non encodé ; `%0A` et `Sa%C3%AFd` présents ; texte décodé identique à l'aperçu ; ouverture d'un nouvel onglet vers le bon numéro ; aucun envoi automatique ; WhatsApp bloqué si le nom ou l'île manquent | UI |
| 9 | 360, 390, 768, 1440 px | lisible, sans défilement horizontal | 5 étapes × 4 tailles : largeur de page ≤ largeur d'écran, aucune cible tactile < 40 px, aucune erreur JavaScript ni violation CSP | UI |
| 10 | Impression, lisibilité, accessibilité, absence de prix | — | Impression : bilan complet, interface masquée (PDF d'exemple généré) ; axe-core : 0 violation ; libellés, noms accessibles, identifiants uniques, focus sur le titre de chaque étape ; aucun terme de prix (€, EUR, KMF, prix, tarif, devis, marge, remise, coût, financement) dans le code, l'interface, l'impression ou le message | UI + statique |

### Vérification manuelle croisée (scénario de démonstration des captures)
Réfrigérateur 150 W × (6 + 4) h = 1,50 ; congélateur coffre 120 W × 12 h = 1,44 ; 2 ventilateurs 60 W × 12 h = 1,44 ; climatiseur 12 000 BTU 1 100 W × 8 h = 8,80 ; TV 100 W × 6 h = 0,60 ; routeur 12 W × 24 h = 0,288 ; 6 LED 10 W × 5 h = 0,30 ; pompe 750 W × 1 h = 0,75.
**Total 15,118 → affiché 15,12 kWh/jour** (jour 8,054 → 8,05 ; nuit 7,064 → 7,06), puissance installée 2 412 W, simultanée (réfrigérateur + climatiseur + TV) 1 350 W, mensuelle 453,54 kWh. Identique à l'application.

## Autres contrôles
- **Performance** : 13 fichiers, 451 Ko non compressés (dont le logo original : 291 Ko ; code et styles : 176 Ko), aucune requête externe, DOMContentLoaded en ≈ 53 ms en local.
- **Compatibilité `file://`** : l'application fonctionne ouverte directement depuis le disque (tous les tests sont exécutés ainsi).
- **Logo** : fichier original fourni, 2016 × 448 px, empreinte SHA-256 `638fdbc5…e903c7` vérifiée.
- **Copie du récapitulatif** : confirmée par un message à l'écran.
- **Duplication et suppression** d'un appareil, avec la fenêtre de confirmation intégrée (annulation et validation) ; aucune boîte de dialogue native du navigateur n'est utilisée.

## Sécurité et confidentialité (contrôle statique)
- `innerHTML` utilisé uniquement pour les icônes SVG (constantes internes) ; toutes les saisies passent par `textContent`. Test d'injection : `<img onerror>` dans une sauvegarde → aucune exécution, aucune balise créée.
- Aucun `eval`, `new Function`, `fetch`, `XMLHttpRequest`, cookie ni `sendBeacon`. Aucune clé, aucun jeton, aucun traceur.
- CSP : `script-src 'self'`, `style-src 'self'`, `connect-src 'none'`, `object-src 'none'`.
- Données personnelles exclues de la sauvegarde locale sans consentement ; effacement en un geste.

## Anomalies trouvées et corrigées pendant les tests
1. Débordement horizontal sur mobile (page élargie à 693 px par la rangée de filtres, masqué par `overflow-x: hidden`) → cause corrigée (`min-width: 0` sur les éléments de grille), masquage supprimé.
2. En-tête chevauché par le bouton « Recommencer » sur téléphone → mise en page mobile revue.
3. Total de la barre basse écrasé entre les boutons → « Précédent » réduit à une icône (avec libellé accessible) sous 480 px.
4. Contraste insuffisant du bouton WhatsApp (2,87:1) → vert assombri, 5,44:1.
5. Boutons −/+ de 38 px à 360 px → 40 px minimum.
6. Coupures typographiques (« 24 / 000 BTU », numéro de téléphone, guillemets) → espaces insécables.
7. Logo redimensionné et recadré dans le prototype → remplacé par le fichier original non modifié.
8. Confirmations par `window.confirm()`, bloquées dans les navigateurs intégrés (aperçu claude.ai, certaines applications) → fenêtre de confirmation intégrée à la page, accessible au clavier (Échap, Tab).

## Non testé automatiquement
- Safari iOS, Firefox et les navigateurs Samsung (seul Chromium a été automatisé).
- Ouverture réelle de l'application WhatsApp sur téléphone et envoi effectif (volontairement exclus).
- Lecteurs d'écran réels (TalkBack, VoiceOver) : seules les règles automatiques axe-core ont été vérifiées.
- Impression physique (seule la génération PDF de Chromium a été vérifiée).

## Reproduire
```bash
node tests/calcul.test.js
npm install && npx playwright install chromium
node tests/e2e.test.js            # ajoute l'audit axe-core automatiquement si installé
CAPTURES=1 node tests/e2e.test.js # régénère docs/captures/
```
