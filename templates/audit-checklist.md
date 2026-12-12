# Liste de contrôle — audit avant remise (CLAUDE.md §14)

Dossier : SS-AAAA-NNN · Étude : ET-…-v… · Auditeur : … · Date : …

| # | Contrôle | OK / NON / S.O. | Commentaire |
|---|---|---|---|
| 1 | Sources citées (document, page, date, version) pour chaque donnée critique | | |
| 2 | Unités cohérentes (W/VA/kWh/kWc/Ah/A/V) ; aucune conversion A→W sans pf | | |
| 3 | Taux de marche non compté deux fois ; scénarios modéré ≤ normal ≤ intensif | | |
| 4 | Somme du profil 24 h = énergie journalière | | |
| 5 | Pertes et marges ajoutées une seule fois, emplacement indiqué | | |
| 6 | Pointe probable, enveloppe maximale et démarrage distingués | | |
| 7 | Strings : Voc froid, Vmp chaud, démarrage, Imp/Isc corrigés, nombre de strings | | |
| 8 | Journée défavorable simulée | | |
| 9 | Batterie : E nominale / utile AC, courant DC à tension minimale, BMS, nombre de modules | | |
| 10 | Onduleur : kW, kVA, surcharge, capacité par phase, PV max | | |
| 11 | Protections dimensionnées par calcul (pas de calibre par défaut) | | |
| 12 | Nomenclature complète, cohérente avec plans et devis | | |
| 13 | Coûts datés, marge ≠ majoration | | |
| 14 | Document client sans donnée confidentielle (`python -m outils.ssbe controle-client`) | | |
| 15 | Enregistrement au registre effectué et VÉRIFIÉ (reçu) | | |

Conclusion : CONFORME / RÉSERVES / NON CONFORME — décisions attendues de la direction : …
