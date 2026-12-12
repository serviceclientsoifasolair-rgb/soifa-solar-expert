# soifa-solar-expert — SOIFASOLAÏR ENGINEERING 360

Bureau d'études de SoifaSolaïR SARL (Ntsaoueni, Grande Comore) — *Nous construisons. Nous équipons. Nous alimentons.*

> Dépôt **public** : code, modèles et projet fictif uniquement. Aucune donnée client, aucun prix fournisseur.

| Dossier | Contenu |
|---|---|
| `CLAUDE.md` | Référentiel permanent v1.1 (dont §17 enregistrement des dossiers clients) |
| `outils/ssbe/` | Calculs (énergie, PV, batteries, onduleur, chiffrage), registre des dossiers, tableau de bord, synchronisation plateforme |
| `plateforme/migrations/` | Extension `be_*` de la base D1 de la plateforme SOIFASOLAÏR |
| `templates/` | Inventaire, hypothèses, nomenclature, chiffrage (interne), audit, devis, demande fournisseur, divergence |
| `projects/SS-2026-000/` | Projet **fictif** de démonstration et de test |
| `docs/` | Architecture du registre, protocole Claude Code ↔ ChatGPT, proposition de dépôt privé |
| `journal/` | Décisions et divergences de méthode |
| `tests/` | 39 tests automatiques |

## Commandes (Python 3.11+, bibliothèque standard ; pytest pour les tests)
```
python3 -m pytest -q                                   # tests
python3 -m outils.ssbe etude projects/SS-2026-000      # pré-étude reproductible
python3 -m outils.ssbe tableau                         # tableau de bord direction (CONFIDENTIEL)
python3 -m outils.ssbe integrite                       # contrôle des empreintes du registre
python3 -m outils.ssbe sync --cible essai              # simulation de synchronisation (aucun envoi)
python3 -m outils.ssbe controle-client <dossier>       # aucune donnée confidentielle dans un export client
```
Le registre local (`donnees/`) est ignoré par Git.

Contact : serviceclientsoifasolair@gmail.com
