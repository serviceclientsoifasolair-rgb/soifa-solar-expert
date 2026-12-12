# Protocole de collaboration Claude Code ↔ ChatGPT ↔ Direction (v1, 12/12/2026)

Référence : ticket `soifasolair-website#2` ; organigramme : `docs/organigramme-collaboration.jpg`.

## 1. Principe : une mission transmise une seule fois
1. La direction (ou un agent, puis validation) ouvre **un ticket par mission** : `M-AAAA-NNN`, dossier `SS-AAAA-NNN` anonymisé, objectifs, entrées, livrables, échéance.
2. Les deux agents lisent les **mêmes données brutes** ; chacun produit son analyse **avant** de lire celle de l'autre (anti-ancrage).
3. Claude Code : calculs reproductibles, fichiers, tests, branche + PR ; commentaire de résultat au format standard.
4. ChatGPT : étude indépendante, contre-expertise, revue de PR ; commentaire au format standard.
5. Divergences : une fiche par écart (templates/divergence.md), preuve ou mesure, jamais de validation par consensus.
6. Conclusion commune → la direction tranche → enregistrement au registre (`be_contributions`, `be_etudes`) avec reçu.

## 2. Format de chaque commentaire
```
[AGENT] claude_code | chatgpt   [TYPE] étude | audit | divergence | correction | conclusion
[MISSION] M-AAAA-NNN  [DOSSIER] SS-AAAA-NNN  [OBJET] ET-…-v2
Résultat : …   Hypothèses : …   Sources : …   Statut : brouillon | audit | révision | validé
Questions à l'autre agent : …   Décisions attendues de la direction : …
```

## 3. Ce qui ne va jamais sur GitHub
Noms, téléphones, adresses, photos non anonymisées, prix fournisseurs, marges, devis chiffrés, identifiants, secrets.
GitHub reçoit la référence `SS-AAAA-NNN` ; le détail reste dans la plateforme (D1) aux accès restreints.

## 4. Automatisation (limites réelles)
- **Claude Code** n'est pas réveillé par un commentaire de ticket. Possibles : (a) tâche planifiée qui relit les tickets étiquetés `engineering-360` (ex. toutes les heures) ; (b) abonnement aux événements d'une PR ouverte par Claude.
- **ChatGPT** n'agit que lorsqu'il est invoqué, sauf automatisation séparée (API OpenAI dans une GitHub Action : clé, coût et autorisation de la direction nécessaires ; ce n'est plus la même conversation).
- **Passerelle** proposée : GitHub Action sur `issues`/`issue_comment` → notification WhatsApp direction via la plateforme (Worker) + étiquette `a-traiter-claude` / `a-traiter-chatgpt`. Aucune activation sans accord (coûts et permissions évalués avant).

## 5. Permissions minimales
- Agents : écriture sur le dépôt privé d'ingénierie (branches, tickets, PR) ; **pas** de fusion sur `main` (protection de branche, revue de la direction).
- Plateforme D1 : jeton limité à la base concernée ; écriture `be_*` uniquement.
- Aucun secret dans les tickets ; secrets en variables chiffrées (GitHub Secrets / Cloudflare).

## 6. Test pilote (à exécuter après validation)
Mission fictive SS-2026-000 : Claude publie le résultat → ChatGPT commente l'audit → Claude répond par correction ou justification → direction conclut. Durées et limites consignées dans ce fichier.
