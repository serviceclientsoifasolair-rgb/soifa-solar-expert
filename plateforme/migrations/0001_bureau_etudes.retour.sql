-- RETOUR ARRIÈRE de 0001_bureau_etudes.sql : supprime UNIQUEMENT les objets be_* ajoutés.
-- ATTENTION : efface aussi les dossiers be_* enregistrés. Sauvegarde/export obligatoire avant usage.
-- Préférer la restauration Cloudflare D1 Time Travel au signet pris avant migration.

DROP TRIGGER IF EXISTS be_etudes_no_upd;
DROP TRIGGER IF EXISTS be_etudes_no_del;
DROP TRIGGER IF EXISTS be_kits_no_upd;
DROP TRIGGER IF EXISTS be_kits_no_del;
DROP TRIGGER IF EXISTS be_kits_int_no_upd;
DROP TRIGGER IF EXISTS be_kits_int_no_del;
DROP TRIGGER IF EXISTS be_devis_no_upd;
DROP TRIGGER IF EXISTS be_devis_no_del;
DROP TRIGGER IF EXISTS be_contrib_no_upd;
DROP TRIGGER IF EXISTS be_contrib_no_del;
DROP TRIGGER IF EXISTS be_echanges_no_upd;
DROP TRIGGER IF EXISTS be_echanges_no_del;
DROP TRIGGER IF EXISTS be_docs_no_del;
DROP TRIGGER IF EXISTS be_docs_sha_fixe;
DROP TRIGGER IF EXISTS be_stat_hist_no_upd;
DROP TRIGGER IF EXISTS be_stat_hist_no_del;
DROP TRIGGER IF EXISTS be_hist_no_upd;
DROP TRIGGER IF EXISTS be_hist_no_del;
DROP TRIGGER IF EXISTS be_dstat_no_upd;
DROP TRIGGER IF EXISTS be_dstat_no_del;
DROP TRIGGER IF EXISTS be_clients_no_del;
DROP TRIGGER IF EXISTS be_dossiers_no_del;
DROP TRIGGER IF EXISTS be_clients_hist;
DROP TRIGGER IF EXISTS be_dossiers_hist;
DROP VIEW IF EXISTS be_etudes_courantes;
DROP VIEW IF EXISTS be_devis_courants;
DROP VIEW IF EXISTS be_vue_client_kits;
DROP VIEW IF EXISTS be_vue_client_devis;
DROP INDEX IF EXISTS idx_be_clients_tel;
DROP TABLE IF EXISTS be_file_sync;
DROP TABLE IF EXISTS be_contributions;
DROP TABLE IF EXISTS be_devis_statuts;
DROP TABLE IF EXISTS be_devis;
DROP TABLE IF EXISTS be_kits_interne;
DROP TABLE IF EXISTS be_kits;
DROP TABLE IF EXISTS be_etudes;
DROP TABLE IF EXISTS be_documents;
DROP TABLE IF EXISTS be_echanges;
DROP TABLE IF EXISTS be_statuts_historique;
DROP TABLE IF EXISTS be_historique;
DROP TABLE IF EXISTS be_dossiers;
DROP TABLE IF EXISTS be_statuts;
DROP TABLE IF EXISTS be_clients;
