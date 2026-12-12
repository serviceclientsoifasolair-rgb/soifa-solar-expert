-- RETOUR ARRIÈRE de 0002 (déconseillé : rouvre la faille REPLACE)
DROP TRIGGER IF EXISTS be_etudes_no_replace;
DROP TRIGGER IF EXISTS be_kits_no_replace;
DROP TRIGGER IF EXISTS be_kits_interne_no_replace;
DROP TRIGGER IF EXISTS be_devis_no_replace;
DROP TRIGGER IF EXISTS be_contributions_no_replace;
DROP TRIGGER IF EXISTS be_echanges_no_replace;
DROP TRIGGER IF EXISTS be_documents_no_replace;
DROP TRIGGER IF EXISTS be_clients_no_replace;
DROP TRIGGER IF EXISTS be_dossiers_no_replace;
DROP TRIGGER IF EXISTS be_statuts_no_replace;
DROP TRIGGER IF EXISTS be_statuts_historique_no_replace;
DROP TRIGGER IF EXISTS be_historique_no_replace;
DROP TRIGGER IF EXISTS be_devis_statuts_no_replace;
DROP TRIGGER IF EXISTS be_statuts_no_upd;
DROP TRIGGER IF EXISTS be_statuts_no_del;
