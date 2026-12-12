# Registre des dossiers clients — architecture (v1, 12/12/2026)

## 1. Existant analysé (lecture seule, 12/12/2026)
| Élément | Constat |
|---|---|
| Site `soifasolair-website` | Astro statique (Cloudflare Pages / Netlify) — aucune base, formulaires vers WhatsApp |
| Cloudflare D1 `soifasolair-plateforme-production` et `-essai` | Plateforme existante : `utilisateurs` (CLI-…), `prospects`, `bureau_projets`, `propositions`, `missions`, `medias`, `versions`, `journal`, `partenaires_*`, `whatsapp_*`, `bureau_claude_messages`… Aucune table d'étude technique, de kit ni de devis versionné du bureau d'études |
| Worker `soifasolair-taches-essai` | Tâches planifiées de la plateforme |
| Supabase (3 projets) | Tous en pause (INACTIVE) — non retenus |
| Code source de la plateforme | Non trouvé dans les dépôts accessibles à Claude Code : à fournir pour intégrer l'interface |

**Décision proposée : aucune nouvelle base.** Les tables `be_*` s'ajoutent à la base D1 existante, avec liens
vers `utilisateurs.id`, `prospects.id`, `bureau_projets.id` et `medias.id` pour éviter les doublons.

## 2. Schéma (`plateforme/migrations/0001_bureau_etudes.sql`)
`be_clients` → `be_dossiers` (SS-AAAA-NNN) → `be_echanges`, `be_documents`, `be_etudes` (versions),
`be_kits` (versions) + `be_kits_interne` (confidentiel), `be_devis` (versions) + `be_devis_statuts`,
`be_contributions` (Claude Code, ChatGPT, direction…), `be_statuts_historique`, `be_historique`, `be_file_sync`.

- Versions immuables : triggers SQL interdisent modification et suppression des études, kits, devis, contributions, échanges et historiques.
- Fiches client/dossier modifiables : l'ancienne valeur et la raison sont conservées dans `be_historique` ; suppression interdite (archivage).
- 17 statuts commerciaux (`be_statuts`) avec correspondance vers `prospects.statut` et `bureau_projets.statut`.
- Empreinte SHA-256 de chaque enregistrement et de chaque fichier original ; coffre de fichiers en lecture seule.
- Vues `be_vue_client_kits` / `be_vue_client_devis` : seules informations publiables dans l'espace client.

## 3. Confirmation d'enregistrement et reprise sur échec
1. Écriture transactionnelle, relecture, comparaison d'empreinte → reçu `ENREGISTRÉ … VÉRIFIÉ`.
2. Chaque écriture entre dans `be_file_sync`. `python -m outils.ssbe sync --cible essai` simule ; `--appliquer` envoie.
3. Échec réseau ou base : l'opération reste en file (`echec`, erreur consignée), renvoi idempotent (`INSERT OR IGNORE`).
4. `python -m outils.ssbe integrite` recalcule toutes les empreintes.

## 4. Confidentialité et accès
| Donnée | Où | Qui |
|---|---|---|
| Identité, téléphone, adresse | `be_clients` (D1) | équipe autorisée, client concerné |
| Études, kits techniques | `be_etudes`, `be_kits` | équipe ; client : vues autorisées |
| Prix fournisseurs, marges, fournisseurs | `be_kits_interne` | direction, finance |
| Échanges entre agents | `be_contributions` (confidentiel=1) | direction, technique |
| Code, modèles, tests, projet fictif | dépôt GitHub | équipe |

Le dépôt `soifa-solar-expert` est **public** : ni registre, ni coffre, ni projet client n'y sont versés (`.gitignore`).

## 5. Mise en service (validation de la direction requise)
1. Appliquer la migration sur `soifasolair-plateforme-essai`, rejouer les tests de synchronisation.
2. Appliquer sur `production`, enregistrer le dossier de référence SS-2026-001.
3. Ajouter les écrans direction / CRM / espace client dans le code de la plateforme (code source à fournir).
4. Rôles : réutiliser `utilisateurs.role` (super_admin, admin, technique, finance, commercial, client).
