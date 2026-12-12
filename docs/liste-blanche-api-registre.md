# Liste blanche d'accès au registre be_* par rôle (spécification, 12/12/2026)

Statut : **SPÉCIFICATION — À IMPLANTER dans l'API de la plateforme** (le code source de l'API D1 n'est dans aucun dépôt accessible ; D1 n'a pas de droits par table). Toute requête hors liste est refusée par défaut.

| Rôle | Lecture autorisée | Écriture autorisée |
|---|---|---|
| client (espace personnel, authentifié, son `utilisateur_id` seulement) | `be_vue_client_devis`, `be_vue_client_kits`, `be_vue_client_documents`, de `be_dossiers` : id, type_projet, lieu_projet, statut, date_premiere_demande ; échanges `confidentiel = 0` : date, sens, resume | aucune (demandes via formulaire, enregistrées par l'équipe) |
| technicien / équipe | tables `be_*` **sauf** `be_kits_interne` ; contributions `confidentiel = 1` en lecture seule | échanges, documents, études, kits (partie technique), statuts de dossier |
| direction | tout, y compris `be_kits_interne`, `be_historique`, tableau de bord | tout ce qui est permis par les triggers |
| agents (Claude Code, ChatGPT) via outil | dossiers anonymisés ; jamais `be_kits_interne` sans autorisation | via `outils/ssbe` uniquement (reçus vérifiés, file de synchronisation) |

Règles : requêtes paramétrées uniquement ; jamais de SQL libre ; colonnes nommées (pas de `SELECT *` vers un client) ; journal des accès ; aucune instruction `DROP`, `ALTER`, `PRAGMA` hors migration autorisée.
