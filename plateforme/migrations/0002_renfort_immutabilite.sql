-- 0002 — Renfort de l'immutabilité (faille trouvée en auto-contrôle le 12/12/2026) :
-- « INSERT OR REPLACE » / « REPLACE INTO » supprimait puis réinsérait une ligne existante sans déclencher
-- les triggers BEFORE DELETE (recursive_triggers désactivé). Un trigger BEFORE INSERT ignore désormais toute
-- insertion dont la clé existe déjà : l'original est conservé, un renvoi identique reste sans effet (idempotence).

CREATE TRIGGER IF NOT EXISTS be_etudes_no_replace BEFORE INSERT ON be_etudes WHEN EXISTS (SELECT 1 FROM be_etudes WHERE id = NEW.id AND version = NEW.version) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_kits_no_replace BEFORE INSERT ON be_kits WHEN EXISTS (SELECT 1 FROM be_kits WHERE id = NEW.id AND version = NEW.version) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_kits_interne_no_replace BEFORE INSERT ON be_kits_interne WHEN EXISTS (SELECT 1 FROM be_kits_interne WHERE kit_id = NEW.kit_id AND version = NEW.version) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_devis_no_replace BEFORE INSERT ON be_devis WHEN EXISTS (SELECT 1 FROM be_devis WHERE numero = NEW.numero AND version = NEW.version) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_contributions_no_replace BEFORE INSERT ON be_contributions WHEN EXISTS (SELECT 1 FROM be_contributions WHERE id = NEW.id) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_echanges_no_replace BEFORE INSERT ON be_echanges WHEN EXISTS (SELECT 1 FROM be_echanges WHERE id = NEW.id) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_documents_no_replace BEFORE INSERT ON be_documents WHEN EXISTS (SELECT 1 FROM be_documents WHERE id = NEW.id) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_clients_no_replace BEFORE INSERT ON be_clients WHEN EXISTS (SELECT 1 FROM be_clients WHERE id = NEW.id) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_dossiers_no_replace BEFORE INSERT ON be_dossiers WHEN EXISTS (SELECT 1 FROM be_dossiers WHERE id = NEW.id) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_statuts_no_replace BEFORE INSERT ON be_statuts WHEN EXISTS (SELECT 1 FROM be_statuts WHERE code = NEW.code) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_statuts_historique_no_replace BEFORE INSERT ON be_statuts_historique WHEN EXISTS (SELECT 1 FROM be_statuts_historique WHERE id = NEW.id) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_historique_no_replace BEFORE INSERT ON be_historique WHEN EXISTS (SELECT 1 FROM be_historique WHERE id = NEW.id) BEGIN SELECT RAISE(IGNORE); END;
CREATE TRIGGER IF NOT EXISTS be_devis_statuts_no_replace BEFORE INSERT ON be_devis_statuts WHEN EXISTS (SELECT 1 FROM be_devis_statuts WHERE id = NEW.id) BEGIN SELECT RAISE(IGNORE); END;

-- Référentiel des statuts : figé (toute évolution passe par une nouvelle migration)
CREATE TRIGGER IF NOT EXISTS be_statuts_no_upd BEFORE UPDATE ON be_statuts BEGIN SELECT RAISE(ABORT,'be_statuts : référentiel figé, passer par une migration'); END;
CREATE TRIGGER IF NOT EXISTS be_statuts_no_del BEFORE DELETE ON be_statuts BEGIN SELECT RAISE(ABORT,'be_statuts : référentiel figé'); END;
