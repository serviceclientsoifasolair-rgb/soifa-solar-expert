-- RETOUR ARRIÈRE de 0003_correctifs_contre_expertise.sql : rétablit exactement l'état 0001+0002.
-- Les colonnes ajoutées (raison_modif, maj_le des documents) sont supprimées : sauvegarde préalable obligatoire.
-- Préférer la restauration D1 Time Travel au signet pris juste avant la migration.

DROP TRIGGER IF EXISTS be_etudes_no_replace;
DROP TRIGGER IF EXISTS be_etudes_conflit;
DROP TRIGGER IF EXISTS be_kits_no_replace;
DROP TRIGGER IF EXISTS be_kits_conflit;
DROP TRIGGER IF EXISTS be_kits_interne_no_replace;
DROP TRIGGER IF EXISTS be_kits_interne_conflit;
DROP TRIGGER IF EXISTS be_devis_no_replace;
DROP TRIGGER IF EXISTS be_devis_conflit;
DROP TRIGGER IF EXISTS be_contributions_no_replace;
DROP TRIGGER IF EXISTS be_contributions_conflit;
DROP TRIGGER IF EXISTS be_echanges_no_replace;
DROP TRIGGER IF EXISTS be_echanges_conflit;
DROP TRIGGER IF EXISTS be_documents_no_replace;
DROP TRIGGER IF EXISTS be_documents_conflit;
DROP TRIGGER IF EXISTS be_clients_no_replace;
DROP TRIGGER IF EXISTS be_clients_conflit;
DROP TRIGGER IF EXISTS be_dossiers_no_replace;
DROP TRIGGER IF EXISTS be_dossiers_conflit;
DROP TRIGGER IF EXISTS be_statuts_historique_no_replace;
DROP TRIGGER IF EXISTS be_statuts_historique_conflit;
DROP TRIGGER IF EXISTS be_historique_no_replace;
DROP TRIGGER IF EXISTS be_historique_conflit;
DROP TRIGGER IF EXISTS be_devis_statuts_no_replace;
DROP TRIGGER IF EXISTS be_devis_statuts_conflit;
DROP TRIGGER IF EXISTS be_clients_valide;
DROP TRIGGER IF EXISTS be_dossiers_valide;
DROP TRIGGER IF EXISTS be_echanges_valide;
DROP TRIGGER IF EXISTS be_documents_valide;
DROP TRIGGER IF EXISTS be_contributions_valide;
DROP TRIGGER IF EXISTS be_etudes_valide;
DROP TRIGGER IF EXISTS be_kits_valide;
DROP TRIGGER IF EXISTS be_kits_meme_dossier;
DROP TRIGGER IF EXISTS be_kits_interne_valide;
DROP TRIGGER IF EXISTS be_devis_valide;
DROP TRIGGER IF EXISTS be_devis_meme_dossier;
DROP TRIGGER IF EXISTS be_hist_no_upd;
DROP TRIGGER IF EXISTS be_clients_raison;
DROP TRIGGER IF EXISTS be_dossiers_raison;
DROP TRIGGER IF EXISTS be_clients_hist;
DROP TRIGGER IF EXISTS be_dossiers_hist;
DROP TRIGGER IF EXISTS be_docs_identite_fixe;
DROP TRIGGER IF EXISTS be_docs_raison;
DROP TRIGGER IF EXISTS be_docs_hist;
DROP TRIGGER IF EXISTS be_statuts_no_ins;

