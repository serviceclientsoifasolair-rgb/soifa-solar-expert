-- 0003 — Correctifs de la contre-expertise M-2026-003 (ticket #4), base d'ESSAI uniquement.
-- Fichier généré à partir du schéma 0001+0002 (comparaisons colonne par colonne exhaustives), puis relu.
-- Contenu :
--  1. suivi des migrations appliquées (be_migrations) ;
--  2. renvoi identique ignoré (idempotence) MAIS renvoi divergent sur une clé existante REFUSÉ explicitement ;
--  3. intégrité inter-dossiers : étude/kit/devis/PDF d'un même dossier ;
--  4. clés TEXT non NULL, versions ≥ 1, indicateurs 0/1, montants ≥ 0 (triggers : SQLite ne permet pas
--     d'ajouter un CHECK sans reconstruire la table) ;
--  5. be_historique strictement en ajout seul ; raison de modification portée par la fiche (raison_modif) ;
--  6. be_documents : métadonnées modifiables avec raison obligatoire et historique ; identité figée ;
--  7. be_statuts : insertion d'un nouveau code interdite ;
--  8. vues client limitées aux versions proposées et autorisées.

CREATE TABLE IF NOT EXISTS be_migrations (
  nom TEXT PRIMARY KEY NOT NULL,
  appliquee_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);
INSERT OR IGNORE INTO be_migrations(nom) VALUES ('0001_bureau_etudes.sql'), ('0002_renfort_immutabilite.sql');

ALTER TABLE be_clients ADD COLUMN raison_modif TEXT;
ALTER TABLE be_dossiers ADD COLUMN raison_modif TEXT;
ALTER TABLE be_documents ADD COLUMN raison_modif TEXT;
ALTER TABLE be_documents ADD COLUMN maj_le TEXT;


-- 2. Renvoi identique : ignoré. Renvoi divergent sur une clé existante : REFUS explicite. ------------
DROP TRIGGER IF EXISTS be_etudes_no_replace;
CREATE TRIGGER be_etudes_no_replace BEFORE INSERT ON be_etudes WHEN EXISTS (SELECT 1 FROM be_etudes x WHERE x.id = NEW.id AND x.version = NEW.version AND x.dossier_id IS NEW.dossier_id AND x.auteur IS NEW.auteur AND x.date IS NEW.date AND x.statut IS NEW.statut AND x.raison_version IS NEW.raison_version AND x.energie_jour_kwh_normal IS NEW.energie_jour_kwh_normal AND x.pointe_kw IS NEW.pointe_kw AND x.pointe_kva IS NEW.pointe_kva AND x.demarrage_kva IS NEW.demarrage_kva AND x.type_projet IS NEW.type_projet AND x.donnees IS NEW.donnees AND x.empreinte IS NEW.empreinte) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_etudes_conflit BEFORE INSERT ON be_etudes WHEN EXISTS (SELECT 1 FROM be_etudes x WHERE x.id = NEW.id AND x.version = NEW.version AND NOT (x.dossier_id IS NEW.dossier_id AND x.auteur IS NEW.auteur AND x.date IS NEW.date AND x.statut IS NEW.statut AND x.raison_version IS NEW.raison_version AND x.energie_jour_kwh_normal IS NEW.energie_jour_kwh_normal AND x.pointe_kw IS NEW.pointe_kw AND x.pointe_kva IS NEW.pointe_kva AND x.demarrage_kva IS NEW.demarrage_kva AND x.type_projet IS NEW.type_projet AND x.donnees IS NEW.donnees AND x.empreinte IS NEW.empreinte)) BEGIN SELECT RAISE(ABORT,'be_etudes : clé existante avec un contenu différent (conflit refusé)'); END;
DROP TRIGGER IF EXISTS be_kits_no_replace;
CREATE TRIGGER be_kits_no_replace BEFORE INSERT ON be_kits WHEN EXISTS (SELECT 1 FROM be_kits x WHERE x.id = NEW.id AND x.version = NEW.version AND x.dossier_id IS NEW.dossier_id AND x.etude_id IS NEW.etude_id AND x.etude_version IS NEW.etude_version AND x.libelle IS NEW.libelle AND x.onduleur_kw IS NEW.onduleur_kw AND x.onduleur_kva IS NEW.onduleur_kva AND x.onduleur_ref IS NEW.onduleur_ref AND x.batterie_kwh_nominal IS NEW.batterie_kwh_nominal AND x.batterie_kwh_utile IS NEW.batterie_kwh_utile AND x.batterie_ref IS NEW.batterie_ref AND x.pv_nb_modules IS NEW.pv_nb_modules AND x.pv_module_w IS NEW.pv_module_w AND x.pv_kwc IS NEW.pv_kwc AND x.pv_ref IS NEW.pv_ref AND x.nomenclature IS NEW.nomenclature AND x.performances IS NEW.performances AND x.avantages IS NEW.avantages AND x.limites IS NEW.limites AND x.retenu IS NEW.retenu AND x.auteur IS NEW.auteur AND x.raison_version IS NEW.raison_version AND x.empreinte IS NEW.empreinte) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_kits_conflit BEFORE INSERT ON be_kits WHEN EXISTS (SELECT 1 FROM be_kits x WHERE x.id = NEW.id AND x.version = NEW.version AND NOT (x.dossier_id IS NEW.dossier_id AND x.etude_id IS NEW.etude_id AND x.etude_version IS NEW.etude_version AND x.libelle IS NEW.libelle AND x.onduleur_kw IS NEW.onduleur_kw AND x.onduleur_kva IS NEW.onduleur_kva AND x.onduleur_ref IS NEW.onduleur_ref AND x.batterie_kwh_nominal IS NEW.batterie_kwh_nominal AND x.batterie_kwh_utile IS NEW.batterie_kwh_utile AND x.batterie_ref IS NEW.batterie_ref AND x.pv_nb_modules IS NEW.pv_nb_modules AND x.pv_module_w IS NEW.pv_module_w AND x.pv_kwc IS NEW.pv_kwc AND x.pv_ref IS NEW.pv_ref AND x.nomenclature IS NEW.nomenclature AND x.performances IS NEW.performances AND x.avantages IS NEW.avantages AND x.limites IS NEW.limites AND x.retenu IS NEW.retenu AND x.auteur IS NEW.auteur AND x.raison_version IS NEW.raison_version AND x.empreinte IS NEW.empreinte)) BEGIN SELECT RAISE(ABORT,'be_kits : clé existante avec un contenu différent (conflit refusé)'); END;
DROP TRIGGER IF EXISTS be_kits_interne_no_replace;
CREATE TRIGGER be_kits_interne_no_replace BEFORE INSERT ON be_kits_interne WHEN EXISTS (SELECT 1 FROM be_kits_interne x WHERE x.kit_id = NEW.kit_id AND x.version = NEW.version AND x.devise_achat IS NEW.devise_achat AND x.achat_fournisseur IS NEW.achat_fournisseur AND x.taux_change IS NEW.taux_change AND x.date_change IS NEW.date_change AND x.transport IS NEW.transport AND x.douane IS NEW.douane AND x.installation IS NEW.installation AND x.autres_frais IS NEW.autres_frais AND x.cout_revient_eur IS NEW.cout_revient_eur AND x.prix_vente_eur IS NEW.prix_vente_eur AND x.prix_vente_kmf IS NEW.prix_vente_kmf AND x.marge_eur IS NEW.marge_eur AND x.marge_sur_vente IS NEW.marge_sur_vente AND x.fournisseur IS NEW.fournisseur AND x.detail IS NEW.detail AND x.empreinte IS NEW.empreinte) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_kits_interne_conflit BEFORE INSERT ON be_kits_interne WHEN EXISTS (SELECT 1 FROM be_kits_interne x WHERE x.kit_id = NEW.kit_id AND x.version = NEW.version AND NOT (x.devise_achat IS NEW.devise_achat AND x.achat_fournisseur IS NEW.achat_fournisseur AND x.taux_change IS NEW.taux_change AND x.date_change IS NEW.date_change AND x.transport IS NEW.transport AND x.douane IS NEW.douane AND x.installation IS NEW.installation AND x.autres_frais IS NEW.autres_frais AND x.cout_revient_eur IS NEW.cout_revient_eur AND x.prix_vente_eur IS NEW.prix_vente_eur AND x.prix_vente_kmf IS NEW.prix_vente_kmf AND x.marge_eur IS NEW.marge_eur AND x.marge_sur_vente IS NEW.marge_sur_vente AND x.fournisseur IS NEW.fournisseur AND x.detail IS NEW.detail AND x.empreinte IS NEW.empreinte)) BEGIN SELECT RAISE(ABORT,'be_kits_interne : clé existante avec un contenu différent (conflit refusé)'); END;
DROP TRIGGER IF EXISTS be_devis_no_replace;
CREATE TRIGGER be_devis_no_replace BEFORE INSERT ON be_devis WHEN EXISTS (SELECT 1 FROM be_devis x WHERE x.numero = NEW.numero AND x.version = NEW.version AND x.dossier_id IS NEW.dossier_id AND x.etude_id IS NEW.etude_id AND x.etude_version IS NEW.etude_version AND x.kit_id IS NEW.kit_id AND x.kit_version IS NEW.kit_version AND x.date_creation IS NEW.date_creation AND x.date_envoi IS NEW.date_envoi AND x.validite_jours IS NEW.validite_jours AND x.montant_eur IS NEW.montant_eur AND x.montant_kmf IS NEW.montant_kmf AND x.taux_eur_kmf IS NEW.taux_eur_kmf AND x.remise_eur IS NEW.remise_eur AND x.remise_motif IS NEW.remise_motif AND x.conditions_paiement IS NEW.conditions_paiement AND x.delai_livraison IS NEW.delai_livraison AND x.delai_installation IS NEW.delai_installation AND x.garanties IS NEW.garanties AND x.pdf_document_id IS NEW.pdf_document_id AND x.statut IS NEW.statut AND x.auteur IS NEW.auteur AND x.raison_version IS NEW.raison_version AND x.empreinte IS NEW.empreinte) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_devis_conflit BEFORE INSERT ON be_devis WHEN EXISTS (SELECT 1 FROM be_devis x WHERE x.numero = NEW.numero AND x.version = NEW.version AND NOT (x.dossier_id IS NEW.dossier_id AND x.etude_id IS NEW.etude_id AND x.etude_version IS NEW.etude_version AND x.kit_id IS NEW.kit_id AND x.kit_version IS NEW.kit_version AND x.date_creation IS NEW.date_creation AND x.date_envoi IS NEW.date_envoi AND x.validite_jours IS NEW.validite_jours AND x.montant_eur IS NEW.montant_eur AND x.montant_kmf IS NEW.montant_kmf AND x.taux_eur_kmf IS NEW.taux_eur_kmf AND x.remise_eur IS NEW.remise_eur AND x.remise_motif IS NEW.remise_motif AND x.conditions_paiement IS NEW.conditions_paiement AND x.delai_livraison IS NEW.delai_livraison AND x.delai_installation IS NEW.delai_installation AND x.garanties IS NEW.garanties AND x.pdf_document_id IS NEW.pdf_document_id AND x.statut IS NEW.statut AND x.auteur IS NEW.auteur AND x.raison_version IS NEW.raison_version AND x.empreinte IS NEW.empreinte)) BEGIN SELECT RAISE(ABORT,'be_devis : clé existante avec un contenu différent (conflit refusé)'); END;
DROP TRIGGER IF EXISTS be_contributions_no_replace;
CREATE TRIGGER be_contributions_no_replace BEFORE INSERT ON be_contributions WHEN EXISTS (SELECT 1 FROM be_contributions x WHERE x.id = NEW.id AND x.dossier_id IS NEW.dossier_id AND x.agent IS NEW.agent AND x.type IS NEW.type AND x.objet_type IS NEW.objet_type AND x.objet_id IS NEW.objet_id AND x.objet_version IS NEW.objet_version AND x.resume IS NEW.resume AND x.contenu IS NEW.contenu AND x.hypotheses IS NEW.hypotheses AND x.impact IS NEW.impact AND x.correction IS NEW.correction AND x.responsable IS NEW.responsable AND x.statut IS NEW.statut AND x.repond_a IS NEW.repond_a AND x.confidentiel IS NEW.confidentiel AND x.empreinte IS NEW.empreinte) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_contributions_conflit BEFORE INSERT ON be_contributions WHEN EXISTS (SELECT 1 FROM be_contributions x WHERE x.id = NEW.id AND NOT (x.dossier_id IS NEW.dossier_id AND x.agent IS NEW.agent AND x.type IS NEW.type AND x.objet_type IS NEW.objet_type AND x.objet_id IS NEW.objet_id AND x.objet_version IS NEW.objet_version AND x.resume IS NEW.resume AND x.contenu IS NEW.contenu AND x.hypotheses IS NEW.hypotheses AND x.impact IS NEW.impact AND x.correction IS NEW.correction AND x.responsable IS NEW.responsable AND x.statut IS NEW.statut AND x.repond_a IS NEW.repond_a AND x.confidentiel IS NEW.confidentiel AND x.empreinte IS NEW.empreinte)) BEGIN SELECT RAISE(ABORT,'be_contributions : clé existante avec un contenu différent (conflit refusé)'); END;
DROP TRIGGER IF EXISTS be_echanges_no_replace;
CREATE TRIGGER be_echanges_no_replace BEFORE INSERT ON be_echanges WHEN EXISTS (SELECT 1 FROM be_echanges x WHERE x.id = NEW.id AND x.dossier_id IS NEW.dossier_id AND x.date IS NEW.date AND x.sens IS NEW.sens AND x.canal IS NEW.canal AND x.auteur IS NEW.auteur AND x.resume IS NEW.resume AND x.contenu IS NEW.contenu AND x.confidentiel IS NEW.confidentiel AND x.empreinte IS NEW.empreinte) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_echanges_conflit BEFORE INSERT ON be_echanges WHEN EXISTS (SELECT 1 FROM be_echanges x WHERE x.id = NEW.id AND NOT (x.dossier_id IS NEW.dossier_id AND x.date IS NEW.date AND x.sens IS NEW.sens AND x.canal IS NEW.canal AND x.auteur IS NEW.auteur AND x.resume IS NEW.resume AND x.contenu IS NEW.contenu AND x.confidentiel IS NEW.confidentiel AND x.empreinte IS NEW.empreinte)) BEGIN SELECT RAISE(ABORT,'be_echanges : clé existante avec un contenu différent (conflit refusé)'); END;
DROP TRIGGER IF EXISTS be_documents_no_replace;
CREATE TRIGGER be_documents_no_replace BEFORE INSERT ON be_documents WHEN EXISTS (SELECT 1 FROM be_documents x WHERE x.id = NEW.id AND x.dossier_id IS NEW.dossier_id AND x.sha256 IS NEW.sha256 AND x.stockage IS NEW.stockage AND x.nom_original IS NEW.nom_original) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_documents_conflit BEFORE INSERT ON be_documents WHEN EXISTS (SELECT 1 FROM be_documents x WHERE x.id = NEW.id AND NOT (x.dossier_id IS NEW.dossier_id AND x.sha256 IS NEW.sha256 AND x.stockage IS NEW.stockage AND x.nom_original IS NEW.nom_original)) BEGIN SELECT RAISE(ABORT,'be_documents : clé existante avec un contenu différent (conflit refusé)'); END;
DROP TRIGGER IF EXISTS be_clients_no_replace;
CREATE TRIGGER be_clients_no_replace BEFORE INSERT ON be_clients WHEN EXISTS (SELECT 1 FROM be_clients x WHERE x.id = NEW.id AND x.nom IS NEW.nom AND x.telephone IS NEW.telephone) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_clients_conflit BEFORE INSERT ON be_clients WHEN EXISTS (SELECT 1 FROM be_clients x WHERE x.id = NEW.id AND NOT (x.nom IS NEW.nom AND x.telephone IS NEW.telephone)) BEGIN SELECT RAISE(ABORT,'be_clients : clé existante avec un contenu différent (conflit refusé)'); END;
DROP TRIGGER IF EXISTS be_dossiers_no_replace;
CREATE TRIGGER be_dossiers_no_replace BEFORE INSERT ON be_dossiers WHEN EXISTS (SELECT 1 FROM be_dossiers x WHERE x.id = NEW.id AND x.client_id IS NEW.client_id AND x.date_premiere_demande IS NEW.date_premiere_demande) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_dossiers_conflit BEFORE INSERT ON be_dossiers WHEN EXISTS (SELECT 1 FROM be_dossiers x WHERE x.id = NEW.id AND NOT (x.client_id IS NEW.client_id AND x.date_premiere_demande IS NEW.date_premiere_demande)) BEGIN SELECT RAISE(ABORT,'be_dossiers : clé existante avec un contenu différent (conflit refusé)'); END;
DROP TRIGGER IF EXISTS be_statuts_historique_no_replace;
CREATE TRIGGER be_statuts_historique_no_replace BEFORE INSERT ON be_statuts_historique WHEN NEW.date IS NOT NULL AND EXISTS (SELECT 1 FROM be_statuts_historique x WHERE x.dossier_id IS NEW.dossier_id AND x.ancien IS NEW.ancien AND x.nouveau IS NEW.nouveau AND x.raison IS NEW.raison AND x.auteur IS NEW.auteur AND x.date IS NEW.date) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_statuts_historique_conflit BEFORE INSERT ON be_statuts_historique WHEN NEW.id IS NOT NULL AND EXISTS (SELECT 1 FROM be_statuts_historique x WHERE x.id = NEW.id AND NOT (x.dossier_id IS NEW.dossier_id AND x.ancien IS NEW.ancien AND x.nouveau IS NEW.nouveau AND x.raison IS NEW.raison AND x.auteur IS NEW.auteur AND x.date IS NEW.date)) BEGIN SELECT RAISE(ABORT,'be_statuts_historique : identifiant existant avec un contenu différent (conflit refusé)'); END;
DROP TRIGGER IF EXISTS be_historique_no_replace;
CREATE TRIGGER be_historique_no_replace BEFORE INSERT ON be_historique WHEN NEW.date IS NOT NULL AND EXISTS (SELECT 1 FROM be_historique x WHERE x.table_nom IS NEW.table_nom AND x.element_id IS NEW.element_id AND x.ancienne_valeur IS NEW.ancienne_valeur AND x.raison IS NEW.raison AND x.date IS NEW.date) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_historique_conflit BEFORE INSERT ON be_historique WHEN NEW.id IS NOT NULL AND EXISTS (SELECT 1 FROM be_historique x WHERE x.id = NEW.id AND NOT (x.table_nom IS NEW.table_nom AND x.element_id IS NEW.element_id AND x.ancienne_valeur IS NEW.ancienne_valeur AND x.raison IS NEW.raison AND x.date IS NEW.date)) BEGIN SELECT RAISE(ABORT,'be_historique : identifiant existant avec un contenu différent (conflit refusé)'); END;
DROP TRIGGER IF EXISTS be_devis_statuts_no_replace;
CREATE TRIGGER be_devis_statuts_no_replace BEFORE INSERT ON be_devis_statuts WHEN NEW.date IS NOT NULL AND EXISTS (SELECT 1 FROM be_devis_statuts x WHERE x.numero IS NEW.numero AND x.version IS NEW.version AND x.statut IS NEW.statut AND x.date IS NEW.date AND x.auteur IS NEW.auteur AND x.raison IS NEW.raison) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_devis_statuts_conflit BEFORE INSERT ON be_devis_statuts WHEN NEW.id IS NOT NULL AND EXISTS (SELECT 1 FROM be_devis_statuts x WHERE x.id = NEW.id AND NOT (x.numero IS NEW.numero AND x.version IS NEW.version AND x.statut IS NEW.statut AND x.date IS NEW.date AND x.auteur IS NEW.auteur AND x.raison IS NEW.raison)) BEGIN SELECT RAISE(ABORT,'be_devis_statuts : identifiant existant avec un contenu différent (conflit refusé)'); END;

-- 3 et 4. Validation à l'insertion : clés, versions, indicateurs, intégrité inter-dossiers ----------------
CREATE TRIGGER IF NOT EXISTS be_clients_valide BEFORE INSERT ON be_clients
  WHEN NEW.id IS NULL OR NEW.id = '' OR NEW.archive NOT IN (0,1) BEGIN SELECT RAISE(ABORT,'be_clients : identifiant vide ou indicateur archive invalide'); END;
CREATE TRIGGER IF NOT EXISTS be_dossiers_valide BEFORE INSERT ON be_dossiers
  WHEN NEW.id IS NULL OR NEW.id = '' BEGIN SELECT RAISE(ABORT,'be_dossiers : identifiant vide'); END;
CREATE TRIGGER IF NOT EXISTS be_echanges_valide BEFORE INSERT ON be_echanges
  WHEN NEW.id IS NULL OR NEW.id = '' OR NEW.confidentiel NOT IN (0,1) BEGIN SELECT RAISE(ABORT,'be_echanges : identifiant vide ou indicateur invalide'); END;
CREATE TRIGGER IF NOT EXISTS be_documents_valide BEFORE INSERT ON be_documents
  WHEN NEW.id IS NULL OR NEW.id = '' OR NEW.confidentiel NOT IN (0,1) OR NEW.visible_client NOT IN (0,1)
    OR (NEW.confidentiel = 1 AND NEW.visible_client = 1)
  BEGIN SELECT RAISE(ABORT,'be_documents : identifiant vide, indicateur invalide ou document confidentiel visible client'); END;
CREATE TRIGGER IF NOT EXISTS be_contributions_valide BEFORE INSERT ON be_contributions
  WHEN NEW.id IS NULL OR NEW.id = '' OR NEW.confidentiel NOT IN (0,1) BEGIN SELECT RAISE(ABORT,'be_contributions : identifiant vide ou indicateur invalide'); END;
CREATE TRIGGER IF NOT EXISTS be_etudes_valide BEFORE INSERT ON be_etudes
  WHEN NEW.id IS NULL OR NEW.id = '' OR NEW.version IS NULL OR NEW.version < 1 BEGIN SELECT RAISE(ABORT,'be_etudes : identifiant vide ou version < 1'); END;
CREATE TRIGGER IF NOT EXISTS be_kits_valide BEFORE INSERT ON be_kits
  WHEN NEW.id IS NULL OR NEW.id = '' OR NEW.version IS NULL OR NEW.version < 1 OR NEW.retenu NOT IN (0,1)
  BEGIN SELECT RAISE(ABORT,'be_kits : identifiant vide, version < 1 ou indicateur retenu invalide'); END;
CREATE TRIGGER IF NOT EXISTS be_kits_meme_dossier BEFORE INSERT ON be_kits
  WHEN NOT EXISTS (SELECT 1 FROM be_etudes e WHERE e.id = NEW.etude_id AND e.version = NEW.etude_version AND e.dossier_id = NEW.dossier_id)
  BEGIN SELECT RAISE(ABORT,'be_kits : étude (id, version) absente ou d''un autre dossier'); END;
CREATE TRIGGER IF NOT EXISTS be_kits_interne_valide BEFORE INSERT ON be_kits_interne
  WHEN NEW.kit_id IS NULL OR NEW.kit_id = '' OR NEW.version IS NULL OR NEW.version < 1
  BEGIN SELECT RAISE(ABORT,'be_kits_interne : identifiant vide ou version < 1'); END;
CREATE TRIGGER IF NOT EXISTS be_devis_valide BEFORE INSERT ON be_devis
  WHEN NEW.numero IS NULL OR NEW.numero = '' OR NEW.version IS NULL OR NEW.version < 1 OR NEW.validite_jours <= 0
    OR NEW.montant_eur < 0 OR NEW.montant_kmf < 0 OR NEW.remise_eur < 0 OR NEW.taux_eur_kmf <= 0
    OR NEW.statut NOT IN ('brouillon','envoye','accepte','refuse','expire','remplace')
  BEGIN SELECT RAISE(ABORT,'be_devis : numéro vide, version < 1, montant/validité/statut invalide'); END;
CREATE TRIGGER IF NOT EXISTS be_devis_meme_dossier BEFORE INSERT ON be_devis
  WHEN NOT EXISTS (SELECT 1 FROM be_etudes e WHERE e.id = NEW.etude_id AND e.version = NEW.etude_version AND e.dossier_id = NEW.dossier_id)
    OR NOT EXISTS (SELECT 1 FROM be_kits k WHERE k.id = NEW.kit_id AND k.version = NEW.kit_version AND k.dossier_id = NEW.dossier_id)
    OR (NEW.pdf_document_id IS NOT NULL AND NOT EXISTS (SELECT 1 FROM be_documents d WHERE d.id = NEW.pdf_document_id AND d.dossier_id = NEW.dossier_id))
  BEGIN SELECT RAISE(ABORT,'be_devis : étude, kit ou PDF absent ou d''un autre dossier'); END;

-- 5. Historique strictement en ajout seul ; raison obligatoire portée par la fiche, et horodatage maj_le
--    (précision milliseconde) obligatoirement renouvelé : une raison ancienne ne peut pas être réutilisée ------------------------
DROP TRIGGER IF EXISTS be_hist_no_upd;
CREATE TRIGGER be_hist_no_upd BEFORE UPDATE ON be_historique BEGIN SELECT RAISE(ABORT,'historique immuable'); END;
CREATE TRIGGER IF NOT EXISTS be_clients_raison BEFORE UPDATE ON be_clients
  WHEN NEW.raison_modif IS NULL OR trim(NEW.raison_modif) = '' OR NEW.maj_le IS OLD.maj_le OR NEW.id IS NOT OLD.id OR NEW.archive NOT IN (0,1)
  BEGIN SELECT RAISE(ABORT,'be_clients : raison de modification obligatoire, identifiant figé'); END;
CREATE TRIGGER IF NOT EXISTS be_dossiers_raison BEFORE UPDATE ON be_dossiers
  WHEN NEW.raison_modif IS NULL OR trim(NEW.raison_modif) = '' OR NEW.maj_le IS OLD.maj_le OR NEW.id IS NOT OLD.id OR NEW.client_id IS NOT OLD.client_id
  BEGIN SELECT RAISE(ABORT,'be_dossiers : raison de modification obligatoire, identifiant et client figés'); END;
DROP TRIGGER IF EXISTS be_clients_hist;
CREATE TRIGGER be_clients_hist AFTER UPDATE ON be_clients BEGIN
  INSERT INTO be_historique(table_nom, element_id, ancienne_valeur, raison) VALUES ('be_clients', OLD.id,
    json_object('nom',OLD.nom,'type_client',OLD.type_client,'telephone',OLD.telephone,'whatsapp',OLD.whatsapp,
      'email',OLD.email,'adresse',OLD.adresse,'ile',OLD.ile,'localite',OLD.localite,'gps',OLD.gps,
      'utilisateur_id',OLD.utilisateur_id,'prospect_id',OLD.prospect_id,'consentement',OLD.consentement,
      'archive',OLD.archive,'maj_le',OLD.maj_le,'raison_modif',OLD.raison_modif), NEW.raison_modif);
END;
DROP TRIGGER IF EXISTS be_dossiers_hist;
CREATE TRIGGER be_dossiers_hist AFTER UPDATE ON be_dossiers BEGIN
  INSERT INTO be_historique(table_nom, element_id, ancienne_valeur, raison) VALUES ('be_dossiers', OLD.id,
    json_object('type_projet',OLD.type_projet,'description_besoins',OLD.description_besoins,'lieu_projet',OLD.lieu_projet,
      'canal',OLD.canal,'statut',OLD.statut,'responsable',OLD.responsable,'date_relance',OLD.date_relance,
      'date_premiere_reponse',OLD.date_premiere_reponse,'bureau_projet_id',OLD.bureau_projet_id,'maj_le',OLD.maj_le,
      'raison_modif',OLD.raison_modif), NEW.raison_modif);
END;

-- 6. Documents : identité figée, métadonnées modifiables avec raison et historique -----------------------
CREATE TRIGGER IF NOT EXISTS be_docs_identite_fixe BEFORE UPDATE OF id, dossier_id, ajoute_par, ajoute_le ON be_documents
  BEGIN SELECT RAISE(ABORT,'be_documents : identité et rattachement en lecture seule'); END;
CREATE TRIGGER IF NOT EXISTS be_docs_raison BEFORE UPDATE ON be_documents
  WHEN NEW.raison_modif IS NULL OR trim(NEW.raison_modif) = '' OR NEW.maj_le IS OLD.maj_le OR NEW.confidentiel NOT IN (0,1) OR NEW.visible_client NOT IN (0,1)
    OR (NEW.confidentiel = 1 AND NEW.visible_client = 1)
  BEGIN SELECT RAISE(ABORT,'be_documents : raison obligatoire ; indicateurs invalides ou document confidentiel visible client'); END;
CREATE TRIGGER IF NOT EXISTS be_docs_hist AFTER UPDATE ON be_documents BEGIN
  INSERT INTO be_historique(table_nom, element_id, ancienne_valeur, raison) VALUES ('be_documents', OLD.id,
    json_object('categorie',OLD.categorie,'type_mime',OLD.type_mime,'taille',OLD.taille,'media_id',OLD.media_id,
      'confidentiel',OLD.confidentiel,'visible_client',OLD.visible_client,'maj_le',OLD.maj_le,'raison_modif',OLD.raison_modif),
    NEW.raison_modif);
END;

-- 7. Référentiel des statuts : aucun nouveau code hors migration ------------------------------------------
CREATE TRIGGER IF NOT EXISTS be_statuts_no_ins BEFORE INSERT ON be_statuts
  WHEN NOT EXISTS (SELECT 1 FROM be_statuts WHERE code = NEW.code)
  BEGIN SELECT RAISE(ABORT,'be_statuts : référentiel figé, passer par une migration'); END;

-- 8. Vues client : uniquement les devis envoyés (ni brouillon, ni remplacé) et les kits qu'ils proposent ----
DROP VIEW IF EXISTS be_vue_client_kits;
DROP VIEW IF EXISTS be_vue_client_devis;
CREATE VIEW be_vue_client_devis AS
  SELECT numero, version, dossier_id, kit_id, kit_version, date_envoi, validite_jours, montant_eur, montant_kmf,
         remise_eur, conditions_paiement, delai_livraison, delai_installation, garanties, pdf_document_id, statut_actuel
  FROM be_devis_courants
  WHERE date_envoi IS NOT NULL AND statut_actuel IN ('envoye','accepte','refuse','expire');
CREATE VIEW be_vue_client_kits AS
  SELECT k.dossier_id, k.id, k.version, k.libelle, k.onduleur_kw, k.onduleur_kva,
         k.batterie_kwh_nominal, k.batterie_kwh_utile, k.pv_nb_modules, k.pv_module_w, k.pv_kwc,
         k.performances, k.avantages, k.limites
  FROM be_kits k
  WHERE EXISTS (SELECT 1 FROM be_vue_client_devis v WHERE v.kit_id = k.id AND v.kit_version = k.version AND v.dossier_id = k.dossier_id);
DROP VIEW IF EXISTS be_vue_client_documents;
CREATE VIEW be_vue_client_documents AS
  SELECT id, dossier_id, categorie, nom_original, type_mime, taille, ajoute_le
  FROM be_documents WHERE visible_client = 1 AND confidentiel = 0;

INSERT OR IGNORE INTO be_migrations(nom) VALUES ('0003_correctifs_contre_expertise.sql');