CREATE TRIGGER IF NOT EXISTS be_etudes_no_replace BEFORE INSERT ON be_etudes WHEN EXISTS (SELECT 1 FROM be_etudes WHERE id = NEW.id AND version = NEW.version) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_kits_no_replace BEFORE INSERT ON be_kits WHEN EXISTS (SELECT 1 FROM be_kits WHERE id = NEW.id AND version = NEW.version) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_kits_interne_no_replace BEFORE INSERT ON be_kits_interne WHEN EXISTS (SELECT 1 FROM be_kits_interne WHERE kit_id = NEW.kit_id AND version = NEW.version) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_devis_no_replace BEFORE INSERT ON be_devis WHEN EXISTS (SELECT 1 FROM be_devis WHERE numero = NEW.numero AND version = NEW.version) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_contributions_no_replace BEFORE INSERT ON be_contributions WHEN EXISTS (SELECT 1 FROM be_contributions WHERE id = NEW.id) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_echanges_no_replace BEFORE INSERT ON be_echanges WHEN EXISTS (SELECT 1 FROM be_echanges WHERE id = NEW.id) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_documents_no_replace BEFORE INSERT ON be_documents WHEN EXISTS (SELECT 1 FROM be_documents WHERE id = NEW.id) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_clients_no_replace BEFORE INSERT ON be_clients WHEN EXISTS (SELECT 1 FROM be_clients WHERE id = NEW.id) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_dossiers_no_replace BEFORE INSERT ON be_dossiers WHEN EXISTS (SELECT 1 FROM be_dossiers WHERE id = NEW.id) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_statuts_historique_no_replace BEFORE INSERT ON be_statuts_historique WHEN EXISTS (SELECT 1 FROM be_statuts_historique WHERE id = NEW.id) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_historique_no_replace BEFORE INSERT ON be_historique WHEN EXISTS (SELECT 1 FROM be_historique WHERE id = NEW.id) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_devis_statuts_no_replace BEFORE INSERT ON be_devis_statuts WHEN EXISTS (SELECT 1 FROM be_devis_statuts WHERE id = NEW.id) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_hist_no_upd BEFORE UPDATE ON be_historique
  WHEN OLD.raison IS NOT NULL OR NEW.ancienne_valeur IS NOT OLD.ancienne_valeur OR NEW.element_id IS NOT OLD.element_id BEGIN SELECT RAISE(ABORT,'historique immuable'); END;
CREATE TRIGGER IF NOT EXISTS be_clients_hist AFTER UPDATE ON be_clients BEGIN
  INSERT INTO be_historique(table_nom, element_id, ancienne_valeur) VALUES ('be_clients', OLD.id,
    json_object('nom',OLD.nom,'type_client',OLD.type_client,'telephone',OLD.telephone,'whatsapp',OLD.whatsapp,
      'email',OLD.email,'adresse',OLD.adresse,'ile',OLD.ile,'localite',OLD.localite,'gps',OLD.gps,
      'utilisateur_id',OLD.utilisateur_id,'prospect_id',OLD.prospect_id,'archive',OLD.archive,'maj_le',OLD.maj_le));
END;
CREATE TRIGGER IF NOT EXISTS be_dossiers_hist AFTER UPDATE ON be_dossiers BEGIN
  INSERT INTO be_historique(table_nom, element_id, ancienne_valeur) VALUES ('be_dossiers', OLD.id,
    json_object('type_projet',OLD.type_projet,'description_besoins',OLD.description_besoins,'lieu_projet',OLD.lieu_projet,
      'statut',OLD.statut,'responsable',OLD.responsable,'date_relance',OLD.date_relance,
      'date_premiere_reponse',OLD.date_premiere_reponse,'bureau_projet_id',OLD.bureau_projet_id,'maj_le',OLD.maj_le));
END;

DROP VIEW IF EXISTS be_vue_client_documents;
DROP VIEW IF EXISTS be_vue_client_kits;
DROP VIEW IF EXISTS be_vue_client_devis;
CREATE VIEW IF NOT EXISTS be_vue_client_kits AS
  SELECT k.dossier_id, k.id, k.version, k.libelle, k.onduleur_kw, k.onduleur_kva,
         k.batterie_kwh_nominal, k.batterie_kwh_utile, k.pv_nb_modules, k.pv_module_w, k.pv_kwc,
         k.performances, k.avantages, k.limites
  FROM be_kits k;
CREATE VIEW IF NOT EXISTS be_vue_client_devis AS
  SELECT numero, version, dossier_id, kit_id, date_envoi, validite_jours, montant_eur, montant_kmf,
         remise_eur, conditions_paiement, delai_livraison, delai_installation, garanties, pdf_document_id, statut_actuel
  FROM be_devis_courants WHERE date_envoi IS NOT NULL;

ALTER TABLE be_documents DROP COLUMN maj_le;
ALTER TABLE be_documents DROP COLUMN raison_modif;
ALTER TABLE be_dossiers DROP COLUMN raison_modif;
ALTER TABLE be_clients DROP COLUMN raison_modif;
DROP TABLE IF EXISTS be_migrations;
